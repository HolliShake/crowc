import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class IoModuleTests(unittest.TestCase):
    def test_scan_uses_core_c_without_manual_math_library(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            executable = Path(directory) / "io-test"
            command = [
                sys.executable,
                str(ROOT / "main.py"),
                "-f",
                str(ROOT / "tests" / "module" / "io.test.rv"),
                "--run",
                "--out",
                str(executable),
            ]
            if not sys.platform.startswith("win"):
                command.extend(["-l", "m"])
            result = subprocess.run(
                command,
                cwd=ROOT,
                input="a line longer than the initial buffer\n\ntail\n",
                capture_output=True,
                text=True,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout, "first:second:third:")


if __name__ == "__main__":
    unittest.main()
