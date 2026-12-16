<p align="center">
  <img src="assets/crow.ico" alt="CROWC logo" width="128">
</p>

# CROWC

A small typed language that parses into an AST, generates C, and compiles
executables with TinyCC.

Source files use the `.rv` extension.

## Clone and install

Clone the repository with its TinyCC and VS Code extension submodules:

```sh
git clone --recurse-submodules https://github.com/HolliShake/crowc.git
cd crowc
```

If the repository was cloned without submodules, initialize them from the
repository root:

```sh
git submodule update --init --recursive
```

Use Python 3.10 or newer. Install the platform build tools before packaging:

- Windows: install MinGW-w64 and make sure `gcc` is available on `PATH`.
- macOS: install the Xcode Command Line Tools with `xcode-select --install`.
- Debian/Ubuntu: install `python3`, `python3-venv`, `build-essential`, and `git`:

  ```sh
  sudo apt update
  sudo apt install python3 python3-venv build-essential git
  ```

Create and activate a virtual environment, then install PyInstaller from
`requirements.txt`:

```powershell
# Windows PowerShell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

```sh
# macOS/Linux
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Build and install a release

From the repository root, build a release for the current operating system:

```sh
python package.py
```

The build requires the TinyCC submodule, PyInstaller, and a C compiler. Windows
uses the checked-in `third_party/tinycc/win32/build-tcc.bat` with MinGW-w64;
macOS and Linux use TinyCC's `configure` script and `make`. The script builds
for the host platform and does not cross-compile. To select a compiler, pass
`--compiler PATH`, for example `python package.py --compiler clang`.

The distributable is assembled in `release/`, with `crowc.exe` on Windows or
`crowc` on macOS/Linux, the `core/` and `tests/` directories, and the TinyCC
runtime library, headers, and support archive. Run it from the repository root
or another directory with a source path:

```sh
# Windows PowerShell
.\release\crowc.exe -f .\path\to\program.rv -r

# macOS/Linux
./release/crowc -f ./path/to/program.rv -r
```

Import `core:c/math` for C math functions such as `math.sin()` and `math.sqrt()`;
the module includes `<math.h>` and links the platform math library. The
packaging script can reuse existing platform outputs with `--skip-tinycc` and
`--skip-pyinstaller`.

## Command line

```text
python3 main.py -f file.rv
python3 main.py --file file.rv --out build/file
python3 main.py -f file.rv --run
python3 main.py -f file.rv --transpile
python3 main.py -f file.rv --transpile --out out.c
python3 main.py --help
python3 main.py -f file.rv -s path/to/helper.c
python3 main.py -f file.rv -s 'path/to/*.c'
python3 main.py -f file.rv -s 'path/to/**/*.c'
python3 main.py --lsp-serve
```

- `-f`, `--file`: source file to compile or transpile.
- `-r`, `--run`: compile and run the executable, returning its exit status.
- `-t`, `--transpile`: generate C without producing an executable.
- `-o`, `--out`: executable or C output path.
- `-h`, `--help`: display CLI help.
- `-s`, `--source`: add a C source file or glob pattern. Repeatable.
- `-L PATH`: add a library search path. Repeatable.
- `-l NAME`: link against a library. Repeatable.
- `--lsp-serve`: run the CROWC language server over standard input/output.

With `--file` only, the executable is named after the source stem. The default
transpile output is `out.c`.

## Language server

Start the CROWC language server with either command:

```text
python3 main.py --lsp-serve
python3 -m compiler.lsp
```

Configure your editor's language-server client to launch one of these commands
using standard input/output (stdio). Run it from the repository root, or set
the working directory to the repository root. The server publishes compiler
parser diagnostics for open `.rv` documents and supports full-document open,
change, and close notifications. It also completes public declarations from
imported modules after a module alias and dot (for example, `utils.`).

## Supported syntax

### Types and declarations

Types can be named identifiers or built-in types:

- Signed integers: `i8`, `i16`, `i32`, `i64`
- Unsigned integers: `u8`, `u16`, `u32`, `u64`
- Pointer-sized unsigned integer: `usize` (`size_t` in C)
- Floating point: `f32`, `f64`
- Other built-ins: `bool`, `char`, `str`, `void`
- Pointers: `*T`, `**T`
- Fixed-size arrays: `[size]T`

Function parameters and return types are explicit:

```text
pub fn add(left: i32, right: i32): i32 {
    return left + right;
}
```

The compiler provides target-platform boolean constants that can be used in
conditions:

```text
if (OSWIN) {
    // Windows-specific behavior
}
```

Available OS constants are `OSWIN`, `OSMAC`, `OSLINUX`, `OSBSD`, and `TERMUX`.
`BIT32` and `BIT64` report pointer width. Architecture constants are
`ARCH_X86`, `ARCH_X86_64`, `ARCH_ARM`, and `ARCH_AARCH64`. They are evaluated
by the C compiler for the generated program's target. `TERMUX` is true for
Android targets, including Termux.

