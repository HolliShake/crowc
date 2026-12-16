import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import PurePosixPath

from compiler.ast import Ast, AstType
from compiler.error import raise_compile_error
from compiler.keyword import is_keyword
from compiler.keyword import is_keyword
from compiler.parser import parser, parse
from compiler.position import Position
from compiler.scope import Scope
from compiler.source_file import SourceFile


@dataclass
class Module:
    path: str
    source_file: SourceFile
    parser: object
    ast: Ast
    module_name: str
    aliases: set[str]
    dependencies: list["Module"]
    exports: dict[str, Ast]
    types: dict[str, object]
    type_scope: Scope | None = None
    types_registered: bool = False
    imports: dict[str, "Module"] = field(default_factory=dict)
    generic_structs: dict[str, Ast] = field(default_factory=dict)
    include_declarations: list[Ast] = field(default_factory=list)


def decode_string(token: str) -> str:
    def decode(match: re.Match) -> str:
        body = match.group(1)
        if body[0] in "uU":
            return chr(int(body[1:], 16))
        return {
            "n": "\n",
            "t": "\t",
            "r": "\r",
            "v": "\v",
            "f": "\f",
            "0": "\0",
            "\\": "\\",
            "'": "'",
            '"': '"',
        }[body]

    return re.sub(r"\\(u.{4}|U.{8}|.)", decode, token[1:-1])


def module_name_from_path(path: str) -> str:
    name = PurePosixPath(path.replace("\\", "/")).stem
    if not name:
        name = "module"
    return _sanitize_module_name(name)


def module_name_from_spec(spec: str) -> str:
    normalized = spec.strip().replace("\\", "/")
    if ":" in normalized:
        prefix, remainder = normalized.split(":", 1)
        parts = prefix.replace(".", "/").split("/") + remainder.split("/")
    else:
        parts = normalized.split("/")
    parts = [part for part in parts if part and part not in (".", "..")]
    if parts and parts[-1].endswith(".rv"):
        parts[-1] = parts[-1][:-3]
    return _sanitize_module_name("_".join(parts) or "module")


def module_name_from_path_relative_to(path: str, root_path: str) -> str:
    module_path = os.path.realpath(path)
    root_directory = os.path.dirname(os.path.realpath(root_path))
    try:
        common_directory = os.path.commonpath((root_directory, module_path))
    except ValueError:
        common_directory = os.path.splitdrive(module_path)[0] + os.sep
    relative_path = os.path.relpath(module_path, common_directory)
    return module_name_from_spec(relative_path)


def _sanitize_module_name(name: str) -> str:
    if not name[0].isidentifier() and f"a{name[0]}".isidentifier():
        name = f"_{name}"
    first = name[0]
    rest = "".join(c if f"a{c}".isidentifier() else "_" for c in name[1:])
    identifier = first + rest
    return f"_{identifier}" if is_keyword(identifier) else identifier


def executable_directories() -> list[str]:
    directories: list[str] = []

    bundle_directory = getattr(sys, "_MEIPASS", None)
    if bundle_directory:
        directories.append(os.path.abspath(bundle_directory))

    if getattr(sys, "frozen", False):
        executable_directory = os.path.dirname(os.path.abspath(sys.executable))
        directories.append(executable_directory)
    else:
        main_file = getattr(sys.modules.get("__main__"), "__file__", None)
        if main_file:
            directories.append(os.path.dirname(os.path.abspath(main_file)))
        elif sys.argv:
            directories.append(os.path.dirname(os.path.abspath(sys.argv[0])))
        else:
            directories.append(os.getcwd())

    return list(dict.fromkeys(directories))


def executable_directory() -> str:
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return executable_directories()[0]


def resolve_module_path(importer_path: str, spec: str) -> str:
    spec = spec.strip().replace("\\", "/")
    if ":" in spec:
        prefix, remainder = spec.split(":", 1)
        prefix_parts = [part for part in prefix.replace(".", "/").split("/") if part]
        remainder_parts = [part for part in remainder.split("/") if part]
        candidates = [
            os.path.join(directory, *prefix_parts, *remainder_parts)
            for directory in executable_directories()
        ]
        for candidate in candidates:
            if not candidate.lower().endswith(".rv"):
                candidate += ".rv"
            if os.path.isfile(candidate):
                return os.path.realpath(candidate)
        candidate = candidates[0]
    else:
        relative = spec
        if relative.startswith("./"):
            relative = relative[2:]
        elif relative.startswith("../"):
            relative = relative
        candidate = os.path.normpath(
            os.path.join(os.path.dirname(os.path.abspath(importer_path)), relative)
        )

    if not candidate.lower().endswith(".rv"):
        candidate += ".rv"
    return os.path.realpath(candidate)


