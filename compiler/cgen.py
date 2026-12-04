"""Generate C source code from the transformed AST.

Assumed node layout (matching how transformer.py reads parser nodes):

    program               a = first declaration
    struct declaration    a = name, b = first member
    function declaration  a = name, b = first parameter, c = return type,
                          d = first body statement
    field / parameter     a = name, b = type
"""

from __future__ import annotations

import os

from compiler.ast import (
    Ast,
    AstType,
    get_operator_by_type,
    is_binary_assignment,
    is_binary_expression,
)
from compiler.error import raise_compile_error
from compiler.parser import Parser
from compiler.typetag import (
    ArrayType,
    Char,
    FunctionType,
    ErrorType,
    PointerType,
    ResultType,
    Str,
    StructType,
    TypeTag,
    UnionType,
    Void,
)
from compiler.module import ModuleGraph
from compiler.transformer import (
    _decode_string,
    _get_module_name,
    transform_ast,
)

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

_COMMON_ESCAPES = {"\\": "\\\\", "\n": "\\n", "\r": "\\r", "\t": "\\t"}
_STRING_ESCAPES = {**_COMMON_ESCAPES, '"': '\\"'}
_CHAR_ESCAPES = {**_COMMON_ESCAPES, "'": "\\'"}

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


def _line_directive(p: Parser, position) -> str:
    filename = "".join(_escape(char, _STRING_ESCAPES) for char in p.source_file.path)
    return f'#line {position.line + 1} "{filename}"'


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
        return _text_literal(node)

    if node.ast_type == AstType.BOOL:
        return str(node.value).lower()

    if node.ast_type == AstType.STRUCT_LITERAL:
        return _literal_fields(p, node, _constant_expression)

    if node.ast_type == AstType.ARRAY:
        return _array_items(p, node, _constant_expression)

    if node.ast_type == AstType.PARENTHESIZED:
        # Braces cannot be wrapped in parentheses.
        if node.a.ast_type in (
            AstType.STRUCT_LITERAL,
            AstType.ARRAY,
            AstType.PARENTHESIZED,
        ):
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
    # For a pointer or `str`, the variable itself is what must be constant.
    if isinstance(data_type, (PointerType, Str)):
        return f"{data_type.C()} const"
    return f"const {data_type.C()}"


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
        fields = [
            f".{field.name} = {value}"
            for field in data_type.fields
            if not isinstance(field, FunctionType)
            and (value := _default_value(field.type_tag)) is not None
        ]
        return f"{{{', '.join(fields)}}}" if fields else None

    return None


def _array_braces(array_type: ArrayType, elements: list[str], index: int) -> str:
    """Generate the braces of an array: `elements`, `capacity` and `index`."""
    fields = [f".capacity = {array_type.length}", f".index = {index}"]
    if elements:
        fields.insert(0, f".elements = {{{', '.join(elements)}}}")
    return f"{{{', '.join(fields)}}}"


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
        elif zero_fill and isinstance(
            data_type, (StructType, UnionType, ArrayType)
        ):
            # A garbage `dynamic` flag would make `free` crash.
            value = f" = {_default_value(data_type) or '{0}'}"

        lines.append(
            f"{c_type} {name}{value};"
        )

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

    # An array literal goes through `__create`, which is a call, so a global
    # one is assigned in the module initializer.
    if ast_type == AstType.ARRAY:
        return False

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

        if deferred:
            runtime.append(f"{name} = {_expression(p, initializer.c, True)};")

        if initializer.c is not None and not deferred:
            value = f" = {_constant_expression(p, initializer.c)}"
        else:
            # Arrays are valid even before the initializer assigns them.
            default = _default_value(data_type)
            value = "" if default is None else f" = {default}"

        lines.append(
            f"{_line_directive(p, initializer.position)}\n"
            f"{c_type} {name}{value};"
        )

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


def _escape(char: str, escapes: dict[str, str]) -> str:
    if char in escapes:
        return escapes[char]
    if ord(char) < 32 or ord(char) == 127:
        return f"\\{ord(char):03o}"
    return char


