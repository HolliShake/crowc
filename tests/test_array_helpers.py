import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ArrayHelperValidationTests(unittest.TestCase):
    def assert_compile_error(self, statement: str, message: str) -> None:
        source = f"""fn main(): i32 {{
    let values: [2]i32 = [1, 2];
    {statement}
    return 0;
}}
"""
        with tempfile.TemporaryDirectory() as directory:
            source_path = Path(directory) / "array_helper_invalid.rv"
            output_path = Path(directory) / "array_helper_invalid.c"
            source_path.write_text(source)
            result = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "main.py"),
                    "-f",
                    str(source_path),
                    "--transpile",
                    "--out",
                    str(output_path),
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn(message, result.stdout + result.stderr)

    def test_get_requires_integer_index(self) -> None:
        self.assert_compile_error('values.get("zero");', "type mismatch")

    def test_set_requires_element_type(self) -> None:
        self.assert_compile_error('values.set(0, "wrong");', "type mismatch")


if __name__ == "__main__":
    unittest.main()
