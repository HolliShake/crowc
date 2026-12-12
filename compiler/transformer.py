"""Semantic pass: scopes, type checks, constant folding and lowering.

The pass runs in this order (see `_transform_program`):

    1. `pub` wrappers are removed, then includes and imports are resolved.
    2. Every struct and union is registered, then every function signature.
    3. Declarations and top-level statements are transformed in source order.
    4. Generic structs, generated value types and generic methods are appended.

Every expression that is transformed gets a `data_type`. The code is split into
regions, and the region "Intrinsics" holds everything the compiler defines by
itself: `error()`, `panic()`, `sizeof`, array helpers and the default `free`.
"""

from __future__ import annotations

import hashlib
import math
import operator
import os
import re
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from copy import copy, deepcopy
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from pathlib import PurePosixPath
from typing import NoReturn

from compiler.ast import (
    Ast,
    AstType,
    ast_function_declaration,
    ast_pointer_type,
    ast_struct_declaration,
    ast_terminal,
    ast_union_declaration,
    ast_variable_initializer,
    is_binary_assignment,
    is_binary_expression,
    is_postfix_expression,
    is_unary_expression,
)
from compiler.error import emit_warning, raise_compile_error
from compiler.keyword import (
    KEY_BOOL,
    KEY_CHAR,
    KEY_BREAK,
    KEY_CONTINUE,
    KEY_FALSE,
    KEY_I8,
    KEY_I16,
    KEY_I32,
    KEY_I64,
    KEY_INITIALIZER,
    KEY_NEW,
    KEY_RETURN,
    KEY_SWITCH,
    KEY_TRUE,
    KEY_U8,
    KEY_U16,
    KEY_U32,
    KEY_U64,
    KEY_USIZE,
    KEY_VOID,
    is_keyword,
)
from compiler.module import (
    Module,
    ModuleGraph,
    decode_string,
    executable_directory,
    resolve_module_path,
)
from compiler.position import Position
from compiler.parser import Parser, parse
from compiler.scope import Allocation, Scope, ScopeType, Variable
from compiler.typetag import (
    F32,
    F64,
    I8,
    I16,
    I32,
    I64,
    SIZE_T_SIZE,
    U8,
    U16,
    U32,
    U64,
    ArrayType,
    Bool,
    Char,
    FloatType,
    FunctionType,
    GenericParameterType,
    ErrorType,
    IntegerType,
    PointerType,
    ResultType,
    Str,
    StructType,
    TypeDef,
    TypeTag,
    UnionType,
    USize,
    Void,
    can_cast,
    can_store,
    dereference_type,
    pointer_type,
    same_type,
)

# ---------------------------------------------------------------------------
# region Constants
# ---------------------------------------------------------------------------

_SIGNED_INT_TYPES: dict[str, TypeTag] = {
    KEY_I8: I8(),
    KEY_I16: I16(),
    KEY_I32: I32(),
    KEY_I64: I64(),
}

_UNSIGNED_INT_TYPES: dict[str, TypeTag] = {
    KEY_U8: U8(),
    KEY_U16: U16(),
    KEY_U32: U32(),
    KEY_U64: U64(),
    KEY_USIZE: USize(),
}

_PLATFORM_CONSTANTS = (
    "OSWIN",
    "OSMAC",
    "OSLINUX",
    "OSBSD",
    "TERMUX",
    "BIT32",
    "BIT64",
    "ARCH_X86",
    "ARCH_X86_64",
    "ARCH_ARM",
    "ARCH_AARCH64",
)

# These share their AstType with the literals, but here the node is a type.
_NAMED_TYPES: dict[AstType, type[TypeTag]] = {
    AstType.BOOL: Bool,
    AstType.STR: Str,
    AstType.CHAR: Char,
    AstType.FLOAT: F32,
    AstType.DOUBLE: F64,
}

# Integer type -> (bits, is_signed)
_INTEGER_INFO: dict[type, tuple[int, bool]] = {
    I8: (8, True),
    I16: (16, True),
    I32: (32, True),
    I64: (64, True),
    U8: (8, False),
    U16: (16, False),
    U32: (32, False),
    U64: (64, False),
    USize: (SIZE_T_SIZE * 8, False),
}

# Escape sequences of the source language (`\u` and `\U` are handled apart).
_SOURCE_ESCAPES = {
    "n": "\n",
    "t": "\t",
    "r": "\r",
    "v": "\v",
    "f": "\f",
    "0": "\0",
    "\\": "\\",
    "'": "'",
    '"': '"',
}

_ESCAPE_PATTERN = re.compile(r"\\(u.{4}|U.{8}|.)")

# Lowercase words joined by single underscores, e.g. `read_line` or `x2`.
_SNAKE_CASE_PATTERN = re.compile(r"[a-zA-Z0-9]+(?:_[a-zA-Z0-9]+)*")

_COMPARISONS = frozenset(
    {
        AstType.BINLT,
        AstType.BINLTE,
        AstType.BINGT,
        AstType.BINGTE,
    }
)

_INTEGER_ONLY = frozenset(
    {
        AstType.BINMOD,
        AstType.BINLSHFT,
        AstType.BINRSHFT,
        AstType.BINAND,
        AstType.BINOR,
        AstType.BINXOR,
    }
)

_INTEGER_ONLY_ASSIGNMENTS = frozenset(
    {
        AstType.ASSMOD,
        AstType.ASSLSHFT,
        AstType.ASSRSHFT,
        AstType.ASSAND,
        AstType.ASSOR,
        AstType.ASSXOR,
    }
)

# `=`, `+=`, ... : an expression statement that assigns is never "unused".
_ASSIGNMENTS = frozenset(
    ast_type for ast_type in AstType if is_binary_assignment(ast_type)
)

# `++` and `--`, which change their operand.
_STEP_OPERATORS = frozenset(
    {
        AstType.UNARYPLUS2,
        AstType.UNARYMINUS2,
        AstType.POSTINC,
        AstType.POSTDEC,
    }
)

# The right side of these may not run.
_SHORT_CIRCUIT_OPERATORS = frozenset({AstType.LOGAND, AstType.LOGOR})

_VARIABLE_DECLARATIONS = frozenset(
    {
        AstType.VAR_DECLARATION,
        AstType.LET_DECLARATION,
        AstType.CONST_DECLARATION,
    }
)

# cgen runs these inside `<module>_initializer()`.
_TOP_LEVEL_STATEMENTS = frozenset(
    {
        AstType.EXPRESSION_STATEMENT,
        AstType.EMPTY_STATEMENT,
        AstType.BLOCK_STATEMENT,
        AstType.IF_STATEMENT,
        AstType.SWITCH_STATEMENT,
        AstType.FOR_STATEMENT,
        AstType.WHILE_STATEMENT,
        AstType.DO_WHILE_STATEMENT,
        AstType.CONTINUE_STATEMENT,
        AstType.BREAK_STATEMENT,
        AstType.RETURN_STATEMENT,
    }
)

_ARITHMETIC = {
    AstType.BINADD: operator.add,
    AstType.BINSUB: operator.sub,
    AstType.BINMUL: operator.mul,
    AstType.BINAND: operator.and_,
    AstType.BINOR: operator.or_,
    AstType.BINXOR: operator.xor,
}

_RELATIONS = {
    AstType.BINEQ: operator.eq,
    AstType.BINNEQ: operator.ne,
    AstType.BINLT: operator.lt,
    AstType.BINLTE: operator.le,
    AstType.BINGT: operator.gt,
    AstType.BINGTE: operator.ge,
}

# endregion


# ---------------------------------------------------------------------------
# region Transformer state
# ---------------------------------------------------------------------------


@dataclass
class GenericStructTemplate:
    parser: Parser
    declaration: Ast
    module: Module | None
    imports: dict[str, Module]


@dataclass
class GenericStructInstance:
    parser: Parser
    declaration: Ast
    struct_type: StructType
    type_parameters: dict[str, TypeTag]
    imports: dict[str, Module]
    module: Module | None


class Transformer:
    # The visitors are filled in below, so other passes may replace them.
    visitor: Callable[[Parser, Transformer, Scope | None, Ast], Ast] = (
        lambda p, t, s, ast: ast
    )
    expression_visitor: Callable[[Parser, Transformer, Scope, Ast], Ast] = (
        lambda p, t, s, ast: ast
    )
    statement_visitor: Callable[[Parser, Transformer, Scope, Ast], Ast] = (
        lambda p, t, s, ast: ast
    )

    def __init__(self):
        # State of the function body being transformed.
        self.return_type: TypeTag | None = None
        self.loop_depth: int = 0
        self.switch_depth: int = 0
        self.current_method_owner: StructType | None = None

        # Modules.
        self.require_main = True
        self.imports: dict[str, Module] = {}
        self.module_prefix: str | None = None
        self.include_headers: list[str] = []
        self.include_aliases: list[tuple[str, str]] = []
        self.include_libraries: list[str] = []
        self.registered_module_includes: set[str] = set()
        self.gpa_runtime_required = False
        self.gpa_runtime_header: str | None = None
        self.gpa_runtime_source: str | None = None
        self.active_generic_module: Module | None = None
        self.global_scope: Scope | None = None

        # Every array type used, by C name. Element types come first.
        self.array_types: dict[str, ArrayType] = {}
        self.array_get_types: dict[str, tuple[ArrayType, ResultType]] = {}
        self.array_set_types: dict[str, ArrayType] = {}

        # Queued warnings: (line, column, message) -> position.
        self.warnings: dict[tuple[int, int, str], object] = {}

        # Every `new` expression, with its statically tracked reference count.
        self.allocations: list[Allocation] = []
        # Number of enclosing conditional or repeated constructs.
        self.branch_depth: int = 0
        # True while visiting the target of a plain `x = value` assignment.
        self.write_only_target: bool = False

        # Generic structs and methods.
        self.generic_structs: dict[str, GenericStructTemplate] = {}
        self.generic_instances: dict[
            tuple[str, str, tuple[str, ...]], GenericStructInstance
        ] = {}
        self.generated_structs: list[GenericStructInstance] = []
        self.generated_structs_by_name: dict[str, GenericStructInstance] = {}
        self.generated_method_functions: list[Ast] = []
        self.generated_method_keys: set[tuple[str, str, tuple[str, ...]]] = set()

        # Value types that the compiler generates on demand.
        self.error_type = ErrorType()
        self.error_type_used = False
        self.panic_used = False
        self.result_types: dict[str, ResultType] = {}


@contextmanager
def _module_context(
    t: Transformer, imports: dict[str, Module], module: Module | None
) -> Iterator[None]:
    """Resolve names as the code of another module would, then switch back."""
    previous = t.imports, t.active_generic_module
    t.imports, t.active_generic_module = imports, module
    try:
        yield
    finally:
        t.imports, t.active_generic_module = previous


@contextmanager
def _function_state(t: Transformer) -> Iterator[None]:
    """Keep the state of the function being transformed while another one is."""
    previous = t.return_type, t.loop_depth, t.switch_depth
    try:
        yield
    finally:
        t.return_type, t.loop_depth, t.switch_depth = previous


@contextmanager
def _method_context(t: Transformer, owner: StructType) -> Iterator[None]:
    previous = t.current_method_owner
    t.current_method_owner = owner
    try:
        yield
    finally:
        t.current_method_owner = previous


# endregion


# ---------------------------------------------------------------------------
# region Helpers
# ---------------------------------------------------------------------------


def _iter_nodes(node: Ast | None) -> Iterator[Ast]:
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


def _strip_parentheses(node: Ast) -> Ast:
    """Return the node inside any number of parentheses."""
    while node.ast_type == AstType.PARENTHESIZED:
        node = node.a
    return node


def _type_error(p: Parser, ast: Ast, message: str) -> NoReturn:
    raise_compile_error(p.source_file, message, ast.position)


def _load_gpa_runtime(p: Parser, t: Transformer, ast: Ast) -> None:
    """Load the allocator runtime that generated heap helpers depend on."""
    if t.gpa_runtime_required:
        return

    runtime_directory = Path(executable_directory()) / "core" / "gpa"
    runtime_files: dict[str, Path] = {
        "header": runtime_directory / "gpa.h",
        "source": runtime_directory / "gpa.c",
    }
    contents: dict[str, str] = {}
    for kind, path in runtime_files.items():
        try:
            contents[kind] = path.read_text(encoding="utf-8")
        except FileNotFoundError:
            _type_error(p, ast, f"required GPA runtime file not found: {path}")
        except OSError as error:
            _type_error(p, ast, f"could not read GPA runtime file {path}: {error}")

    t.gpa_runtime_header = contents["header"]
    t.gpa_runtime_source = contents["source"].replace('#include "gpa.h"', "", 1)
    t.gpa_runtime_required = True


def _require(p: Parser, ast: Ast, condition: bool) -> None:
    if not condition:
        _type_error(p, ast, "invalid operand type")


def _declare_constant(
    scope: Scope,
    name: str,
    type_tag: TypeTag,
    position: Position,
    file_name: str = "",
) -> None:
    """Register a function, a type or a type parameter. None can be assigned."""
    scope.add_variable(
        Variable(
            file_name=file_name,
            name=name,
            type_tag=type_tag,
            is_const=True,
            position=position,
        )
    )


def _declare_type_name(
    scope: Scope,
    name: str,
    type_tag: TypeTag,
    position: Position,
    file_name: str,
) -> None:
    """Register `name` as a type that stands for `type_tag`."""
    _declare_constant(scope, name, TypeDef(name, type_tag), position, file_name)


# endregion


# ---------------------------------------------------------------------------
# region Names
# ---------------------------------------------------------------------------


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


def _check_user_name(p: Parser, name: str, position) -> None:
    """Reject `__`, which is reserved for generated names."""
    if "__" in name:
        raise_compile_error(
            p.source_file, f"'{name}': '__' is reserved by the compiler", position
        )


def _check_snake_case(p: Parser, name: str, node: Ast, kind: str) -> None:
    """Require lowercase snake_case names for methods and variables."""
    if _SNAKE_CASE_PATTERN.fullmatch(name) is None:
        _type_error(p, node, f"{kind} name '{name}' must use snake_case")


def _check_type_name(p: Parser, node: Ast) -> None:
    _check_user_name(p, node.value, node.position)
    # `Dog_` + `_` + `create` would give the same name as `Dog` + `__create`.
    if node.value.endswith("_"):
        raise_compile_error(
            p.source_file,
            f"type name '{node.value}' cannot end with '_'",
            node.position,
        )


def _check_member_name(p: Parser, node: Ast) -> None:
    _check_user_name(p, node.value, node.position)
    _check_snake_case(p, node.value, node, "member")


def _check_method_name(p: Parser, node: Ast) -> None:
    _check_user_name(p, node.value, node.position)
    _check_snake_case(p, node.value, node, "method")
    # `Dog` + `_` + `_create` would give the same name as `Dog` + `__create`.
    if node.value.startswith("_"):
        raise_compile_error(
            p.source_file,
            f"method name '{node.value}' cannot start with '_'",
            node.position,
        )


def _validate_unique_members(p: Parser, members: Ast | None) -> None:
    names: dict[str, str] = {}
    for member in _iter_nodes(members):
        name = member.a
        kind = "function" if member.ast_type == AstType.FN_DECLARATION else "field"
        previous_kind = names.get(name.value)
        if previous_kind is not None:
            if previous_kind != kind:
                _type_error(
                    p,
                    name,
                    f"a field and function cannot share the name '{name.value}'",
                )
            _type_error(p, name, f"duplicate member '{name.value}'")
        names[name.value] = kind


# endregion


# ---------------------------------------------------------------------------
# region Modifiers
# ---------------------------------------------------------------------------


def _unwrap_public(head: Ast | None) -> list[Ast]:
    """Replace each `pub` wrapper with its declaration, marked `is_public`.

    A list that was already unwrapped is returned unchanged.
    """
    nodes = []
    for node in list(_iter_nodes(head)):
        if node.ast_type == AstType.PUBLIC_MODIFIER:
            node = node.a
            node.is_public = True
        nodes.append(node)
    return nodes


# endregion


# ---------------------------------------------------------------------------
# region Imported types
# ---------------------------------------------------------------------------