def _text_literal(node: Ast) -> str:
    """Convert a string token to a C string or character literal."""
    value = _decode_string(node.value)

    if isinstance(node.data_type, Char):
        return f"'{_escape(value, _CHAR_ESCAPES)}'"

    return _c_string_literal(value)


def _c_string_literal(value: str) -> str:
    """Return a Python string as a C string literal."""
    return f'"{"".join(_escape(char, _STRING_ESCAPES) for char in value)}"'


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

    if isinstance(node.data_type, StructType):
        given = {field.a.value for field in _iter_nodes(node.b)}
        fields.extend(
            f".{field.name} = {value}"
            for field in node.data_type.fields
            if not isinstance(field, FunctionType)
            and field.name not in given
            and (value := _default_value(field.type_tag)) is not None
        )

    # Unnamed members are zeroed, including `dynamic`. C11 rejects `{}`.
    return f"{{{', '.join(fields) or '0'}}}"


def _constructor_field_arguments(node: Ast) -> list[str]:
    if not isinstance(node.data_type, StructType):
        return []

    fields = [
        field
        for field in node.data_type.fields
        if not isinstance(field, FunctionType)
    ]
    if not any(
        isinstance(field, FunctionType) and field.method_name == "construct"
        for field in node.data_type.fields
    ):
        return []

    given = {field.a.value for field in _iter_nodes(node.b)}
    return [str(field.name in given).lower() for field in fields]


def _array_items(p: Parser, node: Ast, value_generator) -> str:
    """Generate the braces of an array literal."""
    if not isinstance(node.data_type, ArrayType):
        raise_compile_error(
            p.source_file,
            "an array literal needs a known array type, such as a declaration",
            node.position,
        )
    array_type = node.data_type
    elements = [value_generator(p, item) for item in _iter_nodes(node.a)]
    count = len(elements)

    # Missing elements are zero, but nested arrays still need their `capacity`.
    default = _default_value(array_type.element_type)
    if default is not None:
        elements.extend([default] * (array_type.length - count))

    return _array_braces(array_type, elements, count)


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
        return _text_literal(node)

    if ast_type == AstType.BOOL:
        return str(node.value).lower()

    if ast_type == AstType.NULL:
        return "NULL"

    if ast_type == AstType.SIZEOF:
        return f"sizeof({node.a.data_type.C()})"

    if ast_type == AstType.STRUCT_LITERAL:
        if isinstance(node.data_type, ResultType):
            return _compound_literal(p, node)
        arguments = [
            _compound_literal(p, node),
            *_constructor_field_arguments(node),
        ]
        return f"{node.data_type.C()}__create({', '.join(arguments)})"

    if ast_type == AstType.ARRAY:
        # Same strategy as a struct literal: build a compound literal and
        # pass it through the generated `__create` helper.
        items = _array_items(p, node, _expression_value)
        type_name = node.data_type.C()
        return f"{type_name}__create(({type_name}){items})"

    if ast_type == AstType.NEW:
        # `__new` makes its own copy, so `__create` is not needed here.
        arguments = [
            _compound_literal(p, node.a),
            *_constructor_field_arguments(node.a),
        ]
        return f"{node.a.data_type.C()}__new({', '.join(arguments)})"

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

    if ast_type == AstType.TERNARY:
        condition = _expression(p, node.a, True)
        when_true = _expression(p, node.b, True)
        when_false = _expression(p, node.c, True)
        text = f"{condition} ? {when_true} : {when_false}"
        return text if outer else f"({text})"

    if ast_type == AstType.INDEX:
        base = _base_expression(p, node.a)
        if isinstance(node.a.data_type, ArrayType):
            base = f"{base}.elements"
        return f"{base}[{_expression(p, node.b, True)}]"

    if ast_type == AstType.CALL:
        if getattr(node, "panic_call", False):
            error_value = _expression(p, node.b, True)
            return f"CROW_panic({error_value})"
        if getattr(node, "error_call", False):
            message = _expression(p, node.b, True)
            return (
                f"Error__create((Error){{ "
                f".file = {_c_string_literal(p.source_file.path)}, "
                f".message = {message}, "
                f".line = {node.position.line + 1}, "
                f".column = {node.position.column + 1} }})"
            )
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


