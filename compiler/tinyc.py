import ctypes
import ctypes.util
import os
import re
import sys
from collections.abc import Iterable
from pathlib import Path
from typing import TYPE_CHECKING

from compiler.error_callback import TCC_ERROR_CALLBACK, make_error_callback

if TYPE_CHECKING:
    from compiler.source_file import SourceFile


TCC_OUTPUT_MEMORY = 1
TCC_OUTPUT_EXE = 2
TCC_OUTPUT_DLL = 4
TCC_OUTPUT_OBJ = 3
TCC_OUTPUT_PREPROCESS = 5

_QUOTED_HEADER = re.compile(r'^\s*#\s*include\s*"([^"]+)"', re.MULTILINE)


class TinyCError(RuntimeError):
    pass


class TinyC:
    def __init__(
        self,
        library_path: str | os.PathLike[str] | None = None,
        source_file: "SourceFile | None" = None,
    ):
        found = (
            Path(library_path)
            if library_path is not None
            else self._find_library()
        )
        if found is None or not found.is_file():
            raise TinyCError(
                "libtcc not found; build it with "
                "the provided TinyCC runtime or system tcc"
            )

        self.library_path = found.resolve()
        self.library = ctypes.CDLL(str(self.library_path))
        self._configure_library()

        self._state = self.library.tcc_new()
        if not self._state:
            raise TinyCError("tcc_new() failed")

        self.errors: list[str] = []
        self._added_files: set[Path] = set()
        self.source_file = source_file
        self._error_callback = make_error_callback(
            self.errors,
            lambda: self.source_file,
        )
        self.library.tcc_set_error_func(
            self._state,
            None,
            self._error_callback,
        )

        runtime = self._runtime_directory()
        if runtime.is_dir():
            self.set_lib_path(runtime)
            self.add_library_path(runtime)
            self.add_include_path(runtime / "include")

    @staticmethod
    def _runtime_directory() -> Path:
        if getattr(sys, "frozen", False):
            root = Path(os.path.abspath(sys.executable)).parent
        else:
            root = Path(__file__).resolve().parent.parent
        return root / "third_party" / "tinycc-runtime"

    @staticmethod
    def _find_library() -> Path | None:
        names = ["libtcc.so", "libtcc.dylib", "libtcc.dll", "tcc.dll"]
        candidates = [
            TinyC._runtime_directory() / name
            for name in names
        ]

        installed = ctypes.util.find_library("tcc")
        if installed:
            candidates.append(Path(installed))

        for candidate in candidates:
            if candidate.is_file():
                return candidate.resolve()
            if candidate.parent == Path("."):
                try:
                    loaded = ctypes.util.find_library(candidate.name)
                    if loaded:
                        return Path(loaded)
                except OSError:
                    pass
        return None

    def _configure_library(self) -> None:
        lib = self.library

        lib.tcc_new.argtypes = ()
        lib.tcc_new.restype = ctypes.c_void_p
        lib.tcc_delete.argtypes = (ctypes.c_void_p,)
        lib.tcc_delete.restype = None

        lib.tcc_set_error_func.argtypes = (
            ctypes.c_void_p,
            ctypes.c_void_p,
            TCC_ERROR_CALLBACK,
        )
        lib.tcc_set_error_func.restype = None

        lib.tcc_set_lib_path.argtypes = (ctypes.c_void_p, ctypes.c_char_p)
        lib.tcc_set_lib_path.restype = None
        lib.tcc_add_include_path.argtypes = (ctypes.c_void_p, ctypes.c_char_p)
        lib.tcc_add_include_path.restype = ctypes.c_int
        lib.tcc_add_sysinclude_path.argtypes = (
            ctypes.c_void_p,
            ctypes.c_char_p,
        )
        lib.tcc_add_sysinclude_path.restype = ctypes.c_int
        lib.tcc_set_output_type.argtypes = (ctypes.c_void_p, ctypes.c_int)
        lib.tcc_set_output_type.restype = ctypes.c_int
        lib.tcc_compile_string.argtypes = (ctypes.c_void_p, ctypes.c_char_p)
        lib.tcc_compile_string.restype = ctypes.c_int
        lib.tcc_add_file.argtypes = (ctypes.c_void_p, ctypes.c_char_p)
        lib.tcc_add_file.restype = ctypes.c_int
        lib.tcc_output_file.argtypes = (ctypes.c_void_p, ctypes.c_char_p)
        lib.tcc_output_file.restype = ctypes.c_int
        lib.tcc_run.argtypes = (
            ctypes.c_void_p,
            ctypes.c_int,
            ctypes.POINTER(ctypes.c_char_p),
        )
        lib.tcc_run.restype = ctypes.c_int
        lib.tcc_relocate.argtypes = (ctypes.c_void_p,)
        lib.tcc_relocate.restype = ctypes.c_int
        lib.tcc_get_symbol.argtypes = (ctypes.c_void_p, ctypes.c_char_p)
        lib.tcc_get_symbol.restype = ctypes.c_void_p
        lib.tcc_add_library_path.argtypes = (
            ctypes.c_void_p,
            ctypes.c_char_p,
        )
        lib.tcc_add_library_path.restype = ctypes.c_int
        lib.tcc_add_library.argtypes = (ctypes.c_void_p, ctypes.c_char_p)
        lib.tcc_add_library.restype = ctypes.c_int
        lib.tcc_set_options.argtypes = (ctypes.c_void_p, ctypes.c_char_p)
        lib.tcc_set_options.restype = ctypes.c_int

    def __enter__(self) -> "TinyC":
        return self

    def __exit__(self, *_args: object) -> None:
        self.close()

    def close(self) -> None:
        if self._state:
            self.library.tcc_delete(self._state)
            self._state = None

    def set_lib_path(self, path: str | os.PathLike[str]) -> None:
        self._require_open()
        self.library.tcc_set_lib_path(self._state, os.fsencode(path))

    def add_include_path(self, path: str | os.PathLike[str]) -> int:
        self._require_open()
        return int(self.library.tcc_add_include_path(self._state, os.fsencode(path)))

    def add_library_path(self, path: str | os.PathLike[str]) -> int:
        self._require_open()
        return int(self.library.tcc_add_library_path(self._state, os.fsencode(path)))

    def add_library(self, name: str) -> int:
        self._require_open()
        return int(self.library.tcc_add_library(self._state, name.encode()))

    def set_options(self, options: str) -> int:
        self._require_open()
        return int(self.library.tcc_set_options(self._state, options.encode()))

    def compile_string(self, source: str, output_type: int = TCC_OUTPUT_MEMORY) -> None:
        self._require_open()
        self.errors.clear()
        rpath_option = self._runtime_rpath_option()
        if output_type == TCC_OUTPUT_EXE and rpath_option is not None:
            if self.set_options(rpath_option) < 0:
                raise TinyCError(self.error_text)
        if self.library.tcc_set_output_type(self._state, output_type) == -1:
            raise TinyCError(self.error_text)
        if self.library.tcc_compile_string(self._state, source.encode("utf-8")) == -1:
            raise TinyCError(self.error_text)
        for source_path in self._matching_c_sources(source):
            self.add_file(source_path)

    @staticmethod
    def _runtime_rpath_option() -> str | None:
        if sys.platform.startswith("linux"):
            return "-Wl,-rpath=$ORIGIN/third_party/tinycc-runtime"
        if sys.platform == "darwin":
            return "-Wl,-rpath,@loader_path/third_party/tinycc-runtime"
        return None

    def add_file(self, path: str | os.PathLike[str]) -> None:
        self._require_open()
        resolved_path = Path(path).resolve()
        if resolved_path in self._added_files:
            return
        self.errors.clear()
        if self.library.tcc_add_file(self._state, os.fsencode(resolved_path)) == -1:
            raise TinyCError(self.error_text)
        self._added_files.add(resolved_path)

    def _matching_c_sources(self, source: str) -> list[Path]:
        if self.source_file is None:
            source_directory = Path.cwd()
        else:
            source_directory = Path(self.source_file.path).resolve().parent

        matches: list[Path] = []
        seen: set[Path] = set()
        for header in _QUOTED_HEADER.findall(source):
            header_path = Path(header)
            if header_path.suffix.lower() != ".h":
                continue
            if not header_path.is_absolute():
                module_header = source_directory / header_path
                header_path = (
                    module_header
                    if module_header.is_file()
                    else Path.cwd() / header_path
                )

            source_path = header_path.with_suffix(".c").resolve()
            if source_path.is_file() and source_path not in seen:
                seen.add(source_path)
                matches.append(source_path)
        return matches

    def output_file(self, path: str | os.PathLike[str]) -> None:
        self._require_open()
        if self.library.tcc_output_file(self._state, os.fsencode(path)) == -1:
            raise TinyCError(self.error_text)

    def compile_executable(
        self,
        source: str,
        output_path: str | os.PathLike[str],
    ) -> None:
        self.compile_string(source, TCC_OUTPUT_EXE)
        self.output_file(output_path)

    def run(self, argv: Iterable[str] = ()) -> int:
        self._require_open()
        args = [os.fsencode(arg) for arg in argv]
        argc = len(args)
        argv_array = (ctypes.c_char_p * argc)(*args)
        return int(self.library.tcc_run(self._state, argc, argv_array))

    @property
    def error_text(self) -> str:
        return "\n".join(self.errors) if self.errors else "TinyCC compilation failed"

    def _require_open(self) -> None:
        if not self._state:
            raise TinyCError("TinyCC context is closed")