def _get_imported_type(
    p: Parser,
    t: Transformer,
    s: Scope,
    ast: Ast,
    module: Module | None = None,
) -> TypeTag | None:
    """Resolve `alias.Type`. Return None if `ast` is not a member of an alias."""
    if ast.ast_type != AstType.MEMBER or ast.a.ast_type != AstType.IDN:
        return None

    alias = ast.a.value
    context_module = module or t.active_generic_module
    imports = context_module.imports if context_module is not None else t.imports
    imported_module = imports.get(alias)
    if imported_module is None:
        return None

    export_name = ast.b.value
    declaration = imported_module.exports.get(export_name)
    if (
        declaration is not None
        and declaration.ast_type == AstType.STRUCT_DECLARATION
        and declaration.c is not None
    ):
        _type_error(p, ast, f"generic struct '{export_name}' requires type arguments")

    imported_type = _get_module_type(imported_module, t, s, export_name)
    if imported_type is None:
        _type_error(p, ast, f"'{alias}.{export_name}' is not a public struct or union")

    return imported_type


def _get_module_type(
    module: Module, t: Transformer, s: Scope, export_name: str
) -> TypeTag | None:
    """Return a struct or union that `module` exports, building it once."""
    declaration = module.exports.get(export_name)
    if declaration is None or declaration.ast_type not in (
        AstType.STRUCT_DECLARATION,
        AstType.UNION_DECLARATION,
    ):
        return None
    if declaration.ast_type == AstType.STRUCT_DECLARATION and declaration.c is not None:
        return None

    cached_type = module.types.get(export_name)
    if isinstance(cached_type, TypeTag):
        return cached_type

    _register_module_types(module, t, s)
    registered_type = module.types.get(export_name)
    return registered_type if isinstance(registered_type, TypeTag) else None


def _register_module_types(module: Module, t: Transformer, s: Scope) -> None:
    """Register every non-generic module type before resolving any member types."""
    if module.types_registered:
        return

    module_scope = Scope(ScopeType.GLOBAL, s)
    declarations = []
    for node in _iter_nodes(module.ast.a):
        is_public = node.ast_type == AstType.PUBLIC_MODIFIER
        declaration = node.a if is_public else node
        if declaration.ast_type not in (
            AstType.STRUCT_DECLARATION,
            AstType.UNION_DECLARATION,
        ):
            continue
        if declaration.ast_type == AstType.STRUCT_DECLARATION and declaration.c is not None:
            continue

        declaration.is_public = is_public
        declaration.b = _link_nodes(_unwrap_public(declaration.b))
        _validate_unique_members(module.parser, declaration.b)
        name = declaration.a.value
        _check_type_name(module.parser, declaration.a)
        if module_scope.exists(name, recurse=False):
            _type_error(
                module.parser,
                declaration.a,
                f"type '{name}' already exists in scope",
            )

        module_name = module.module_name
        if declaration.ast_type == AstType.STRUCT_DECLARATION:
            data_type = StructType(
                module_name, name, [], is_public=is_public
            )
        else:
            data_type = UnionType(
                module_name, name, [], is_public=is_public
            )
        _declare_type_name(
            module_scope,
            name,
            data_type,
            declaration.position,
            file_name=module_name,
        )
        module.types[name] = data_type
        declarations.append(declaration)

    module.type_scope = module_scope
    module.types_registered = True
    for declaration in declarations:
        data_type = module.types[declaration.a.value]
        if declaration.ast_type == AstType.STRUCT_DECLARATION:
            _forward_struct_declaration(
                module.parser,
                t,
                module_scope,
                declaration,
                existing_type=data_type,
                module_context=module,
            )
        else:
            _forward_union_declaration(
                module.parser,
                t,
                module_scope,
                declaration,
                existing_type=data_type,
                module_context=module,
            )


# endregion


# ---------------------------------------------------------------------------
# region Generic structs
# ---------------------------------------------------------------------------


def _generic_struct_template_exists(module: Module, name: str) -> bool:
    return name in module.generic_structs


def _clone_struct_declaration(declaration: Ast) -> Ast:
    clone = copy(declaration)
    clone.a = deepcopy(declaration.a)
    clone.b = deepcopy(declaration.b)
    clone.c = deepcopy(declaration.c)
    clone.next = None
    return clone


def _module_template(declaration: Ast, module: Module) -> GenericStructTemplate:
    """Copy a generic struct of `module`, so instances never share nodes."""
    template_declaration = _clone_struct_declaration(declaration)
    template_declaration.b = _link_nodes(_unwrap_public(template_declaration.b))
    return GenericStructTemplate(
        module.parser, template_declaration, module, module.imports
    )


def _generic_struct_template(
    p: Parser,
    t: Transformer,
    base: Ast,
    module: Module | None,
) -> GenericStructTemplate:
    """Find the generic struct that `base` names, here or in an imported module."""
    context_module = module or t.active_generic_module

    if base.ast_type == AstType.MEMBER and base.a.ast_type == AstType.IDN:
        imports = context_module.imports if context_module is not None else t.imports
        imported_module = imports.get(base.a.value)
        if imported_module is None:
            _type_error(p, base, f"unknown module alias '{base.a.value}'")

        declaration = imported_module.exports.get(base.b.value)
        if declaration is None or declaration.ast_type != AstType.STRUCT_DECLARATION:
            _type_error(p, base, f"'{base.b.value}' is not a public struct")
        if declaration.c is None:
            _type_error(p, base, f"struct '{base.b.value}' is not generic")
        return _module_template(declaration, imported_module)

    if base.ast_type != AstType.IDN:
        _type_error(p, base, "expected a generic struct name")

    if context_module is None:
        template = t.generic_structs.get(base.value)
        if template is not None:
            return template
    else:
        declaration = context_module.generic_structs.get(base.value)
        if declaration is not None:
            return _module_template(declaration, context_module)

    _type_error(p, base, f"'{base.value}' is not a generic struct")


def _generic_type_argument_name(type_tag: TypeTag) -> str:
    """Spell a type as a C identifier, for the name of a generic instance."""
    if isinstance(type_tag, TypeDef):
        return _generic_type_argument_name(type_tag.type_tag)

    if isinstance(type_tag, PointerType):
        component = f"ptr_{_generic_type_argument_name(type_tag.element_type)}"
    elif isinstance(type_tag, ArrayType):
        component = (
            f"array{type_tag.length}_"
            f"{_generic_type_argument_name(type_tag.element_type)}"
        )
    elif isinstance(type_tag, (StructType, UnionType)):
        component = type_tag.C()
    else:
        component = type_tag.name

    # `z` introduces an escape, so a literal `z` is escaped too.
    return "".join(
        (
            char
            if char.isascii() and char.isalnum() and char.lower() != "z"
            else f"z{ord(char):06x}"
        )
        for char in component
    )


def _instantiate_generic_struct(
    p: Parser,
    t: Transformer,
    s: Scope,
    ast: Ast,
    module: Module | None,
) -> StructType:
    """Create, once per list of type arguments, the struct of `Name<A, B>`."""
    template = _generic_struct_template(p, t, ast.a, module)
    parameters = list(_iter_nodes(template.declaration.c))
    arguments = list(_iter_nodes(ast.b))
    if len(parameters) != len(arguments):
        _type_error(
            p,
            ast,
            f"generic struct '{template.declaration.a.value}' expects "
            f"{len(parameters)} type argument(s), got {len(arguments)}",
        )

    context_module = module or t.active_generic_module
    argument_types = [
        _get_datatype(p, t, s, argument, context_module) for argument in arguments
    ]
    key = (
        template.parser.source_file.path,
        template.declaration.a.value,
        tuple(argument.C() for argument in argument_types),
    )
    existing = t.generic_instances.get(key)
    if existing is not None:
        return existing.struct_type

    type_arguments_name = "_".join(
        _generic_type_argument_name(argument) for argument in argument_types
    )
    internal_name = f"{template.declaration.a.value}_{type_arguments_name}"
    display_arguments = ", ".join(argument.name for argument in argument_types)
    display_name = f"{template.declaration.a.value}<{display_arguments}>"
    definition_module = _get_module_name(template.parser)
    struct_type = StructType(
        definition_module,
        display_name,
        [],
        c_name=f"{definition_module}_{internal_name}",
    )
    type_parameters = {
        parameter.value: argument_type
        for parameter, argument_type in zip(parameters, argument_types)
    }

    declaration = _clone_struct_declaration(template.declaration)
    declaration.a.value = internal_name
    declaration.c = None
    declaration.next = None
    declaration.is_public = False

    instance = GenericStructInstance(
        template.parser,
        declaration,
        struct_type,
        type_parameters,
        dict(template.imports),
        template.module,
    )
    t.generic_instances[key] = instance
    t.generated_structs.append(instance)
    t.generated_structs_by_name[internal_name] = instance

    _forward_struct_declaration(
        template.parser,
        t,
        t.global_scope or s,
        declaration,
        generic_types=type_parameters,
        existing_type=struct_type,
        module_context=template.module,
    )
    return struct_type


def _get_struct_type_parameter(s: Scope, name: str) -> TypeTag | None:
    """Return the type that a generic parameter of the enclosing struct stands for."""
    scope: Scope | None = s
    while scope is not None:
        if scope.scope_type == ScopeType.STRUCT:
            variable = scope.variables.get(name)
            if variable is not None and type(variable.type_tag) is TypeDef:
                return variable.type_tag.type_tag
        scope = scope.parent
    return None


# endregion


# ---------------------------------------------------------------------------
# region Type resolution
# ---------------------------------------------------------------------------


def _ensure_error_type(p: Parser, t: Transformer, s: Scope, ast: Ast) -> ErrorType:
    """Register `Error` when a result type, `error()` or `panic()` first needs it."""
    scope = t.global_scope or s
    existing = scope.variables.get("Error")

    if existing is not None:
        if type(existing.type_tag) is not TypeDef or not isinstance(
            existing.type_tag.type_tag, ErrorType
        ):
            _type_error(p, ast, "'Error' is reserved for result types")
    elif "Error" in t.generic_structs:
        _type_error(p, ast, "'Error' is reserved for result types")
    else:
        _declare_type_name(scope, "Error", t.error_type, ast.position, file_name="")

    t.error_type_used = True
    return t.error_type


def _get_named_type(
    p: Parser, t: Transformer, s: Scope, ast: Ast, module: Module | None
) -> TypeTag:
    """Resolve a plain type name: a struct, a union, a type parameter or `Error`."""
    name = ast.value

    variable = s.retrieve(name)
    if variable is not None and type(variable.type_tag) is TypeDef:
        data_type = variable.type_tag.type_tag
        if isinstance(data_type, ErrorType):
            t.error_type_used = True
        return data_type

    parameter_type = _get_struct_type_parameter(s, name)
    if parameter_type is not None:
        return parameter_type

    if module is not None:
        _register_module_types(module, t, s)
        if module.type_scope is not None:
            module_variable = module.type_scope.retrieve(name)
            if (
                module_variable is not None
                and isinstance(module_variable.type_tag, TypeDef)
            ):
                return module_variable.type_tag.type_tag

        imported_type = _get_module_type(module, t, s, name)
        if imported_type is not None:
            return imported_type

    context_module = module or t.active_generic_module
    if name in t.generic_structs or (
        context_module is not None
        and _generic_struct_template_exists(context_module, name)
    ):
        _type_error(p, ast, f"generic struct '{name}' requires type arguments")

    # Search parent scopes too: types are declared outside struct/union scopes.
    if not s.exists(name, recurse=True):
        _type_error(p, ast, f"type '{name}' not found in scope")

    variable = s.retrieve(name)
    if type(variable.type_tag) is not TypeDef:
        _type_error(p, ast, f"variable '{name}' is not a type definition")

    # Unwrap the TypeDef: only the StructType has the prefixed C name.
    return variable.type_tag.type_tag


def _get_result_type(
    p: Parser, t: Transformer, s: Scope, ast: Ast, module: Module | None
) -> ResultType:
    """Resolve `T!`, a value of `T` or an `Error`."""
    error_type = _ensure_error_type(p, t, s, ast)
    value_type = _get_datatype(p, t, s, ast.a, module)
    if isinstance(value_type, Void):
        _type_error(p, ast, f"a result type cannot wrap '{KEY_VOID}'")

    result_type = ResultType(
        value_type,
        error_type,
        f"_result_{_generic_type_argument_name(value_type)}",
    )
    t.result_types.setdefault(result_type.C(), result_type)
    return result_type


def _get_pointer_type(
    p: Parser, t: Transformer, s: Scope, ast: Ast, module: Module | None
) -> PointerType:
    # `void` is only a type of its own behind a pointer.
    if ast.a.ast_type == AstType.VOID:
        data_type = Void()
    else:
        data_type = _get_datatype(p, t, s, ast.a, module)

    for _ in range(ast.value):  # value is the pointer depth
        data_type = PointerType(data_type)
    return data_type


def _get_array_type(
    p: Parser,
    t: Transformer,
    s: Scope,
    ast: Ast,
    module: Module | None = None,
) -> ArrayType:
    """Resolve `[size]element`. The size must be a constant above zero."""
    size = Transformer.expression_visitor(p, t, s, ast.a)
    length = _constant_value(p, size)

    if not _is_integer(size.data_type) or length is None or length <= 0:
        _type_error(p, size, "array size must be a constant integer greater than zero")

    element_type = _get_datatype(p, t, s, ast.b, module)
    ast.b.data_type = element_type

    array_type = ArrayType(element_type, length)
    t.array_types.setdefault(array_type.C(), array_type)
    return array_type


def _get_datatype(
    p: Parser,
    t: Transformer,
    s: Scope,
    ast: Ast,
    module: Module | None = None,
) -> TypeTag:
    """Resolve a type node to its type tag."""
    ast_type = ast.ast_type
    data_type = None

    if ast_type == AstType.MEMBER:
        data_type = _get_imported_type(p, t, s, ast, module)
    elif ast_type == AstType.GENERIC_TYPE:
        data_type = _instantiate_generic_struct(p, t, s, ast, module)
    elif ast_type == AstType.RESULT_TYPE:
        data_type = _get_result_type(p, t, s, ast, module)
    elif ast_type == AstType.POINTER_TYPE:
        data_type = _get_pointer_type(p, t, s, ast, module)
    elif ast_type == AstType.ARRAY_TYPE:
        data_type = _get_array_type(p, t, s, ast, module)
    elif ast_type == AstType.IDN:
        data_type = _get_named_type(p, t, s, ast, module)
    elif ast_type == AstType.SIGNED_INT:
        data_type = _SIGNED_INT_TYPES.get(ast.value)
    elif ast_type == AstType.UNSIGNED_INT:
        data_type = _UNSIGNED_INT_TYPES.get(ast.value)
    elif ast_type in _NAMED_TYPES:
        data_type = _NAMED_TYPES[ast_type]()

    if data_type is None:
        _type_error(p, ast, "unsupported data type")

    return data_type


def _get_return_type(p: Parser, t: Transformer, s: Scope, ast: Ast) -> TypeTag:
    # `void` is only valid as a return type, so _get_datatype rejects it.
    if ast.ast_type == AstType.VOID:
        return Void()
    return _get_datatype(p, t, s, ast)


def _resolve_signature(
    p: Parser,
    t: Transformer,
    s: Scope,
    parameters: Ast | None,
    return_type: Ast,
    module: Module | None = None,
) -> tuple[list[FunctionType.FunctionParam], TypeTag]:
    """Resolve the parameter types and the return type of a declaration."""
    resolved = [
        FunctionType.FunctionParam(
            parameter.a.value, _get_datatype(p, t, s, parameter.b, module)
        )
        for parameter in _iter_nodes(parameters)
    ]
    if return_type.ast_type == AstType.VOID:
        return resolved, Void()
    return resolved, _get_datatype(p, t, s, return_type, module)


# endregion


# ---------------------------------------------------------------------------
# region Warnings and reference tracking
# ---------------------------------------------------------------------------


def _warn(t: Transformer, position, message: str) -> None:
    """Queue a warning. The same warning at the same place is reported once."""
    t.warnings.setdefault((position.line, position.column, message), position)


