"""Generate C source code from the transformed AST.

Assumed node layout (matching how transformer.py reads parser nodes):

    program               a = first declaration
    struct declaration    a = name, b = first member
    function declaration  a = name, b = first parameter, c = return type,
                          d = first body statement
    field / parameter     a = name, b = type

Regions, in order:

    Imports
    Constants
    Common utilities
    Names and literals
    Types and default values
    Constant expressions
    Variable declarations
    Intrinsics
    Expressions
    Statements
    Functions and types
    Program assembly
    Public entry point
"""

# region Imports

from __future__ import annotations

import os
from collections.abc import Callable, Iterator

from compiler.ast import (
    Ast,
    AstType,
    get_operator_by_type,
    is_binary_assignment,
    is_binary_expression,
)
from compiler.error import raise_compile_error
from compiler.keyword import KEY_NEW, KEY_STRUCT, KEY_UNION
from compiler.module import ModuleGraph, resolve_module_path
from compiler.parser import Parser
from compiler.transformer import (
    _decode_string,
    _get_module_name,
    transform_ast,
)
from compiler.typetag import (
    ArrayType,
    Char,
    FunctionType,
    PointerType,
    ResultType,
    Str,
    StructType,
    TypeTag,
    UnionType,
    Void,
)

# endregion


# region Constants

_INDENT = "    "

_VARIABLE_DECLARATIONS = (
    AstType.VAR_DECLARATION,
    AstType.LET_DECLARATION,
    AstType.CONST_DECLARATION,
)

# Statements that may appear at the top level. C only allows them in a function.
_TOP_LEVEL_STATEMENTS = (
    AstType.EXPRESSION_STATEMENT,
    AstType.EMPTY_STATEMENT,
    AstType.BLOCK_STATEMENT,
    AstType.IF_STATEMENT,
    AstType.SWITCH_STATEMENT,
    AstType.FOR_STATEMENT,
    AstType.WHILE_STATEMENT,
    AstType.DO_WHILE_STATEMENT,
)

# A switch case ending in one of these needs no extra `break`.
_JUMP_STATEMENTS = (
    AstType.BREAK_STATEMENT,
    AstType.CONTINUE_STATEMENT,
    AstType.RETURN_STATEMENT,
)

# Literals that C accepts as a global initial value without further checks.
_SCALAR_LITERALS = (
    AstType.INT,
    AstType.NUM,
    AstType.BOOL,
    AstType.STR,
    AstType.NULL,
)

# get_operator_by_type() rejects unary operators, so they are listed here.
_UNARY_OPERATORS = {
    AstType.UNARYNOT: "!",
    AstType.UNARYPLUS: "+",
    AstType.UNARYMINUS: "-",
}

_PREFIX_OPERATORS = {
    **_UNARY_OPERATORS,
    AstType.UNARYPLUS2: "++",
    AstType.UNARYMINUS2: "--",
    AstType.UNARYADDRESS: "&",
    AstType.UNARYDEREFERENCE: "*",
}

_POSTFIX_OPERATORS = {
    AstType.POSTINC: "++",
    AstType.POSTDEC: "--",
}

_COMMON_ESCAPES = {
    "\\": "\\\\",
    "\n": "\\n",
    "\r": "\\r",
    "\t": "\\t",
    "\v": "\\v",
    "\f": "\\f",
}
_STRING_ESCAPES = {**_COMMON_ESCAPES, '"': '\\"'}
_CHAR_ESCAPES = {**_COMMON_ESCAPES, "'": "\\'"}

_STANDARD_HEADERS = (
    "<stdbool.h>",
    "<stddef.h>",
    "<stdint.h>",
    "<stdio.h>",
    "<stdlib.h>",
)

_PLATFORM_HEADER = """\
#if defined(_WIN32) || defined(_WIN64)
#define OSWIN 1
#else
#define OSWIN 0
#endif

#if defined(__APPLE__) && defined(__MACH__)
#define OSMAC 1
#else
#define OSMAC 0
#endif

#if defined(__linux__) || defined(__ANDROID__)
#define OSLINUX 1
#else
#define OSLINUX 0
#endif

#if defined(__FreeBSD__) || defined(__NetBSD__) || defined(__OpenBSD__) || defined(__DragonFly__)
#define OSBSD 1
#else
#define OSBSD 0
#endif

#if defined(__ANDROID__)
#define TERMUX 1
#else
#define TERMUX 0
#endif

#if UINTPTR_MAX == UINT32_MAX
#define BIT32 1
#define BIT64 0
#elif UINTPTR_MAX == UINT64_MAX
#define BIT32 0
#define BIT64 1
#else
#define BIT32 0
#define BIT64 0
#endif

#if defined(__x86_64__) || defined(__amd64__) || defined(_M_X64)
#define ARCH_X86 0
#define ARCH_X86_64 1
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__i386__) || defined(_M_IX86)
#define ARCH_X86 1
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__aarch64__) || defined(_M_ARM64)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 1
#elif defined(__arm__) || defined(_M_ARM)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 1
#define ARCH_AARCH64 0
#else
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#endif
"""

_C_KEYWORDS = frozenset(
    """
    auto break case char const continue default do double else enum extern
    float for goto if inline int long register restrict return short signed
    sizeof static struct switch typedef union unsigned void volatile while
    _Alignas _Alignof _Atomic _Bool _Complex _Generic _Imaginary _Noreturn
    _Static_assert _Thread_local
    alignas alignof bool constexpr false nullptr static_assert thread_local
    true typeof typeof_unqual
    """.split()
)

# endregion


# region Common utilities


def _iter_nodes(node: Ast | None) -> Iterator[Ast]:
    """Yield each node of a linked AST list."""
    while node is not None:
        yield node
        node = node.next


def _iter_tree_nodes(node: Ast | None) -> Iterator[Ast]:
    """Yield every node reachable through AST child and list links."""
    pending = [node]
    seen: set[int] = set()
    while pending:
        current = pending.pop()
        if current is None or id(current) in seen:
            continue
        seen.add(id(current))
        yield current
        pending.extend(
            (
                current.a,
                current.b,
                current.c,
                current.d,
                current.next,
                current.generic_parameters,
                current.generic_arguments,
            )
        )


def _indent(lines: list[str], levels: int = 1) -> list[str]:
    prefix = _INDENT * levels
    return [f"{prefix}{line}" for line in lines]


def _guarded(code: str, guard: str) -> str:
    """Wrap code in a preprocessor guard."""
    return f"#ifndef {guard}\n#define {guard}\n{code}\n#endif"


# endregion


# region Names and literals


def _escape(char: str, escapes: dict[str, str]) -> str:
    if char in escapes:
        return escapes[char]
    if ord(char) < 32 or ord(char) == 127:
        return f"\\{ord(char):03o}"
    return char


