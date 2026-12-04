import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ExportVisibilityTests(unittest.TestCase):
    def transpile_source(self, source: str) -> subprocess.CompletedProcess[str]:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source_path = root / "program.rv"
            source_path.write_text(source)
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
            return result

    def assert_source_compile_error(self, source: str, message: str) -> None:
        result = self.transpile_source(source)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(message, result.stderr)

    def assert_private_member_is_rejected(self, access: str, message: str) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            library = root / "library"
            app = root / "app"
            library.mkdir()
            app.mkdir()

            (library / "shared.rv").write_text(
                """pub struct Item {
    hidden: i32;
    fn construct(): void { self.hidden = 1; }
    fn secret(): i32 { return self.hidden; }
}

pub fn create(): Item {
    return Item {};
}
"""
            )
            source_path = app / "shared.rv"
            source_path.write_text(
                f"""import "../library/shared" as library;

fn main(): i32 {{
    let item: library.Item = library.create();
    return {access};
}}
"""
            )
            output_path = root / "shared.c"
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
        self.assertIn(message, result.stderr)

    def test_private_field_is_rejected_for_same_named_modules(self) -> None:
        self.assert_private_member_is_rejected("item.hidden", "has no member 'hidden'")

    def test_private_method_is_rejected_for_same_named_modules(self) -> None:
        self.assert_private_member_is_rejected("item.secret()", "has no method 'secret'")

    def test_private_member_access_through_self_is_allowed(self) -> None:
        result = self.transpile_source(
            """struct Item {
    hidden: i32;

    fn secret(): i32 {
        return self.hidden;
    }

    pub fn reveal(): i32 {
        return self.secret();
    }
}

fn main(): i32 {
    let item: Item = Item {};
    return item.reveal();
}
"""
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_private_field_is_rejected_from_same_module_free_function(self) -> None:
        self.assert_source_compile_error(
            """struct Item {
    hidden: i32;
}

fn main(): i32 {
    let item: Item = Item {};
    return item.hidden;
}
""",
            "has no member 'hidden'",
        )

    def test_private_method_is_rejected_from_same_module_free_function(self) -> None:
        self.assert_source_compile_error(
            """struct Item {
    fn secret(): i32 { return 1; }
}

fn main(): i32 {
    let item: Item = Item {};
    return item.secret();
}
""",
            "has no method 'secret'",
        )

    def test_private_member_cannot_be_accessed_through_another_instance(self) -> None:
        self.assert_source_compile_error(
            """struct Item {
    hidden: i32;

    fn read_other(other: *Item): i32 {
        return other.hidden;
    }
}

fn main(): i32 {
    return 0;
}
""",
            "has no member 'hidden'",
        )

    def test_private_field_can_be_set_in_struct_literals_and_allocations(self) -> None:
        result = self.transpile_source(
            """struct Item {
    hidden: i32;
}

fn main(): i32 {
    let item: Item = Item { hidden = 1 };
    let allocated: *Item = new Item { hidden = 2 };
    return 0;
}
"""
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_private_free_method_does_not_fall_back_to_intrinsic(self) -> None:
        self.assert_source_compile_error(
            """struct Item {
    fn free(): void {}
}

fn main(): i32 {
    let item: Item = Item {};
    item.free();
    return 0;
}
""",
            "has no method 'free'",
        )


if __name__ == "__main__":
    unittest.main()
