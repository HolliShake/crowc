import enum

from compiler.position import Position


class TokenType(enum.Enum):
    IDN = enum.auto()
    KEY = enum.auto()
    INT = enum.auto()
    NUM = enum.auto()
    STR = enum.auto()
    SYM = enum.auto()
    EOF = enum.auto()


class Token:
    def __init__(self, ttype: TokenType, value: str, position: Position):
        self.ttype = ttype
        self.value = value
        self.position = position

    def __repr__(self):
        return f"Token(type={self.ttype}, value={self.value}, position={self.position})"