def _c_string_literal(value: str) -> str:
    """Return a Python string as a C string literal."""
    body = "".join(_escape(char, _STRING_ESCAPES) for char in value)
    return f'"{body}"'


def _line_directive(p: Parser, position) -> str:
    filename = _c_string_literal(p.source_file.path)
    return f"#line {position.line + 1} {filename}"


def _name(p: Parser, node: Ast | str, position) -> str:
    """Return a C-safe name from a terminal node or a plain string."""
    name = node if isinstance(node, str) else node.value
    if name in _C_KEYWORDS:
        raise_compile_error(
            p.source_file, f"'{name}' is a reserved word in C", position
        )
    return name


def _text_literal(node: Ast) -> str:
    """Convert a string token to a C string or character literal."""
    value = _decode_string(node.value)

    if isinstance(node.data_type, Char):
        return f"'{_escape(value, _CHAR_ESCAPES)}'"

    return _c_string_literal(value)


def _number_literal(value: int | float | str) -> str:
    """Convert a number token to a spelling that C accepts."""
    text = str(value).replace("_", "")
    prefix = text[:2].lower()

    if prefix == "0b":  # binary literals are not standard C11
        return str(int(text, 2))
    if prefix == "0o":  # C spells octal with a leading zero
        return f"0{text[2:]}"
    return text


def _integer_literal(node: Ast) -> str:
    """Spell an integer, keeping the C type of a folded result."""
    if not getattr(node, "folded", False):
        return _number_literal(node.value)

    value = node.value
    # e.g. `int64_t` -> `INT64_C`, a standard macro from <stdint.h>.
    c_type = node.data_type.C()
    bits = int("".join(filter(str.isdigit, c_type)))
    unsigned = c_type.startswith("u")
    needs_macro = bits > 32 or (bits == 32 and unsigned)
    macro = f"{'U' if unsigned else ''}INT{bits}_C"

    def spell(magnitude: int) -> str:
        return f"{macro}({magnitude})" if needs_macro else str(magnitude)

    # The smallest signed value cannot be written as a single literal.
    if not unsigned and value == -(2 ** (bits - 1)):
        return f"(-{spell(-(value + 1))} - 1)"
    if value < 0:
        return f"-{spell(-value)}"
    return spell(value)


def _boolean_literal(node: Ast) -> str:
    return str(node.value).lower()


# endregion


# region Types and default values


def _data_fields(data_type: TypeTag) -> list:
    """Return the fields of a type that store data, skipping methods."""
    return [
        field
        for field in getattr(data_type, "fields", None) or []
        if not isinstance(field, FunctionType)
    ]


def _const_type(data_type: TypeTag) -> str:
    # For a pointer or `str`, the variable itself is what must be constant.
    if isinstance(data_type, (PointerType, Str)):
        return f"{data_type.C()} const"
    return f"const {data_type.C()}"


def _array_braces(array_type: ArrayType, elements: list[str], index: int) -> str:
    """Generate the braces of an array: `elements`, `capacity` and `index`."""
    fields = [f".capacity = {array_type.length}", f".index = {index}"]
    if elements:
        fields.insert(0, f".elements = {{{', '.join(elements)}}}")
    return f"{{{', '.join(fields)}}}"


def _default_value(data_type: TypeTag) -> str | None:
    """Return the initial value of a type that holds arrays, or None.

    Zero-filling is not enough for these: each array needs its `capacity`.
    A union is left zeroed, because its members share storage.
    """
    if isinstance(data_type, ArrayType):
        element = _default_value(data_type.element_type)
        elements = [] if element is None else [element] * data_type.length
        return _array_braces(data_type, elements, 0)

    if isinstance(data_type, StructType):
        fields = _default_field_initializers(data_type)
        return f"{{{', '.join(fields)}}}" if fields else None

    return None


def _default_field_initializers(
    struct_type: StructType, skip: set[str] | frozenset[str] = frozenset()
) -> list[str]:
    """Return `.name = value` for each field that needs a non-zero default."""
    return [
        f".{field.name} = {value}"
        for field in _data_fields(struct_type)
        if field.name not in skip
        and (value := _default_value(field.type_tag)) is not None
    ]


# endregion


# region Constant expressions


def _literal_fields(p: Parser, node: Ast, value_generator: Callable) -> str:
    """Generate the braces of a struct or union literal."""
    members = list(_iter_nodes(node.b))
    fields = [
        f".{_name(p, member.a, member.position)} = {value_generator(p, member.b)}"
        for member in members
    ]

    if isinstance(node.data_type, StructType):
        given = {member.a.value for member in members}
        fields.extend(_default_field_initializers(node.data_type, given))

    # Unnamed members are zeroed, including `dynamic`. C11 rejects `{}`.
    return f"{{{', '.join(fields) or '0'}}}"


def _array_items(p: Parser, node: Ast, value_generator: Callable) -> str:
    """Generate the braces of an array literal."""
    array_type = node.data_type
    if not isinstance(array_type, ArrayType):
        raise_compile_error(
            p.source_file,
            "an array literal needs a known array type, such as a declaration",
            node.position,
        )

    elements = [value_generator(p, item) for item in _iter_nodes(node.a)]
    count = len(elements)

    # Missing elements are zero, but nested arrays still need their `capacity`.
    default = _default_value(array_type.element_type)
    if default is not None:
        elements.extend([default] * (array_type.length - count))

    return _array_braces(array_type, elements, count)


def _constant_expression(p: Parser, node: Ast) -> str:
    """Generate an expression that C accepts as a global initializer."""
    ast_type = node.ast_type

    if ast_type == AstType.INT:
        return _integer_literal(node)

    if ast_type == AstType.NUM:
        return _number_literal(node.value)

    if ast_type == AstType.NULL:
        return "NULL"

    if ast_type == AstType.STR:
        return _text_literal(node)

    if ast_type == AstType.BOOL:
        return _boolean_literal(node)

    if ast_type == AstType.STRUCT_LITERAL:
        return _literal_fields(p, node, _constant_expression)

    if ast_type == AstType.ARRAY:
        return _array_items(p, node, _constant_expression)

    if ast_type == AstType.PARENTHESIZED:
        inner = _constant_expression(p, node.a)
        # Braces cannot be wrapped in parentheses.
        if node.a.ast_type in (
            AstType.STRUCT_LITERAL,
            AstType.ARRAY,
            AstType.PARENTHESIZED,
        ):
            return inner
        return f"({inner})"

    if ast_type in _UNARY_OPERATORS:
        return f"{_UNARY_OPERATORS[ast_type]}({_constant_expression(p, node.a)})"

    if is_binary_expression(ast_type):
        left = _constant_expression(p, node.a)
        right = _constant_expression(p, node.b)
        # Parentheses keep the grouping of the AST.
        return f"({left} {get_operator_by_type(ast_type)} {right})"

    raise_compile_error(
        p.source_file, "unsupported global initializer", node.position
    )