def _case_block(p: Parser, labels: list[str], head: Ast | None) -> list[str]:
    """Generate one case. It ends with `break`, so nothing falls through."""
    statements = list(_iter_nodes(head))
    body = [line for item in statements for line in _statement(p, item)]

    jumps = (
        AstType.BREAK_STATEMENT,
        AstType.CONTINUE_STATEMENT,
        AstType.RETURN_STATEMENT,
    )
    if not statements or statements[-1].ast_type not in jumps:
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

    head = f"switch ({_expression(p, node.a, True)}) {{"
    return [head, *_indent(lines), "}"]


def _expression_value(p: Parser, node: Ast) -> str:
    return _expression(p, node, True)


def _statement(p: Parser, node: Ast) -> list[str]:
    return [
        _line_directive(p, node.position),
        *_statement_lines(p, node),
    ]


def _statement_lines(p: Parser, node: Ast) -> list[str]:
    """Generate the C lines of one statement."""
    ast_type = node.ast_type

    if ast_type in _VARIABLE_DECLARATIONS:
        return _variables(p, node, _expression_value, zero_fill=True)

    if ast_type == AstType.EXPRESSION_STATEMENT:
        if getattr(node.a, "imported_member", False):
            return [f"(void){_expression(p, node.a, True)};"]
        return [f"{_expression(p, node.a, True)};"]

    if ast_type == AstType.RETURN_STATEMENT:
        if node.a is None:
            return ["return;"]
        if node.result_wrap:
            result_type = node.data_type
            value = _expression(p, node.a, True)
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
            return [
                f"return {result_type.C()}__create(({result_type.C()}){{ "
                f".result = {result_value}, "
                f".is_error = {str(node.result_is_error).lower()}, "
                f".error = {error_value} "
                "});"
            ]
        return [f"return {_expression(p, node.a, True)};"]

    if ast_type == AstType.BLOCK_STATEMENT:
        return ["{", *_body(p, node), "}"]

    if ast_type == AstType.IF_STATEMENT:
        return _if_statement(p, node)

    if ast_type == AstType.SWITCH_STATEMENT:
        return _switch_statement(p, node)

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
    type_tag = node.b.b.data_type

    if node.helper == "create":
        if getattr(node, "has_construct", False):
            lines = [f"{type_name} instance = {{0}};"]
            lines.append(f"{type_name}_construct(&instance);")
            for field in getattr(type_tag, "fields", []) or []:
                if isinstance(field, FunctionType):
                    continue
                lines.extend([
                    f"if (provided_{field.name}) {{",
                    f"{_INDENT}instance.{field.name} = i.{field.name};",
                    "}",
                ])
        else:
            lines = [f"{type_name} instance = i;"]
        if getattr(node, "has_dynamic", True):
            # `i` may be a copy of a heap object.
            lines.append("instance.dynamic = false;")
        lines.append("return instance;")
        return lines

    lines = [
        f"{type_name}* instance = ({type_name}*)malloc(sizeof({type_name}));",
        "if (instance == NULL) {",
        f'{_INDENT}fprintf(stderr, "%s:%d::OOM\\n", __FILE__, __LINE__);',
        f"{_INDENT}exit(EXIT_FAILURE);",
        "}",
    ]
    if getattr(node, "has_construct", False):
        lines.extend([
            f"*instance = ({type_name}){{0}};",
            f"{type_name}_construct(instance);",
        ])
        for field in getattr(type_tag, "fields", []) or []:
            if isinstance(field, FunctionType):
                continue
            lines.extend([
                f"if (provided_{field.name}) {{",
                f"{_INDENT}instance->{field.name} = i.{field.name};",
                "}",
            ])
        lines.append("instance->dynamic = true;")
        lines.append("return instance;")
        return lines
    lines.extend([
        "*instance = i;",
        "instance->dynamic = true;",  # after the copy, which overwrites it
        "return instance;",
    ])
    return lines


