import io
import json
import unittest

from compiler.lsp import _parse_diagnostics, serve
from compiler.source_file import SourceFile


def _encode_message(message: dict[str, object]) -> bytes:
    body = json.dumps(message).encode("utf-8")
    return f"Content-Length: {len(body)}\r\n\r\n".encode("ascii") + body


def _decode_messages(stream: io.BytesIO) -> list[dict[str, object]]:
    messages = []
    stream.seek(0)
    while stream.tell() < len(stream.getvalue()):
        headers = {}
        while (line := stream.readline()) != b"\r\n":
            name, value = line.decode("ascii").split(":", 1)
            headers[name.lower()] = value.strip()
        length = int(headers["content-length"])
        messages.append(json.loads(stream.read(length)))
    return messages


class LanguageServerTests(unittest.TestCase):
    def test_parser_diagnostic_uses_utf16_columns(self) -> None:
        text = 'fn main(): i32 { return "😀" + ; }'
        diagnostics = _parse_diagnostics(SourceFile("/tmp/test.rv", text))

        self.assertEqual(len(diagnostics), 1)
        expected_column = len(text[:text.index(";")].encode("utf-16-le")) // 2
        self.assertEqual(
            diagnostics[0]["range"]["start"],
            {"line": 0, "character": expected_column},
        )

    def test_document_lifecycle_publishes_and_clears_diagnostics(self) -> None:
        uri = "file:///tmp/test.rv"
        messages = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
            {
                "jsonrpc": "2.0",
                "method": "textDocument/didOpen",
                "params": {
                    "textDocument": {
                        "uri": uri,
                        "version": 1,
                        "text": "fn main(): i32 { return 0; }",
                    }
                },
            },
            {
                "jsonrpc": "2.0",
                "method": "textDocument/didChange",
                "params": {
                    "textDocument": {"uri": uri, "version": 2},
                    "contentChanges": [{"text": "fn main(): i32 { return @; }"}],
                },
            },
            {
                "jsonrpc": "2.0",
                "method": "textDocument/didClose",
                "params": {"textDocument": {"uri": uri}},
            },
            {"jsonrpc": "2.0", "id": 2, "method": "shutdown", "params": {}},
            {"jsonrpc": "2.0", "method": "exit", "params": {}},
        ]
        input_stream = io.BytesIO(b"".join(map(_encode_message, messages)))
        output_stream = io.BytesIO()

        self.assertEqual(serve(input_stream, output_stream), 0)
        responses = _decode_messages(output_stream)

        self.assertEqual(responses[0]["id"], 1)
        self.assertEqual(responses[1]["params"]["diagnostics"], [])
        self.assertEqual(responses[2]["params"]["diagnostics"][0]["severity"], 1)
        self.assertEqual(
            responses[3]["params"],
            {"uri": uri, "diagnostics": []},
        )
        self.assertEqual(responses[4], {"jsonrpc": "2.0", "id": 2, "result": None})


if __name__ == "__main__":
    unittest.main()