def _is_c_constant(node: Ast) -> bool:
    """Return True if C accepts the value as a global initial value.

    Anything else, such as a call, `new`, another variable or `++`, needs code.
    An array literal goes through `__create`, which is a call, so a global
    one is assigned in the module initializer.
    """
    ast_type = node.ast_type

    if ast_type in _SCALAR_LITERALS:
        return True

    if ast_type == AstType.PARENTHESIZED:
        return not getattr(node, "address_of", False) and _is_c_constant(node.a)

    if ast_type in _UNARY_OPERATORS:
        return _is_c_constant(node.a)

    if is_binary_expression(ast_type):
        # Arithmetic on `null` is not a constant in standard C.
        return (
            not isinstance(node.data_type, PointerType)
            and _is_c_constant(node.a)
            and _is_c_constant(node.b)
        )

    if ast_type == AstType.STRUCT_LITERAL:
        return all(_is_c_constant(field.b) for field in _iter_nodes(node.b))

    return False


# endregion


# region Variable declarations


def _variables(p: Parser, node: Ast) -> list[str]:
    """Generate one C definition for each initializer of a local declaration."""
    is_const = node.ast_type == AstType.CONST_DECLARATION
    lines: list[str] = []

    for initializer in _iter_nodes(node.a):
        data_type = initializer.b.data_type
        c_type = _const_type(data_type) if is_const else data_type.C()
        name = _name(p, initializer.a, initializer.position)

        value = ""
        if initializer.c is not None:
            value = f" = {_expression_value(p, initializer.c)}"
        elif isinstance(data_type, (StructType, UnionType, ArrayType)):
            # A garbage `dynamic` flag would make `free` crash.
            value = f" = {_default_value(data_type) or '{0}'}"

        lines.append(f"{c_type} {name}{value};")

    return lines


def _global_declarations(p: Parser, node: Ast, runtime: list[str]) -> list[str]:
    """Generate globals. Values that need code are appended to `runtime`."""
    is_const = node.ast_type == AstType.CONST_DECLARATION
    lines: list[str] = []

    for initializer in _iter_nodes(node.a):
        data_type = initializer.b.data_type
        name = _name(p, initializer.a, initializer.position)
        has_value = initializer.c is not None
        deferred = has_value and not _is_c_constant(initializer.c)

        # A deferred value is assigned later, so C cannot declare it `const`.
        # The transformer still rejects assignments to it.
        c_type = (
            _const_type(data_type) if is_const and not deferred else data_type.C()
        )

        if deferred:
            runtime.append(f"{name} = {_expression_value(p, initializer.c)};")

        if has_value and not deferred:
            value = f" = {_constant_expression(p, initializer.c)}"
        else:
            # Arrays are valid even before the initializer assigns them.
            default = _default_value(data_type)
            value = "" if default is None else f" = {default}"

        lines.append(
            f"{_line_directive(p, initializer.position)}\n{c_type} {name}{value};"
        )

    return lines


# endregion


# region Intrinsics
#
# Everything the compiler provides itself rather than translating from user
# code: `sizeof`, `new`, literal constructors, `panic`, `error`, result
# wrapping, the generated `__create` / `__new` / `free` helpers, array
# helpers, the module initializer and the C entry point.

# -- Intrinsic expressions ----------------------------------------------------


def _sizeof(node: Ast) -> str:
    return f"sizeof({node.a.data_type.C()})"


def _compound_literal(p: Parser, node: Ast) -> str:
    """Generate the argument of `__create` or `__new`."""
    return f"({node.data_type.C()}){_literal_fields(p, node, _expression_value)}"


def _constructor_field_arguments(node: Ast) -> list[str]:
    """Return the `provided_*` flags for a type that has a `construct` method."""
    struct_type = node.data_type
    if not isinstance(struct_type, StructType):
        return []

    has_construct = any(
        isinstance(field, FunctionType) and field.method_name == "construct"
        for field in struct_type.fields
    )
    if not has_construct:
        return []

    given = {field.a.value for field in _iter_nodes(node.b)}
    return [str(field.name in given).lower() for field in _data_fields(struct_type)]


def _constructor_call(p: Parser, literal: Ast, helper: str) -> str:
    """Call the `__create` or `__new` helper of a struct literal."""
    arguments = [
        _compound_literal(p, literal),
        *_constructor_field_arguments(literal),
    ]
    return f"{literal.data_type.C()}__{helper}({', '.join(arguments)})"


def _struct_literal(p: Parser, node: Ast) -> str:
    if isinstance(node.data_type, ResultType):
        return _compound_literal(p, node)
    return _constructor_call(p, node, "create")


def _array_literal(p: Parser, node: Ast) -> str:
    # Same strategy as a struct literal: build a compound literal and
    # pass it through the generated `__create` helper.
    items = _array_items(p, node, _expression_value)
    type_name = node.data_type.C()
    return f"{type_name}__create(({type_name}){items})"


def _new_expression(p: Parser, node: Ast) -> str:
    # `__new` makes its own copy, so `__create` is not needed here.
    return _constructor_call(p, node.a, KEY_NEW)


def _panic_call(p: Parser, node: Ast) -> str:
    return f"CROW_panic({_expression_value(p, node.b)})"


def _error_call(p: Parser, node: Ast) -> str:
    message = _expression_value(p, node.b)
    return (
        f"Error__create((Error){{ "
        f".file = {_c_string_literal(p.source_file.path)}, "
        f".message = {message}, "
        f".line = {node.position.line + 1}, "
        f".column = {node.position.column + 1} }})"
    )


# -- Result returns -----------------------------------------------------------


def _result_return(p: Parser, node: Ast) -> str:
    """Wrap a returned value or error in the function's result type."""
    result_type = node.data_type
    type_name = result_type.C()
    value = _expression_value(p, node.a)

    if node.result_is_error:
        payload_type = result_type.result_type
        if isinstance(payload_type, (StructType, UnionType, ArrayType)):
            result_value = f"({payload_type.C()}){{0}}"
        else:
            result_value = "0"
        error_value = value
    else:
        result_value = value
        error_value = "{0}"

    return (
        f"return {type_name}__create(({type_name}){{ "
        f".result = {result_value}, "
        f".is_error = {str(node.result_is_error).lower()}, "
        f".error = {error_value} "
        "});"
    )


# -- Struct and union helpers -------------------------------------------------


def _free_if_dynamic(condition: str, gpa_prefix: str) -> list[str]:
    return [
        f"if ({condition}) {{",
        f"{_INDENT}{gpa_prefix}_GeneralPurposeAllocator_release({gpa_prefix}_runtime_allocator, self);",
        "}",
    ]


