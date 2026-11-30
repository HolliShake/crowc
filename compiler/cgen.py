"""Generate C source code from the transformed AST.

Assumed node layout (matching how transformer.py reads parser nodes):

    program               a = first declaration
    struct declaration    a = name, b = first member
    function declaration  a = name, b = first parameter, c = return type,
                          d = first body statement
    field / parameter     a = name, b = type
"""

from __future__ import annotations

import re

from compiler.ast import (
    Ast,
    AstType,
    get_operator_by_type,
    is_binary_assignment,
    is_binary_expression,
)
from compiler.error import raise_compile_error
from compiler.parser import Parser
from compiler.typetag import PointerType, StructType, UnionType, Void
from compiler.transformer import _get_module_name, transform

_INDENT = "    "

_VARIABLE_DECLARATIONS = (
    AstType.VAR_DECLARATION,
    AstType.LET_DECLARATION,
    AstType.CONST_DECLARATION,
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
}

_POSTFIX_OPERATORS = {
    AstType.POSTINC: "++",
    AstType.POSTDEC: "--",
}

_STRING_ESCAPES = {"\\": "\\\\", '"': '\\"', "\n": "\\n", "\r": "\\r", "\t": "\\t"}

# Escape sequences of the source language (`\u` and `\U` are handled apart).
_SOURCE_ESCAPES = {
    "n": "\n",
    "t": "\t",
    "r": "\r",
    "0": "\0",
    "\\": "\\",
    "'": "'",
    '"': '"',
}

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


def _iter_nodes(node: Ast | None):
    """Yield each node of a linked AST list."""
    while node is not None:
        yield node
        node = node.next


def _name(p: Parser, node: Ast | str, position) -> str:
    """Return a C-safe name from a terminal node or a plain string."""
    name = node if isinstance(node, str) else node.value
    if name in _C_KEYWORDS:
        raise_compile_error(
            p.source_file, f"'{name}' is a reserved word in C", position
        )
    return name


def _parameter(p: Parser, param: Ast) -> str:
    return f"{param.b.data_type.C()} {_name(p, param.a, param.position)}"


def _signature(p: Parser, node: Ast) -> str:
    params = ", ".join(_parameter(p, param) for param in _iter_nodes(node.b))
    name = _name(p, node.a, node.position)
    return f"{node.c.data_type.C()} {name}({params or 'void'})"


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
    bits = int("".join(char for char in c_type if char.isdigit()))
    unsigned = c_type.startswith("u")

    def spell(magnitude: int) -> str:
        if bits < 32 or (bits == 32 and not unsigned):
            return str(magnitude)
        return f"{'U' if unsigned else ''}INT{bits}_C({magnitude})"

    # The smallest signed value cannot be written as a single literal.
    if not unsigned and value == -(2 ** (bits - 1)):
        return f"(-{spell(-(value + 1))} - 1)"
    if value < 0:
        return f"-{spell(-value)}"
    return spell(value)


def _constant_expression(p: Parser, node: Ast) -> str:
    """Generate an expression that C accepts as a global initializer."""
    if node.ast_type == AstType.INT:
        return _integer_literal(node)

    if node.ast_type == AstType.NUM:
        return _number_literal(node.value)

    if node.ast_type == AstType.NULL:
        return "NULL"

    if node.ast_type == AstType.STR:
        return _string_literal(node.value)

    if node.ast_type == AstType.BOOL:
        return str(node.value).lower()

    if node.ast_type == AstType.STRUCT_LITERAL:
        return _literal_fields(p, node, _constant_expression)

    if node.ast_type == AstType.PARENTHESIZED:
        # Braces cannot be wrapped in parentheses.
        if node.a.ast_type in (AstType.STRUCT_LITERAL, AstType.PARENTHESIZED):
            return _constant_expression(p, node.a)
        return f"({_constant_expression(p, node.a)})"

    if node.ast_type in _UNARY_OPERATORS:
        operand = _constant_expression(p, node.a)
        return f"{_UNARY_OPERATORS[node.ast_type]}({operand})"

    if is_binary_expression(node.ast_type):
        left = _constant_expression(p, node.a)
        right = _constant_expression(p, node.b)
        # Parentheses keep the grouping of the AST.
        return f"({left} {get_operator_by_type(node.ast_type)} {right})"

    raise_compile_error(
        p.source_file, "unsupported global initializer", node.position
    )


