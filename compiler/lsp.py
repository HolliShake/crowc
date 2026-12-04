








from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass
from io import StringIO
from pathlib import Path
from typing import BinaryIO
from contextlib import redirect_stderr
from urllib.parse import urlsplit
from urllib.request import url2pathname

from compiler.parser import parse, parser
from compiler.source_file import SourceFile


_DIAGNOSTIC_HEADER = re.compile(
    r"^\[(?P<path>.*):(?P<line>\d+):(?P<column>\d+)\]::"
    r"(?P<severity>error|warning): (?P<message>.*)$"
)


@dataclass
class Document:
    text: str
    version: int | None


def _path_from_uri(uri: str) -> str:
    parsed = urlsplit(uri)
    if parsed.scheme != "file":
        return uri
    path = url2pathname(parsed.path)
    if parsed.netloc and parsed.netloc != "localhost":
        path = f"//{parsed.netloc}{path}"
    return str(Path(path))


def _utf16_column(line: str, column: int) -> int:
    return len(line[:column].encode("utf-16-le")) // 2


def _parse_diagnostics(source: SourceFile) -> list[dict[str, object]]:
    error_output = StringIO()
    try:
        with redirect_stderr(error_output):
            parse(parser(source))
    except SystemExit as error:
        if error.code not in (1, None):
            raise
        header = error_output.getvalue().splitlines()
        match = _DIAGNOSTIC_HEADER.match(header[0]) if header else None
        if match is None:
            raise RuntimeError(
                f"compiler failed without a recognizable diagnostic: "
                f"{error_output.getvalue()}"
            ) from error

        line_index = int(match.group("line")) - 1
        line_index = min(max(line_index, 0), max(0, source.content.count("\n")))
        lines = source.content.split("\n")
        line = lines[line_index]
        codepoint_column = min(max(int(match.group("column")) - 1, 0), len(line))
        start_column = _utf16_column(line, codepoint_column)
        end_column = start_column
        if codepoint_column < len(line):
            end_column += _utf16_column(line[codepoint_column:codepoint_column + 1], 1)

        return [
            {
                "range": {
                    "start": {"line": line_index, "character": start_column},
                    "end": {"line": line_index, "character": end_column},
                },
                "severity": 1 if match.group("severity") == "error" else 2,
                "source": "crowc",
                "message": match.group("message"),
            }
        ]
    return []


