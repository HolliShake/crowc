
import argparse
import glob
import os
import re
import subprocess
import sys

from compiler.cgen import generate
from compiler.parser import parser
from compiler.source_file import SourceFile
from compiler.tinyc import TinyC, TinyCError


def glob_regex(pattern: str) -> re.Pattern[str]:
    """Convert a glob pattern to a regex while preserving recursive **."""
    normalized = pattern.replace("\\", "/")
    chunks = []
    index = 0
    while index < len(normalized):
        char = normalized[index]
        if char == "*" and index + 1 < len(normalized) and normalized[index + 1] == "*":
            if index + 2 < len(normalized) and normalized[index + 2] == "/":
                chunks.append("(?:.*/)?")
                index += 3
            else:
                chunks.append(".*")
                index += 2
        elif char == "*":
            chunks.append("[^/]*")
            index += 1
        elif char == "?":
            chunks.append("[^/]")
            index += 1
        else:
            chunks.append(re.escape(char))
            index += 1
    return re.compile("^" + "".join(chunks) + "$")


def resolve_c_sources(patterns: list[str]) -> list[str]:
    matches: list[str] = []
    seen: set[str] = set()

    for pattern in patterns:
        absolute = os.path.abspath(pattern)
        if glob.has_magic(absolute):
            for match in glob.glob(absolute, recursive=True):
                if not match.lower().endswith(".c"):
                    continue
                resolved = os.path.realpath(match)
                if resolved not in seen and os.path.isfile(resolved):
                    seen.add(resolved)
                    matches.append(resolved)
            continue

        resolved = os.path.realpath(absolute)
        if not resolved.lower().endswith(".c"):
            raise ValueError(f"C source must end with .c: {pattern}")
        if not os.path.isfile(resolved):
            regex = glob_regex(absolute)
            directory = os.path.dirname(absolute) or "."
            for root, _, filenames in os.walk(directory):
                for filename in filenames:
                    candidate = os.path.join(root, filename)
                    if candidate.lower().endswith(".c") and regex.match(
                        os.path.abspath(candidate).replace("\\", "/")
                    ):
                        resolved_candidate = os.path.realpath(candidate)
                        if resolved_candidate not in seen:
                            seen.add(resolved_candidate)
                            matches.append(resolved_candidate)
            continue
        if resolved not in seen:
            seen.add(resolved)
            matches.append(resolved)

    return matches


def create_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog=os.path.basename(sys.argv[0]),
        description="Compile or transpile CROWC source files.",
    )
    parser.add_argument(
        "-f",
        "--file",
        dest="file",
        metavar="PATH",
        help="source file to compile",
    )
    parser.add_argument(
        "-t",
        "--transpile",
        action="store_true",
        help="transpile the source file to C",
    )
    parser.add_argument(
        "-r",
        "--run",
        action="store_true",
        help="compile and run the executable",
    )
    parser.add_argument(
        "-o",
        "--out",
        dest="out",
        metavar="PATH",
        help="C output path (default: out.c)",
    )
    parser.add_argument(
        "-L",
        dest="library_paths",
        metavar="PATH",
        action="append",
        default=[],
        help="add a library search path",
    )
    parser.add_argument(
        "-l",
        dest="libraries",
        metavar="NAME",
        action="append",
        default=[],
        help="link against a library",
    )
    parser.add_argument(
        "-s",
        "--source",
        dest="c_sources",
        metavar="PATH",
        action="append",
        default=[],
        help="add a C source file or glob pattern",
    )
    parser.add_argument(
        "--lsp-serve",
        action="store_true",
        help="run the CROWC language server over standard input/output",
    )
    return parser


def main() -> int:
    argument_parser = create_argument_parser()
    args = argument_parser.parse_args()

    if args.lsp_serve:
        if (
            args.file
            or args.transpile
            or args.run
            or args.out
            or args.library_paths
            or args.libraries
            or args.c_sources
        ):
            argument_parser.error("--lsp-serve cannot be used with compilation options")
        from compiler.lsp import main as lsp_main

        return lsp_main()

    if args.transpile and not args.file:
        argument_parser.error("--transpile requires --file")
    if args.run and not args.file:
        argument_parser.error("--run requires --file")
    if args.transpile and args.run:
        argument_parser.error("--run cannot be used with --transpile")

    if not args.file:
        argument_parser.print_help()
        return 0

    file_path = os.path.abspath(args.file)
    if not os.path.isfile(file_path):
        print(f"error: file not found: {file_path}", file=sys.stderr)
        return 1

    with open(file_path, "r", encoding="utf-8") as file:
        file_data = file.read()

    source = SourceFile(file_path, file_data)
    program_parser = parser(source)
    c_source = generate(program_parser)

    try:
        c_sources = resolve_c_sources(args.c_sources)
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    if args.transpile:
        out_path = os.path.abspath(args.out or "out.c")
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as file:
            file.write(c_source)
        print(out_path)
        return 0

    source_stem = os.path.splitext(os.path.basename(file_path))[0]
    out_path = os.path.abspath(args.out or source_stem)

    try:
        with TinyC(source_file=source) as tinyc:
            for library_path in args.library_paths:
                if tinyc.add_library_path(os.path.abspath(library_path)) != 0:
                    raise TinyCError(
                        f"failed to add library path: {library_path}"
                    )
            tinyc.compile_string(c_source, 2)
            for c_source_path in c_sources:
                tinyc.add_file(c_source_path)
            for library in dict.fromkeys(
                [*args.libraries, *program_parser.link_libraries]
            ):
                if tinyc.add_library(library) != 0:
                    raise TinyCError(f"failed to add library: {library}")
            tinyc.output_file(out_path)
    except TinyCError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    if os.path.isfile(out_path):
        if args.run:
            try:
                return subprocess.run([out_path], check=False).returncode
            except OSError as error:
                print(f"error: failed to run {out_path}: {error}", file=sys.stderr)
                return 1
        print(out_path)
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())