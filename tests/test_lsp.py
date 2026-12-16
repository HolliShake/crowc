import io
import json
import tempfile
import unittest
from pathlib import Path

from compiler.lsp import Document, LanguageServer


class CompletionTests(unittest.TestCase):
    def test_completion_returns_public_imported_exports_for_default_alias(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "util.rv").write_text(
                "pub fn answer(): i32 { return 42; }\n"
                "pub struct Answer {}\n"
                "fn hidden(): i32 { return 0; }\n",
                encoding="utf-8",
            )
            uri = (root / "main.rv").as_uri()
            text = (
                'import "./util.rv";\n'
                "fn main(): i32 { return util.ans; }\n"
            )
            server = LanguageServer()
            server.documents[uri] = Document(text, 1)

            output = io.BytesIO()
            server._handle_message(
                {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "textDocument/completion",
                    "params": {
                        "textDocument": {"uri": uri},
                        "position": {
                            "line": 1,
                            "character": len("fn main(): i32 { return util.ans"),
                        },
                    },
                },
                output,
            )
            response_body = output.getvalue().split(b"\r\n\r\n", 1)[1]
            items = json.loads(response_body)["result"]["items"]

        self.assertEqual([item["label"] for item in items], ["answer"])

    def test_initialize_advertises_member_completion(self):
        result = LanguageServer()._dispatch("initialize", {}, io.BytesIO())
        self.assertEqual(
            result["capabilities"]["completionProvider"]["triggerCharacters"],
            ["."],
        )

    def test_completion_resolves_core_imports_from_the_repository(self):
        with tempfile.TemporaryDirectory() as directory:
            uri = (Path(directory) / "main.rv").as_uri()
            text = 'import "core:string" as string;\nfn main(): i32 { return string.; }\n'
            server = LanguageServer()
            server.documents[uri] = Document(text, 1)

            items = server._dispatch(
                "textDocument/completion",
                {
                    "textDocument": {"uri": uri},
                    "position": {
                        "line": 1,
                        "character": len("fn main(): i32 { return string."),
                    },
                },
                io.BytesIO(),
            )["items"]

        self.assertIn("string_equal", [item["label"] for item in items])


if __name__ == "__main__":
    unittest.main()
