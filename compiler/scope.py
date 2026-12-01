



import enum
from symtable import Function

from compiler.position import Position
from compiler.typetag import TypeTag


class Variable:

    def __init__(self, file_name: str, name: str, type_tag: TypeTag, is_const: bool, position: Position):
        self.file_name = file_name
        self.name = name
        self.type_tag = type_tag
        self.is_const = is_const
        self.position = position


class ScopeType(enum.Enum):
    GLOBAL   = enum.auto()
    LOCAL    = enum.auto()
    BLOCK    = enum.auto()
    LOOP     = enum.auto()
    STRUCT   = enum.auto() # for struct
    UNION    = enum.auto() # for union types
    FUNCTION = enum.auto()

class Scope:

    def __init__(self, scope_type: ScopeType, parent: 'Scope' | None = None):
        self.parent = parent
        self.scope_type: ScopeType = scope_type
        self.variables: dict[str, Variable] = {}

    def exists(self, name: str, recurse:bool) -> bool:
        if name in self.variables:
            return True
        if recurse and self.parent is not None:
            return self.parent.exists(name, recurse)
        return False


    def retrieve(self, name: str) -> Variable | None:
        if name in self.variables:
            return self.variables[name]
        if self.parent:
            return self.parent.retrieve(name)
        return None

    def add_variable(self, variable: Variable) -> None:
        assert variable.name not in self.variables, f"Variable '{variable.name}' already exists in this scope"
        self.variables[variable.name] = variable