def _const_type(data_type) -> str:
    # For a pointer, the variable itself is what must be constant.
    if isinstance(data_type, PointerType):
        return f"{data_type.C()} const"
    return f"const {data_type.C()}"


def _variables(
    p: Parser, node: Ast, value_generator, zero_fill: bool = False
) -> list[str]:
    """Generate one C definition for each initializer of a declaration."""
    lines: list[str] = []

    for initializer in _iter_nodes(node.a):
        data_type = initializer.b.data_type
        c_type = data_type.C()
        name = _name(p, initializer.a, initializer.position)

        if node.ast_type == AstType.CONST_DECLARATION:
            c_type = _const_type(data_type)

        value = ""
        if initializer.c is not None:
            value = f" = {value_generator(p, initializer.c)}"
        elif zero_fill and isinstance(data_type, (StructType, UnionType)):
            # A garbage `dynamic` flag would make `free` crash.
            value = " = {0}"

        lines.append(f"{c_type} {name}{value};")

    return lines


def _is_c_constant(node: Ast) -> bool:
    """Return True if C accepts the value as a global initial value.

    Anything else, such as a call, `new`, another variable or `++`, needs code.
    """
    ast_type = node.ast_type

    if ast_type in (
        AstType.INT,
        AstType.NUM,
        AstType.BOOL,
        AstType.STR,
        AstType.NULL,
    ):
        return True

    if ast_type == AstType.PARENTHESIZED:
        if getattr(node, "address_of", False):
            return False
        return _is_c_constant(node.a)

    if ast_type in _UNARY_OPERATORS:
        return _is_c_constant(node.a)

    if is_binary_expression(ast_type):
        # Arithmetic on `null` is not a constant in standard C.
        return not isinstance(node.data_type, PointerType) and all(
            _is_c_constant(child) for child in (node.a, node.b)
        )

    if ast_type == AstType.STRUCT_LITERAL:
        return all(_is_c_constant(field.b) for field in _iter_nodes(node.b))

    return False


def _global_declarations(
    p: Parser, node: Ast, runtime: list[str]
) -> list[str]:
    """Generate globals. Values that need code are appended to `runtime`."""
    lines: list[str] = []

    for initializer in _iter_nodes(node.a):
        data_type = initializer.b.data_type
        c_type = data_type.C()
        name = _name(p, initializer.a, initializer.position)
        deferred = initializer.c is not None and not _is_c_constant(initializer.c)

        # A deferred value is assigned later, so C cannot declare it `const`.
        # The transformer still rejects assignments to it.
        if node.ast_type == AstType.CONST_DECLARATION and not deferred:
            c_type = _const_type(data_type)

        value = ""
        if deferred:
            runtime.append(f"{name} = {_expression(p, initializer.c, True)};")
        elif initializer.c is not None:
            value = f" = {_constant_expression(p, initializer.c)}"

        lines.append(f"{c_type} {name}{value};")

    return lines


def _module_init(name: str, statements: list[str]) -> str:
    """Generate the function that runs the code C forbids at global scope."""
    lines = [
        f"void {name}(void) {{",
        f"{_INDENT}static bool initialized = false;",
        f"{_INDENT}if (initialized) {{",
        f"{_INDENT * 2}return;",
        f"{_INDENT}}}",
        f"{_INDENT}initialized = true;",
        *_indent(statements),
        "}",
    ]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Expressions
# ---------------------------------------------------------------------------


def _decode_string(token: str) -> str:
    """Return the text of a string token, which includes its quotes.

    The parser has already validated the escape sequences.
    """

    def decode(match: re.Match) -> str:
        body = match.group(1)
        if body[0] in "uU":
            return chr(int(body[1:], 16))
        return _SOURCE_ESCAPES[body]

    return re.sub(r"\\(u.{4}|U.{8}|.)", decode, token[1:-1])


def _string_literal(token: str) -> str:
    """Convert a string token to a C string literal."""
    value = _decode_string(token)
    escaped = "".join(
        _STRING_ESCAPES.get(char)
        or (f"\\{ord(char):03o}" if ord(char) < 32 or ord(char) == 127 else char)
        for char in value
    )
    return f'"{escaped}"'