def _function_definition(p: Parser, node: Ast) -> str:
    lines = [_line_directive(p, node.position), f"{_signature(p, node)} {{"]
    if getattr(node, "helper", None):
        body = _helper_body(node)
    else:
        body = [
            line
            for statement in _iter_nodes(node.d)
            for line in _statement(p, statement)
        ]
        if (
            node.a is not None
            and isinstance(node.a.value, str)
            and node.a.value.endswith("_free")
        ):
            body.extend([
                "if (self->dynamic) {",
                f"{_INDENT}free(self);",
                "}",
            ])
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
            field_type = getattr(
                member, "c_type_override", None
            ) or member.b.data_type.C()
            fields.append(f"{_INDENT}{field_type} {field_name};")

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

    if node.has_dynamic:
        fields.append(f"{_INDENT}bool dynamic;")

    return "\n".join([f"struct {name} {{", *fields, "};"])


def _guarded(code: str, guard: str) -> str:
    return f"#ifndef {guard}\n#define {guard}\n{code}\n#endif"


def _array_definition(array_type: ArrayType) -> str:
    element = array_type.element_type.C()
    return (
        f"struct {array_type.C()} {{\n"
        f"{_INDENT}{element} elements[{array_type.length}];\n"
        f"{_INDENT}size_t capacity;\n"
        f"{_INDENT}size_t index;\n"
        "};"
    )


def _array_helper_prototype(array_type: ArrayType) -> str:
    name = array_type.C()
    return "\n".join([
        f"{name} {name}__create({name} i);",
        f"size_t {name}_length({name} i);",
    ])


def _array_helper_definition(array_type: ArrayType) -> str:
    """Generate `__create`. Arrays have no `dynamic` flag, so it returns a copy."""
    name = array_type.C()
    return "\n".join(
        [
            f"{name} {name}__create({name} i) {{",
            f"{_INDENT}{name} instance = i;",
            f"{_INDENT}return instance;",
            "}",
            f"size_t {name}_length({name} i) {{",
            f"{_INDENT}return i.capacity;",
            "}",
        ]
    )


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


def _c_main(
    main_function: Ast,
    init_name: str | None,
    dependency_init_names: list[str] | None = None,
) -> str:
    """Generate the C entry point, which calls the module's `main`."""
    call = f"{main_function.a.value}()"
    lines = ["int main(void) {"]

    # Globals must be ready before the program starts.
    for dependency_init_name in dependency_init_names or []:
        lines.append(f"{_INDENT}{dependency_init_name}();")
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