class LanguageServer:
    def __init__(self) -> None:
        self.documents: dict[str, Document] = {}
        self.shutdown_requested = False
        self.exit_requested = False

    def _send(self, message: dict[str, object], output: BinaryIO) -> None:
        body = json.dumps(message, ensure_ascii=False).encode("utf-8")
        output.write(f"Content-Length: {len(body)}\r\n\r\n".encode("ascii"))
        output.write(body)
        output.flush()

    def _send_result(
        self, request_id: object, result: object, output: BinaryIO
    ) -> None:
        self._send(
            {"jsonrpc": "2.0", "id": request_id, "result": result},
            output,
        )

    def _send_error(
        self,
        request_id: object,
        code: int,
        message: str,
        output: BinaryIO,
    ) -> None:
        self._send(
            {
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {"code": code, "message": message},
            },
            output,
        )

    def _publish_diagnostics(self, uri: str, output: BinaryIO) -> None:
        document = self.documents[uri]
        source = SourceFile(_path_from_uri(uri), document.text)
        params: dict[str, object] = {
            "uri": uri,
            "diagnostics": _parse_diagnostics(source),
        }
        if document.version is not None:
            params["version"] = document.version
        self._send(
            {
                "jsonrpc": "2.0",
                "method": "textDocument/publishDiagnostics",
                "params": params,
            },
            output,
        )

    def _dispatch(
        self, method: str, params: dict[str, object], output: BinaryIO
    ) -> object:
        if method == "initialize":
            return {
                "capabilities": {
                    "positionEncoding": "utf-16",
                    "textDocumentSync": 1,
                },
                "serverInfo": {"name": "crowc", "version": "0.1.0"},
            }
        if method == "shutdown":
            self.shutdown_requested = True
            return None
        if method == "exit":
            self.exit_requested = True
            return None
        if method == "textDocument/didOpen":
            text_document = params.get("textDocument")
            if not isinstance(text_document, dict):
                raise ValueError("textDocument must be an object")
            uri = text_document.get("uri")
            text = text_document.get("text")
            version = text_document.get("version")
            if not isinstance(uri, str) or not isinstance(text, str):
                raise ValueError("textDocument requires string uri and text")
            if version is not None and not isinstance(version, int):
                raise ValueError("textDocument version must be an integer")
            self.documents[uri] = Document(text, version)
            self._publish_diagnostics(uri, output)
            return None
        if method == "textDocument/didChange":
            text_document = params.get("textDocument")
            changes = params.get("contentChanges")
            if not isinstance(text_document, dict) or not isinstance(changes, list):
                raise ValueError("textDocument and contentChanges are required")
            uri = text_document.get("uri")
            version = text_document.get("version")
            if not isinstance(uri, str) or not isinstance(version, int):
                raise ValueError("textDocument requires string uri and integer version")
            document = self.documents.get(uri)
            if document is None:
                return None
            if document.version is not None and version < document.version:
                return None
            text = document.text
            for change in changes:
                if not isinstance(change, dict) or not isinstance(change.get("text"), str):
                    raise ValueError("each content change requires string text")
                text = change["text"]
            if changes:
                document.text = text
                document.version = version
                self._publish_diagnostics(uri, output)
            return None
        if method == "textDocument/didClose":
            text_document = params.get("textDocument")
            if not isinstance(text_document, dict) or not isinstance(
                text_document.get("uri"), str
            ):
                raise ValueError("textDocument requires a string uri")
            uri = text_document["uri"]
            self.documents.pop(uri, None)
            self._send(
                {
                    "jsonrpc": "2.0",
                    "method": "textDocument/publishDiagnostics",
                    "params": {"uri": uri, "diagnostics": []},
                },
                output,
            )
            return None
        if method in ("initialized", "textDocument/didSave"):
            return None
        raise LookupError(f"method not found: {method}")

    def _handle_message(self, message: object, output: BinaryIO) -> None:
        if (
            not isinstance(message, dict)
            or message.get("jsonrpc") != "2.0"
            or not isinstance(message.get("method"), str)
        ):
            self._send_error(None, -32600, "Invalid Request", output)
            return

        request_id = message.get("id")
        is_request = "id" in message
        params = message.get("params", {})
        if not isinstance(params, dict):
            if is_request:
                self._send_error(request_id, -32602, "Invalid params", output)
            return
        try:
            result = self._dispatch(message["method"], params, output)
        except ValueError as error:
            if is_request:
                self._send_error(request_id, -32602, str(error), output)
            else:
                print(f"invalid LSP notification: {error}", file=sys.stderr)
            return
        except LookupError as error:
            if is_request:
                self._send_error(request_id, -32601, str(error), output)
            return

        if is_request:
            self._send_result(request_id, result, output)


def _read_message(input_stream: BinaryIO) -> object | None:
    headers: dict[str, str] = {}
    while True:
        line = input_stream.readline()
        if not line:
            if not headers:
                return None
            raise ValueError("unexpected end of LSP message headers")
        if line in (b"\r\n", b"\n"):
            break
        try:
            name, value = line.decode("ascii").split(":", 1)
        except (UnicodeDecodeError, ValueError) as error:
            raise ValueError("invalid LSP message header") from error
        headers[name.strip().lower()] = value.strip()

    try:
        content_length = int(headers["content-length"])
    except (KeyError, ValueError) as error:
        raise ValueError("missing or invalid Content-Length header") from error
    if content_length < 0:
        raise ValueError("Content-Length cannot be negative")
    body = input_stream.read(content_length)
    if len(body) != content_length:
        raise ValueError("incomplete LSP message body")
    return json.loads(body.decode("utf-8"))


def serve(input_stream: BinaryIO, output_stream: BinaryIO) -> int:
    server = LanguageServer()
    while not server.exit_requested:
        try:
            message = _read_message(input_stream)
        except (ValueError, UnicodeDecodeError, json.JSONDecodeError) as error:
            print(f"invalid LSP message: {error}", file=sys.stderr)
            return 1
        if message is None:
            break
        server._handle_message(message, output_stream)
    return 0 if server.shutdown_requested else 1


def main() -> int:
    return serve(sys.stdin.buffer, sys.stdout.buffer)


if __name__ == "__main__":
    raise SystemExit(main())