def _apply_provided_fields(type_tag: TypeTag, target: str) -> list[str]:
    """Overwrite constructed fields with the ones the caller provided."""
    lines: list[str] = []
    for field in _data_fields(type_tag):
        lines.extend([
            f"if (provided_{field.name}) {{",
            f"{_INDENT}{target}{field.name} = i.{field.name};",
            "}",
        ])
    return lines


def _create_helper_body(node: Ast, type_tag: TypeTag) -> list[str]:
    type_name = type_tag.C()

    if getattr(node, "has_construct", False):
        lines = [
            f"{type_name} instance = {{0}};",
            f"{type_name}_construct(&instance);",
            *_apply_provided_fields(type_tag, "instance."),
        ]
    else:
        lines = [f"{type_name} instance = i;"]

    if getattr(node, "has_dynamic", True):
        # `i` may be a copy of a heap object.
        lines.append("instance.dynamic = false;")

    lines.append("return instance;")
    return lines


def _new_helper_body(node: Ast, type_tag: TypeTag, gpa_prefix: str) -> list[str]:
    type_name = type_tag.C()
    lines = [
        f"{type_name}* instance = ({type_name}*){gpa_prefix}_GeneralPurposeAllocator_allocate({gpa_prefix}_runtime_allocator, sizeof({type_name}));",
        "if (instance == NULL) {",
        f'{_INDENT}fprintf(stderr, "%s:%d::OOM\\n", __FILE__, __LINE__);',
        f"{_INDENT}exit(EXIT_FAILURE);",
        "}",
    ]

    if getattr(node, "has_construct", False):
        lines.extend([
            f"*instance = ({type_name}){{0}};",
            f"{type_name}_construct(instance);",
            *_apply_provided_fields(type_tag, "instance->"),
        ])
    else:
        lines.append("*instance = i;")

    # Set after any copy, which would overwrite it.
    lines.extend(["instance->dynamic = true;", "return instance;"])
    return lines


def _helper_body(node: Ast, gpa_prefix: str) -> list[str]:
    """Return the body lines of a `__create`, `__new` or `free` helper."""
    if node.helper == "free":
        return _free_if_dynamic("self != NULL && self->dynamic", gpa_prefix)

    type_tag = node.b.b.data_type  # type of the parameter `i`
    if node.helper == "create":
        return _create_helper_body(node, type_tag)
    return _new_helper_body(node, type_tag, gpa_prefix)


# -- Array helpers ------------------------------------------------------------


def _array_definition(array_type: ArrayType) -> str:
    return "\n".join([
        f"struct {array_type.C()} {{",
        f"{_INDENT}{array_type.element_type.C()} elements[{array_type.length}];",
        f"{_INDENT}size_t capacity;",
        f"{_INDENT}size_t index;",
        "};",
    ])


def _array_guard(array_type: ArrayType) -> str:
    return f"CROW_ARRAY_{array_type.C().upper()}"


def _array_helper_prototype(array_type: ArrayType) -> str:
    name = array_type.C()
    return "\n".join([
        f"{name} {name}__create({name} i);",
        f"size_t {name}_length({name} i);",
    ])


def _array_get_helper_prototype(
    array_type: ArrayType, result_type: ResultType
) -> str:
    return (
        f"{result_type.C()} {array_type.C()}_get("
        f"{array_type.C()} i, size_t index, const char* file, int line, int column);"
    )


def _array_set_helper_prototype(array_type: ArrayType) -> str:
    return (
        f"bool {array_type.C()}_set("
        f"{array_type.C()}* self, size_t index, "
        f"{array_type.element_type.C()} value);"
    )


def _array_helper_definition(array_type: ArrayType) -> str:
    """Generate `__create`. Arrays have no `dynamic` flag, so it returns a copy."""
    name = array_type.C()
    return "\n".join([
        f"{name} {name}__create({name} i) {{",
        f"{_INDENT}{name} instance = i;",
        f"{_INDENT}return instance;",
        "}",
        f"size_t {name}_length({name} i) {{",
        f"{_INDENT}return i.capacity;",
        "}",
    ])


def _array_get_helper_definition(
    array_type: ArrayType, result_type: ResultType
) -> str:
    array_name = array_type.C()
    result_name = result_type.C()
    element_name = array_type.element_type.C()
    return "\n".join([
        f"{result_name} {array_name}_get(",
        f"{_INDENT}{array_name} i, size_t index,",
        f"{_INDENT}const char* file, int line, int column) {{",
        "    if (index >= i.capacity) {",
        f"        return {result_name}__create(({result_name}){{",
        f"            .result = ({element_name}){{0}},",
        "            .is_error = true,",
        "            .error = Error__create((Error){",
        "                .file = file,",
        '                .message = "array index is out of range",',
        "                .line = line,",
        "                .column = column",
        "            })",
        "        });",
        "    }",
        f"    return {result_name}__create(({result_name}){{",
        "        .result = i.elements[index],",
        "        .is_error = false,",
        "        .error = (Error){0}",
        "    });",
        "}",
    ])


def _array_set_helper_definition(array_type: ArrayType) -> str:
    array_name = array_type.C()
    return "\n".join([
        f"bool {array_name}_set(",
        f"{_INDENT}{array_name}* self, size_t index,",
        f"{_INDENT}{array_type.element_type.C()} value) {{",
        "    if (index >= self->capacity) {",
        "        return false;",
        "    }",
        "    self->elements[index] = value;",
        "    return true;",
        "}",
    ])


# -- Runtime support ----------------------------------------------------------


def _panic_runtime() -> str:
    """Generate the `CROW_panic` function, guarded against duplicates."""
    code = "\n".join([
        "static void CROW_panic(Error err) {",
        f'{_INDENT}fprintf(stderr, "%s:%d:%d: %s\\n",',
        f'{_INDENT * 2}(err.file != NULL ? err.file : "<unknown>"),',
        f"{_INDENT * 2}err.line,",
        f"{_INDENT * 2}err.column,",
        f'{_INDENT * 2}(err.message != NULL ? err.message : "<no message>"));',
        f"{_INDENT}exit(EXIT_FAILURE);",
        "}",
    ])
    return _guarded(code, "CROW_PANIC_IMPLEMENTATION")


def _module_init(name: str, statements: list[str]) -> str:
    """Generate the function that runs the code C forbids at global scope."""
    return "\n".join([
        f"void {name}(void) {{",
        f"{_INDENT}static bool initialized = false;",
        f"{_INDENT}if (initialized) {{",
        f"{_INDENT * 2}return;",
        f"{_INDENT}}}",
        f"{_INDENT}initialized = true;",
        *_indent(statements),
        "}",
    ])


