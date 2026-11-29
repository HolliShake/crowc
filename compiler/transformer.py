from __future__ import annotations

from collections.abc import Callable
from functools import lru_cache
from pathlib import PurePosixPath

from compiler.ast import (
    Ast,
    AstType,
    ast_function_declaration,
    ast_struct_declaration,
    ast_union_declaration,
    ast_terminal,
    ast_variable_initializer,
)
from compiler.error import raise_compile_error
from compiler.keyword import is_keyword
from compiler.parser import Parser, parse
from compiler.scope import Scope, ScopeType, Variable
from compiler.typetag import (
    F32,
    F64,
    I8,
    I16,
    I32,
    I64,
    U8,
    U16,
    U32,
    U64,
    FunctionType,
    PointerType,
    StructType,
    UnionType,
    TypeDef,
    TypeTag,
)

_SIGNED_INT_TYPES: dict[str, TypeTag] = {
    "i8": I8(),
    "i16": I16(),
    "i32": I32(),
    "i64": I64(),
}

_UNSIGNED_INT_TYPES: dict[str, TypeTag] = {
    "u8": U8(),
    "u16": U16(),
    "u32": U32(),
    "u64": U64(),
}


class Transformer:
    visitor: Callable[[Parser, Transformer, Scope | None, Ast], Ast] = (
        lambda p, t, s, ast: ast
    )


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _iter_nodes(node: Ast | None):
    """Yield each node of a linked AST list."""
    while node is not None:
        yield node
        node = node.next


def _link_nodes(nodes: list[Ast]) -> Ast | None:
    """Link the nodes in order and return the head."""
    if not nodes:
        return None

    for current, following in zip(nodes, nodes[1:]):
        current.next = following
    nodes[-1].next = None

    return nodes[0]


@lru_cache(maxsize=None)
def _module_name_from_path(path: str) -> str:
    """Convert a source file path into a valid module identifier."""
    name = PurePosixPath(path.replace("\\", "/")).stem
    if not name:
        return "module"

    # A character such as a digit may continue an identifier but not start one.
    if not name[0].isidentifier() and f"a{name[0]}".isidentifier():
        name = f"_{name}"

    first = name[0] if name[0].isidentifier() else "_"
    rest = "".join(c if f"a{c}".isidentifier() else "_" for c in name[1:])
    identifier = first + rest

    return f"_{identifier}" if is_keyword(identifier) else identifier


def _get_module_name(p: Parser) -> str:
    return _module_name_from_path(p.source_file.path)


def _prepend_module_name(p: Parser, name: str) -> str:
    return f"{_get_module_name(p)}_{name}"


def _get_datatype(p: Parser, t: Transformer, s: Scope, ast: Ast) -> TypeTag:
    data_type = None
    if ast.ast_type == AstType.IDN:
        if not s.exists(ast.value, recurse=False):
            raise_compile_error(
                p.source_file,
                f"variable '{ast.value}' not found in scope",
                ast.position,
            )

        variable: Variable = s.retrieve(ast.value)
        if type(variable.type_tag) is not TypeDef:
            raise_compile_error(
                p.source_file,
                f"variable '{ast.value}' is not a type definition",
                ast.position,
            )
        # Unwrap the TypeDef: only the StructType has the prefixed C name.
        data_type = variable.type_tag.type_tag

    elif ast.ast_type == AstType.SIGNED_INT:
        data_type = _SIGNED_INT_TYPES.get(ast.value)
    elif ast.ast_type == AstType.UNSIGNED_INT:
        data_type = _UNSIGNED_INT_TYPES.get(ast.value)
    elif ast.ast_type == AstType.FLOAT:
        data_type = F32()
    elif ast.ast_type == AstType.DOUBLE:
        data_type = F64()

    if data_type is None:
        raise_compile_error(p.source_file, "unsupported data type", ast.position)

    return data_type


# ---------------------------------------------------------------------------
# Struct declarations
# ---------------------------------------------------------------------------


def _resolve_method_type(
    p: Parser, t: Transformer, s: Scope, struct_type: StructType, node: Ast
) -> FunctionType:
    params = [FunctionType.FunctionParam("self", PointerType(struct_type))]
    params.extend(
        FunctionType.FunctionParam(param.a.value, _get_datatype(p, t, s, param.b))
        for param in _iter_nodes(node.b)
    )
    return FunctionType(_get_datatype(p, t, s, node.c), params)


def _forward_struct_declaration(
    p: Parser, t: Transformer, s: Scope, ast: Ast
) -> None:
    """Register a struct type in scope before the transform pass."""
    struct_name = ast.a.value
    if s.exists(struct_name, recurse=False):
        raise_compile_error(
            p.source_file,
            f"struct '{struct_name}' already exists in scope",
            ast.a.position,
        )

    struct_scope = Scope(ScopeType.STRUCT, s)
    module_name = _get_module_name(p)
    fields = []
    struct_type = StructType(module_name, struct_name, fields)

    for member in _iter_nodes(ast.b):
        if member.ast_type == AstType.FN_DECLARATION:
            fields.append(
                _resolve_method_type(p, t, struct_scope, struct_type, member)
            )
        else:
            field_type = _get_datatype(p, t, struct_scope, member.b)
            fields.append(StructType.StructField(member.a.value, field_type))

    s.add_variable(
        Variable(
            file_name=module_name,
            name=struct_name,
            type_tag=TypeDef(struct_name, struct_type),
            is_const=True,
            position=ast.position,
        )
    )