def _call(p: Parser, node: Ast) -> str:
    # The transformer has already lowered method calls to plain calls.
    arguments = ", ".join(_expression(p, item, True) for item in _iter_nodes(node.b))
    return f"{_expression(p, node.a)}({arguments})"


def _literal_fields(p: Parser, node: Ast, value_generator) -> str:
    """Generate the braces of a struct or union literal."""
    fields = [
        f".{_name(p, field.a, field.position)} = {value_generator(p, field.b)}"
        for field in _iter_nodes(node.b)
    ]
    # Unnamed members are zeroed, including `dynamic`. C11 rejects `{}`.
    return f"{{{', '.join(fields) or '0'}}}"


def _compound_literal(p: Parser, node: Ast) -> str:
    """Generate the argument of `__create` or `__new`."""
    return f"({node.data_type.C()}){_literal_fields(p, node, _expression_value)}"


def _base_expression(p: Parser, node: Ast) -> str:
    """Generate the object of `.`, `->` or `[]`.

    These bind tighter than `++`, `--` and unary operators, so such an object
    needs parentheses: `++(p)->age` would mean `++(p->age)`.
    """
    inner = node
    while inner.ast_type == AstType.PARENTHESIZED:
        if getattr(inner, "address_of", False):
            break
        inner = inner.a

    text = _expression(p, node)
    if inner.ast_type in _PREFIX_OPERATORS or inner.ast_type in _POSTFIX_OPERATORS:
        return f"({text})"
    return text


def _expression(p: Parser, node: Ast, outer: bool = False) -> str:
    """Generate an expression. `outer` means no extra parentheses are needed."""
    ast_type = node.ast_type

    if ast_type == AstType.IDN:
        return _name(p, node, node.position)

    if ast_type == AstType.INT:
        return _integer_literal(node)

    if ast_type == AstType.NUM:
        return _number_literal(node.value)

    if ast_type == AstType.STR:
        return _string_literal(node.value)

    if ast_type == AstType.BOOL:
        return str(node.value).lower()

    if ast_type == AstType.NULL:
        return "NULL"

    if ast_type == AstType.STRUCT_LITERAL:
        return f"{node.data_type.C()}__create({_compound_literal(p, node)})"

    if ast_type == AstType.NEW:
        # `__new` makes its own copy, so `__create` is not needed here.
        literal = _compound_literal(p, node.a)
        return f"{node.a.data_type.C()}__new({literal})"

    if ast_type == AstType.PARENTHESIZED:
        if getattr(node, "address_of", False):
            return f"&({_expression(p, node.a, True)})"
        # Operators add their own parentheses, so none are needed here.
        return _expression(p, node.a, outer)

    if ast_type in _PREFIX_OPERATORS:
        return f"{_PREFIX_OPERATORS[ast_type]}({_expression(p, node.a, True)})"

    if ast_type in _POSTFIX_OPERATORS:
        return f"{_expression(p, node.a)}{_POSTFIX_OPERATORS[ast_type]}"

    if is_binary_expression(ast_type) or is_binary_assignment(ast_type):
        operator = get_operator_by_type(ast_type)
        text = f"{_expression(p, node.a)} {operator} {_expression(p, node.b)}"
        return text if outer else f"({text})"

    if ast_type == AstType.MEMBER:
        operator = "->" if isinstance(node.a.data_type, PointerType) else "."
        field = _name(p, node.b, node.position)
        return f"{_base_expression(p, node.a)}{operator}{field}"

    if ast_type == AstType.INDEX:
        return f"{_base_expression(p, node.a)}[{_expression(p, node.b, True)}]"

    if ast_type == AstType.CALL:
        return _call(p, node)

    raise_compile_error(p.source_file, "unsupported expression", node.position)


# ---------------------------------------------------------------------------
# Statements
# ---------------------------------------------------------------------------


def _indent(lines: list[str]) -> list[str]:
    return [f"{_INDENT}{line}" for line in lines]


def _body(p: Parser, node: Ast) -> list[str]:
    """Generate the inside of a braced body, whether or not it was a block."""
    if node.ast_type == AstType.BLOCK_STATEMENT:
        statements = _iter_nodes(node.a)
    else:
        statements = [node]

    return _indent([line for item in statements for line in _statement(p, item)])


