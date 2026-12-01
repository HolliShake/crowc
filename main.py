
import argparse
import os
import sys

from compiler.cgen import generate
from compiler.parser import parser
from compiler.source_file import SourceFile
from compiler.tinyc import TinyC, TinyCError


def create_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog=os.path.basename(sys.argv[0]),
        description="Compile or transpile Mark-I source files.",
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
        "-o",
        "--out",
        dest="out",
        metavar="PATH",
        help="C output path (default: out.c)",
    )
    return parser


def main() -> int:
    args = create_argument_parser().parse_args()

    if args.transpile and not args.file:
        create_argument_parser().error("--transpile requires --file")

    if not args.file:
        create_argument_parser().print_help()
        return 0

    file_path = os.path.abspath(args.file)
    if not os.path.isfile(file_path):
        print(f"error: file not found: {file_path}", file=sys.stderr)
        return 1

    with open(file_path, "r", encoding="utf-8") as file:
        file_data = file.read()

    source = SourceFile(file_path, file_data)
    c_source = generate(parser(source))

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
            tinyc.compile_executable(c_source, out_path)
    except TinyCError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    if os.path.isfile(out_path):
        print(out_path)
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())