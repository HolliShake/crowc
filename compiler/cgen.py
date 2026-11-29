"""Generate C source code from the transformed AST.

Assumed node layout (matching how transformer.py reads parser nodes):

    program               a = first declaration
    struct declaration    a = name, b = first member
    function declaration  a = name, b = first parameter, c = return type,
                          d = first body statement
    field / parameter     a = name, b = type
"""

from __future__ import annotations

from compiler.ast import Ast, AstType
from compiler.error import raise_compile_error
from compiler.parser import Parser
from compiler.typetag import TypeTag
from compiler.transformer import _get_module_name, transform

_INDENT = "    "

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
    # `self` holds its type tag directly; other parameters hold a type node.
    type_tag = param.b if isinstance(param.b, TypeTag) else param.b.data_type
    return f"{type_tag.C()} {_name(p, param.a, param.position)}"


def _signature(p: Parser, node: Ast) -> str:
    params = ", ".join(_parameter(p, param) for param in _iter_nodes(node.b))
    name = _name(p, node.a, node.position)
    return f"{node.c.data_type.C()} {name}({params or 'void'})"


def _statement(p: Parser, node: Ast) -> str:
    """Generate one statement. Add a branch here for each statement type."""
    raise_compile_error(
        p.source_file, "unsupported statement in code generation", node.position
    )


def _function_definition(p: Parser, node: Ast) -> str:
    lines = [f"{_signature(p, node)} {{"]
    lines.extend(
        f"{_INDENT}{_statement(p, node)}" for node in _iter_nodes(node.d)
    )
    lines.append("}")
    return "\n".join(lines)


def _struct_definition(
    p: Parser, node: Ast, name: str, functions: list[Ast]
) -> str:
    """Generate a struct, moving its methods into `functions`."""
    fields: list[str] = []

    for member in _iter_nodes(node.b):
        if member.ast_type == AstType.FN_DECLARATION:
            functions.append(member)
        else:
            field_name = _name(p, member.a, member.position)
            fields.append(f"{_INDENT}{member.b.data_type.C()} {field_name};")

    # Standard C does not allow an empty struct.
    if not fields:
        fields.append(f"{_INDENT}char _unused;")

    return "\n".join([f"struct {name} {{", *fields, "};"])

def _union_definition(
    p: Parser, node: Ast, name: str, functions: list[Ast]
) -> str:
    """Generate a union, moving its methods into `functions`."""
    fields: list[str] = []

    for member in _iter_nodes(node.b):
        if member.ast_type == AstType.FN_DECLARATION:
            functions.append(member)
        else:
            field_name = _name(p, member.a, member.position)
            fields.append(f"{_INDENT}{member.b.data_type.C()} {field_name};")

    # Standard C does not allow an empty union.
    if not fields:
        fields.append(f"{_INDENT}char _unused;")

    return "\n".join([f"union {name} {{", *fields, "};"])


def _wrap_module(module_name: str, body: str) -> str:
    """Wrap a module's code in an include guard."""
    guard = f"MODULE_{module_name}"
    return f"#ifndef {guard}\n#define {guard}\n\n{body}\n\n#endif\n"


def generate_program(p: Parser, program: Ast) -> str:
    """Generate C source from an already transformed program."""
    typedefs: list[str] = []
    structs: list[str] = []
    functions: list[Ast] = []

    for node in _iter_nodes(program.a):
        if node.ast_type == AstType.STRUCT_DECLARATION:
            name = _name(p, node.a, node.position)
            typedefs.append(f"typedef struct {name} {name};")
            structs.append(_struct_definition(p, node, name, functions))
            continue
        elif node.ast_type == AstType.UNION_DECLARATION:
            name = _name(p, node.a, node.position)
            typedefs.append(f"typedef union {name} {name};")
            structs.append(_union_definition(p, node, name, functions))
            continue

        raise_compile_error(
            p.source_file, "unsupported declaration", node.position
        )


    # Prototypes may name structs that are only typedef'd so far, even by value.
    sections = [
        "#include <stdbool.h>\n#include <stdint.h>",
        "\n".join(typedefs),
        "\n".join(f"{_signature(p, f)};" for f in functions),
        "\n\n".join(structs),
        "\n\n".join(_function_definition(p, f) for f in functions),
    ]
    body = "\n\n".join(filter(None, sections))

    return _wrap_module(_get_module_name(p), body)


def generate(p: Parser) -> str:
    """Parse, transform and generate C source."""
    return generate_program(p, transform(p))