def _c_main(
    main_function: Ast,
    init_name: str | None,
    dependency_init_names: list[str] | None = None,
    gpa_runtime_required: bool = False,
    gpa_prefix: str = "gpa",
    gpa_initializer_name: str | None = None,
) -> str:
    """Generate the C entry point, which calls the module's `main`."""
    takes_arguments = main_function.b is not None
    arguments = "(argc, argv)" if takes_arguments else "()"
    call = f"{main_function.a.value}{arguments}"

    # Globals must be ready before the program starts.
    initializers = [*(dependency_init_names or [])]
    if init_name is not None:
        initializers.append(init_name)

    body = []
    if gpa_runtime_required:
        allocator_type = f"{gpa_prefix}_GeneralPurposeAllocator"
        body.extend([
            f"static {allocator_type} {gpa_prefix}_runtime_allocator_storage;",
            f"{gpa_initializer_name or f'{gpa_prefix}_initializer'}();",
            f"{gpa_prefix}_runtime_allocator = &{gpa_prefix}_runtime_allocator_storage;",
            f"{gpa_prefix}_GeneralPurposeAllocator_construct({gpa_prefix}_runtime_allocator);",
        ])
    body.extend(f"{name}();" for name in initializers)
    if isinstance(main_function.c.data_type, Void):
        body.append(f"{call};")
        if gpa_runtime_required:
            body.extend([
                f"{gpa_prefix}_GeneralPurposeAllocator_destroy({gpa_prefix}_runtime_allocator);",
                f"{gpa_prefix}_runtime_allocator = NULL;",
            ])
        body.append("return 0;")
    else:
        if gpa_runtime_required:
            body.extend([
                f"int crowc_main_result = {call};",
                f"{gpa_prefix}_GeneralPurposeAllocator_destroy({gpa_prefix}_runtime_allocator);",
                f"{gpa_prefix}_runtime_allocator = NULL;",
                "return crowc_main_result;",
            ])
        else:
            body.append(f"return {call};")

    signature = (
        "int main(int argc, char **argv) {"
        if takes_arguments
        else "int main(void) {"
    )
    return "\n".join([signature, *_indent(body), "}"])


# endregion


# region Expressions


def _expression(p: Parser, node: Ast, outer: bool = False) -> str:
    """Generate an expression. `outer` means no extra parentheses are needed."""
    ast_type = node.ast_type

    handler = _EXPRESSION_HANDLERS.get(ast_type)
    if handler is not None:
        return handler(p, node, outer)

    if ast_type in _PREFIX_OPERATORS:
        return f"{_PREFIX_OPERATORS[ast_type]}({_expression_value(p, node.a)})"

    if ast_type in _POSTFIX_OPERATORS:
        return f"{_expression(p, node.a)}{_POSTFIX_OPERATORS[ast_type]}"

    if is_binary_expression(ast_type) or is_binary_assignment(ast_type):
        operator = get_operator_by_type(ast_type)
        text = f"{_expression(p, node.a)} {operator} {_expression(p, node.b)}"
        return text if outer else f"({text})"

    raise_compile_error(p.source_file, "unsupported expression", node.position)


def _expression_value(p: Parser, node: Ast) -> str:
    """Generate an expression that needs no surrounding parentheses."""
    return _expression(p, node, True)


def _parenthesized(p: Parser, node: Ast, outer: bool) -> str:
    if getattr(node, "address_of", False):
        return f"&({_expression_value(p, node.a)})"
    # Operators add their own parentheses, so none are needed here.
    return _expression(p, node.a, outer)


def _base_expression(p: Parser, node: Ast) -> str:
    """Generate the object of `.`, `->` or `[]`.

    These bind tighter than `++`, `--` and unary operators, so such an object
    needs parentheses: `++(p)->age` would mean `++(p->age)`.
    """
    inner = node
    while inner.ast_type == AstType.PARENTHESIZED and not getattr(
        inner, "address_of", False
    ):
        inner = inner.a

    text = _expression(p, node)
    if inner.ast_type in _PREFIX_OPERATORS or inner.ast_type in _POSTFIX_OPERATORS:
        return f"({text})"
    return text


def _member(p: Parser, node: Ast, outer: bool) -> str:
    operator = "->" if isinstance(node.a.data_type, PointerType) else "."
    field = _name(p, node.b, node.position)
    return f"{_base_expression(p, node.a)}{operator}{field}"


def _index(p: Parser, node: Ast, outer: bool) -> str:
    base = _base_expression(p, node.a)
    if isinstance(node.a.data_type, ArrayType):
        base = f"{base}.elements"
    return f"{base}[{_expression_value(p, node.b)}]"


def _ternary(p: Parser, node: Ast, outer: bool) -> str:
    condition = _expression_value(p, node.a)
    when_true = _expression_value(p, node.b)
    when_false = _expression_value(p, node.c)
    text = f"{condition} ? {when_true} : {when_false}"
    return text if outer else f"({text})"


def _call(p: Parser, node: Ast, outer: bool) -> str:
    if getattr(node, "panic_call", False):
        return _panic_call(p, node)
    if getattr(node, "error_call", False):
        return _error_call(p, node)
    if getattr(node, "array_helper", None) is not None:
        receiver = node.a.a
        arguments = list(_iter_nodes(node.b))
        array_type = receiver.data_type
        if node.array_helper == "get":
            index = _expression_value(p, arguments[0])
            return (
                f"{array_type.C()}_get({_expression_value(p, receiver)}, {index}, "
                f"{_c_string_literal(p.source_file.path)}, "
                f"{node.position.line + 1}, {node.position.column + 1})"
            )
        index = _expression_value(p, arguments[0])
        value = _expression_value(p, arguments[1])
        return (
            f"{array_type.C()}_set(&({_expression_value(p, receiver)}), "
            f"{index}, {value})"
        )

    # The transformer has already lowered method calls to plain calls.
    arguments = ", ".join(_expression_value(p, item) for item in _iter_nodes(node.b))
    return f"{_expression(p, node.a)}({arguments})"


def _cast(p: Parser, node: Ast, outer: bool) -> str:
    return f"(({node.b.data_type.C()})({_expression_value(p, node.a)}))"


