# mark-I-transpiler

A parser front end for a small language intended to transpile to C. The current
implementation parses source into an AST; C code generation is not available
yet.

## Supported syntax

### Types and declarations

Types can be named identifiers or built-in types:

- Signed integers: `i8`, `i16`, `i32`, `i64`
- Unsigned integers: `u8`, `u16`, `u32`, `u64`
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

Top-level imports use an identifier as the module name, with an optional
identifier alias:

```text
import math;
import collections as collections;
```

Imports load `.mt` modules. A prefixed import such as `import "core:io" as io;`
resolves relative to the script or executable directory as `core/io.mt`.
Relative imports resolve from the importing file, for example
`import "./math" as math;` loads `math.mt` beside the current module. Module
paths are loaded once, so circular dependencies are safely handled.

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

Block declarations support `let` and `const`. A `for` initializer can use
`var`, `let`, or `const`. Declarations use `name: type`, with an optional
initializer.

### Expressions

Expressions include identifiers; integer, decimal, boolean, null, and
single- or double-quoted string literals; parenthesized expressions; and array
literals. Calls, member access, indexing, and postfix `++`/`--` are supported.
Strings support common escapes and Unicode `\u`/`\U` escapes. Line (`//`) and
block (`/* ... */`) comments are supported.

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

Assignments are right-associative; the other binary operators are
left-associative.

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

## Roadmap

- [ ] Resolve imported modules.
- [ ] Implement the compiler/transpiler backend, including C code generation.