class ModuleGraph:
    def __init__(
        self,
        root: SourceFile,
        module_root_path: str | None = None,
        root_module_name: str | None = None,
    ):
        self.root = root
        self.module_root_path = os.path.realpath(module_root_path or root.path)
        self.root_module_name = root_module_name
        self.modules: list[Module] = []
        self.by_path: dict[str, Module] = {}
        self._loading: set[str] = set()

    def load(self) -> list[Module]:
        self._load(self.root.path, self.root.content)
        runtime_path = os.path.realpath(
            resolve_module_path(self.root.path, "core:gpa")
        )
        if (
            runtime_path not in self.by_path
            and os.path.realpath(self.root.path) != runtime_path
        ):
            root_module = self.by_path[os.path.realpath(self.root.path)]
            alias = "gpa"
            while alias in root_module.imports:
                alias += "_"
            self.root.content += (
                f'\nimport "core:gpa" as {alias};\n'
            )
            self.root.size = len(self.root.content)
            self.modules.clear()
            self.by_path.clear()
            self._loading.clear()
            self._load(self.root.path, self.root.content)
        return self.modules

    def resolve(self, importer_path: str, spec: str) -> Module:
        path = resolve_module_path(importer_path, spec)
        if not os.path.isfile(path):
            with open(importer_path, "r", encoding="utf-8") as file:
                source = SourceFile(importer_path, file.read())
            raise_compile_error(source, f"import '{spec}' not found: {path}", Position(0, 0))
        return self._load(path, module_name=self._module_name_for_import(path, spec))

    def _module_name_for_import(self, path: str, spec: str) -> str:
        if ":" in spec:
            return module_name_from_spec(spec)
        return module_name_from_path_relative_to(path, self.module_root_path)

    def _load(
        self,
        path: str,
        content: str | None = None,
        module_name: str | None = None,
    ) -> Module:
        path = os.path.realpath(path)
        if path in self.by_path:
            return self.by_path[path]

        if content is None:
            with open(path, "r", encoding="utf-8") as file:
                content = file.read()
        source = SourceFile(path, content)
        p = parser(source)
        ast = parse(p)
        resolved_module_name = (
            module_name
            or (
                self.root_module_name
                if path == os.path.realpath(self.root.path)
                else None
            )
            or module_name_from_path(path)
        )
        p.module_name = resolved_module_name
        p.module_root_path = self.module_root_path

        module = Module(
            path=path,
            source_file=source,
            parser=p,
            ast=ast,
            module_name=resolved_module_name,
            aliases=set(),
            dependencies=[],
            exports={},
            types={},
            imports={},
        )
        for declaration_node in self._top_level(ast):
            if declaration_node.ast_type == AstType.INCLUDE_DECLARATION:
                module.include_declarations.append(declaration_node)
            declaration = (
                declaration_node.a
                if declaration_node.ast_type == AstType.PUBLIC_MODIFIER
                else declaration_node
            )
            if (
                declaration.ast_type == AstType.STRUCT_DECLARATION
                and declaration.c is not None
            ):
                module.generic_structs[declaration.a.value] = declaration
        self.by_path[path] = module
        self._loading.add(path)

        node = ast.a
        while node is not None:
            if node.ast_type == AstType.PUBLIC_MODIFIER:
                declaration = node.a
                if declaration.ast_type in (
                    AstType.FN_DECLARATION,
                    AstType.STRUCT_DECLARATION,
                    AstType.UNION_DECLARATION,
                    AstType.VAR_DECLARATION,
                    AstType.CONST_DECLARATION,
                ):
                    if declaration.ast_type in (
                        AstType.STRUCT_DECLARATION,
                        AstType.UNION_DECLARATION,
                    ):
                        name = declaration.a.value
                    elif declaration.ast_type == AstType.FN_DECLARATION:
                        name = declaration.a.value
                    else:
                        initializer = declaration.a
                        while initializer is not None:
                            name = initializer.a.value
                            module.exports[name] = declaration
                            initializer = initializer.next
                        node = node.next
                        continue
                    if name in module.exports:
                        raise_compile_error(
                            source,
                            f"duplicate public export '{name}'",
                            declaration.position,
                        )
                    module.exports[name] = declaration
            node = node.next

        # Parse imports first. Re-loading a module currently in the graph is
        # intentionally a no-op; the graph records every module once.
        for declaration in self._top_level(ast):
            if declaration.ast_type == AstType.IMPORT_DECLARATION:
                spec = decode_string(declaration.a.value)
                resolved = resolve_module_path(path, spec)
                if not os.path.isfile(resolved):
                    raise_compile_error(
                        source,
                        f"import '{spec}' not found: {resolved}",
                        declaration.position,
                    )
                imported = self._load(
                    resolved, module_name=self._module_name_for_import(resolved, spec)
                )
                alias = (
                    declaration.b.value
                    if declaration.b is not None
                    else spec.rsplit("/", 1)[-1].rsplit(":", 1)[-1]
                )
                imported.aliases.add(alias)
                module.imports[alias] = imported

        self._loading.discard(path)
        self.modules.append(module)
        return module

    @staticmethod
    def _top_level(ast: Ast) -> list[Ast]:
        nodes = []
        node = ast.a
        while node is not None:
            nodes.append(node)
            node = node.next
        return nodes
