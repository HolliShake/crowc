import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from compiler.cgen import generate
from compiler.parser import parser
from compiler.source_file import SourceFile


ROOT = Path(__file__).resolve().parent.parent


class IncludeTests(unittest.TestCase):
    def test_matching_c_file_is_compiled_for_imported_header(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "native.h").write_text(
                "int native_value(void);\n",
                encoding="utf-8",
            )
            (root / "native.c").write_text(
                '#include "native.h"\n'
                "int native_value(void) { return 42; }\n",
                encoding="utf-8",
            )
            helper = root / "helper.rv"
            helper.write_text(
                'include "./native.h" { fn native_value(): i32; }\n'
                "pub fn value(): i32 { return native_value(); }\n",
                encoding="utf-8",
            )
            main = root / "main.rv"
            main.write_text(
                'import "./helper" as helper;\n'
                "fn main(): i32 { return helper.value() - 42; }\n",
                encoding="utf-8",
            )

            executable = root / "program"
            result = subprocess.run(
                [sys.executable, str(ROOT / "main.py"), "-f", str(main), "-o", str(executable)],
                cwd=ROOT,
                text=True,
                capture_output=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(subprocess.run([str(executable)]).returncode, 0)

    def test_local_headers_resolve_per_module_and_compile(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            imported = root / "sub"
            imported.mkdir()
            (root / "local.h").write_text(
                "static int local_value(void) { return 10; }\n",
                encoding="utf-8",
            )
            (imported / "local.h").write_text(
                "static int imported_value(void) { return 20; }\n",
                encoding="utf-8",
            )
            (imported / "helper.rv").write_text(
                'include "./local.h" { fn imported_value(): i32; }\n'
                "pub fn value(): i32 { return imported_value(); }\n",
                encoding="utf-8",
            )
            main = root / "main.rv"
            main.write_text(
                'import "./sub/helper" as helper;\n'
                'include "./local.h" { fn local_value(): i32; }\n'
                'include "\\"./local.h\\"" {}\n'
                'include "<stdio.h>" {}\n'
                "fn main(): i32 { return local_value() + helper.value() - 30; }\n",
                encoding="utf-8",
            )

            generated = generate(parser(SourceFile(str(main), main.read_text(encoding="utf-8"))))
            self.assertIn(f'#include "{(root / "local.h").as_posix()}"', generated)
            self.assertIn(f'#include "{(imported / "local.h").as_posix()}"', generated)
            self.assertEqual(generated.count(f'#include "{(root / "local.h").as_posix()}"'), 1)

            executable = root / "program"
            result = subprocess.run(
                [sys.executable, str(ROOT / "main.py"), "-f", str(main), "-o", str(executable)],
                cwd=ROOT,
                text=True,
                capture_output=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(subprocess.run([str(executable)]).returncode, 0)

    def test_header_forms_preserve_c_search_and_absolute_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            absolute_header = (Path(directory) / "absolute.h").as_posix()
            source = SourceFile(
                os.path.join(directory, "main.rv"),
                'include "missing_header.h" {}\n'
                'include "<missing_system_header.h>" {}\n'
                f'include "{absolute_header}" {{}}\n'
                "fn main(): i32 { return 0; }\n",
            )
            generated = generate(parser(source))
            self.assertIn('#include "missing_header.h"', generated)
            self.assertIn("#include <missing_system_header.h>", generated)
            self.assertIn(f'#include "{absolute_header}"', generated)


if __name__ == "__main__":
    unittest.main()