def _flush_warnings(p: Parser, t: Transformer) -> None:
    """Report the queued warnings in source order."""
    for (_, _, message), position in sorted(t.warnings.items(), key=lambda i: i[0]):
        emit_warning(p.source_file, message, position)
    t.warnings.clear()


def _allocations_of(node: Ast) -> set[Allocation]:
    """Return the allocations an expression may refer to."""
    node = _strip_parentheses(node)

    if node.ast_type == AstType.NEW:
        return {node.allocation}
    if node.ast_type == AstType.CAST and isinstance(
        node.data_type, (PointerType, Str)
    ):
        return _allocations_of(node.a)
    if node.ast_type == AstType.IDN:
        variable = getattr(node, "variable", None)
        return set(variable.allocations) if variable is not None else set()
    if node.ast_type == AstType.TERNARY:
        return _allocations_of(node.b) | _allocations_of(node.c)
    if node.ast_type == AstType.ASSSIM:  # `a = b = new T {}`
        return _allocations_of(node.a)
    return set()


def _escape(value: Ast) -> None:
    """Stop counting references: the value is stored or passed where we cannot follow.

    This covers fields, items, globals, arguments and return values.
    """
    for allocation in _allocations_of(value):
        allocation.escaped = True


def _warn_freeable(t: Transformer, allocation: Allocation, reason: str) -> None:
    """Warn once that an allocation has no references left but was not freed."""
    if allocation.freed or allocation.escaped or allocation.warned:
        return

    allocation.warned = True
    _warn(
        t,
        allocation.position,
        f"reference count of 'new {allocation.type_name}' is 0 and it can be "
        f"freed: {reason}",
    )


def _release_reference(
    t: Transformer, variable: Variable, allocation: Allocation, reason: str
) -> None:
    """Drop one reference. The programmer still has to call `free()` by hand."""
    allocation.holders.discard(variable)
    if not allocation.holders:
        _warn_freeable(t, allocation, reason)


def _bind_allocations(
    t: Transformer, variable: Variable, value: Ast, strong: bool
) -> None:
    """Make a local variable refer to the allocations of `value`.

    A strong update replaces what the variable referred to. Inside a branch or a
    loop it is not known whether the assignment runs, so it only adds.
    """
    gained = _allocations_of(value)
    lost = variable.allocations - gained if strong else set()

    variable.allocations = set(gained) if strong else variable.allocations | gained
    for allocation in gained:
        allocation.holders.add(variable)
        allocation.ever_held = True

    for allocation in lost:
        _release_reference(
            t,
            variable,
            allocation,
            f"'{variable.name}' was its last reference and has been reassigned",
        )


def _mark_freed(receiver: Ast) -> None:
    """Remember that `receiver.free()` released the allocations it refers to."""
    for allocation in _allocations_of(receiver):
        allocation.freed = True


def _has_side_effects(node: Ast) -> bool:
    """Return True if evaluating the expression does more than yield a value."""
    ast_type = node.ast_type

    if (
        ast_type
        in (
            AstType.CALL,
            AstType.NEW,
            AstType.UNARYPLUS2,
            AstType.UNARYMINUS2,
            AstType.POSTINC,
            AstType.POSTDEC,
        )
        or ast_type in _ASSIGNMENTS
    ):
        return True
    if ast_type == AstType.PARENTHESIZED:
        return _has_side_effects(node.a)
    if ast_type == AstType.CAST:
        return _has_side_effects(node.a)
    if ast_type == AstType.TERNARY:
        return any(_has_side_effects(child) for child in (node.a, node.b, node.c))
    if ast_type in _SHORT_CIRCUIT_OPERATORS:  # `ok && run();`
        return _has_side_effects(node.a) or _has_side_effects(node.b)
    return False


def _close_scope(t: Transformer, scope: Scope) -> None:
    """Warn about unused locals, and release the references the locals held."""
    for variable in scope.variables.values():
        if variable.file_name or variable.is_parameter:
            continue

        name = variable.name
        if not variable.used:
            if variable.assigned:
                message = f"variable '{name}' is assigned but its value is never used"
            else:
                message = f"unused variable '{name}'"
            _warn(t, variable.position, message)

        for allocation in variable.allocations:
            _release_reference(
                t,
                variable,
                allocation,
                f"'{name}' was its last reference and goes out of scope",
            )


def _report_unreferenced_allocations(t: Transformer) -> None:
    """An allocation that no variable ever held has a count of 0 from the start."""
    for allocation in t.allocations:
        if not allocation.ever_held:
            _warn_freeable(t, allocation, "no variable ever refers to it")


# endregion


# ---------------------------------------------------------------------------
# region Number types
# ---------------------------------------------------------------------------


def _is_integer(data_type: TypeTag) -> bool:
    return type(data_type) in _INTEGER_INFO


def _is_number(data_type: TypeTag) -> bool:
    return _is_integer(data_type) or isinstance(data_type, (F32, F64))


def _is_scalar(data_type: TypeTag) -> bool:
    """Return True for types that can be used as a condition."""
    return _is_number(data_type) or isinstance(data_type, (Bool, PointerType))


def _is_steppable_pointer(data_type: TypeTag) -> bool:
    """Return True for pointers that allow arithmetic. `*void` does not."""
    return isinstance(data_type, PointerType) and not isinstance(
        data_type.element_type, Void
    )


def _promote(data_type: TypeTag) -> TypeTag:
    """C integer promotion: integers narrower than 32 bits become i32."""
    if _is_integer(data_type) and _INTEGER_INFO[type(data_type)][0] < 32:
        return I32()
    return data_type


def _common_type(left: TypeTag, right: TypeTag) -> TypeTag:
    """C's usual arithmetic conversions for two numeric types."""
    for float_type in (F64, F32):
        if isinstance(left, float_type) or isinstance(right, float_type):
            return float_type()

    left, right = _promote(left), _promote(right)
    left_bits, left_signed = _INTEGER_INFO[type(left)]
    right_bits, right_signed = _INTEGER_INFO[type(right)]

    if left_signed == right_signed:
        return left if left_bits >= right_bits else right

    unsigned, signed = (right, left) if left_signed else (left, right)
    unsigned_bits = _INTEGER_INFO[type(unsigned)][0]
    signed_bits = _INTEGER_INFO[type(signed)][0]
    return unsigned if unsigned_bits >= signed_bits else signed


def _integer_value(p: Parser, ast: Ast) -> int:
    value = ast.value
    try:
        return int(value, 0) if isinstance(value, str) else int(value)
    except ValueError:
        _type_error(p, ast, f"invalid integer '{value}'")


def _integer_literal_type(p: Parser, ast: Ast) -> TypeTag:
    """Pick the first of i32, i64 and u64 that can hold the literal."""
    number = _integer_value(p, ast)

    for limit, data_type in ((2**31, I32), (2**63, I64), (2**64, U64)):
        if number < limit:
            return data_type()

    _type_error(p, ast, f"integer '{ast.value}' is too large")


def _integer_range(data_type: TypeTag) -> tuple[int, int]:
    """Return the smallest and largest value of an integer type."""
    bits, signed = _INTEGER_INFO[type(data_type)]
    if signed:
        return -(2 ** (bits - 1)), 2 ** (bits - 1) - 1
    return 0, 2**bits - 1


# endregion


# ---------------------------------------------------------------------------
# region Operator types
# ---------------------------------------------------------------------------


def _unary_type(p: Parser, ast: Ast) -> TypeTag:
    operand = ast.a.data_type

    if ast.ast_type == AstType.UNARYADDRESS:
        if not is_assignable(ast.a):
            _type_error(p, ast.a, "cannot take the address of this expression")
        return pointer_type(operand)

    if ast.ast_type == AstType.UNARYDEREFERENCE:
        if isinstance(operand, Str):
            ast.is_const = True
            return Char()
        if not isinstance(operand, PointerType) or isinstance(
            operand.element_type, Void
        ):
            _type_error(p, ast, "dereference requires a pointer to an object")
        return dereference_type(operand)

    if ast.ast_type == AstType.UNARYNOT:
        _require(p, ast, _is_scalar(operand))
        return Bool()

    if ast.ast_type in (AstType.UNARYPLUS, AstType.UNARYMINUS):
        _require(p, ast, _is_number(operand))
        return _promote(operand)

    # Prefix and postfix `++` / `--` keep the operand type.
    _require(p, ast, _is_number(operand) or _is_steppable_pointer(operand))
    return operand


def _binary_type(p: Parser, ast: Ast) -> TypeTag:
    op = ast.ast_type
    left, right = ast.a.data_type, ast.b.data_type
    numbers = _is_number(left) and _is_number(right)
    pointers = isinstance(left, (PointerType, Str)) and isinstance(
        right, (PointerType, Str)
    )

    if op in _SHORT_CIRCUIT_OPERATORS:
        _require(p, ast, _is_scalar(left) and _is_scalar(right))
        return Bool()

    chars = isinstance(left, Char) and isinstance(right, Char)

    if op in (AstType.BINEQ, AstType.BINNEQ):
        bools = isinstance(left, Bool) and isinstance(right, Bool)
        _require(p, ast, numbers or pointers or bools or chars)
        return Bool()

    if op in _COMPARISONS:
        _require(p, ast, numbers or pointers or chars)
        return Bool()

    # Pointer arithmetic
    if op in (AstType.BINADD, AstType.BINSUB):
        if _is_steppable_pointer(left) and _is_integer(right):
            return left
        if op == AstType.BINADD and _is_integer(left) and _is_steppable_pointer(right):
            return right
        if op == AstType.BINSUB and pointers:
            _require(p, ast, _is_steppable_pointer(left) and left.C() == right.C())
            return I64()

    if op in _INTEGER_ONLY:
        _require(p, ast, _is_integer(left) and _is_integer(right))
        if op in (AstType.BINLSHFT, AstType.BINRSHFT):
            return _promote(left)

    _require(p, ast, numbers)
    return _common_type(left, right)


# endregion


# ---------------------------------------------------------------------------
# region Members and indexing
# ---------------------------------------------------------------------------


def _find_member(
    p: Parser,
    owner: StructType | UnionType,
    name: str,
    allow_private: bool = False,
) -> TypeTag | None:
    """Return the type of a field or method, or None if there is no such member.

    A method has a FunctionType. A field never does.
    """
    for field in owner.fields:
        if isinstance(field, FunctionType):
            matches = field.method_name == name
            member_type = field
        else:
            matches = field.name == name
            member_type = field.type_tag

        if matches:
            if not (field.is_public or allow_private):
                return None
            return member_type

    return _intrinsic_member(owner, name)


def _private_member_access_allowed(
    t: Transformer, receiver: Ast, owner: StructType | UnionType
) -> bool:
    receiver = _strip_parentheses(receiver)
    return (
        isinstance(owner, StructType)
        and t.current_method_owner is owner
        and receiver.ast_type == AstType.IDN
        and receiver.value == "self"
    )


def _member_type(p: Parser, t: Transformer, ast: Ast) -> TypeTag:
    """Return the type of a field access."""
    owner = ast.a.data_type
    if isinstance(owner, PointerType):  # `self.age` works through a pointer
        owner = owner.element_type

    name = ast.b.value

    # Only one pointer level is followed automatically, as with C's `->`.
    if isinstance(owner, PointerType):
        _type_error(p, ast, f"cannot access '{name}' through a pointer to a pointer")
    if not isinstance(owner, (StructType, UnionType)):
        _type_error(
            p, ast, f"cannot access '{name}': the object is not a struct or union"
        )

    member_type = _find_member(
        p, owner, name, _private_member_access_allowed(t, ast.a, owner)
    )

    if member_type is None:
        _type_error(p, ast.b, f"'{owner.name}' has no member '{name}'")
    if isinstance(member_type, FunctionType):
        _type_error(p, ast.b, f"method '{name}' must be called")

    return member_type


def _index_type(p: Parser, ast: Ast) -> TypeTag:
    container = ast.a.data_type
    if not _is_integer(ast.b.data_type):
        _type_error(p, ast.b, "an index must be an integer")

    if isinstance(container, Str):
        return Char()

    if isinstance(container, ArrayType):
        index = _constant_value(p, ast.b)
        if index is not None and not 0 <= index < container.length:
            _type_error(
                p, ast.b, f"index {index} is out of range for '{container.name}'"
            )
    elif not _is_steppable_pointer(container):
        _type_error(p, ast, f"cannot index '{container.name}'")

    return container.element_type


def _array_literal_type() -> TypeTag:
    """The type of `[...]` until a destination gives it a real one.

    cgen rejects an array literal that never gets a destination.
    """
    return TypeTag("array literal", "<array literal>")


# endregion


# ---------------------------------------------------------------------------
# region Character literals
# ---------------------------------------------------------------------------


def _decode_string(token: str) -> str:
    """Return the text of a string token, which includes its quotes.

    The parser has already validated the escape sequences.
    """

    def decode(match: re.Match) -> str:
        body = match.group(1)
        if body[0] in "uU":
            return chr(int(body[1:], 16))
        return _SOURCE_ESCAPES[body]

    return _ESCAPE_PATTERN.sub(decode, token[1:-1])


def _is_char_literal(node: Ast) -> bool:
    """Return True for one ASCII character in single quotes, such as `'a'`.

    The lexer reads both kinds of quotes as strings, so the destination decides.
    """
    node = _strip_parentheses(node)

    if node.ast_type != AstType.STR or not node.value.startswith("'"):
        return False

    text = _decode_string(node.value)
    return len(text) == 1 and text.isascii()


def _char_value(node: Ast) -> str | None:
    """Return the character of a constant `char` operand, or None."""
    node = _strip_parentheses(node)
    if node.ast_type == AstType.STR and isinstance(node.data_type, Char):
        return _decode_string(node.value)
    return None


def _adapt_char_operands(p: Parser, ast: Ast) -> None:
    """In `c == 'a'`, give the literal the type `char`."""
    for operand, other in ((ast.a, ast.b), (ast.b, ast.a)):
        if isinstance(other.data_type, Char):
            _adapt_literal(p, other.data_type, operand)


# endregion


# ---------------------------------------------------------------------------
# region Constant folding
# ---------------------------------------------------------------------------


def _convert(value: int | float, data_type: TypeTag) -> int | float:
    """Convert an operand to the type in which C performs the operation."""
    if not _is_integer(data_type):
        return float(value)

    bits, signed = _INTEGER_INFO[type(data_type)]
    # Unsigned conversion wraps. A signed common type always holds the value.
    return value if signed else value % 2**bits


def _constant_value(p: Parser, node: Ast) -> bool | int | float | None:
    """Return the value of a constant operand, or None if it is not constant."""
    ast_type = node.ast_type

    if ast_type == AstType.INT:
        return _integer_value(p, node)
    if ast_type == AstType.NUM:
        return float(str(node.value).replace("_", ""))
    if ast_type == AstType.BOOL:
        return str(node.value).lower() == KEY_TRUE
    if ast_type == AstType.CAST:
        value = _constant_value(p, node.a)
        if value is None:
            return None
        if isinstance(node.data_type, Bool):
            return bool(value)
        if isinstance(node.data_type, IntegerType):
            bits, signed = _INTEGER_INFO[type(node.data_type)]
            value = int(value) % 2**bits
            if signed and value >= 2 ** (bits - 1):
                value -= 2**bits
            return value
        if isinstance(node.data_type, FloatType):
            return float(value)
        return None

    if ast_type not in (
        AstType.PARENTHESIZED,
        AstType.UNARYPLUS,
        AstType.UNARYMINUS,
        AstType.UNARYNOT,
    ) or getattr(node, "address_of", False):
        return None

    value = _constant_value(p, node.a)
    if value is None or ast_type == AstType.PARENTHESIZED:
        return value
    if ast_type == AstType.UNARYNOT:
        return not value

    value = _convert(value, node.data_type)
    if ast_type == AstType.UNARYPLUS:
        return value
    return _fit(p, node, -value, node.data_type)


