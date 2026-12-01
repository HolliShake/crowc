from __future__ import annotations

import ctypes
import re
from collections.abc import Callable
from io import StringIO
from pathlib import Path
from typing import TYPE_CHECKING, Protocol, cast

if TYPE_CHECKING:
    from compiler.source_file import SourceFile


TCC_ERROR_CALLBACK = ctypes.CFUNCTYPE(
    None,
    ctypes.c_void_p,
    ctypes.c_char_p,
)


class TCCErrorCallback(Protocol):
    def __call__(self, opaque: int, message: bytes) -> None: ...

_LOCATION = re.compile(
    r"^(?P<file>.+?):(?P<line>\d+)(?::(?P<column>\d+))?"
    r"(?:[:\s]+)(?:error|warning):?\s*(?P<message>.*)$",
    re.IGNORECASE,
)


def remap_source_error(
    message: str,
    source_file: SourceFile | None,
) -> str:
    match = _LOCATION.match(message.strip())
    if source_file is None or match is None:
        return message

    reported_path = match.group("file")
    reported_line = int(match.group("line"))
    reported_column = int(match.group("column") or "1")
    severity = "error" if "error" in message.lower() else "warning"

    if (
        reported_path not in ("<string>", "")
        and Path(reported_path).resolve() != Path(source_file.path).resolve()
    ):
        return message

    lines = source_file.content.split("\n")
    line_index = reported_line - 1
    if not 0 <= line_index < len(lines):
        return message

    padding = 4
    start_line = max(0, line_index - padding)
    end_line = min(len(lines), line_index + padding + 1)
    line_width = len(str(end_line))
    output = StringIO()

    print(
        f"[{source_file.path}:{reported_line}:{reported_column}]::{severity}: "
        f"{match.group('message')}",
        file=output,
    )
    for index in range(start_line, end_line):
        text = lines[index].removesuffix("\r").expandtabs()
        print(f"{index + 1:>{line_width}} | {text}", file=output)
        if index == line_index:
            column = min(
                len(lines[index][:reported_column - 1].expandtabs()),
                len(text),
            )
            underline = "^" + "~" * max(0, len(text) - column - 1)
            print(f"{'':>{line_width}} | {' ' * column}{underline}", file=output)

    return output.getvalue().rstrip()


def make_error_callback(
    errors: list[str],
    source_file_getter: Callable[[], SourceFile | None],
) -> TCCErrorCallback:
    def on_error(_opaque: int, message: bytes) -> None:
        try:
            text = message.decode("utf-8", errors="replace") if message else ""
            if text:
                errors.append(remap_source_error(text, source_file_getter()))
        except Exception as error:
            errors.append(f"failed to remap TinyCC error: {error}")

    return cast(TCCErrorCallback, TCC_ERROR_CALLBACK(on_error))