def _forward_union_declaration(
    p: Parser, t: Transformer, s: Scope, ast: Ast
) -> None:
    """Register a union type in scope before the transform pass."""
    union_name = ast.a.value
    if s.exists(union_name, recurse=False):
        raise_compile_error(
            p.source_file,
            f"union '{union_name}' already exists in scope",
            ast.a.position,
        )

    union_scope = Scope(ScopeType.UNION, s)
    module_name = _get_module_name(p)
    fields = []
    union_type = UnionType(module_name, union_name, fields)

    for member in _iter_nodes(ast.b):
        field_type = _get_datatype(p, t, union_scope, member.b)
        fields.append(UnionType.UnionField(member.a.value, field_type))

    s.add_variable(
        Variable(
            file_name=module_name,
            name=union_name,
            type_tag=TypeDef(union_name, union_type),
            is_const=True,
            position=ast.position,
        )
    )


def _transform_method(
    p: Parser,
    struct_name: str,
    method_type: FunctionType,
    node: Ast,
) -> Ast:
    """Lower a method into a function whose first parameter is `self`."""
    self_param = ast_variable_initializer(
        position=node.position,
        name=ast_terminal(
            ast_type=AstType.IDN,
            position=node.position,
            value="self",
        ),
        vtype=method_type.param_types[0].type_tag,  # PointerType
        value=None,
    )

    params = list(_iter_nodes(node.b))
    # param_types[0] is `self`, so declared parameters start at index 1.
    for param, param_type in zip(params, method_type.param_types[1:]):
        param.b.data_type = param_type.type_tag

    return_type = node.c
    return_type.data_type = method_type.return_type

    return ast_function_declaration(
        position=node.position,
        name=f"{_prepend_module_name(p, struct_name)}_{node.a.value}",
        params=_link_nodes([self_param, *params]),
        return_type=return_type,
        body=node.d,
    )


def _transform_struct_declaration(p: Parser, s: Scope, ast: Ast) -> Ast:
    struct_name = ast.a.value
    struct_type = s.retrieve(struct_name).type_tag.type_tag

    members = []
    for member, info in zip(_iter_nodes(ast.b), struct_type.fields):
        if member.ast_type == AstType.FN_DECLARATION:
            members.append(_transform_method(p, struct_name, info, member))
        else:
            member.b.data_type = info.type_tag
            members.append(member)

    return ast_struct_declaration(
        position=ast.position,
        name=ast_terminal(
            ast_type=AstType.IDN,
            position=ast.a.position,
            value=_prepend_module_name(p, struct_name),
        ),
        fields=_link_nodes(members),
    )

def _transform_union_declaration(p: Parser, s: Scope, ast: Ast) -> Ast:
    union_name = ast.a.value
    union_type = s.retrieve(union_name).type_tag.type_tag

    members = []
    for member, info in zip(_iter_nodes(ast.b), union_type.fields):
        member.b.data_type = info.type_tag
        members.append(member)

    return ast_union_declaration(
        position=ast.position,
        name=ast_terminal(
            ast_type=AstType.IDN,
            position=ast.a.position,
            value=_prepend_module_name(p, union_name),
        ),
        fields=_link_nodes(members),
    )


# ---------------------------------------------------------------------------
# Program and dispatch
# ---------------------------------------------------------------------------


def _transform_program(p: Parser, t: Transformer, ast: Ast) -> Ast:
    scope = Scope(ScopeType.GLOBAL)
    declarations = list(_iter_nodes(ast.a))

    # Pass 1: register all struct types.
    for node in declarations:
        if node.ast_type == AstType.STRUCT_DECLARATION:
            _forward_struct_declaration(p, t, scope, node)
        elif node.ast_type == AstType.UNION_DECLARATION:
            _forward_union_declaration(p, t, scope, node)

    # Pass 2: transform, keeping the returned nodes.
    transformed = [Transformer.visitor(p, t, scope, node) for node in declarations]
    ast.a = _link_nodes(transformed)

    return ast


def _visit(p: Parser, t: Transformer, s: Scope | None, ast: Ast) -> Ast:
    if ast.ast_type == AstType.PROGRAM:
        # The program creates its own global scope.
        return _transform_program(p, t, ast)

    if ast.ast_type == AstType.STRUCT_DECLARATION:
        return _transform_struct_declaration(p, s, ast)
    elif ast.ast_type == AstType.UNION_DECLARATION:
        return _transform_union_declaration(p, s, ast)

    raise_compile_error(p.source_file, "unsupported AST type", ast.position)


Transformer.visitor = _visit


def transform(p: Parser) -> Ast:
    return Transformer.visitor(p, Transformer(), None, parse(p))