def _fit(p: Parser, node: Ast, value: int | float, data_type: TypeTag) -> int | float:
    """Bring a result into its type: unsigned wraps, signed may not overflow."""
    if not _is_integer(data_type):
        return value

    low, high = _integer_range(data_type)
    if not _INTEGER_INFO[type(data_type)][1]:
        return value % (high + 1)

    if not low <= value <= high:
        _type_error(p, node, f"constant overflows '{data_type.name}'")
    return value


def _truncated_quotient(left: int, right: int) -> int:
    """C integer division rounds toward zero; Python's `//` rounds down."""
    quotient = abs(left) // abs(right)
    return quotient if (left < 0) == (right < 0) else -quotient


def _evaluate_shift(
    p: Parser, ast: Ast, left: int | float, right: int | float
) -> int | None:
    """Compute `<<` or `>>`. None means: leave it unfolded."""
    result_type = ast.data_type
    left = _convert(left, result_type)
    bits, signed = _INTEGER_INFO[type(result_type)]

    if not 0 <= right < bits:
        _type_error(p, ast, f"shift count must be from 0 to {bits - 1}")
    if signed and left < 0:
        if ast.ast_type == AstType.BINLSHFT:
            _type_error(p, ast, "cannot shift a negative value left")
        return None  # right shift of a negative value depends on the target

    shifted = left << right if ast.ast_type == AstType.BINLSHFT else left >> right
    return _fit(p, ast, shifted, result_type)


def _evaluate_division(
    p: Parser, ast: Ast, left: int | float, right: int | float
) -> int | float | None:
    """Compute `/` or `%`. None means: leave it unfolded."""
    if right == 0:
        if _is_integer(ast.data_type):
            _type_error(p, ast, "division by zero")
        return None

    if not _is_integer(ast.data_type):
        return left / right

    quotient = _truncated_quotient(left, right)
    # `MIN % -1` is also invalid in C, because `MIN / -1` overflows.
    _fit(p, ast, quotient, ast.data_type)
    if ast.ast_type == AstType.BINDIV:
        return quotient
    return left - right * quotient


def _evaluate(
    p: Parser, ast: Ast, left: int | float, right: int | float
) -> bool | int | float | None:
    """Compute a binary operation as C would. None means: leave it unfolded."""
    op = ast.ast_type

    if op == AstType.LOGAND:
        return bool(left) and bool(right)
    if op == AstType.LOGOR:
        return bool(left) or bool(right)

    if op in (AstType.BINLSHFT, AstType.BINRSHFT):
        return _evaluate_shift(p, ast, left, right)

    # Bool is only compared with Bool; other operands are numbers.
    if not isinstance(ast.a.data_type, Bool):
        common = _common_type(ast.a.data_type, ast.b.data_type)
        left, right = _convert(left, common), _convert(right, common)

    if op in _RELATIONS:
        return _RELATIONS[op](left, right)

    if op in (AstType.BINDIV, AstType.BINMOD):
        result = _evaluate_division(p, ast, left, right)
        return None if result is None else _fit(p, ast, result, ast.data_type)

    return _fit(p, ast, _ARITHMETIC[op](left, right), ast.data_type)


def _fold_binary(p: Parser, ast: Ast) -> Ast:
    """Replace a binary operation on two constants with its value.

    The node is changed in place, so its position and list links are kept.
    """
    left = _constant_value(p, ast.a)
    right = _constant_value(p, ast.b)
    if left is None or right is None:
        return ast

    result = _evaluate(p, ast, left, right)
    if result is None:
        return ast

    if isinstance(ast.data_type, Bool):
        ast.ast_type = AstType.BOOL
        ast.value = KEY_TRUE if result else KEY_FALSE
    elif _is_integer(ast.data_type):
        ast.ast_type = AstType.INT
        ast.value = result
    else:
        # C has no literal for infinity or NaN.
        if not math.isfinite(result):
            return ast
        ast.ast_type = AstType.NUM
        ast.value = result

    ast.a = ast.b = None
    ast.folded = True  # cgen spells the C type of folded integers
    return ast


# endregion


# ---------------------------------------------------------------------------
# region Intrinsics
#
# Everything the compiler defines by itself. None of these has a declaration in
# the program, so each one is recognized here and given its type and lowering:
#
#   error(message)   builds an `Error`                   (_visit_error_call)
#   panic(error)     stops the program with an `Error`   (_visit_panic_call)
#   sizeof(Type)     the size of a type, as a `usize`    (_visit_sizeof)
#   array.length()   the item count, as a `usize`        (_lower_array_length)
#   array.get(i)     a checked `!T` value                (_lower_array_get)
#   array.set(i, v)  a checked write, as a `bool`        (_lower_array_set)
#   value.free()     the default `free` of a struct      (_intrinsic_member)
#
# A function that the program declares under the same name wins over
# `error` and `panic`. cgen reads the marks that these functions set on a node:
# `error_call`, `panic_call`, and the name `<array type>_length`.
# ---------------------------------------------------------------------------


def _intrinsic_member(owner: StructType | UnionType, name: str) -> TypeTag | None:
    """Return the type of a method that every struct and union has, or None."""
    if name == "free" and not isinstance(owner, ResultType):
        self_param = FunctionType.FunctionParam("self", PointerType(owner))
        method_type = FunctionType(Void(), [self_param])
        method_type.method_name = name
        return method_type
    return None


def _single_argument(p: Parser, call: Ast, name: str) -> Ast:
    """Return the only argument of an intrinsic call, which is already visited."""
    arguments = list(_iter_nodes(call.b))
    if len(arguments) != 1:
        _type_error(p, call, f"{name}() takes 1 argument, got {len(arguments)}")
    return arguments[0]


def _visit_error_call(p: Parser, t: Transformer, s: Scope, call: Ast) -> Ast:
    """`error(message)` creates an `Error` that holds a `str`."""
    call.b = _visit_expression_list(p, t, s, call.b)
    _check_store(p, Str(), _single_argument(p, call, "error"))
    _ensure_error_type(p, t, s, call)
    call.error_call = True
    call.data_type = t.error_type
    return call


def _visit_panic_call(p: Parser, t: Transformer, s: Scope, call: Ast) -> Ast:
    """`panic(error)` stops the program. It has no value."""
    _ensure_error_type(p, t, s, call)
    call.b = _visit_expression_list(p, t, s, call.b)
    _check_store(p, t.error_type, _single_argument(p, call, "panic"))
    call.panic_call = True
    call.data_type = Void()
    t.panic_used = True
    return call


_INTRINSIC_FUNCTIONS: dict[str, Callable[[Parser, Transformer, Scope, Ast], Ast]] = {
    "error": _visit_error_call,
    "panic": _visit_panic_call,
}


def _visit_intrinsic_call(
    p: Parser, t: Transformer, s: Scope, call: Ast, callee: Ast
) -> Ast | None:
    """Handle a call to `error` or `panic`. Return None for any other call."""
    if callee.ast_type != AstType.IDN:
        return None

    handler = _INTRINSIC_FUNCTIONS.get(callee.value)
    if handler is None or s.exists(callee.value, recurse=True):
        return None
    return handler(p, t, s, call)