def generate_program(
    p: Parser,
    program: Ast,
    is_main: bool = True,
    dependency_init_names: list[str] | None = None,
    initializer_name: str | None = None,
) -> str:
    """Generate C source from an already transformed program."""
    typedefs: list[str] = []
    definitions: dict[str, tuple[str, list[TypeTag]]] = {}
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
        typedef = (
            f"{_line_directive(p, node.position)}\ntypedef struct {name} {name};"
        )
        generic_guard = node.generic_type_guard
        if generic_guard is not None:
            typedef = _guarded(typedef, f"{generic_guard}_TYPEDEF")
        typedefs.append(typedef)
        code = f"{_line_directive(p, node.position)}\n{_type_definition(p, keyword, node, name, functions)}"
        if generic_guard is not None:
            code = _guarded(code, f"{generic_guard}_DEFINITION")
        definitions[name] = (code, _value_types(node))

    for array_type in program.array_types:
        name = array_type.C()
        typedefs.append(f"typedef struct {name} {name};")
        definitions[name] = (_array_definition(array_type), [array_type.element_type])

    module_name = _get_module_name(p)
    init_name = initializer_name or f"{module_name}_initializer"
    prototypes = []
    definitions_of_functions = []
    for function in functions:
        prototype = f"{_line_directive(p, function.position)}\n{_signature(p, function)};"
        definition = _function_definition(p, function)
        generic_guard = function.generic_function_guard
        if generic_guard is not None:
            prototype = _guarded(prototype, f"{generic_guard}_PROTOTYPE")
            definition = _guarded(definition, f"{generic_guard}_IMPLEMENTATION")
        prototypes.append(prototype)
        definitions_of_functions.append(definition)

    if getattr(program, "panic_used", False):
        definitions_of_functions.insert(0, _guarded(
            "\n".join([
                "static void CROW_panic(Error err) {",
                f'{_INDENT}fprintf(stderr, "%s:%d:%d: %s\\n",',
                f'{_INDENT * 2}(err.file != NULL ? err.file : "<unknown>"),',
                f"{_INDENT * 2}err.line,",
                f"{_INDENT * 2}err.column,",
                f'{_INDENT * 2}(err.message != NULL ? err.message : "<no message>"));',
                f"{_INDENT}exit(EXIT_FAILURE);",
                "}",
            ]),
            "CROW_PANIC_IMPLEMENTATION",
        ))

    # Every array type gets a `__create` helper, like struct and union types.
    for array_type in program.array_types:
        prototypes.append(_array_helper_prototype(array_type))
        definitions_of_functions.append(_array_helper_definition(array_type))

    if runtime:
        prototypes.append(f"void {init_name}(void);")
        definitions_of_functions.append(_module_init(init_name, runtime))
    else:
        prototypes.append(f"void {init_name}(void);")
        definitions_of_functions.append(
            _module_init(init_name, [])
        )

    # Only executable modules receive a C main function.
    if is_main:
        main_function = next(
            f for f in functions if f.a.value == f"{module_name}_main"
        )
        definitions_of_functions.append(
            _c_main(
                main_function,
                init_name,
                dependency_init_names,
            )
        )

    # Prototypes may name types that are only typedef'd so far, even by value.
    standard_headers = (
        "#include <stdbool.h>\n#include <stddef.h>\n#include <stdint.h>\n"
        "#include <stdio.h>\n#include <stdlib.h>"
    )
    include_headers = [
        f"#include {header}"
        for header in getattr(program, "include_headers", [])
        if header not in ("<stdbool.h>", "<stddef.h>", "<stdint.h>", "<stdio.h>", "<stdlib.h>")
    ]
    sections = [
        "\n".join([standard_headers, *include_headers]),
        "\n".join(typedefs),
        "\n".join(prototypes),
        "\n\n".join(_order_definitions(definitions)),
        "\n".join(variables),
        "\n\n".join(definitions_of_functions),
    ]
    body = "\n\n".join(filter(None, sections))

    return _wrap_module(module_name, body)


def generate(p: Parser) -> str:
    """Load imports, transform the dependency graph, and generate C source."""
    graph = ModuleGraph(p.source_file)
    modules = graph.load()

    units = []
    root_path = os.path.realpath(p.source_file.path)
    dependency_init_names: list[str] = []
    for module in modules:
        if os.path.realpath(module.path) == root_path:
            continue
        aliases = sorted(module.aliases)
        public_names = []
        if aliases:
            source_node = module.ast.a
            while source_node is not None:
                declaration = source_node
                if declaration.ast_type == AstType.PUBLIC_MODIFIER:
                    declaration = declaration.a
                    if declaration.ast_type == AstType.FN_DECLARATION:
                        public_names.append(declaration.a.value)
                source_node = source_node.next

        transformed = transform_ast(module.parser, module.ast, require_main=False)
        if aliases:
            alias = aliases[0]
            for node in _iter_nodes(transformed.a):
                if node.ast_type == AstType.FN_DECLARATION:
                    for export_name in public_names:
                        if node.a.value.endswith(f"_{export_name}"):
                            node.a.value = f"{alias}_{export_name}"
                            break
        if aliases:
            alias = aliases[0]
            module_init_name = f"{alias}_initializer"
            dependency_init_names.append(module_init_name)
        else:
            module_init_name = f"{module.module_name}_initializer"
        units.append(
            generate_program(
                module.parser,
                transformed,
                is_main=False,
                initializer_name=module_init_name,
            )
        )

    transformed_root = transform_ast(p, graph.by_path[root_path].ast, require_main=True)
    units.append(
        generate_program(
            p,
            transformed_root,
            is_main=True,
            dependency_init_names=dependency_init_names,
        )
    )
    return "\n\n".join(units)