Imports load `.rv` modules. A prefixed import such as `import "core:io" as io;`
resolves relative to the script or executable directory as `core/io.rv`.
Relative imports resolve from the importing file, for example
`import "./math" as math;` loads `math.rv` beside the current module. Module
paths are loaded once, so circular dependencies are safely handled.

The `core:io` module provides `print()`, `println()`, and `scan(prompt)`.
`scan()` reads one line without its newline and returns a dynamically allocated
string; release it with `io.free_string()`. It returns `null` if it cannot
allocate the result.

The `core:map` module provides a generic `Map<K, V>` for key/value storage.
Keys are hashed from their object bytes and compared with `==`, so equal keys
must have identical object representations. `str` keys use pointer identity,
not string-content equality.

```text
import "./math" as math;
import "core:io" as io;

fn main(): i32 {
    io.println("hello");
    let name: str = io.scan("Name: ");
    io.free_string(name);
    return math.answer();
}
```

C headers and external C functions can be declared with `include`:

```text
include "<stdio.h>" {
    fn printf(__fmt: const str, ...): i32;
}

include "<string.h>" {
    fn memcpy(dst: *void, src: *void, n: usize): *void as c_memcpy;
}

pub fn println(s: str): void {
    printf("%s\n", s);
}
```

The include body contains C function prototypes. The header is emitted in the
generated C module, and the function names are registered in source scope.
Append `as alias` to a prototype to register the alias instead of the declared
name in Crow scope and emit a module-qualified C macro mapping it to the
declared C function. For example, module `c` emits
`#define c_c_memcpy memcpy`, so `c_memcpy(...)` calls the C function `memcpy`.
Append `link "m"` after a header path to have the compiler automatically link
that library when building an executable, including when the include is in an
imported module.
Use `include "./local.h" { ... }` for a local header. Existing relative
headers resolve from the directory containing the `.rv` source file; otherwise
the C compiler searches for them normally. The form
`include "\"./local.h\"" { ... }` is also supported.

Top-level declarations include `struct`, `union`, `fn`, `var`, and `const`.
`pub` can mark top-level declarations and struct/union members. Structs support
fields and methods; unions support fields only. Fields end in semicolons.

```text
pub struct Point {
    pub x: i32;
    y: i32;

    pub fn reset(): void {}
}

union Number {
    integer: i32;
    decimal: f64;
}

const LIMIT: i32 = 10;
var origin: Point;
```

Structs can declare type parameters. Supply every type argument explicitly in
type annotations, literals, and `new` expressions; nested generic structs are
supported. Unions remain non-generic.
Struct methods can declare their own type parameters. Calls infer those types
from arguments, or accept explicit type arguments after the method name.

```text
struct Box<T> {
    value: T;

    pub fn echo<U>(value: U): U {
        return value;
    }
}

let integer: Box<i32> = Box<i32> { value = 42 };
let nested: Box<Box<str>> = Box<Box<str>> {
    value = Box<str> { value = "text" }
};

let text: str = integer.echo("text");
let number: i32 = integer.echo<i32>(42);
```

Struct literals create values through `__create`. A struct may define
`construct()` to initialize itself before the supplied field values are copied
over.

```text
struct Builder {
    value: i32;

    fn construct(): void {
        self.value = 0;
    }

    pub fn append(value: i32): void {
        self.value += value;
    }
}

let builder: Builder = Builder { value = 0 };
let heap: *Builder = new Builder { value = 0 };
builder.append(1);
heap.append(1);
heap.free();
```

The default `free()` method frees heap-allocated structs. `construct()` is
called once for both `Builder { ... }` values and `new Builder { ... }`
pointers.

`StringBuilder` provides heap-managed text operations:

```text
let builder: StringBuilder = StringBuilder {};
builder.append("hello");
builder.append(" world");
builder.clear();
builder.append("safe");
builder.destroy();
```

`append()` reallocates safely, `clear()` resets the text, and `to_string()`
returns an independently allocated copy. Release that copy with
`io.free_string()` or C `free()`. `destroy()` releases the builder's internal
buffer; for a builder created with `new`, call `destroy()` and then `free()` to
release the heap-allocated struct as well.

Block declarations support `let` and `const`. A `for` initializer can use
`var`, `let`, or `const`. Declarations use `name: type`, with an optional
initializer.

Methods and variables use snake_case. Struct fields, parameters, locals,
globals, and constants follow the same naming rule.

```text
let old_length: usize = 10;
pub fn append_text(s: str): void {}
```

### Expressions

Expressions include identifiers; integer, decimal, boolean, null, and
single- or double-quoted string literals; parenthesized expressions; and array
literals. Calls, member access, indexing, and postfix `++`/`--` are supported.
Strings support `\n`, `\t`, `\r`, `\v`, `\f`, `\0`, `\\`, `\'`, `\"`, and
Unicode `\u`/`\U` escapes. Line (`//`) and block (`/* ... */`) comments are
supported.
`sizeof(Type)` returns the size of an object type as `usize`.

Supported operators, from lower to higher precedence:

1. Assignments: `=`, `+=`, `-=`, `*=`, `/=`, `%=`, `<<=`, `>>=`, `&=`, `|=`,
   `^=`
