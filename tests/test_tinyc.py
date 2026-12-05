import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from compiler.tinyc import TinyC


class TinyCRuntimeDiscoveryTests(unittest.TestCase):
    def test_frozen_executable_finds_runtime_after_bundle_is_copied(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            original_directory = Path(directory) / "release"
            original_directory.mkdir()
            executable = original_directory / "crowc"
            executable.touch()
            runtime = (
                original_directory / "third_party" / "tinycc-runtime"
            )
            runtime.mkdir(parents=True)
            library = runtime / "libtcc.so"
            library.touch()

            copied_directory = Path(directory) / "moved" / "release"
            copied_directory.parent.mkdir()
            shutil.copytree(original_directory, copied_directory)
            copied_executable = copied_directory / "crowc"
            copied_library = (
                copied_directory / "third_party" / "tinycc-runtime" / "libtcc.so"
            )

            with (
                patch("compiler.tinyc.sys.frozen", True, create=True),
                patch("compiler.tinyc.sys.executable", str(copied_executable)),
            ):
                self.assertEqual(TinyC._runtime_directory(), copied_library.parent)
                self.assertEqual(TinyC._find_library(), copied_library.resolve())


if __name__ == "__main__":
    unittest.main()
