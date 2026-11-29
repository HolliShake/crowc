from pathlib import PurePosixPath

from compiler.ast import Ast, AstType
from compiler.parser import Parser, parse
from compiler.scope import ScopeType, Scope, Variable
from compiler.error import raise_compile_error
from compiler.keyword import is_keyword
from compiler.scope import Scope
from compiler.typetag import F32, F64, I32, I8, I16, I64, StructType, TypeTag


class Transformer:

    visitor: callable[[Parser,Transformer, Scope, Ast], Ast] = lambda p, t, s, ast: ast

    def __init__(self):
        pass

def _get_module_name(p: Parser) -> str:
    path = p.source_file.path.replace("\\", "/")
    name = PurePosixPath(path).stem
    if not name:
        return "module"

    if not name[0].isidentifier() and ("a" + name[0]).isidentifier():
        name = "_" + name

    identifier = "".join(
        char if (char.isidentifier() if index == 0 else ("a" + char).isidentifier()) else "_"
        for index, char in enumerate(name)
    )
    if is_keyword(identifier):
        identifier = "_" + identifier
    return identifier

_SIGNED_INT_TYPES = {
    "i8": I8(),
    "i16": I16(),
    "i32": I32  (),
    "i64": I64(),
}

_UNSIGNED_INT_TYPES = {
    "u8": I8(),
    "u16": I16(),
    "u32": I32(),
    "u64": I64(),
}

def _get_datatype(p: Parser, t: Transformer, s: Scope, ast: Ast) -> TypeTag:
    if ast.ast_type == AstType.SIGNED_INT:
        return _SIGNED_INT_TYPES[ast.value]
    if ast.ast_type == AstType.UNSIGNED_INT:
        return _UNSIGNED_INT_TYPES[ast.value]
    if ast.ast_type == AstType.FLOAT:
        return F32()
    if ast.ast_type == AstType.DOUBLE:
        return F64()

    raise_compile_error(p.source_file, "unsupported data type", ast.position)

def _register_struct():
    ...

def _transform_program(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    scope = Scope(ScopeType.GLOBAL)
    current = ast.a
    while current is not None:
        Transformer.visitor(p, t, scope, current)
        current = current.next
    return ast

def _transform_struct_declaration(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    scope = Scope(ScopeType.STRUCT, s) 
    ast.value = _get_module_name(p) + "_" + ast.a.value

    # Fields
    fields: list[StructType.StructField] = []

    current = ast.b
    while current is not None:
        name_node = current.a
        type_node = current.b
        fields.append(StructType.StructField(name_node.value, _get_datatype(p, t, scope, type_node)))
        current = current.next

    return ast

def _visit(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    if ast.ast_type == AstType.PROGRAM:
        # Program creates a dedicated scope internally
        return _transform_program(p, t, s, ast)
    
    elif ast.ast_type == AstType.STRUCT_DECLARATION:
        return _transform_struct_declaration(p, t, s, ast)

    raise_compile_error(p.source_file, "unsupported AST type", ast.position)


Transformer.visitor = _visit

def transform(p: Parser) -> Ast:
    t = Transformer()
    return Transformer.visitor(p, t, None, parse(p))