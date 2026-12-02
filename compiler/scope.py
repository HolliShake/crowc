from __future__ import annotations

import enum

from compiler.position import Position
from compiler.typetag import TypeTag


class Variable:

    def __init__(
        self,
        file_name: str,
        name: str,
        type_tag: TypeTag,
        is_const: bool,
        position: Position,
        is_parameter: bool = False,
    ):
        self.file_name = file_name
        self.name = name
        self.type_tag = type_tag
        self.is_const = is_const
        self.position = position
        self.is_parameter = is_parameter

        # Usage tracking, filled in by the transformer for warnings.
        self.used: bool = False  # its value is read
        self.assigned: bool = False  # it is written with a plain `x = value`
        # The `new` allocations it may refer to, and how deep in branches it lives.
        self.allocations: set[Allocation] = set()
        self.branch_depth: int = 0


class Allocation:
    """One `new Type {}` expression and its statically tracked reference count.

    The count only exists at compile time, nothing is added to the generated C,
    and nothing is freed automatically: the transformer warns when the count of
    an allocation that was never freed drops to zero.
    """

    def __init__(self, type_name: str, position: Position):
        self.type_name = type_name
        self.position = position
        # The local variables that currently refer to it.
        self.holders: set[Variable] = set()
        self.ever_held: bool = False  # some variable referred to it at some point
        self.escaped: bool = False  # stored or passed where it cannot be followed
        self.freed: bool = False  # `free()` was called on it
        self.warned: bool = False  # the zero count warning was already reported

    @property
    def reference_count(self) -> int:
        return len(self.holders)


class ScopeType(enum.Enum):
    GLOBAL   = enum.auto()
    LOCAL    = enum.auto()
    BLOCK    = enum.auto()
    LOOP     = enum.auto()
    STRUCT   = enum.auto() # for struct
    UNION    = enum.auto() # for union types
    FUNCTION = enum.auto()


class Scope:

    def __init__(self, scope_type: ScopeType, parent: Scope | None = None):
        self.parent = parent
        self.scope_type: ScopeType = scope_type
        self.variables: dict[str, Variable] = {}

    def exists(self, name: str, recurse: bool) -> bool:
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