import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class StructHelperValidationTests(unittest.TestCase):
    def transpile(self, source: str) -> tuple[subprocess.CompletedProcess[str], str]:
        with tempfile.TemporaryDirectory() as directory:
            source_path = Path(directory) / "helper_probe.rv"
            output_path = Path(directory) / "helper_probe.c"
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
            generated = output_path.read_text() if output_path.exists() else ""
            return result, generated

    def assert_compile_error(self, declaration: str) -> None:
        result, _ = self.transpile(
            f"""struct Item {{
    value: i32;
    {declaration}
}}

fn main(): i32 {{
    return 0;
}}
"""
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("must take no parameters and return void", result.stderr)

    def test_construct_rejects_parameters(self) -> None:
        self.assert_compile_error("fn construct(value: i32): void {}")

    def test_construct_rejects_non_void_return(self) -> None:
        self.assert_compile_error("fn construct(): i32 { return 0; }")

    def test_construct_cannot_be_public(self) -> None:
        result, _ = self.transpile(
            """struct Item {
    pub fn construct(): void {}
}

fn main(): i32 {
    return 0;
}
"""
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("'construct' method cannot be public", result.stderr)

    def test_construct_without_parameters_and_void_return_is_accepted(self) -> None:
        result, _ = self.transpile(
            """struct Item {
                pub value: i32;
    fn construct(): void {
        self.value = 1;
    }
}

fn main(): i32 {
    let item: Item = Item {};
    return item.value - 1;
}
"""
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_free_rejects_parameters(self) -> None:
        self.assert_compile_error("fn free(value: i32): void {}")

    def test_free_rejects_non_void_return(self) -> None:
        self.assert_compile_error("fn free(): i32 { return 0; }")

    def test_custom_free_replaces_default_and_is_callable(self) -> None:
        result, generated = self.transpile(
            """struct Item {
                pub value: i32;
                pub fn free(): void {
        self.value = 0;
    }
}

fn main(): i32 {
    let item: Item = Item { value = 1 };
    item.free();
    return 0;
}
"""
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        definitions = re.findall(
            r"void helper_probe_Item_free\([^;]*\) \{", generated
        )
        self.assertEqual(len(definitions), 1)
        self.assertIn("self->value = 0;", generated)

    def test_default_free_is_available_for_structs_and_unions(self) -> None:
        result, _ = self.transpile(
            """struct Item {
    pub value: i32;
}

union Value {
    pub integer: i32;
}

fn main(): i32 {
    let item: Item = Item { value = 1 };
    let value: Value = Value { integer = 2 };
    item.free();
    value.free();
    return 0;
}
"""
        )
        self.assertEqual(result.returncode, 0, result.stderr)