def _visit_sizeof(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    """`sizeof(Type)` has the type `usize`."""
    sized_type = _get_datatype(p, t, s, ast.a)
    if isinstance(sized_type, (Void, FunctionType)):
        _type_error(p, ast, "sizeof requires an object type")
    ast.a.data_type = sized_type
    ast.data_type = USize()
    return ast


def _is_array_length(receiver_type: TypeTag, name: str) -> bool:
    return isinstance(receiver_type, ArrayType) and name == "length"


def _lower_array_length(p: Parser, call: Ast, member: Ast, receiver: Ast) -> Ast:
    """Lower `array.length()` to `<array type>_length(array)`."""
    if call.b is not None:
        _type_error(p, call, "array.length() takes no arguments")

    callee = ast_terminal(
        AstType.IDN,
        member.b.position,
        f"{receiver.data_type.C()}_length",
    )
    callee.data_type = FunctionType(USize(), [])
    call.a = callee
    call.b = _link_nodes([receiver])
    call.data_type = USize()
    return call


def _lower_array_get(
    p: Parser,
    t: Transformer,
    s: Scope,
    call: Ast,
    member: Ast,
    receiver: Ast,
) -> Ast:
    array_type = receiver.data_type
    assert isinstance(array_type, ArrayType)

    call.b = _visit_expression_list(p, t, s, call.b)
    method_type = FunctionType(
        Void(),
        [
            FunctionType.FunctionParam("self", array_type),
            FunctionType.FunctionParam("index", USize()),
        ],
    )
    method_type.method_name = "get"
    _check_arguments(p, method_type, call)

    error_type = _ensure_error_type(p, t, s, call)
    result_type = ResultType(
        array_type.element_type,
        error_type,
        f"_result_{_generic_type_argument_name(array_type.element_type)}",
    )
    t.result_types.setdefault(result_type.C(), result_type)
    result_type = t.result_types[result_type.C()]
    t.array_get_types[array_type.C()] = (array_type, result_type)

    member.a = receiver
    call.array_helper = "get"
    call.data_type = result_type
    return call


def _lower_array_set(
    p: Parser,
    t: Transformer,
    s: Scope,
    call: Ast,
    member: Ast,
    receiver: Ast,
) -> Ast:
    array_type = receiver.data_type
    assert isinstance(array_type, ArrayType)

    call.b = _visit_expression_list(p, t, s, call.b)
    method_type = FunctionType(
        Bool(),
        [
            FunctionType.FunctionParam("self", array_type),
            FunctionType.FunctionParam("index", USize()),
            FunctionType.FunctionParam("value", array_type.element_type),
        ],
    )
    method_type.method_name = "set"
    _check_arguments(p, method_type, call)
    if not is_assignable(receiver):
        _type_error(p, member, "cannot call 'set': the array is not assignable")

    t.array_set_types[array_type.C()] = array_type
    member.a = receiver
    call.array_helper = "set"
    call.data_type = Bool()
    return call


# endregion


# ---------------------------------------------------------------------------
# region Struct and union literals
# ---------------------------------------------------------------------------


def _visit_struct_literal(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    """Check `Type { field = value, ... }` for a struct or union."""
    type_node = ast.a
    literal_type = _get_datatype(p, t, s, type_node)
    type_node.data_type = ast.data_type = literal_type

    fields = list(_iter_nodes(ast.b))

    if isinstance(literal_type, UnionType) and len(fields) > 1:
        _type_error(
            p, fields[1].a, f"union '{literal_type.name}' can only set one field"
        )

    for field in fields:
        name = field.a.value
        field_type = _find_member(p, literal_type, name, allow_private=True)

        if field_type is None or isinstance(field_type, FunctionType):
            _type_error(p, field.a, f"'{literal_type.name}' has no field '{name}'")

        field.a.data_type = field.data_type = field_type
        field.b = _visit_value(p, t, s, field_type, field.b)

    return ast


# endregion


# ---------------------------------------------------------------------------
# region Imported members
# ---------------------------------------------------------------------------


def _is_module_alias(t: Transformer, node: Ast) -> bool:
    """Return True if the node names an imported module."""
    return node.ast_type == AstType.IDN and node.value in t.imports


def _imported_function_type(
    t: Transformer, s: Scope, module: Module, export: Ast
) -> FunctionType:
    """Build the type of an exported function declaration."""
    params, return_type = _resolve_signature(
        module.parser, t, s, export.b, export.c, module
    )
    function_type = FunctionType(return_type, params)
    function_type.method_name = None
    return function_type


def _visit_imported_member(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    """Lower `alias.name` to the identifier of a public variable or function."""
    alias = ast.a.value
    export_name = ast.b.value
    module = t.imports[alias]
    export = module.exports.get(export_name)

    if export is None:
        _type_error(p, ast.b, f"'{alias}.{export_name}' is not exported")

    if export.ast_type in (AstType.VAR_DECLARATION, AstType.CONST_DECLARATION):
        initializer = export.a
        if initializer is None:
            _type_error(p, ast.b, f"'{alias}.{export_name}' has no initializer")
        data_type = _get_datatype(module.parser, t, s, initializer.b, module)
        value = f"{module.module_name}_{export_name}"
        is_const = export.ast_type == AstType.CONST_DECLARATION
    elif export.ast_type == AstType.FN_DECLARATION:
        data_type = _imported_function_type(t, s, module, export)
        value = f"{alias}_{export_name}"
        is_const = True
    else:
        _type_error(
            p,
            ast.b,
            f"'{alias}.{export_name}' is not a public function or variable",
        )

    ast.ast_type = AstType.IDN
    ast.value = value
    ast.a = ast.b = None
    ast.data_type = data_type
    ast.is_const = is_const
    ast.imported_member = True
    return ast


def _visit_imported_call(
    p: Parser, t: Transformer, s: Scope, call: Ast, callee: Ast, alias_node: Ast
) -> Ast:
    """Check `alias.function(args)` and lower it to `alias_function(args)`."""
    if callee.generic_arguments is not None:
        _type_error(p, callee, "generic type arguments are only supported on methods")

    alias = alias_node.value
    module = t.imports[alias]
    export_name = callee.b.value
    export = module.exports.get(export_name)

    if export is None:
        _type_error(p, callee.b, f"'{alias}.{export_name}' is not a public function")
    if export.ast_type != AstType.FN_DECLARATION:
        _type_error(p, callee.b, f"'{alias}.{export_name}' is not callable")

    function_type = _imported_function_type(t, s, module, export)
    call.b = _visit_expression_list(p, t, s, call.b)
    call.a = ast_terminal(AstType.IDN, callee.position, f"{alias}_{export_name}")
    call.a.data_type = function_type
    _check_arguments(p, function_type, call)
    call.data_type = function_type.return_type
    return call


# endregion


# ---------------------------------------------------------------------------
# region Generic methods
# ---------------------------------------------------------------------------


def _infer_method_type(
    p: Parser,
    pattern: TypeTag,
    actual: TypeTag,
    inferred: dict[str, TypeTag],
    position_node: Ast,
) -> None:
    """Match a parameter type against an argument type to find the type parameters."""
    if isinstance(pattern, GenericParameterType):
        existing = inferred.get(pattern.name)
        if existing is None:
            inferred[pattern.name] = actual
        elif not same_type(existing, actual):
            _type_error(
                p,
                position_node,
                f"conflicting inferred types for '{pattern.name}'",
            )
        return

    if isinstance(pattern, PointerType):
        if not isinstance(actual, PointerType):
            _type_error(
                p, position_node, "cannot infer generic type from this argument"
            )
        _infer_method_type(
            p, pattern.element_type, actual.element_type, inferred, position_node
        )
        return

    if isinstance(pattern, ArrayType):
        if not isinstance(actual, ArrayType) or pattern.length != actual.length:
            _type_error(
                p, position_node, "cannot infer generic type from this argument"
            )
        _infer_method_type(
            p, pattern.element_type, actual.element_type, inferred, position_node
        )


def _substitute_method_type(
    type_tag: TypeTag, substitutions: dict[str, TypeTag]
) -> TypeTag:
    if isinstance(type_tag, GenericParameterType):
        return substitutions[type_tag.name]
    if isinstance(type_tag, PointerType):
        return PointerType(
            _substitute_method_type(type_tag.element_type, substitutions)
        )
    if isinstance(type_tag, ArrayType):
        return ArrayType(
            _substitute_method_type(type_tag.element_type, substitutions),
            type_tag.length,
        )
    return type_tag


def _specialize_method_type(
    p: Parser,
    t: Transformer,
    s: Scope,
    call: Ast,
    member: Ast,
    method_type: FunctionType,
) -> tuple[FunctionType, list[TypeTag]]:
    """Fill in the type parameters of a method, from the call or from `<A, B>`."""
    parameters = method_type.generic_parameters
    explicit_arguments = list(_iter_nodes(member.generic_arguments))

    if not parameters:
        if explicit_arguments:
            _type_error(p, member, f"'{member.b.value}' is not a generic method")
        return method_type, []

    if explicit_arguments and len(explicit_arguments) != len(parameters):
        _type_error(
            p,
            member,
            f"generic method '{member.b.value}' expects {len(parameters)} "
            f"type argument(s), got {len(explicit_arguments)}",
        )

    inferred: dict[str, TypeTag] = {
        parameter: _get_datatype(p, t, s, argument)
        for parameter, argument in zip(parameters, explicit_arguments)
    }

    arguments = list(_iter_nodes(call.b))
    for parameter, argument in zip(method_type.param_types[1:], arguments):
        _infer_method_type(
            p, parameter.type_tag, argument.data_type, inferred, argument
        )

    unresolved = [parameter for parameter in parameters if parameter not in inferred]
    if unresolved:
        _type_error(
            p,
            member,
            f"cannot infer generic type parameter(s) "
            f"{', '.join(unresolved)} for method '{member.b.value}'",
        )

    specialized = FunctionType(
        _substitute_method_type(method_type.return_type, inferred),
        [
            FunctionType.FunctionParam(
                parameter.name,
                _substitute_method_type(parameter.type_tag, inferred),
            )
            for parameter in method_type.param_types
        ],
        method_type.variadic,
    )
    specialized.method_name = method_type.method_name
    specialized.is_public = method_type.is_public
    return specialized, [inferred[parameter] for parameter in parameters]


def _generate_generic_method(
    t: Transformer,
    owner: StructType,
    method_type: FunctionType,
    specialized_type: FunctionType,
    concrete_arguments: list[TypeTag],
) -> str:
    """Generate, once per list of type arguments, a copy of a generic method."""
    argument_names = tuple(argument.C() for argument in concrete_arguments)
    key = (owner.C(), method_type.method_name, argument_names)
    identity = "\0".join([owner.C(), method_type.method_name, *argument_names])
    suffix = hashlib.sha256(identity.encode("utf-8")).hexdigest()[:16]
    function_name = f"{owner.C()}_{method_type.method_name}__generic_{suffix}"
    if key in t.generated_method_keys:
        return function_name
    t.generated_method_keys.add(key)

    parser = method_type.generic_parser
    method_node = deepcopy(method_type.generic_declaration)
    method_scope = Scope(ScopeType.FUNCTION, method_type.generic_scope.parent)
    for parameter, argument in zip(method_type.generic_parameters, concrete_arguments):
        _declare_type_name(
            method_scope,
            parameter,
            argument,
            method_node.position,
            file_name=_get_module_name(parser),
        )

    with _module_context(
        t, method_type.generic_imports, method_type.generic_module
    ), _function_state(t), _method_context(t, owner):
        params = list(_iter_nodes(method_node.b))
        for param, param_type in zip(params, specialized_type.param_types[1:]):
            param.b.data_type = param_type.type_tag
            param.c = _visit_value(
                parser, t, method_scope, param_type.type_tag, param.c
            )

        method_node.c.data_type = specialized_type.return_type
        _transform_body(parser, t, method_scope, specialized_type, params, method_node)

        function = _transform_method(parser, owner.C(), specialized_type, method_node)
        function.a.value = function_name
        function.generic_function_guard = f"GENERIC_METHOD_{suffix.upper()}"
        t.generated_method_functions.append(function)

    return function_name


# endregion


# ---------------------------------------------------------------------------
# region Method calls
# ---------------------------------------------------------------------------


def _address_of(node: Ast) -> Ast:
    """Wrap an expression to mean `&(node)`. cgen reads `address_of`.

    AstType has no address-of node, so a marked PARENTHESIZED node is used.
    """
    wrapper = Ast(AstType.PARENTHESIZED, node.position)
    wrapper.a = node
    wrapper.address_of = True
    wrapper.data_type = PointerType(node.data_type)
    return wrapper


def _visit_method_call(
    p: Parser, t: Transformer, s: Scope, call: Ast, member: Ast
) -> Ast:
    """Check `obj.method(args)` and lower it to `Type_method(obj, args)`.

    A struct or union value is passed by address; a pointer is passed as is.
    """
    receiver = Transformer.expression_visitor(p, t, s, member.a)
    name = member.b.value

    if _is_array_length(receiver.data_type, name):
        return _lower_array_length(p, call, member, receiver)
    if isinstance(receiver.data_type, ArrayType):
        if name == "get":
            return _lower_array_get(p, t, s, call, member, receiver)
        if name == "set":
            return _lower_array_set(p, t, s, call, member, receiver)

    owner = receiver.data_type
    is_pointer = isinstance(owner, PointerType)
    if is_pointer:
        owner = owner.element_type

    if not isinstance(owner, (StructType, UnionType)):
        _type_error(
            p, member, f"cannot call '{name}': the object is not a struct or union"
        )

    if name == "free":  # `p.free()` and `new T {}.free()` free by hand
        _mark_freed(receiver)

    allow_private = _private_member_access_allowed(t, member.a, owner)
    member.a = receiver
    method_type = _find_member(p, owner, name, allow_private)

    if method_type is None:
        _type_error(p, member.b, f"'{owner.name}' has no method '{name}'")
    if not isinstance(method_type, FunctionType):
        _type_error(p, member.b, f"'{name}' is a field of '{owner.name}', not a method")

    call.b = _visit_expression_list(p, t, s, call.b)
    generic_method_type = method_type
    method_type, concrete_arguments = _specialize_method_type(
        p, t, s, call, member, method_type
    )

    method_c_name = f"{owner.C()}_{name}"
    if concrete_arguments:
        method_c_name = _generate_generic_method(
            t, owner, generic_method_type, method_type, concrete_arguments
        )
    _check_arguments(p, method_type, call)

    if not is_pointer:
        # The method gets `self` by address, so it needs changeable storage.
        if not is_assignable(receiver):
            _type_error(
                p,
                receiver,
                f"cannot call '{name}' on a constant or temporary value",
            )
        receiver = _address_of(receiver)

    callee = ast_terminal(
        ast_type=AstType.IDN,
        position=member.b.position,
        value=method_c_name,
    )
    callee.data_type = method_type

    call.a = callee
    call.b = _link_nodes([receiver, *_iter_nodes(call.b)])
    call.data_type = method_type.return_type
    return call


# endregion


# ---------------------------------------------------------------------------
# region Type compatibility
# ---------------------------------------------------------------------------


def _check_array_items(p: Parser, dst: ArrayType, ast: Ast) -> None:
    """Check `[a, b, ...]` against an array type. Missing items become zero."""
    items = list(_iter_nodes(ast.a))
    if len(items) > dst.length:
        _type_error(p, ast, f"too many items for '{dst.name}': got {len(items)}")

    for item in items:
        _check_store(p, dst.element_type, item)


def _adapt_literal(p: Parser, dst: TypeTag, ast: Ast, negative: bool = False) -> bool:
    """Give a literal the destination type if it can represent it.

    This also covers a literal wrapped in parentheses or a unary `+` / `-`.
    """
    if ast.ast_type in (
        AstType.PARENTHESIZED,
        AstType.UNARYPLUS,
        AstType.UNARYMINUS,
    ):
        if ast.ast_type == AstType.UNARYMINUS:
            negative = not negative
        adapted = _adapt_literal(p, dst, ast.a, negative)

    elif ast.ast_type == AstType.ARRAY and isinstance(dst, ArrayType):
        _check_array_items(p, dst, ast)
        adapted = True

    elif ast.ast_type == AstType.STR and isinstance(dst, Char):
        adapted = _is_char_literal(ast)

    elif ast.ast_type == AstType.INT and _is_integer(dst):
        bits, signed = _INTEGER_INFO[type(dst)]
        low = -(2 ** (bits - 1)) if signed else 0
        high = 2 ** (bits - 1) if signed else 2**bits
        number = _integer_value(p, ast)

        if not low <= (-number if negative else number) < high:
            _type_error(p, ast, f"integer does not fit in '{dst.name}'")
        adapted = True

    elif ast.ast_type == AstType.NUM:
        adapted = isinstance(dst, (F32, F64))

    else:
        # `null` has no sign and fits any pointer.
        adapted = ast.ast_type == AstType.NULL and isinstance(dst, PointerType)

    if adapted:
        ast.data_type = dst
    return adapted


def _check_store(p: Parser, dst: TypeTag, value: Ast, escapes: bool = True) -> None:
    """Report an error if `value` cannot be stored in the type `dst`.

    `escapes` is False when the destination is a local variable, which keeps
    counting its references. Every other destination takes the value out of sight.
    """
    if escapes:
        _escape(value)
    _adapt_literal(p, dst, value)

    if not can_store(dst, value.data_type):
        _type_error(
            p,
            value,
            f"type mismatch: cannot store '{value.data_type.name}' in '{dst.name}'",
        )


def _check_arguments(p: Parser, method_type: FunctionType, call: Ast) -> None:
    params = method_type.param_types
    if method_type.method_name is not None:
        params = params[1:]  # `self` is passed implicitly
    arguments = list(_iter_nodes(call.b))

    if method_type.variadic:
        if len(arguments) < len(params):
            _type_error(
                p,
                call,
                f"expected at least {len(params)} argument(s), got {len(arguments)}",
            )
    elif len(arguments) != len(params):
        _type_error(
            p, call, f"expected {len(params)} argument(s), got {len(arguments)}"
        )

    for param, argument in zip(params, arguments):
        _check_store(p, param.type_tag, argument)


def _visit_value(
    p: Parser,
    t: Transformer,
    s: Scope,
    dst: TypeTag,
    value: Ast | None,
    escapes: bool = True,
) -> Ast | None:
    """Visit an optional initial value and check it against `dst`."""
    value = _visit_optional(p, t, s, value)
    if value is not None:
        _check_store(p, dst, value, escapes)
    return value


# endregion


# ---------------------------------------------------------------------------
# region Expressions
# ---------------------------------------------------------------------------


def _visit_optional(p: Parser, t: Transformer, s: Scope, ast: Ast | None) -> Ast | None:
    """Visit an expression that may be absent, such as an initializer value."""
    return None if ast is None else Transformer.expression_visitor(p, t, s, ast)


def _visit_expression_list(
    p: Parser, t: Transformer, s: Scope, head: Ast | None
) -> Ast | None:
    """Visit each expression of a linked list and relink the results."""
    return _link_nodes(
        [Transformer.expression_visitor(p, t, s, node) for node in _iter_nodes(head)]
    )


def is_assignable(node: Ast) -> bool:
    """Return True if `node` names storage that may be changed."""
    if node is None:
        return False

    if node.ast_type == AstType.PARENTHESIZED:
        return is_assignable(node.a)

    if node.ast_type == AstType.IDN:
        return not node.is_const and not isinstance(node.data_type, FunctionType)

    if node.ast_type == AstType.MEMBER:
        if isinstance(node.data_type, FunctionType):
            return False
        # Through a pointer, a constant pointer does not make the field constant.
        return isinstance(node.a.data_type, PointerType) or is_assignable(node.a)

    if node.ast_type == AstType.INDEX:
        container = node.a.data_type
        if isinstance(container, ArrayType):
            return is_assignable(node.a)  # items are part of the array
        # Text is read-only; a pointer's target may be changed.
        return isinstance(container, PointerType)

    if node.ast_type == AstType.UNARYDEREFERENCE:
        return isinstance(node.a.data_type, PointerType) and not isinstance(
            node.a.data_type.element_type, Void
        )

    return False


def _require_assignable(p: Parser, node: Ast) -> None:
    if not is_assignable(node):
        _type_error(p, node, "cannot assign to this expression")


def _check_compound_assignment(p: Parser, ast: Ast) -> None:
    left, right = ast.a.data_type, ast.b.data_type

    if ast.ast_type in (AstType.ASSADD, AstType.ASSSUB):
        if _is_steppable_pointer(left) and _is_integer(right):
            return

    check = _is_integer if ast.ast_type in _INTEGER_ONLY_ASSIGNMENTS else _is_number
    _require(p, ast, check(left) and check(right))


# --- Visitors ----------------------------------------------------------------
# One visitor for each kind of expression, found through `_EXPRESSION_VISITORS`.


def _visit_identifier(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    """Resolve a name used as a value to its C name."""
    name = ast.value

    if not s.exists(name, recurse=True):
        _type_error(p, ast, f"'{name}' not found in scope")

    variable: Variable = s.retrieve(name)
    if type(variable.type_tag) is TypeDef:
        _type_error(p, ast, f"'{name}' is a type, not a value")

    # Locals have an empty `file_name`; globals carry a module prefix.
    if variable.file_name:
        ast.value = f"{variable.file_name}_{name}"
    ast.data_type = variable.type_tag
    ast.is_const = variable.is_const
    ast.variable = variable  # lets later checks reach the symbol

    if t.write_only_target:
        variable.assigned = True
    else:
        variable.used = True
    return ast


def _visit_integer(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    ast.data_type = _integer_literal_type(p, ast)
    return ast


# Literals whose type does not depend on their value.
_LITERAL_TYPES: dict[AstType, Callable[[], TypeTag]] = {
    AstType.NUM: F64,
    AstType.STR: Str,
    AstType.BOOL: Bool,
    AstType.NULL: lambda: PointerType(Void()),
}


def _visit_literal(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    ast.data_type = _LITERAL_TYPES[ast.ast_type]()
    return ast


def _visit_new(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    ast.a = Transformer.expression_visitor(p, t, s, ast.a)
    if isinstance(ast.a.data_type, ResultType):
        _type_error(p, ast, "generated result types cannot be heap allocated")

    ast.data_type = PointerType(ast.a.data_type)
    ast.allocation = Allocation(ast.a.data_type.name, ast.position)
    t.allocations.append(ast.allocation)
    return ast


def _visit_parenthesized(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    ast.a = Transformer.expression_visitor(p, t, s, ast.a)
    ast.data_type = ast.a.data_type
    return ast


def _visit_cast(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    ast.a = Transformer.expression_visitor(p, t, s, ast.a)
    if isinstance(ast.a.data_type, Str) and _is_char_literal(ast.a):
        _adapt_literal(p, Char(), ast.a)

    target_type = _get_datatype(p, t, s, ast.b)
    ast.b.data_type = target_type
    if not can_cast(ast.a.data_type, target_type):
        _type_error(
            p,
            ast,
            f"cannot cast '{ast.a.data_type.name}' to '{target_type.name}'",
        )

    if isinstance(ast.a.data_type, (PointerType, Str)) and not isinstance(
        target_type, (PointerType, Str)
    ):
        _escape(ast.a)

    ast.data_type = target_type
    return ast


def _visit_unary(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    """Visit a prefix, postfix or unary operator."""
    ast.a = Transformer.expression_visitor(p, t, s, ast.a)
    if ast.ast_type in _STEP_OPERATORS:
        _require_assignable(p, ast.a)
    ast.data_type = _unary_type(p, ast)
    return ast


def _visit_binary(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    ast.a = Transformer.expression_visitor(p, t, s, ast.a)

    # The right side of `&&` and `||` may not run.
    short_circuit = ast.ast_type in _SHORT_CIRCUIT_OPERATORS
    t.branch_depth += short_circuit
    ast.b = Transformer.expression_visitor(p, t, s, ast.b)
    t.branch_depth -= short_circuit

    _adapt_char_operands(p, ast)
    ast.data_type = _binary_type(p, ast)
    return _fold_binary(p, ast)


def _store_assignment(p: Parser, t: Transformer, ast: Ast) -> None:
    """Check `target = value`. A local keeps counting the references it holds."""
    variable = getattr(_strip_parentheses(ast.a), "variable", None)
    is_local = variable is not None and not variable.file_name

    _check_store(p, ast.a.data_type, ast.b, escapes=not is_local)
    if is_local:
        strong = t.branch_depth == variable.branch_depth
        _bind_allocations(t, variable, ast.b, strong)


def _visit_assignment(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    is_simple = ast.ast_type == AstType.ASSSIM

    # `x = value` only writes `x`, so it is not a use of `x`.
    t.write_only_target = (
        is_simple and _strip_parentheses(ast.a).ast_type == AstType.IDN
    )
    ast.a = Transformer.expression_visitor(p, t, s, ast.a)
    t.write_only_target = False

    ast.b = Transformer.expression_visitor(p, t, s, ast.b)
    _require_assignable(p, ast.a)

    if is_simple:
        _store_assignment(p, t, ast)
    else:
        _check_compound_assignment(p, ast)

    ast.data_type = ast.a.data_type
    return ast


def _visit_index(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    ast.a = Transformer.expression_visitor(p, t, s, ast.a)
    ast.b = Transformer.expression_visitor(p, t, s, ast.b)
    ast.data_type = _index_type(p, ast)
    return ast


def _visit_ternary(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    ast.a = Transformer.expression_visitor(p, t, s, ast.a)

    t.branch_depth += 1  # only one of the branches runs
    ast.b = Transformer.expression_visitor(p, t, s, ast.b)
    ast.c = Transformer.expression_visitor(p, t, s, ast.c)
    t.branch_depth -= 1

    _require(p, ast.a, _is_scalar(ast.a.data_type))
    if not same_type(ast.b.data_type, ast.c.data_type):
        _type_error(p, ast, "ternary branches must have the same type")
    ast.data_type = ast.b.data_type
    return ast


def _visit_member(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    # `b` is a member name, not a variable, so it is not looked up.
    if _is_module_alias(t, ast.a):
        return _visit_imported_member(p, t, s, ast)

    ast.a = Transformer.expression_visitor(p, t, s, ast.a)
    ast.data_type = ast.b.data_type = _member_type(p, t, ast)
    return ast


def _visit_call(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    callee = _strip_parentheses(ast.a)

    if callee.ast_type == AstType.MEMBER:
        alias_node = _strip_parentheses(callee.a)
        if _is_module_alias(t, alias_node):
            return _visit_imported_call(p, t, s, ast, callee, alias_node)
        return _visit_method_call(p, t, s, ast, callee)

    intrinsic = _visit_intrinsic_call(p, t, s, ast, callee)
    if intrinsic is not None:
        return intrinsic

    ast.a = Transformer.expression_visitor(p, t, s, ast.a)
    ast.b = _visit_expression_list(p, t, s, ast.b)
    if not isinstance(ast.a.data_type, FunctionType):
        _type_error(p, ast, "expression is not callable")

    _check_arguments(p, ast.a.data_type, ast)
    ast.data_type = ast.a.data_type.return_type
    return ast


def _visit_array(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    ast.a = _visit_expression_list(p, t, s, ast.a)
    ast.data_type = _array_literal_type()
    return ast


def _build_expression_visitors() -> (
    dict[AstType, Callable[[Parser, Transformer, Scope, Ast], Ast]]
):
    visitors = {
        AstType.IDN: _visit_identifier,
        AstType.INT: _visit_integer,
        AstType.SIZEOF: _visit_sizeof,
        AstType.STRUCT_LITERAL: _visit_struct_literal,
        AstType.NEW: _visit_new,
        AstType.PARENTHESIZED: _visit_parenthesized,
        AstType.CAST: _visit_cast,
        AstType.INDEX: _visit_index,
        AstType.TERNARY: _visit_ternary,
        AstType.MEMBER: _visit_member,
        AstType.CALL: _visit_call,
        AstType.ARRAY: _visit_array,
    }
    visitors.update(dict.fromkeys(_LITERAL_TYPES, _visit_literal))

    for ast_type in AstType:
        if is_unary_expression(ast_type) or is_postfix_expression(ast_type):
            visitors[ast_type] = _visit_unary
        elif is_binary_expression(ast_type):
            visitors[ast_type] = _visit_binary
        elif is_binary_assignment(ast_type):
            visitors[ast_type] = _visit_assignment

    return visitors


_EXPRESSION_VISITORS = _build_expression_visitors()


def _visit_expression(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    """Visit an expression and set `data_type` on it and its children."""
    visitor = _EXPRESSION_VISITORS.get(ast.ast_type)
    if visitor is None:
        _type_error(p, ast, "unsupported expression")
    return visitor(p, t, s, ast)


Transformer.expression_visitor = _visit_expression

# endregion


# ---------------------------------------------------------------------------
# region Statements
# ---------------------------------------------------------------------------


def _declare_local(
    p: Parser,
    s: Scope,
    name_node: Ast,
    data_type: TypeTag,
    is_const: bool,
    is_parameter: bool = False,
) -> None:
    """Register a parameter or local variable in the current scope."""
    name = name_node.value
    _check_user_name(p, name, name_node.position)
    _check_snake_case(p, name, name_node, "variable")

    # Such a name could hide a global in the generated C.
    if name.startswith(f"{_get_module_name(p)}_"):
        _type_error(p, name_node, f"'{name}' cannot start with the module name")

    # Such a name could hide a generated array type.
    if name.startswith("Array_"):
        _type_error(p, name_node, f"'{name}': 'Array_' is reserved by the compiler")

    if s.exists(name, recurse=False):
        _type_error(p, name_node, f"'{name}' already exists in scope")

    s.add_variable(
        Variable(
            file_name="",  # marks a local: no module prefix
            name=name,
            type_tag=data_type,
            is_const=is_const,
            position=name_node.position,
            is_parameter=is_parameter,
        )
    )


def _uses_name(node: Ast | None, name: str) -> bool:
    """Return True if an expression refers to the identifier `name`."""
    if node is None:
        return False
    if node.ast_type == AstType.IDN:
        return node.value == name

    if node.ast_type == AstType.MEMBER:
        children = [node.a]  # `b` is a member name, not a variable
    elif node.ast_type in (AstType.STRUCT_LITERAL, AstType.FIELD_INITIALIZER):
        children = [node.b]  # `a` is a type or field name
    else:
        children = [node.a, node.b]

    return any(
        _uses_name(item, name) for child in children for item in _iter_nodes(child)
    )


def _transform_local_declaration(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    is_const = ast.ast_type == AstType.CONST_DECLARATION

    for initializer in _iter_nodes(ast.a):
        name = initializer.a.value

        if is_const and initializer.c is None:
            _type_error(p, initializer.a, f"constant '{name}' needs a value")

        # In C, the new name is already visible inside its own initial value.
        if _uses_name(initializer.c, name):
            _type_error(p, initializer.a, f"'{name}' is used in its own value")

        data_type = _get_datatype(p, t, s, initializer.b)
        initializer.b.data_type = data_type
        initializer.c = _visit_value(p, t, s, data_type, initializer.c, escapes=False)
        _declare_local(p, s, initializer.a, data_type, is_const)

        variable = s.retrieve(name)
        variable.branch_depth = t.branch_depth
        if initializer.c is not None:
            _bind_allocations(t, variable, initializer.c, strong=True)

    return ast


def _visit_condition(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    ast = Transformer.expression_visitor(p, t, s, ast)
    _require(p, ast, _is_scalar(ast.data_type))
    return ast


def _visit_nested(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    """Visit the body of an `if` or a loop in a scope of its own."""
    scope = Scope(ScopeType.BLOCK, s)
    t.branch_depth += 1
    node = Transformer.statement_visitor(p, t, scope, ast)
    t.branch_depth -= 1
    _close_scope(t, scope)
    return node


def _visit_loop_body(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    t.loop_depth += 1
    body = _visit_nested(p, t, s, ast)
    t.loop_depth -= 1
    return body


def _visit_for_clause(
    p: Parser, t: Transformer, s: Scope, ast: Ast | None
) -> Ast | None:
    """Normalise a `for` clause: unwrap statements and drop empty ones."""
    if ast is None or ast.ast_type == AstType.EMPTY_STATEMENT:
        return None
    if ast.ast_type == AstType.EXPRESSION_STATEMENT:
        ast = ast.a
    return _visit_optional(p, t, s, ast)


def _visit_return_value(p: Parser, t: Transformer, s: Scope, ast: Ast) -> None:
    """Check the value of `return` in a function that returns a result type."""
    result_type = t.return_type
    ast.a = Transformer.expression_visitor(p, t, s, ast.a)
    value_type = ast.a.data_type

    if isinstance(value_type, ErrorType):
        _check_store(p, t.error_type, ast.a)
        ast.result_wrap = True
        ast.result_is_error = True
    elif isinstance(value_type, ResultType):
        if not same_type(result_type, value_type):
            _type_error(
                p,
                ast.a,
                f"type mismatch: cannot return '{value_type.name}' "
                f"from a function returning '{result_type.name}'",
            )
    else:
        _check_store(p, result_type.result_type, ast.a)
        ast.result_wrap = True
        ast.result_is_error = False

    ast.data_type = result_type


def _visit_return_statement(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    if t.return_type is None:
        _type_error(p, ast, f"'{KEY_RETURN}' is only allowed inside a function")

    if isinstance(t.return_type, Void):
        if ast.a is not None:
            _type_error(p, ast, "a void function cannot return a value")
    elif ast.a is None:
        _type_error(p, ast, "missing return value")
    elif isinstance(t.return_type, ResultType):
        _visit_return_value(p, t, s, ast)
    else:
        ast.a = _visit_value(p, t, s, t.return_type, ast.a)
    return ast


def _visit_case_value(
    p: Parser, t: Transformer, s: Scope, switch_type: TypeTag, value: Ast
) -> tuple[Ast, int | str]:
    """Check one `case` value. Return its node and the constant it stands for."""
    value = Transformer.expression_visitor(p, t, s, value)

    if isinstance(switch_type, Char):
        _adapt_literal(p, switch_type, value)
        constant = _char_value(value)
        if constant is None:
            _type_error(p, value, "a case value must be a character literal")
        return value, constant

    constant = _constant_value(p, value)
    if constant is None or not _is_integer(value.data_type):
        _type_error(p, value, "a case value must be a constant integer")

    low, high = _integer_range(switch_type)
    if not low <= constant <= high:
        _type_error(
            p, value, f"case value {constant} does not fit in '{switch_type.name}'"
        )
    return value, constant


def _visit_case_body(p: Parser, t: Transformer, s: Scope, head: Ast | None) -> None:
    """Each case has a scope of its own. `break` leaves the switch."""
    scope = Scope(ScopeType.BLOCK, s)
    t.switch_depth += 1
    t.branch_depth += 1
    for statement in _iter_nodes(head):
        Transformer.statement_visitor(p, t, scope, statement)
    t.branch_depth -= 1
    t.switch_depth -= 1
    _close_scope(t, scope)


def _visit_switch_statement(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    ast.a = Transformer.expression_visitor(p, t, s, ast.a)
    switch_type = ast.a.data_type

    if not _is_integer(switch_type) and not isinstance(switch_type, Char):
        _type_error(p, ast.a, f"'{KEY_SWITCH}' needs an integer or a '{KEY_CHAR}'")

    seen: set[int | str] = set()

    for case in _iter_nodes(ast.b):
        values = []
        for node in _iter_nodes(case.a):
            value, constant = _visit_case_value(p, t, s, switch_type, node)
            if constant in seen:
                _type_error(p, value, f"duplicate case value {constant!r}")
            seen.add(constant)
            values.append(value)

        case.a = _link_nodes(values)
        _visit_case_body(p, t, s, case.b)

    _visit_case_body(p, t, s, ast.c)
    return ast


def _visit_expression_statement(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    ast.a = Transformer.expression_visitor(p, t, s, ast.a)
    if not _has_side_effects(ast.a):
        _warn(t, ast.position, "expression result is unused")
    return ast


def _visit_block_statement(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    block_scope = Scope(ScopeType.BLOCK, s)
    for statement in _iter_nodes(ast.a):
        Transformer.statement_visitor(p, t, block_scope, statement)
    _close_scope(t, block_scope)
    return ast


def _visit_if_statement(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    ast.a = _visit_condition(p, t, s, ast.a)
    ast.b = _visit_nested(p, t, s, ast.b)
    if ast.c is not None:
        ast.c = _visit_nested(p, t, s, ast.c)
    return ast


def _visit_while_statement(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    ast.a = _visit_condition(p, t, s, ast.a)
    ast.b = _visit_loop_body(p, t, s, ast.b)
    return ast


def _visit_do_while_statement(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    ast.a = _visit_loop_body(p, t, s, ast.a)
    ast.b = _visit_condition(p, t, s, ast.b)
    return ast


def _visit_for_statement(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    for_scope = Scope(ScopeType.BLOCK, s)  # holds the loop variables

    if ast.a is not None and ast.a.ast_type in _VARIABLE_DECLARATIONS:
        ast.a = _transform_local_declaration(p, t, for_scope, ast.a)
    else:
        ast.a = _visit_for_clause(p, t, for_scope, ast.a)

    t.branch_depth += 1  # the condition and the step repeat or may not run
    ast.b = _visit_for_clause(p, t, for_scope, ast.b)
    if ast.b is not None:
        _require(p, ast.b, _is_scalar(ast.b.data_type))

    ast.c = _visit_for_clause(p, t, for_scope, ast.c)
    t.branch_depth -= 1

    ast.d = _visit_loop_body(p, t, for_scope, ast.d)
    _close_scope(t, for_scope)
    return ast


def _visit_break_statement(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    if t.loop_depth == 0 and t.switch_depth == 0:
        _type_error(p, ast, f"'{KEY_BREAK}' needs a loop or a switch")
    return ast


def _visit_continue_statement(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    if t.loop_depth == 0:
        _type_error(p, ast, f"'{KEY_CONTINUE}' needs a loop")
    return ast


def _visit_empty_statement(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    return ast


_STATEMENT_VISITORS: dict[AstType, Callable[[Parser, Transformer, Scope, Ast], Ast]] = {
    AstType.EXPRESSION_STATEMENT: _visit_expression_statement,
    AstType.RETURN_STATEMENT: _visit_return_statement,
    AstType.BLOCK_STATEMENT: _visit_block_statement,
    AstType.IF_STATEMENT: _visit_if_statement,
    AstType.WHILE_STATEMENT: _visit_while_statement,
    AstType.DO_WHILE_STATEMENT: _visit_do_while_statement,
    AstType.FOR_STATEMENT: _visit_for_statement,
    AstType.SWITCH_STATEMENT: _visit_switch_statement,
    AstType.BREAK_STATEMENT: _visit_break_statement,
    AstType.CONTINUE_STATEMENT: _visit_continue_statement,
    AstType.EMPTY_STATEMENT: _visit_empty_statement,
    **dict.fromkeys(_VARIABLE_DECLARATIONS, _transform_local_declaration),
}


def _visit_statement(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    """Check a statement. Nodes are updated in place, so lists stay linked."""
    visitor = _STATEMENT_VISITORS.get(ast.ast_type)
    if visitor is None:
        _type_error(p, ast, "unsupported statement")
    return visitor(p, t, s, ast)


Transformer.statement_visitor = _visit_statement


# --- Control flow ------------------------------------------------------------


def _has_break(ast: Ast) -> bool:
    """Return True if a `break` in `ast` leaves the surrounding switch."""
    if ast.ast_type == AstType.BREAK_STATEMENT:
        return True
    if ast.ast_type == AstType.BLOCK_STATEMENT:
        return any(_has_break(node) for node in _iter_nodes(ast.a))
    if ast.ast_type == AstType.IF_STATEMENT:
        return _has_break(ast.b) or (ast.c is not None and _has_break(ast.c))
    # A `break` inside a nested loop or switch belongs to that statement.
    return False


def _switch_always_returns(ast: Ast) -> bool:
    """Every case and a non-empty `default` must return without `break`."""
    bodies = [case.b for case in _iter_nodes(ast.b)] + [ast.c]

    return all(
        any(_always_returns(node) for node in _iter_nodes(body))
        and not any(_has_break(node) for node in _iter_nodes(body))
        for body in bodies
    )


def _always_returns(ast: Ast) -> bool:
    """Conservative check: loops are never assumed to return."""
    if ast.ast_type == AstType.RETURN_STATEMENT:
        return True
    if ast.ast_type == AstType.BLOCK_STATEMENT:
        return any(_always_returns(node) for node in _iter_nodes(ast.a))
    if ast.ast_type == AstType.IF_STATEMENT:
        return ast.c is not None and _always_returns(ast.b) and _always_returns(ast.c)
    if ast.ast_type == AstType.SWITCH_STATEMENT:
        return _switch_always_returns(ast)
    return False


# endregion


# ---------------------------------------------------------------------------
# region Function declarations
# ---------------------------------------------------------------------------


def _transform_body(
    p: Parser,
    t: Transformer,
    s: Scope,
    function_type: FunctionType,
    params: list[Ast],
    node: Ast,
) -> None:
    """Transform a function or method body. `node` is the parsed declaration."""
    # Parameters and top-level locals share one scope, as they do in C.
    scope = Scope(ScopeType.FUNCTION, s)

    if function_type.method_name is not None:
        self_type = function_type.param_types[0].type_tag
        self_node = ast_terminal(AstType.IDN, node.position, "self")
        _declare_local(p, scope, self_node, self_type, True, is_parameter=True)
        param_types = function_type.param_types[1:]
    else:
        param_types = function_type.param_types

    for param, param_type in zip(params, param_types):
        _declare_local(p, scope, param.a, param_type.type_tag, False, is_parameter=True)

    t.return_type = function_type.return_type
    t.loop_depth = t.switch_depth = 0

    for statement in _iter_nodes(node.d):
        Transformer.statement_visitor(p, t, scope, statement)

    _close_scope(t, scope)

    if not isinstance(function_type.return_type, Void):
        if not any(_always_returns(item) for item in _iter_nodes(node.d)):
            _type_error(p, node.a, f"'{node.a.value}' does not return on every path")


def _forward_function_declaration(
    p: Parser, t: Transformer, s: Scope, ast: Ast
) -> None:
    """Register a function's signature before any body is transformed."""
    name = ast.a.value
    _check_user_name(p, name, ast.a.position)
    _check_snake_case(p, name, ast.a, "function")

    if s.exists(name, recurse=False):
        _type_error(p, ast.a, f"'{name}' already exists in scope")

    params = []
    for param in _iter_nodes(ast.b):
        _check_member_name(p, param.a)
        param_type = _get_datatype(p, t, s, param.b)
        params.append(FunctionType.FunctionParam(param.a.value, param_type))

    function_type = FunctionType(_get_return_type(p, t, s, ast.c), params)
    function_type.method_name = None  # not a method: there is no `self`

    _declare_constant(
        s, name, function_type, ast.position, file_name=_get_module_name(p)
    )


def _transform_function_declaration(
    p: Parser, t: Transformer, s: Scope, ast: Ast
) -> Ast:
    name = ast.a.value
    function_type = s.retrieve(name).type_tag
    params = list(_iter_nodes(ast.b))

    for param, param_type in zip(params, function_type.param_types):
        param.c = _visit_value(p, t, s, param_type.type_tag, param.c)
        param.b.data_type = param_type.type_tag

    ast.c.data_type = function_type.return_type
    _transform_body(p, t, s, function_type, params, ast)

    return ast_function_declaration(
        position=ast.position,
        name=ast_terminal(
            ast_type=AstType.IDN,
            position=ast.a.position,
            value=_prepend_module_name(p, name),
        ),
        params=_link_nodes(params),
        return_type=ast.c,
        body=ast.d,
    )


# endregion


# ---------------------------------------------------------------------------
# region Struct and union declarations
# ---------------------------------------------------------------------------


def _resolve_method_type(
    p: Parser,
    t: Transformer,
    s: Scope,
    struct_type: StructType,
    node: Ast,
    module: Module | None = None,
) -> FunctionType:
    method_scope = Scope(ScopeType.FUNCTION, s)
    generic_parameters = []
    for parameter in _iter_nodes(node.generic_parameters):
        generic_parameters.append(parameter.value)
        _declare_type_name(
            method_scope,
            parameter.value,
            GenericParameterType(parameter.value),
            parameter.position,
            file_name=_get_module_name(p),
        )

    params = [FunctionType.FunctionParam("self", PointerType(struct_type))]
    declared_params, return_type = _resolve_signature(
        p, t, method_scope, node.b, node.c, module
    )
    params.extend(declared_params)

    method_type = FunctionType(return_type, params)
    method_type.method_name = node.a.value  # used by member access
    method_type.generic_parameters = generic_parameters
    if generic_parameters:
        method_type.generic_declaration = node
        method_type.generic_scope = method_scope
        method_type.generic_parser = p
        method_type.generic_module = module or t.active_generic_module
        method_type.generic_imports = (
            dict(module.imports) if module is not None else dict(t.imports)
        )
    return method_type


def _forward_struct_declaration(
    p: Parser,
    t: Transformer,
    s: Scope,
    ast: Ast,
    generic_types: dict[str, TypeTag] | None = None,
    existing_type: StructType | None = None,
    module_context: Module | None = None,
) -> None:
    """Register a struct type in scope before the transform pass."""
    _register_module_include_prototypes(p, t, s, module_context)

    if existing_type is None:
        _check_type_name(p, ast.a)
    struct_name = ast.a.value
    existing_variable = s.variables.get(struct_name)
    if existing_variable is not None and (
        existing_type is None
        or not isinstance(existing_variable.type_tag, TypeDef)
        or existing_variable.type_tag.type_tag is not existing_type
    ):
        _type_error(p, ast.a, f"struct '{struct_name}' already exists in scope")

    struct_scope = Scope(ScopeType.STRUCT, s)
    module_name = (
        existing_type.module_name if existing_type is not None else _get_module_name(p)
    )
    for parameter, type_tag in (generic_types or {}).items():
        _declare_type_name(
            struct_scope, parameter, type_tag, ast.position, file_name=module_name
        )

    fields = [] if existing_type is None else existing_type.fields
    fields.clear()
    struct_type = existing_type or StructType(
        module_name, struct_name, fields, is_public=ast.is_public
    )

    # Registered before its fields are resolved, so it may refer to itself.
    if existing_variable is None:
        _declare_type_name(
            s, struct_name, struct_type, ast.position, file_name=module_name
        )

    for member in _iter_nodes(ast.b):
        if member.ast_type == AstType.FN_DECLARATION:
            _check_method_name(p, member.a)
            for param in _iter_nodes(member.b):
                _check_member_name(p, param.a)
            method_type = _resolve_method_type(
                p, t, struct_scope, struct_type, member, module_context
            )
            if member.a.value == "construct" and member.is_public:
                _type_error(p, member, "'construct' method cannot be public")
            if member.a.value in ("construct", "free") and (
                any(_iter_nodes(member.b))
                or not isinstance(method_type.return_type, Void)
            ):
                _type_error(
                    p,
                    member,
                    f"'{member.a.value}' method must take no parameters and return void",
                )
            method_type.is_public = member.is_public
            fields.append(method_type)
        else:
            _check_member_name(p, member.a)
            field_type = _get_datatype(p, t, struct_scope, member.b, module_context)
            fields.append(
                StructType.StructField(member.a.value, field_type, member.is_public)
            )


def _forward_union_declaration(
    p: Parser,
    t: Transformer,
    s: Scope,
    ast: Ast,
    existing_type: UnionType | None = None,
    module_context: Module | None = None,
) -> None:
    """Register a union type in scope before the transform pass."""
    _register_module_include_prototypes(p, t, s, module_context)

    _check_type_name(p, ast.a)
    union_name = ast.a.value
    existing_variable = s.variables.get(union_name)
    if existing_variable is not None and (
        existing_type is None
        or not isinstance(existing_variable.type_tag, TypeDef)
        or existing_variable.type_tag.type_tag is not existing_type
    ):
        _type_error(p, ast.a, f"union '{union_name}' already exists in scope")

    union_scope = Scope(ScopeType.UNION, s)
    module_name = _get_module_name(p)
    fields = [] if existing_type is None else existing_type.fields
    fields.clear()
    union_type = existing_type or UnionType(
        module_name, union_name, fields, is_public=ast.is_public
    )

    for member in _iter_nodes(ast.b):
        _check_member_name(p, member.a)
        field_type = _get_datatype(
            p, t, union_scope, member.b, module_context
        )
        fields.append(
            UnionType.UnionField(member.a.value, field_type, member.is_public)
        )

    if existing_variable is None:
        _declare_type_name(s, union_name, union_type, ast.position, file_name=module_name)


def _transform_method(
    p: Parser,
    struct_c_name: str,
    method_type: FunctionType,
    node: Ast,
) -> Ast:
    """Lower a method into a function whose first parameter is `self`."""
    self_type = method_type.param_types[0].type_tag  # PointerType
    self_type_node = ast_pointer_type(
        position=node.position,
        depth=1,
        pointee_type=ast_terminal(
            ast_type=AstType.IDN, position=node.position, value=struct_c_name
        ),
    )
    self_type_node.data_type = self_type

    self_param = ast_variable_initializer(
        position=node.position,
        name=ast_terminal(
            ast_type=AstType.IDN,
            position=node.position,
            value="self",
        ),
        vtype=self_type_node,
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
        name=ast_terminal(
            ast_type=AstType.IDN,
            position=node.a.position,
            value=f"{struct_c_name}_{node.a.value}",
        ),
        params=_link_nodes([self_param, *params]),
        return_type=return_type,
        body=node.d,
    )


def _transform_struct_declaration(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    _load_gpa_runtime(p, t, ast)
    struct_name = ast.a.value
    struct_type = s.retrieve(struct_name).type_tag.type_tag
    instance = t.generated_structs_by_name.get(struct_name)

    # The methods of a generic instance see its type arguments by name.
    method_scope = s
    if instance is not None:
        method_scope = Scope(ScopeType.STRUCT, s)
        for parameter, type_tag in instance.type_parameters.items():
            _declare_type_name(
                method_scope,
                parameter,
                type_tag,
                ast.position,
                file_name=struct_type.module_name,
            )

    # Add the helpers. A user-defined `free` method replaces the generated one.
    method_names = {
        member.a.value
        for member in _iter_nodes(ast.b)
        if member.ast_type == AstType.FN_DECLARATION
    }
    members = _create_struct_and_union_helper_function(
        struct_type,
        ast.position,
        has_construct="construct" in method_names,
    )
    if "free" not in method_names:
        members.append(_create_free_method(struct_type, ast.position))

    for member, info in zip(_iter_nodes(ast.b), struct_type.fields):
        if member.ast_type == AstType.FN_DECLARATION:
            if member.generic_parameters is not None:
                continue  # generated when it is called
            for param, param_type in zip(_iter_nodes(member.b), info.param_types[1:]):
                param.c = _visit_value(p, t, s, param_type.type_tag, param.c)
            with _method_context(t, struct_type):
                _transform_body(
                    p, t, method_scope, info, list(_iter_nodes(member.b)), member
                )
            method = _transform_method(p, struct_type.C(), info, member)
            method.is_public = member.is_public
            members.append(method)
        else:
            member.b.data_type = info.type_tag
            member.c = _visit_value(p, t, s, info.type_tag, member.c)
            members.append(member)

    if instance is not None:
        for member in members:
            if member.ast_type == AstType.FN_DECLARATION:
                member.generic_function_guard = f"GENERIC_FN_{member.a.value.upper()}"

    declaration = ast_struct_declaration(
        position=ast.position,
        name=ast_terminal(
            ast_type=AstType.IDN,
            position=ast.a.position,
            value=struct_type.C(),
        ),
        fields=_link_nodes(members),
    )
    if instance is not None:
        declaration.generic_type_guard = f"GENERIC_TYPE_{struct_type.C().upper()}"
    return declaration


def _transform_union_declaration(p: Parser, t: Transformer, s: Scope, ast: Ast) -> Ast:
    _load_gpa_runtime(p, t, ast)
    union_name = ast.a.value
    union_type = s.retrieve(union_name).type_tag.type_tag

    # Add the helpers. Unions have no user-defined methods.
    members = _create_struct_and_union_helper_function(
        union_type,
        ast.position,
        has_construct=False,
    )
    members.append(_create_free_method(union_type, ast.position))

    for member, info in zip(_iter_nodes(ast.b), union_type.fields):
        member.b.data_type = info.type_tag
        member.c = _visit_value(p, t, s, info.type_tag, member.c)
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


# endregion


# ---------------------------------------------------------------------------
# region Generated helpers
# ---------------------------------------------------------------------------


def _type_node(position, name: str, data_type: TypeTag) -> Ast:
    """Create a type node for a generated declaration. cgen reads `data_type`."""
    node = ast_terminal(ast_type=AstType.IDN, position=position, value=name)
    node.data_type = data_type
    return node


def _create_struct_and_union_helper_function(
    struct_or_union_type: StructType | UnionType,
    position,
    has_construct: bool = False,
) -> list[Ast]:
    """Declare the `__create` and `__new` helpers of a struct or union.

    The nodes have no AST body: cgen writes it based on `node.helper`.
    """
    type_name = struct_or_union_type.C()
    helpers: list[Ast] = []

    for kind, result_type in (
        ("create", struct_or_union_type),
        (KEY_NEW, PointerType(struct_or_union_type)),
    ):
        # Build fresh nodes for each helper: linked nodes must not be shared.
        param = ast_variable_initializer(
            position=position,
            name=ast_terminal(ast_type=AstType.IDN, position=position, value="i"),
            vtype=_type_node(position, type_name, struct_or_union_type),
            value=None,
        )
        params = [param]
        if has_construct:
            params.extend(
                ast_variable_initializer(
                    position=position,
                    name=ast_terminal(
                        ast_type=AstType.IDN,
                        position=position,
                        value=f"provided_{field.name}",
                    ),
                    vtype=_type_node(position, KEY_BOOL, Bool()),
                    value=None,
                )
                for field in struct_or_union_type.fields
                if not isinstance(field, FunctionType)
            )

        helper = ast_function_declaration(
            position=position,
            name=ast_terminal(
                ast_type=AstType.IDN,
                position=position,
                value=f"{type_name}__{kind}",
            ),
            params=_link_nodes(params),
            return_type=_type_node(position, type_name, result_type),
            body=None,
        )
        helper.helper = kind
        helper.has_construct = has_construct
        helpers.append(helper)

    return helpers


def _create_free_method(struct_or_union_type: StructType | UnionType, position) -> Ast:
    """Declare the default `free` method. cgen writes its body."""
    type_name = struct_or_union_type.C()

    self_param = ast_variable_initializer(
        position=position,
        name=ast_terminal(ast_type=AstType.IDN, position=position, value="self"),
        vtype=_type_node(position, type_name, PointerType(struct_or_union_type)),
        value=None,
    )

    method = ast_function_declaration(
        position=position,
        # Named like a user method (one `_`), so calls work the same for both.
        name=ast_terminal(
            ast_type=AstType.IDN, position=position, value=f"{type_name}_free"
        ),
        params=self_param,
        return_type=_type_node(position, KEY_VOID, Void()),
        body=None,
    )
    method.helper = "free"
    return method


def _generated_value_type_declaration(
    type_tag: StructType, position: Position, guard: str
) -> Ast:
    """Declare `Error` or a result type, which no source file declares."""
    is_error = isinstance(type_tag, ErrorType)

    fields = []
    for field in type_tag.fields:
        if isinstance(field, FunctionType):
            continue
        name = ast_terminal(AstType.IDN, position, field.name)
        field_type = ast_terminal(AstType.IDN, position, field.type_tag.name)
        declaration = ast_variable_initializer(position, name, field_type, None)
        declaration.b.data_type = field.type_tag

        if is_error and field.name == "file":
            declaration.c_type_override = "const char*"
        elif is_error and field.name in ("line", "column"):
            declaration.c_type_override = "int"
        else:
            declaration.c_type_override = None
        fields.append(declaration)

    if is_error:
        helpers = _create_struct_and_union_helper_function(type_tag, position)
        helpers.append(_create_free_method(type_tag, position))
        for helper in helpers:
            helper.generic_function_guard = f"{guard}_{helper.a.value.upper()}"
        fields.extend(helpers)
    elif isinstance(type_tag, ResultType):
        helper = _create_struct_and_union_helper_function(type_tag, position)[0]
        helper.has_dynamic = False
        helper.generic_function_guard = f"{guard}_{helper.a.value.upper()}"
        fields.append(helper)

    declaration = ast_struct_declaration(
        position,
        ast_terminal(AstType.IDN, position, type_tag.C()),
        _link_nodes(fields),
    )
    declaration.generic_type_guard = guard
    declaration.has_dynamic = is_error
    return declaration


def _generated_value_types(t: Transformer, position: Position) -> list[Ast]:
    """Declare `Error`, then the result types that wrap it."""
    declarations = [
        _generated_value_type_declaration(t.error_type, position, "CROW_ERROR_TYPE")
    ]
    declarations.extend(
        _generated_value_type_declaration(
            result_type, position, f"RESULT_TYPE_{result_type.C().upper()}"
        )
        for result_type in t.result_types.values()
    )
    return declarations


# endregion


# ---------------------------------------------------------------------------
# region Variable declarations
# ---------------------------------------------------------------------------


def _transform_variable_declaration(
    p: Parser, t: Transformer, s: Scope, ast: Ast
) -> Ast:
    """Resolve and register every initializer of a global var, let or const."""
    is_const = ast.ast_type == AstType.CONST_DECLARATION
    module_name = _get_module_name(p)

    for initializer in _iter_nodes(ast.a):
        name = initializer.a.value
        _check_user_name(p, name, initializer.a.position)
        _check_snake_case(p, name, initializer.a, "variable")

        if s.exists(name, recurse=False):
            _type_error(p, initializer.a, f"'{name}' already exists in scope")

        if is_const and initializer.c is None:
            _type_error(p, initializer.a, f"constant '{name}' needs a value")

        data_type = _get_datatype(p, t, s, initializer.b)
        initializer.b.data_type = data_type

        # Visit before registering the name, so `a: i32 = a` is an error.
        initializer.c = _visit_value(p, t, s, data_type, initializer.c)

        s.add_variable(
            Variable(
                file_name=module_name,
                name=name,
                type_tag=data_type,
                is_const=is_const,
                position=initializer.position,
            )
        )

        initializer.a = ast_terminal(
            ast_type=AstType.IDN,
            position=initializer.a.position,
            value=_prepend_module_name(p, name),
        )

    return ast


# endregion


# ---------------------------------------------------------------------------
# region Top-level statements and the entry point
# ---------------------------------------------------------------------------


def _transform_top_level_statement(
    p: Parser, t: Transformer, s: Scope, ast: Ast
) -> Ast:
    # Forget the last function body: there is no function or loop here.
    t.return_type = None
    t.loop_depth = t.switch_depth = 0
    return Transformer.statement_visitor(p, t, s, ast)


def _check_reserved_global_names(p: Parser, declarations: list[Ast]) -> None:
    """`initializer` would clash with the generated `<module>_initializer`."""
    for node in declarations:
        if node.ast_type in _VARIABLE_DECLARATIONS:
            names = [item.a for item in _iter_nodes(node.a)]
        elif node.ast_type in (
            AstType.STRUCT_DECLARATION,
            AstType.UNION_DECLARATION,
            AstType.FN_DECLARATION,
        ):
            names = [node.a]
        else:
            names = []

        for name in names:
            if name.value == KEY_INITIALIZER:
                _type_error(
                    p, name, f"'{KEY_INITIALIZER}' is reserved by the compiler"
                )


def _check_main_function(
    p: Parser, s: Scope, program: Ast, declarations: list[Ast]
) -> None:
    """Require a supported C entry point returning `i32` or `void`."""
    node = next(
        (
            item
            for item in declarations
            if item.ast_type == AstType.FN_DECLARATION and item.a.value == "main"
        ),
        None,
    )
    if node is None:
        _type_error(p, program, "missing required function 'main'")

    main_type = s.retrieve("main").type_tag

    if main_type.param_types:
        valid_arguments = (
            len(main_type.param_types) == 2
            and isinstance(main_type.param_types[0].type_tag, I32)
            and isinstance(main_type.param_types[1].type_tag, PointerType)
            and isinstance(
                main_type.param_types[1].type_tag.element_type, PointerType
            )
            and isinstance(
                main_type.param_types[1].type_tag.element_type.element_type, Char
            )
        )
        if not valid_arguments:
            _type_error(
                p,
                node.a,
                "'main' parameters must be either absent or (i32, **char)",
            )
    if not isinstance(main_type.return_type, (I32, Void)):
        _type_error(p, node.a, f"'main' must return '{KEY_I32}' or '{KEY_VOID}'")


# endregion


# ---------------------------------------------------------------------------
# region Includes and imports
# ---------------------------------------------------------------------------


def _resolve_include_header(source_path: str, header: str) -> str:
    """Return the header as a quoted path, resolved against the source file."""
    if header.startswith("<") and header.endswith(">"):
        return header

    path = header[1:-1] if header.startswith('"') and header.endswith('"') else header

    if not os.path.isabs(path):
        resolved_path = os.path.realpath(
            os.path.join(os.path.dirname(os.path.abspath(source_path)), path)
        )
        if os.path.isfile(resolved_path):
            path = resolved_path

    path = path.replace(os.sep, "/")
    return f'"{path}"'


def _prototype_type(
    p: Parser,
    t: Transformer,
    s: Scope,
    prototype: Ast,
    module: Module | None = None,
) -> FunctionType:
    """Build the type of a C function that an `include` declares."""
    params, return_type = _resolve_signature(p, t, s, prototype.b, prototype.c, module)
    function_type = FunctionType(return_type, params, variadic=prototype.variadic)
    function_type.method_name = None
    return function_type


def _register_c_include_declaration(
    p: Parser,
    t: Transformer,
    s: Scope,
    declaration: Ast,
    module: Module | None = None,
    allow_existing: bool = False,
) -> None:
    if declaration.ast_type == AstType.C_FUNCTION_PROTOTYPE:
        name_node = declaration.a
        name = name_node.value
        _check_user_name(p, name, name_node.position)
        _check_snake_case(p, name, name_node, "C function")
        symbol_type = _prototype_type(p, t, s, declaration, module)
        existing = s.variables.get(name)
        if existing is not None:
            compatible_existing = (
                allow_existing
                and isinstance(existing.type_tag, FunctionType)
                and existing.type_tag.variadic == symbol_type.variadic
                and same_type(existing.type_tag, symbol_type)
            )
            if not compatible_existing:
                _type_error(p, name_node, f"'{name}' already exists in scope")
        else:
            _declare_constant(s, name, symbol_type, declaration.position)

        alias = declaration.c_alias
        if alias is not None and alias != name:
            _check_user_name(p, alias, declaration.position)
            _check_snake_case(p, alias, declaration, "C function alias")
            alias_existing = s.variables.get(alias)
            module_name = module.module_name if module is not None else _get_module_name(p)
            if alias_existing is not None:
                if (
                    allow_existing
                    and alias_existing.file_name == module_name
                    and isinstance(alias_existing.type_tag, FunctionType)
                    and alias_existing.type_tag.variadic == symbol_type.variadic
                    and same_type(alias_existing.type_tag, symbol_type)
                ):
                    return
                _type_error(p, declaration, f"'{alias}' already exists in scope")

            _declare_constant(
                s,
                alias,
                symbol_type,
                declaration.position,
                file_name=module_name,
            )
        return

    if declaration.ast_type not in (
        AstType.VAR_DECLARATION,
        AstType.CONST_DECLARATION,
    ):
        _type_error(p, declaration, "include expects a C function or variable")

    is_const = declaration.ast_type == AstType.CONST_DECLARATION
    for variable in _iter_nodes(declaration.a):
        name_node = variable.a
        name = name_node.value
        _check_user_name(p, name, name_node.position)
        _check_snake_case(p, name, name_node, "C variable")
        symbol_type = _get_datatype(p, t, s, variable.b, module)
        existing = s.variables.get(name)
        if existing is not None:
            if (
                allow_existing
                and existing.is_const == is_const
                and same_type(existing.type_tag, symbol_type)
            ):
                continue
            _type_error(p, name_node, f"'{name}' already exists in scope")

        s.add_variable(
            Variable(
                file_name="",
                name=name,
                type_tag=symbol_type,
                is_const=is_const,
                position=variable.position,
            )
        )


def _register_module_include_prototypes(
    p: Parser, t: Transformer, s: Scope, module: Module | None
) -> None:
    """Make the C functions that an imported module includes visible once."""
    if module is None or module.path in t.registered_module_includes:
        return

    for include in module.include_declarations:
        for declaration in _iter_nodes(include.b):
            _register_c_include_declaration(
                p, t, s, declaration, module, allow_existing=True
            )

    t.registered_module_includes.add(module.path)


def _process_includes(
    p: Parser,
    t: Transformer,
    scope: Scope,
    declarations: list[Ast],
) -> list[Ast]:
    """Collect the headers and register the C functions. Return the other nodes."""
    remaining = []

    for node in declarations:
        if node.ast_type != AstType.INCLUDE_DECLARATION:
            remaining.append(node)
            continue

        header = _decode_string(node.a.value)
        header = _resolve_include_header(p.source_file.path, header)
        header_path = Path(header[1:-1]) if header.startswith('"') else None
        if header_path is not None and not header_path.is_absolute():
            header_path = Path(p.source_file.path).resolve().parent / header_path
        gpa_header_path = Path(executable_directory()) / "core" / "gpa" / "gpa.h"
        if (
            header_path is not None
            and os.path.realpath(header_path) == os.path.realpath(gpa_header_path)
        ):
            _load_gpa_runtime(p, t, node)
        elif header not in t.include_headers:
            t.include_headers.append(header)

        if node.c is not None:
            library = _decode_string(node.c.value)
            if not library:
                _type_error(p, node.c, "link library cannot be empty")
            if library not in t.include_libraries:
                t.include_libraries.append(library)

        for declaration in _iter_nodes(node.b):
            if (
                declaration.ast_type == AstType.C_FUNCTION_PROTOTYPE
                and declaration.c_alias is not None
            ):
                t.include_aliases.append((declaration.c_alias, declaration.a.value))
            _register_c_include_declaration(p, t, scope, declaration)

    return remaining


def _process_imports(p: Parser, t: Transformer, declarations: list[Ast]) -> list[Ast]:
    """Load the imported modules under their aliases. Return the other nodes."""
    graph = ModuleGraph(p.source_file)
    graph.load()
    remaining = []

    for node in declarations:
        if node.ast_type != AstType.IMPORT_DECLARATION:
            remaining.append(node)
            continue

        spec = decode_string(node.a.value)
        path = resolve_module_path(p.source_file.path, spec)
        if not os.path.isfile(path):
            _type_error(p, node, f"import '{spec}' not found: {path}")

        module = graph.by_path.get(os.path.realpath(path))
        if module is None:
            module = graph.resolve(p.source_file.path, spec)

        if node.b is not None:
            alias = node.b.value
        else:
            alias = spec.rsplit("/", 1)[-1].rsplit(":", 1)[-1]
        t.imports[alias] = module

    return remaining


# endregion


# ---------------------------------------------------------------------------
# region Program
# ---------------------------------------------------------------------------


def _prepare_declarations(
    p: Parser, t: Transformer, scope: Scope, ast: Ast
) -> list[Ast]:
    """Remove `pub`, resolve includes and imports, and return the declarations."""
    # Remove the `pub` wrappers first, so later passes only see declarations.
    declarations = _unwrap_public(ast.a)
    ast.a = _link_nodes(declarations)

    for node in declarations:
        if node.ast_type in (AstType.STRUCT_DECLARATION, AstType.UNION_DECLARATION):
            node.b = _link_nodes(_unwrap_public(node.b))
            _validate_unique_members(p, node.b)

    declarations = _process_includes(p, t, scope, declarations)
    ast.a = _link_nodes(declarations)

    declarations = _process_imports(p, t, declarations)
    ast.a = _link_nodes(declarations)
    ast.include_headers = list(t.include_headers)
    ast.include_aliases = list(t.include_aliases)
    ast.link_libraries = list(t.include_libraries)
    return declarations


def _register_declarations(
    p: Parser, t: Transformer, scope: Scope, declarations: list[Ast], program: Ast
) -> None:
    """Register generic templates, then types, then function signatures."""
    for node in declarations:
        if node.ast_type == AstType.STRUCT_DECLARATION and node.c is not None:
            t.generic_structs[node.a.value] = GenericStructTemplate(
                p, node, None, dict(t.imports)
            )

    _ensure_error_type(p, t, scope, program)

    # Pass 1: register all struct and union types.
    for node in declarations:
        if node.ast_type == AstType.STRUCT_DECLARATION and node.c is None:
            _forward_struct_declaration(p, t, scope, node)
        elif node.ast_type == AstType.UNION_DECLARATION:
            _forward_union_declaration(p, t, scope, node)

    # Then every function signature, which may use any of those types.
    for node in declarations:
        if node.ast_type == AstType.FN_DECLARATION:
            _forward_function_declaration(p, t, scope, node)


def _transform_declarations(
    p: Parser, t: Transformer, scope: Scope, declarations: list[Ast]
) -> list[Ast]:
    """Pass 2: transform in source order. A generic template has no code of its own."""
    transformed = []
    for node in declarations:
        if node.ast_type == AstType.STRUCT_DECLARATION and node.c is not None:
            continue
        result = Transformer.visitor(p, t, scope, node)
        result.is_public = node.is_public  # some results are new nodes
        transformed.append(result)
    return transformed


def _transform_generated_structs(t: Transformer, scope: Scope) -> list[Ast]:
    """Transform the generic instances. Doing so may create more of them."""
    transformed = []
    index = 0
    while index < len(t.generated_structs):
        instance = t.generated_structs[index]
        index += 1
        with _module_context(t, instance.imports, instance.module):
            transformed.append(
                _transform_struct_declaration(
                    instance.parser, t, scope, instance.declaration
                )
            )
    return transformed


def _transform_program(p: Parser, t: Transformer, ast: Ast) -> Ast:
    # The module name is part of every generated name.
    module_name = _get_module_name(p)
    _check_user_name(p, module_name, ast.position)
    if module_name == "Array":
        _type_error(p, ast, "'Array' is reserved and cannot be a module name")

    scope = Scope(ScopeType.GLOBAL)
    t.global_scope = scope
    for name in _PLATFORM_CONSTANTS:
        _declare_constant(scope, name, Bool(), ast.position)

    declarations = _prepare_declarations(p, t, scope, ast)
    _check_reserved_global_names(p, declarations)
    _register_declarations(p, t, scope, declarations, ast)

    if t.require_main:
        _check_main_function(p, scope, ast, declarations)

    transformed = _transform_declarations(p, t, scope, declarations)
    transformed.extend(_transform_generated_structs(t, scope))
    if t.error_type_used:
        _load_gpa_runtime(p, t, ast)
        transformed.extend(_generated_value_types(t, ast.position))
    transformed.extend(t.generated_method_functions)

    ast.a = _link_nodes(transformed)
    ast.array_types = list(t.array_types.values())  # cgen defines them
    ast.array_get_types = list(t.array_get_types.values())
    ast.array_set_types = list(t.array_set_types.values())
    ast.panic_used = t.panic_used
    ast.gpa_runtime_required = t.gpa_runtime_required
    ast.gpa_runtime_header = t.gpa_runtime_header
    ast.gpa_runtime_source = t.gpa_runtime_source

    _report_unreferenced_allocations(t)
    _flush_warnings(p, t)

    return ast


_DECLARATION_VISITORS: dict[
    AstType, Callable[[Parser, Transformer, Scope, Ast], Ast]
] = {
    AstType.STRUCT_DECLARATION: _transform_struct_declaration,
    AstType.UNION_DECLARATION: _transform_union_declaration,
    AstType.FN_DECLARATION: _transform_function_declaration,
    **dict.fromkeys(_VARIABLE_DECLARATIONS, _transform_variable_declaration),
    **dict.fromkeys(_TOP_LEVEL_STATEMENTS, _transform_top_level_statement),
}


def _visit(p: Parser, t: Transformer, s: Scope | None, ast: Ast) -> Ast:
    ast_type = ast.ast_type

    if ast_type == AstType.PROGRAM:
        # The program creates its own global scope.
        return _transform_program(p, t, ast)
    if ast_type == AstType.IMPORT_DECLARATION:
        return ast

    visitor = _DECLARATION_VISITORS.get(ast_type)
    if visitor is None:
        _type_error(p, ast, "unsupported AST type")
    return visitor(p, t, s, ast)


Transformer.visitor = _visit


def transform(p: Parser) -> Ast:
    return Transformer.visitor(p, Transformer(), None, parse(p))


def transform_ast(p: Parser, ast: Ast, require_main: bool = True) -> Ast:
    transformer = Transformer()
    transformer.require_main = require_main
    return Transformer.visitor(p, transformer, None, ast)


# endregion