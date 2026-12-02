from io import StringIO
import sys

from compiler.position import Position
from compiler.source_file import SourceFile


PADDING = 4

def format_diagnostic(file: SourceFile, message: str, position: Position, severity: str) -> str:
    lines = file.content.split("\n")
    if not 0 <= position.line < len(lines):
        raise ValueError(f"line {position.line} is outside the source file")

    if not 0 <= position.column <= len(lines[position.line]):
        raise ValueError(f"column {position.column} is outside line {position.line}")

    start_line = max(0, position.line - PADDING)
    end_line = min(len(lines), position.line + PADDING + 1)
    line_width = len(str(end_line))

    output = StringIO()
    print(
        f"[{file.path}:{position.line + 1}:{position.column + 1}]::{severity}: {message}",
        file=output,
    )
    for line_index in range(start_line, end_line):
        line_number = line_index + 1
        text = lines[line_index].removesuffix("\r").expandtabs()
        print(f"{line_number:>{line_width}} | {text}", file=output)
        if line_index == position.line:
            column = len(lines[line_index][:position.column].expandtabs())
            column = min(column, len(text))
            underline = "^" + "~" * max(0, len(text) - column - 1)
            print(f"{'':>{line_width}} | {' ' * column}{underline}", file=output)

    return output.getvalue()


def format_error(file: SourceFile, message: str, position: Position) -> str:
    return format_diagnostic(file, message, position, "error")


def format_warning(file: SourceFile, message: str, position: Position) -> str:
    return format_diagnostic(file, message, position, "warning")


#[public]
#[exit(1)]
def raise_compile_error(file: SourceFile, message: str, position: Position):
    print(format_error(file, message, position), file=sys.stderr, end="")
    sys.exit(1)


#[public]
def emit_warning(file: SourceFile, message: str, position: Position) -> None:
    """Report a problem and keep compiling."""
    print(format_warning(file, message, position), file=sys.stderr, end="")