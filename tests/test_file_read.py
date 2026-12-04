import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class FileReadTests(unittest.TestCase):
    def assert_file_read(self, contents: str) -> None:
        with tempfile.TemporaryDirectory() as directory:
            data_path = Path(directory) / "input file.txt"
            source_path = Path(directory) / "file_read.rv"
            output_path = Path(directory) / "file_read"
            data_path.write_text(contents)
            path_literal = json.dumps(str(data_path))
            expected_literal = json.dumps(contents)
            fileio_source = (ROOT / "core" / "file" / "fileio.rv").read_text()
            source_path.write_text(
                fileio_source
                + f"""

fn main(): i32 {{
    let item: File = file({path_literal});
    item.read();
    if (item.file_data == null) {{
        return 1;
    }}
    let matches: i32 = c.string_compare(item.file_data, {expected_literal});
    item.destroy();
    if (matches != 0) {{
        return 2;
    }}
    return 0;
}}
"""
            )
            command = [
                sys.executable,
                str(ROOT / "main.py"),
                "-f",
                str(source_path),
                "--run",
                "--out",
                str(output_path),
            ]
            if not sys.platform.startswith("win"):
                command.extend(["-l", "m"])
            result = subprocess.run(
                command,
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_reads_empty_file(self) -> None:
        self.assert_file_read("")

    def test_reads_file_larger_than_initial_buffer(self) -> None:
        self.assert_file_read("x" * 4097)


if __name__ == "__main__":
    unittest.main()
