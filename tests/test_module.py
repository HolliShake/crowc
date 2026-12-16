import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from compiler.cgen import generate
from compiler.module import (
    ModuleGraph,
    module_name_from_path_relative_to,
    module_name_from_spec,
)
from compiler.parser import parser
from compiler.source_file import SourceFile


class ModuleNameTests(unittest.TestCase):
    def test_module_names_include_import_path_components(self):
        self.assertEqual(module_name_from_spec("core:string"), "core_string")
        self.assertEqual(module_name_from_spec("core:c/string"), "core_c_string")
        self.assertEqual(module_name_from_spec("./util/file.rv"), "util_file")

    def test_relative_module_name_uses_shared_root_not_absolute_path(self):
        self.assertEqual(
            module_name_from_path_relative_to(
                "/project/bootstrap/ast.rv", "/project/tests/main.rv"
            ),
            "bootstrap_ast",
        )

    def test_modules_with_same_stem_get_distinct_names(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "main.rv").write_text("", encoding="utf-8")
            string_module = root / "core" / "string.rv"
            c_string_module = root / "core" / "c" / "string.rv"
            string_module.parent.mkdir(parents=True)
            c_string_module.parent.mkdir(parents=True)
            source = "pub fn value(): i32 { return 1; }\n"
            string_module.write_text(source, encoding="utf-8")
            c_string_module.write_text(source, encoding="utf-8")

            graph = ModuleGraph(SourceFile(str(root / "main.rv"), ""))
            string = graph.resolve(str(root / "main.rv"), "./core/string.rv")
            c_string = graph.resolve(str(root / "main.rv"), "./core/c/string.rv")

        self.assertEqual(string.module_name, "core_string")
        self.assertEqual(c_string.module_name, "core_c_string")

    def test_initializers_use_module_names_when_import_aliases_repeat(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "core").mkdir()
            (root / "core" / "gpa.rv").write_text(
                "pub struct GeneralPurposeAllocator {}\n"
                "pub var runtime_allocator: *GeneralPurposeAllocator = null;\n",
                encoding="utf-8",
            )
            (root / "a").mkdir()
            (root / "b").mkdir()
            (root / "a" / "module.rv").write_text(
                'import "./string.rv";\n', encoding="utf-8"
            )
            (root / "b" / "module.rv").write_text(
                'import "./string.rv";\n', encoding="utf-8"
            )
            (root / "a" / "string.rv").write_text("", encoding="utf-8")
            (root / "b" / "string.rv").write_text("", encoding="utf-8")
            source = (
                'import "./a/module.rv" as a;\n'
                'import "./b/module.rv" as b;\n'
                "fn main(): i32 { return 0; }\n"
            )
            main_path = root / "main.rv"
            main_path.write_text(source, encoding="utf-8")

            with patch(
                "compiler.module.executable_directories",
                return_value=[directory],
            ):
                generated = generate(
                    parser(SourceFile(str(main_path), source))
                )

        self.assertIn("void a_string_initializer(void)", generated)
        self.assertIn("void b_string_initializer(void)", generated)
        self.assertNotIn("void string_initializer(void)", generated)


if __name__ == "__main__":
    unittest.main()
