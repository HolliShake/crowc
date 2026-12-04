import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ErrorTypeTests(unittest.TestCase):
    def test_error_type_is_available_without_result_types(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source_path = root / "program.rv"
            source_path.write_text(
                """fn main(): i32 {
    let err: Error = Error {
        file = "source",
        message = "failure",
        line = 1,
        column = 1
    };
    return 0;
}
"""
            )
            result = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "main.py"),
                    "-f",
                    str(source_path),
                    "--transpile",
                    "--out",
                    str(root / "program.c"),
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
