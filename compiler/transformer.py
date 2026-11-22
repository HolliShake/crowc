from compiler.ast import Ast, AstType
from compiler.parser import Parser, parse
from compiler.scope import ScopeType, Scope, Variable
from compiler.error import raise_compile_error
from compiler.scope import Scope


class Transformer:

    visitor: callable[[Parser,Transformer, Scope, Ast], Ast] = lambda p, t, s, ast: ast

    def __init__(self):
        pass


def _transform_program(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    scope = Scope(ScopeType.GLOBAL)
    return ast

def _visit(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    if ast.ast_type == AstType.PROGRAM:
        # Program creates a dedicated scope internally
        return _transform_program(p, t, s, ast)

    raise_compile_error(p.source_file, "unsupported AST type", ast.position)


Transformer.visitor = _visit

def transform(p: Parser) -> Ast:
    t = Transformer()
    return Transformer.visitor(p, t, None, parse(p))