_EXPRESSION_HANDLERS: dict[AstType, Callable[[Parser, Ast, bool], str]] = {
    # Names and literals
    AstType.IDN: lambda p, node, outer: _name(p, node, node.position),
    AstType.INT: lambda p, node, outer: _integer_literal(node),
    AstType.NUM: lambda p, node, outer: _number_literal(node.value),
    AstType.STR: lambda p, node, outer: _text_literal(node),
    AstType.BOOL: lambda p, node, outer: _boolean_literal(node),
    AstType.NULL: lambda p, node, outer: "NULL",
    # Intrinsics
    AstType.SIZEOF: lambda p, node, outer: _sizeof(node),
    AstType.NEW: lambda p, node, outer: _new_expression(p, node),
    AstType.STRUCT_LITERAL: lambda p, node, outer: _struct_literal(p, node),
    AstType.ARRAY: lambda p, node, outer: _array_literal(p, node),
    # Compound expressions
    AstType.PARENTHESIZED: _parenthesized,
    AstType.MEMBER: _member,
    AstType.INDEX: _index,
    AstType.CAST: _cast,
    AstType.TERNARY: _ternary,
    AstType.CALL: _call,
}


# endregion


# region Statements


def _statement(p: Parser, node: Ast) -> list[str]:
    """Generate a statement, preceded by its `#line` directive."""
    return [_line_directive(p, node.position), *_statement_lines(p, node)]


def _statements(p: Parser, head: Ast | None) -> list[str]:
    """Generate every statement of a linked list."""
    return [line for item in _iter_nodes(head) for line in _statement(p, item)]


def _statement_lines(p: Parser, node: Ast) -> list[str]:
    """Generate the C lines of one statement."""
    handler = _STATEMENT_HANDLERS.get(node.ast_type)
    if handler is None:
        raise_compile_error(
            p.source_file, "unsupported statement in code generation", node.position
        )
    return handler(p, node)


def _body(p: Parser, node: Ast) -> list[str]:
    """Generate the inside of a braced body, whether or not it was a block."""
    if node.ast_type == AstType.BLOCK_STATEMENT:
        return _indent(_statements(p, node.a))
    return _indent(_statement(p, node))


def _block_statement(p: Parser, node: Ast) -> list[str]:
    return ["{", *_body(p, node), "}"]


def _expression_statement(p: Parser, node: Ast) -> list[str]:
    cast = "(void)" if getattr(node.a, "imported_member", False) else ""
    return [f"{cast}{_expression_value(p, node.a)};"]


def _return_statement(p: Parser, node: Ast) -> list[str]:
    if node.a is None:
        return ["return;"]
    if node.result_wrap:
        return [_result_return(p, node)]
    return [f"return {_expression_value(p, node.a)};"]


def _if_statement(p: Parser, node: Ast) -> list[str]:
    lines = [f"if ({_expression_value(p, node.a)}) {{", *_body(p, node.b)]

    if node.c is None:
        return [*lines, "}"]

    if node.c.ast_type == AstType.IF_STATEMENT:
        first, *rest = _if_statement(p, node.c)
        return [*lines, f"}} else {first}", *rest]

    return [*lines, "} else {", *_body(p, node.c), "}"]


def _case_block(p: Parser, labels: list[str], head: Ast | None) -> list[str]:
    """Generate one case. It ends with `break`, so nothing falls through."""
    statements = list(_iter_nodes(head))
    body = _statements(p, head)

    if not statements or statements[-1].ast_type not in _JUMP_STATEMENTS:
        body.append("break;")

    # Braces give each case its own scope, so it may declare variables.
    *first, last = labels
    return [*first, f"{last} {{", *_indent(body), "}"]


def _switch_statement(p: Parser, node: Ast) -> list[str]:
    lines: list[str] = []

    for case in _iter_nodes(node.b):
        labels = [
            f"case {_constant_expression(p, value)}:"
            for value in _iter_nodes(case.a)
        ]
        lines.extend(_case_block(p, labels, case.b))

    if node.c is not None:
        lines.extend(_case_block(p, ["default:"], node.c))

    head = f"switch ({_expression_value(p, node.a)}) {{"
    return [head, *_indent(lines), "}"]


def _while_statement(p: Parser, node: Ast) -> list[str]:
    head = f"while ({_expression_value(p, node.a)}) {{"
    return [head, *_body(p, node.b), "}"]


def _do_while_statement(p: Parser, node: Ast) -> list[str]:
    tail = f"}} while ({_expression_value(p, node.b)});"
    return ["do {", *_body(p, node.a), tail]


def _for_statement(p: Parser, node: Ast) -> list[str]:
    init: list[str] = []
    if node.a is not None:
        if node.a.ast_type in _VARIABLE_DECLARATIONS:
            init = _variables(p, node.a)
        else:
            init = [f"{_expression_value(p, node.a)};"]

    condition = "" if node.b is None else f" {_expression_value(p, node.b)}"
    mutation = "" if node.c is None else f" {_expression_value(p, node.c)}"
    loop = [f"for (;{condition};{mutation}) {{", *_body(p, node.d), "}"]

    if not init:
        return loop

    # C allows only one type in a `for` clause, so declare outside the loop.
    return ["{", *_indent([*init, *loop]), "}"]


_STATEMENT_HANDLERS: dict[AstType, Callable[[Parser, Ast], list[str]]] = {
    # Declarations
    **dict.fromkeys(_VARIABLE_DECLARATIONS, _variables),
    # Simple statements
    AstType.EXPRESSION_STATEMENT: _expression_statement,
    AstType.RETURN_STATEMENT: _return_statement,
    AstType.BREAK_STATEMENT: lambda p, node: ["break;"],
    AstType.CONTINUE_STATEMENT: lambda p, node: ["continue;"],
    AstType.EMPTY_STATEMENT: lambda p, node: [";"],
    # Control flow
    AstType.BLOCK_STATEMENT: _block_statement,
    AstType.IF_STATEMENT: _if_statement,
    AstType.SWITCH_STATEMENT: _switch_statement,
    AstType.WHILE_STATEMENT: _while_statement,
    AstType.DO_WHILE_STATEMENT: _do_while_statement,
    AstType.FOR_STATEMENT: _for_statement,
}


# endregion


# region Functions and types


def _parameter(p: Parser, param: Ast) -> str:
    return f"{param.b.data_type.C()} {_name(p, param.a, param.position)}"


def _signature(p: Parser, node: Ast) -> str:
    params = ", ".join(_parameter(p, param) for param in _iter_nodes(node.b))
    name = _name(p, node.a, node.position)
    return f"{node.c.data_type.C()} {name}({params or 'void'})"


def _is_free_method(node: Ast) -> bool:
    if (
        node.a is None
        or not isinstance(node.a.value, str)
        or not node.a.value.endswith("_free")
        or node.b is None
        or node.b.a is None
        or node.b.a.value != "self"
        or node.b.b is None
    ):
        return False

    receiver_type = node.b.b.data_type
    return (
        isinstance(receiver_type, PointerType)
        and isinstance(receiver_type.element_type, (StructType, UnionType))
        and node.a.value == f"{receiver_type.element_type.C()}_free"
    )


