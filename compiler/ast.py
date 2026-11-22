
import enum

from compiler.position import Position

class AstType(enum.Enum):
    IDN  = enum.auto()
    INT  = enum.auto()
    NUM  = enum.auto()
    STR  = enum.auto()
    BOOL = enum.auto()
    NULL = enum.auto()


import enum

class Ast:
    def __init__(self, ast_type: AstType, position: Position):
        self.ast_type = ast_type
        self.position = position