def _if_statement(p: Parser, node: Ast) -> list[str]:
    lines = [f"if ({_expression(p, node.a, True)}) {{", *_body(p, node.b)]

    if node.c is None:
        return [*lines, "}"]

    if node.c.ast_type == AstType.IF_STATEMENT:
        first, *rest = _if_statement(p, node.c)
        return [*lines, f"}} else {first}", *rest]

    return [*lines, "} else {", *_body(p, node.c), "}"]


def _for_statement(p: Parser, node: Ast) -> list[str]:
    init: list[str] = []
    if node.a is not None:
        if node.a.ast_type in _VARIABLE_DECLARATIONS:
            init = _variables(p, node.a, _expression_value, zero_fill=True)
        else:
            init = [f"{_expression(p, node.a, True)};"]

    condition = "" if node.b is None else f" {_expression(p, node.b, True)}"
    mutation = "" if node.c is None else f" {_expression(p, node.c, True)}"
    loop = [f"for (;{condition};{mutation}) {{", *_body(p, node.d), "}"]

    if not init:
        return loop

    # C allows only one type in a `for` clause, so declare outside the loop.
    return ["{", *_indent([*init, *loop]), "}"]


def _expression_value(p: Parser, node: Ast) -> str:
    return _expression(p, node, True)


def _statement(p: Parser, node: Ast) -> list[str]:
    """Generate the C lines of one statement."""
    ast_type = node.ast_type

    if ast_type in _VARIABLE_DECLARATIONS:
        return _variables(p, node, _expression_value, zero_fill=True)

    if ast_type == AstType.EXPRESSION_STATEMENT:
        return [f"{_expression(p, node.a, True)};"]

    if ast_type == AstType.RETURN_STATEMENT:
        if node.a is None:
            return ["return;"]
        return [f"return {_expression(p, node.a, True)};"]

    if ast_type == AstType.BLOCK_STATEMENT:
        return ["{", *_body(p, node), "}"]

    if ast_type == AstType.IF_STATEMENT:
        return _if_statement(p, node)

    if ast_type == AstType.WHILE_STATEMENT:
        head = f"while ({_expression(p, node.a, True)}) {{"
        return [head, *_body(p, node.b), "}"]

    if ast_type == AstType.DO_WHILE_STATEMENT:
        tail = f"}} while ({_expression(p, node.b, True)});"
        return ["do {", *_body(p, node.a), tail]

    if ast_type == AstType.FOR_STATEMENT:
        return _for_statement(p, node)

    if ast_type == AstType.BREAK_STATEMENT:
        return ["break;"]

    if ast_type == AstType.CONTINUE_STATEMENT:
        return ["continue;"]

    if ast_type == AstType.EMPTY_STATEMENT:
        return [";"]

    raise_compile_error(
        p.source_file, "unsupported statement in code generation", node.position
    )


# ---------------------------------------------------------------------------
# Declarations
# ---------------------------------------------------------------------------


def _helper_body(node: Ast) -> list[str]:
    """Return the body lines of a `__create`, `__new` or `free` helper."""
    if node.helper == "free":
        return [
            "if (self != NULL && self->dynamic) {",
            f"{_INDENT}free(self);",
            "}",
        ]

    type_name = node.b.b.data_type.C()  # type of the parameter `i`

    if node.helper == "create":
        return [
            f"{type_name} instance = i;",
            "instance.dynamic = false;",  # `i` may be a copy of a heap object
            "return instance;",
        ]

    return [
        f"{type_name}* instance = ({type_name}*)malloc(sizeof({type_name}));",
        "if (instance == NULL) {",
        f'{_INDENT}fprintf(stderr, "%s:%d::OOM\\n", __FILE__, __LINE__);',
        f"{_INDENT}exit(EXIT_FAILURE);",
        "}",
        "*instance = i;",
        "instance->dynamic = true;",  # after the copy, which overwrites it
        "return instance;",
    ]


def _function_definition(p: Parser, node: Ast) -> str:
    lines = [f"{_signature(p, node)} {{"]
    if getattr(node, "helper", None):
        body = _helper_body(node)
    else:
        body = [
            line
            for statement in _iter_nodes(node.d)
            for line in _statement(p, statement)
        ]
    lines.extend(f"{_INDENT}{line}" for line in body)
    lines.append("}")
    return "\n".join(lines)