def _function_definition(p: Parser, node: Ast, gpa_prefix: str) -> str:
    header = [_line_directive(p, node.position), f"{_signature(p, node)} {{"]

    if getattr(node, "helper", None):
        body = _helper_body(node, gpa_prefix)
    else:
        body = _statements(p, node.d)
        if _is_free_method(node):
            body.extend(_free_if_dynamic("self->dynamic", gpa_prefix))

    return "\n".join([*header, *_indent(body), "}"])


def _type_definition(
    p: Parser, keyword: str, node: Ast, name: str, functions: list[Ast]
) -> str:
    """Generate a struct or union, moving any methods into `functions`."""
    fields: list[str] = []

    for member in _iter_nodes(node.b):
        if member.ast_type == AstType.FN_DECLARATION:
            functions.append(member)
            continue
        field_name = _name(p, member.a, member.position)
        field_type = (
            getattr(member, "c_type_override", None) or member.b.data_type.C()
        )
        fields.append(f"{field_type} {field_name};")

    if keyword == KEY_UNION:
        # Standard C does not allow an empty union.
        if not fields:
            fields.append("char _unused;")
        # Only the user's fields share storage. `dynamic` must stay outside.
        fields = ["union {", *_indent(fields), "};"]

    if node.has_dynamic:
        fields.append("bool dynamic;")

    return "\n".join([f"struct {name} {{", *_indent(fields), "};"])


def _value_types(node: Ast) -> list[TypeTag]:
    """Return the field types that a struct or union holds by value."""
    return [
        member.b.data_type
        for member in _iter_nodes(node.b)
        if member.ast_type != AstType.FN_DECLARATION
    ]


def _order_definitions(
    definitions: dict[str, tuple[str, list[TypeTag]]]
) -> list[str]:
    """Order type definitions so each comes after the types it holds.

    `definitions` maps a C name to (C code, types held by value). A pointer only
    needs the typedef, so it adds no dependency.
    """
    ordered: list[str] = []
    done: set[str] = set()

    def add(name: str) -> None:
        if name in done or name not in definitions:
            return
        done.add(name)
        code, held = definitions[name]
        for data_type in held:
            add(data_type.C())
        ordered.append(code)

    for name in definitions:
        add(name)

    return ordered


# endregion


# region Program assembly


def _type_declaration(
    p: Parser, node: Ast, functions: list[Ast]
) -> tuple[str, str, str]:
    """Return the (name, typedef, definition) of a struct or union."""
    if node.ast_type == AstType.STRUCT_DECLARATION:
        keyword = KEY_STRUCT
    elif node.ast_type == AstType.UNION_DECLARATION:
        keyword = KEY_UNION
    else:
        raise_compile_error(p.source_file, "unsupported declaration", node.position)

    name = _name(p, node.a, node.position)
    directive = _line_directive(p, node.position)
    typedef = f"{directive}\ntypedef struct {name} {name};"
    definition = f"{directive}\n{_type_definition(p, keyword, node, name, functions)}"

    guard = node.generic_type_guard
    if guard is not None:
        typedef = _guarded(typedef, f"{guard}_TYPEDEF")
        definition = _guarded(definition, f"{guard}_DEFINITION")

    return name, typedef, definition


def _function_declaration(
    p: Parser, node: Ast, gpa_prefix: str
) -> tuple[str, str]:
    """Return the (prototype, definition) of a function."""
    prototype = f"{_line_directive(p, node.position)}\n{_signature(p, node)};"
    definition = _function_definition(p, node, gpa_prefix)

    guard = node.generic_function_guard
    if guard is not None:
        prototype = _guarded(prototype, f"{guard}_PROTOTYPE")
        definition = _guarded(definition, f"{guard}_IMPLEMENTATION")

    return prototype, definition


def _include_section(program: Ast, module_name: str) -> str:
    """List the standard headers, followed by any extra ones."""
    extra = [
        header
        for header in getattr(program, "include_headers", [])
        if header not in _STANDARD_HEADERS
    ]
    includes = "\n".join(
        f"#include {header}" for header in (*_STANDARD_HEADERS, *extra)
    )
    aliases = "\n".join(
        f"#define {module_name}_{alias} {name}"
        for alias, name in getattr(program, "include_aliases", [])
    )
    section = f"{includes}\n\n{_PLATFORM_HEADER}"
    return f"{section}\n\n{aliases}" if aliases else section


def _module_guard_name(module_name: str) -> str:
    identifier = "".join(
        character
        if character.isascii() and character.isalnum()
        else "_"
        for character in module_name
    )
    return f"MODULE_{identifier}"


def _wrap_module(module_name: str, body: str) -> str:
    """Wrap a module's code in an include guard."""
    return _guarded(f"\n{body}\n", _module_guard_name(module_name)) + "\n"