2. Logical OR `||`
3. Logical AND `&&`
4. Bitwise OR `|`
5. Bitwise XOR `^`
6. Bitwise AND `&`
7. Equality: `==`, `!=`
8. Comparisons: `<`, `<=`, `>`, `>=`
9. Shifts: `<<`, `>>`
10. Addition and subtraction: `+`, `-`
11. Multiplication, division, and remainder: `*`, `/`, `%`
12. Unary: `!`, `+`, `-`
13. Casts: `as Type`

Use `as` to convert between arithmetic types, between pointer types, or between
integer and pointer types:

```text
let value: i32 = 100 as i8;
```

Ternary expressions use `condition ? true_value : false_value`. They are
right-associative and require matching branch types:

```text
let value: i32 = enabled ? 10 : 20;
```

Assignments are right-associative; the other binary operators are
left-associative.

### Error results

Prefix a return type with `!` to return either a value or an `Error`. Returning
a value constructs a successful result; returning `error("message")` constructs
an error using the call site's file, line, and column. The generated result
exposes `result`, `is_error`, and `error` fields. `Error` contains `file`,
`message`, `line`, and `column`.
Call `panic(err)` to print an error's source location and message to standard
error, then terminate with a failure status.

```text
fn parse_value(fail: bool): !i32 {
    if (fail) {
        return error("invalid value");
    }
    return 42;
}

fn main(): i32 {
    let outcome: !i32 = parse_value(false);
    if (outcome.is_error) {
        return 1;
    }
    let value: i32 = outcome.result;
    if (value != 42) {
        return 2;
    }
    return 0;
}
```

Result values can be returned directly from another function with the same
`!T` type to pass the success or error through unchanged.

Fixed arrays provide a real `length()` method that returns `usize`:

```text
let values: [10]i32 = [1,2,3];
if (values.length() != 10) {
    return 1;
}
```

`get(index)` returns a checked `!T` result and carries an `Error` when the
index is out of range. `set(index, value)` validates the index and returns
`false` without changing the array when it is out of range:

```text
let item: !i32 = values.get(2);
if (item.is_error) {
    return 1;
}
if (!values.set(2, 42)) {
    return 2;
}
```

### Statements

Supported statements include blocks, variable declarations, expression and
empty statements, `if`/`else`, `switch`, `for`, `while`, `do`/`while`,
`return`, `break`, and `continue`.

`if` conditions use parentheses. Branches can be blocks or expression lists
introduced by `:`; colon branches end with a semicolon:

```text
if (value > 0) {
    return value;
} else {
    return 0;
}
```

For expression-only branches, use a colon and end the expression list with a
semicolon:

```text
if (enabled): result = 1;
else: result = 0;
```

`switch` cases can have comma-separated expressions. Case bodies continue up
to the next `case`, `default`, or closing brace; use `break` when a case should
stop the switch:

```text
switch (value) {
    case 1, 2:
        return 2;
    default:
        return 0;
}
```

`for` loops use `for (initializer; condition; mutation) statement`; the
initializer, condition, and mutation may be omitted. `while` loops use
`while (condition) statement`. A `do`/`while` loop uses
`do statement while (condition);`.

### Imports and public names

Imported functions are called through the import alias:

```text
io.println("hello");
helper.value();
```

A bare exported function member can also be lowered to its alias-prefixed C
name:

```text
helper.value;
```

Imported modules expose declarations marked `pub`. Relative and prefixed
imports are loaded once; circular dependencies are handled as one dependency
graph.

Public modules can export functions, variables, constants, structs, and unions.
Qualified names use the import alias:

```text
let p: lib.Point = lib.Point { x = 7 };
let value: i32 = lib.value;
lib.println("hello");
```

Public struct fields and methods are accessible wherever the type is available.
Private struct fields and methods can only be accessed through `self` inside a
method of that struct. Union fields have no `self` context, so only public union
fields can be accessed.

### Test suite

The `tests/` directory contains smoke tests for declarations, expressions,
blocks, conditionals, loops, switch statements, imports, C includes, and
struct construction. `tests/module/stress.test.rv` exercises nested loops, switches,
stack and heap structs, constructors, methods, include calls, and free.

The repository includes a TinyCC binding for executable compilation. TinyCC
runtime headers and libraries are available under `third_party/tinycc-runtime`;
the full TinyCC source checkout remains available as a Git submodule under
`third_party/tinycc`. Packaged executables use the `third_party/tinycc-runtime`
directory beside the executable.

TinyCC is licensed separately from this project under LGPL-2.1. See
`THIRD_PARTY_NOTICES` and `third_party/tinycc/COPYING` for the notice and
license text.

## Roadmap

- [x] Resolve relative, prefixed, and circular imports.
- [x] Generate C from the AST.
- [x] Compile executables through TinyCC.
- [x] Import public struct and union types with qualified names.
- [x] Expose public struct and union fields and methods across modules.
- [x] Export and import public variables and constants.
- [x] Complete public struct and union member visibility across modules.
- [x] Implement module export validation for types and variables.