def _type_definition(
    p: Parser, keyword: str, node: Ast, name: str, functions: list[Ast]
) -> str:
    """Generate a struct or union, moving any methods into `functions`."""
    fields: list[str] = []

    for member in _iter_nodes(node.b):
        if member.ast_type == AstType.FN_DECLARATION:
            functions.append(member)
        else:
            field_name = _name(p, member.a, member.position)
            fields.append(f"{_INDENT}{member.b.data_type.C()} {field_name};")

    if keyword == "union":
        # Standard C does not allow an empty union.
        if not fields:
            fields.append(f"{_INDENT}char _unused;")

        # Only the user's fields share storage. `dynamic` must stay outside.
        fields = [
            f"{_INDENT}union {{",
            *(f"{_INDENT}{field}" for field in fields),
            f"{_INDENT}}};",
        ]

    fields.append(f"{_INDENT}bool dynamic;")

    return "\n".join([f"struct {name} {{", *fields, "};"])


def _c_main(main_function: Ast, init_name: str | None) -> str:
    """Generate the C entry point, which calls the module's `main`."""
    call = f"{main_function.a.value}()"
    lines = ["int main(void) {"]

    # Globals must be ready before the program starts.
    if init_name is not None:
        lines.append(f"{_INDENT}{init_name}();")

    if isinstance(main_function.c.data_type, Void):
        lines.extend([f"{_INDENT}{call};", f"{_INDENT}return 0;"])
    else:
        lines.append(f"{_INDENT}return {call};")

    lines.append("}")
    return "\n".join(lines)


def _wrap_module(module_name: str, body: str) -> str:
    """Wrap a module's code in an include guard."""
    guard = f"MODULE_{module_name}"
    return f"#ifndef {guard}\n#define {guard}\n\n{body}\n\n#endif\n"


def generate_program(p: Parser, program: Ast) -> str:
    """Generate C source from an already transformed program."""
    typedefs: list[str] = []
    definitions: list[str] = []
    variables: list[str] = []
    runtime: list[str] = []  # code for the initializer, in source order
    functions: list[Ast] = []

    for node in _iter_nodes(program.a):
        if node.ast_type in _VARIABLE_DECLARATIONS:
            variables.extend(_global_declarations(p, node, runtime))
            continue

        if node.ast_type == AstType.FN_DECLARATION:
            functions.append(node)
            continue

        if node.ast_type in _TOP_LEVEL_STATEMENTS:
            if node.ast_type != AstType.EMPTY_STATEMENT:
                runtime.extend(_statement(p, node))
            continue

        if node.ast_type == AstType.STRUCT_DECLARATION:
            keyword = "struct"
        elif node.ast_type == AstType.UNION_DECLARATION:
            keyword = "union"
        else:
            raise_compile_error(
                p.source_file, "unsupported declaration", node.position
            )

        name = _name(p, node.a, node.position)
        typedefs.append(f"typedef struct {name} {name};")
        definitions.append(_type_definition(p, keyword, node, name, functions))

    module_name = _get_module_name(p)
    init_name = f"{module_name}_initializer"
    prototypes = [f"{_signature(p, f)};" for f in functions]
    definitions_of_functions = [_function_definition(p, f) for f in functions]

    if runtime:
        prototypes.append(f"void {init_name}(void);")
        definitions_of_functions.append(_module_init(init_name, runtime))

    # The transformer guarantees that the module has a `main` function.
    main_function = next(
        f for f in functions if f.a.value == f"{module_name}_main"
    )
    definitions_of_functions.append(
        _c_main(main_function, init_name if runtime else None)
    )

    # Prototypes may name types that are only typedef'd so far, even by value.
    sections = [
        "#include <stdbool.h>\n#include <stdint.h>\n"
        "#include <stdio.h>\n#include <stdlib.h>",
        "\n".join(typedefs),
        "\n".join(prototypes),
        "\n\n".join(definitions),
        "\n".join(variables),
        "\n\n".join(definitions_of_functions),
    ]
    body = "\n\n".join(filter(None, sections))

    return _wrap_module(module_name, body)


def generate(p: Parser) -> str:
    """Parse, transform and generate C source."""
    return generate_program(p, transform(p))