def generate_program(
    p: Parser,
    program: Ast,
    is_main: bool = True,
    dependency_init_names: list[str] | None = None,
    initializer_name: str | None = None,
    gpa_prefix: str = "gpa",
    gpa_initializer_name: str | None = None,
) -> str:
    """Generate C source from an already transformed program."""
    typedefs: list[str] = []
    definitions: dict[str, tuple[str, list[TypeTag]]] = {}
    variables: list[str] = []
    runtime: list[str] = []  # code for the initializer, in source order
    functions: list[Ast] = []

    # 1. Sort the top-level nodes.
    for node in _iter_nodes(program.a):
        if node.ast_type in _VARIABLE_DECLARATIONS:
            variables.extend(_global_declarations(p, node, runtime))
        elif node.ast_type == AstType.FN_DECLARATION:
            functions.append(node)
        elif node.ast_type in _TOP_LEVEL_STATEMENTS:
            if node.ast_type != AstType.EMPTY_STATEMENT:
                runtime.extend(_statement(p, node))
        else:
            name, typedef, definition = _type_declaration(p, node, functions)
            typedefs.append(typedef)
            definitions[name] = (definition, _value_types(node))

    # 2. Register array types.
    for array_type in program.array_types:
        name = array_type.C()
        guard = _array_guard(array_type)
        typedefs.append(
            _guarded(f"typedef struct {name} {name};", f"{guard}_TYPEDEF")
        )
        definitions[name] = (
            _guarded(_array_definition(array_type), f"{guard}_DEFINITION"),
            [array_type.element_type],
        )

    # 3. Generate functions, including methods collected from types.
    module_name = _get_module_name(p)
    init_name = initializer_name or f"{module_name}_initializer"
    prototypes: list[str] = []
    bodies: list[str] = []

    for function in functions:
        prototype, definition = _function_declaration(p, function, gpa_prefix)
        prototypes.append(prototype)
        bodies.append(definition)

    # 4. Add intrinsic support code.
    if getattr(program, "panic_used", False):
        bodies.insert(0, _panic_runtime())

    # Every array type gets a `__create` helper, like struct and union types.
    for array_type in program.array_types:
        guard = _array_guard(array_type)
        prototypes.append(
            _guarded(_array_helper_prototype(array_type), f"{guard}_PROTOTYPE")
        )
        bodies.append(
            _guarded(_array_helper_definition(array_type), f"{guard}_HELPERS")
        )

    for array_type, result_type in getattr(program, "array_get_types", []):
        guard = _array_guard(array_type)
        prototypes.append(
            _guarded(
                _array_get_helper_prototype(array_type, result_type),
                f"{guard}_GET_PROTOTYPE",
            )
        )
        bodies.append(
            _guarded(
                _array_get_helper_definition(array_type, result_type),
                f"{guard}_GET_HELPER",
            )
        )

    for array_type in getattr(program, "array_set_types", []):
        guard = _array_guard(array_type)
        prototypes.append(
            _guarded(
                _array_set_helper_prototype(array_type), f"{guard}_SET_PROTOTYPE"
            )
        )
        bodies.append(
            _guarded(
                _array_set_helper_definition(array_type), f"{guard}_SET_HELPER"
            )
        )

    prototypes.append(f"void {init_name}(void);")
    bodies.append(_module_init(init_name, runtime))

    gpa_runtime_required = getattr(program, "gpa_runtime_required", False)
    # Only executable modules receive a C main function.
    if is_main:
        main_function = next(
            f for f in functions if f.a.value == f"{module_name}_main"
        )
        bodies.append(
            _c_main(
                main_function,
                init_name,
                dependency_init_names,
                gpa_runtime_required,
                gpa_prefix,
                gpa_initializer_name,
            )
        )

    # 5. Join the sections. Prototypes may name types that are only typedef'd
    # so far, even by value.
    sections = [
        _include_section(program, module_name),
        "\n".join(typedefs),
        "\n".join(prototypes),
        "\n\n".join(_order_definitions(definitions)),
        "\n".join(variables),
        "\n\n".join(bodies),
    ]

    return _wrap_module(module_name, "\n\n".join(filter(None, sections)))


# endregion


# region Public entry point


def _public_function_names(program: Ast) -> list[str]:
    """Return the names of the functions a module marks as public."""
    return [
        node.a.a.value
        for node in _iter_nodes(program.a)
        if node.ast_type == AstType.PUBLIC_MODIFIER
        and node.a.ast_type == AstType.FN_DECLARATION
    ]


def _apply_alias(
    program: Ast,
    module_name: str,
    alias: str,
    public_names: list[str],
) -> None:
    """Rename exported function definitions and references to use `alias`."""
    renamed_names = {
        f"{module_name}_{export_name}": f"{alias}_{export_name}"
        for export_name in public_names
    }
    for node in _iter_tree_nodes(program.a):
        if node.ast_type == AstType.IDN and node.value in renamed_names:
            node.value = renamed_names[node.value]


def _generate_dependency(
    module, gpa_prefix: str
) -> tuple[str, str | None, list[str], bool]:
    """Return a module's C code and the initializer `main` must call, if aliased."""
    aliases = sorted(module.aliases)
    alias = aliases[0] if aliases else None
    # Read the exports before the transformer rewrites the tree.
    public_names = _public_function_names(module.ast) if alias is not None else []

    transformed = transform_ast(module.parser, module.ast, require_main=False)
    if alias is not None:
        _apply_alias(transformed, module.module_name, alias, public_names)

    prefix = module.module_name if alias is None else alias
    init_name = f"{prefix}_initializer"
    code = generate_program(
        module.parser,
        transformed,
        is_main=False,
        initializer_name=init_name,
        gpa_prefix=gpa_prefix,
    )
    return (
        code,
        None if alias is None else init_name,
        list(getattr(transformed, "link_libraries", [])),
        getattr(transformed, "gpa_runtime_required", False),
    )


def _gpa_runtime_declarations(prefix: str) -> str:
    allocator_type = f"{prefix}_GeneralPurposeAllocator"
    return "\n".join([
        "#include <stddef.h>",
        f"typedef struct {allocator_type} {allocator_type};",
        f"extern {allocator_type}* {prefix}_runtime_allocator;",
        f"void {prefix}_GeneralPurposeAllocator_construct({allocator_type}*);",
        f"void* {prefix}_GeneralPurposeAllocator_allocate({allocator_type}*, size_t);",
        f"void {prefix}_GeneralPurposeAllocator_release({allocator_type}*, void*);",
        f"size_t {prefix}_GeneralPurposeAllocator_destroy({allocator_type}*);",
    ])


def generate(p: Parser) -> str:
    """Load imports, transform the dependency graph, and generate C source."""
    graph = ModuleGraph(p.source_file)
    modules = graph.load()
    root_path = os.path.realpath(p.source_file.path)
    root_module = graph.by_path[root_path]
    p.module_name = root_module.module_name
    p.module_root_path = graph.module_root_path
    runtime_path = os.path.realpath(
        resolve_module_path(p.source_file.path, "core:gpa")
    )
    gpa_module = graph.by_path[runtime_path]
    gpa_prefix = gpa_module.module_name
    gpa_aliases = sorted(gpa_module.aliases)
    gpa_initializer_name = (
        f"{gpa_aliases[0]}_initializer"
        if gpa_aliases
        else f"{gpa_prefix}_initializer"
    )

    units: list[str] = []
    dependency_init_names: list[str] = []
    link_libraries: list[str] = []
    gpa_runtime_required = False
    for module in modules:
        if os.path.realpath(module.path) == root_path:
            continue
        code, init_name, module_libraries, module_gpa_required = (
            _generate_dependency(module, gpa_prefix)
        )
        units.append(code)
        link_libraries.extend(module_libraries)
        if init_name is not None:
            dependency_init_names.append(init_name)
        gpa_runtime_required = gpa_runtime_required or module_gpa_required

    transformed_root = transform_ast(p, graph.by_path[root_path].ast, require_main=True)
    gpa_runtime_required = (
        gpa_runtime_required
        or getattr(transformed_root, "gpa_runtime_required", False)
    )
    if gpa_runtime_required:
        transformed_root.gpa_runtime_required = True
    link_libraries.extend(getattr(transformed_root, "link_libraries", []))
    p.link_libraries = list(dict.fromkeys(link_libraries))
    units.append(
        generate_program(
            p,
            transformed_root,
            is_main=True,
            dependency_init_names=dependency_init_names,
            gpa_prefix=gpa_prefix,
            gpa_initializer_name=gpa_initializer_name,
        )
    )
    generated = "\n\n".join(units)
    if gpa_runtime_required:
        return "\n\n".join((_gpa_runtime_declarations(gpa_prefix), generated))
    return generated


# endregion