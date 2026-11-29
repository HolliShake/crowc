"""Generate C source code from the transformed AST.

Assumed node layout (matching how transformer.py reads parser nodes):

    program               a = first declaration
    struct declaration    a = name, b = first member
    function declaration  a = name, b = first parameter, c = return type,
                          d = first body statement
    field / parameter     a = name, b = type
"""

from __future__ import annotations

from dataclasses import dataclass

from compiler.ast import Ast, AstType
from compiler.error import raise_compile_error
from compiler.parser import Parser
from compiler.typetag import StructType
from compiler.transformer import _prepend_module_name, transform

_INDENT = "    "

_SIGNED_C_TYPES = {
    "i8": "int8_t",
    "i16": "int16_t",
    "i32": "int32_t",
    "i64": "int64_t",
}

_UNSIGNED_C_TYPES = {
    "u8": "uint8_t",
    "u16": "uint16_t",
    "u32": "uint32_t",
    "u64": "uint64_t",
}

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


@dataclass
class _Function:
    node: Ast
    owner: str  # C name of the struct that declared the method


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


def _c_type(p: Parser, node: Ast) -> str:
    # Use the AST node, not its type tag: the tag loses signedness.
    c_type = None

    if node.ast_type == AstType.IDN:
        # A struct name: the transformer has already checked that it is a type.
        c_type = _prepend_module_name(p, node.value)
    elif node.ast_type == AstType.SIGNED_INT:
        c_type = _SIGNED_C_TYPES.get(node.value)
    elif node.ast_type == AstType.UNSIGNED_INT:
        c_type = _UNSIGNED_C_TYPES.get(node.value)
    elif node.ast_type == AstType.FLOAT:
        c_type = "float"
    elif node.ast_type == AstType.DOUBLE:
        c_type = "double"

    if c_type is None:
        raise_compile_error(p.source_file, "unsupported data type", node.position)

    return c_type


def _parameter(p: Parser, param: Ast, owner: str) -> str:
    # The generated `self` parameter holds a StructType instead of a type node.
    c_type = owner if isinstance(param.b, StructType) else _c_type(p, param.b)
    return f"{c_type} {_name(p, param.a, param.position)}"


def _signature(p: Parser, function: _Function) -> str:
    node = function.node
    params = ", ".join(
        _parameter(p, param, function.owner) for param in _iter_nodes(node.b)
    )
    name = _name(p, node.a, node.position)
    return f"{_c_type(p, node.c)} {name}({params or 'void'})"


def _statement(p: Parser, node: Ast) -> str:
    """Generate one statement. Add a branch here for each statement type."""
    raise_compile_error(
        p.source_file, "unsupported statement in code generation", node.position
    )


def _function_definition(p: Parser, function: _Function) -> str:
    lines = [f"{_signature(p, function)} {{"]
    lines.extend(
        f"{_INDENT}{_statement(p, node)}" for node in _iter_nodes(function.node.d)
    )
    lines.append("}")
    return "\n".join(lines)


def _struct_definition(
    p: Parser, node: Ast, name: str, functions: list[_Function]
) -> str:
    """Generate a struct, moving its methods into `functions`."""
    fields: list[str] = []

    for member in _iter_nodes(node.b):
        if member.ast_type == AstType.FN_DECLARATION:
            functions.append(_Function(member, name))
        else:
            field_name = _name(p, member.a, member.position)
            fields.append(f"{_INDENT}{_c_type(p, member.b)} {field_name};")

    # Standard C does not allow an empty struct.
    if not fields:
        fields.append(f"{_INDENT}char _unused;")

    return "\n".join([f"struct {name} {{", *fields, "};"])


def generate_program(p: Parser, program: Ast) -> str:
    """Generate C source from an already transformed program."""
    typedefs: list[str] = []
    structs: list[str] = []
    functions: list[_Function] = []

    for node in _iter_nodes(program.a):
        if node.ast_type != AstType.STRUCT_DECLARATION:
            raise_compile_error(
                p.source_file, "unsupported declaration", node.position
            )

        name = _name(p, node.a, node.position)
        typedefs.append(f"typedef struct {name} {name};")
        structs.append(_struct_definition(p, node, name, functions))

    # Order matters in C: types, then prototypes, then definitions.
    sections = [
        "#include <stdint.h>",
        "\n".join(typedefs),
        "\n\n".join(structs),
        "\n".join(f"{_signature(p, f)};" for f in functions),
        "\n\n".join(_function_definition(p, f) for f in functions),
    ]

    return "\n\n".join(filter(None, sections)) + "\n"


def generate(p: Parser) -> str:
    """Parse, transform and generate C source."""
    return generate_program(p, transform(p))