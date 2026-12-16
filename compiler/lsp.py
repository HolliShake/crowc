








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

from compiler.ast import Ast, AstType
from compiler.module import decode_string, resolve_module_path
from compiler.parser import parse, parser
from compiler.source_file import SourceFile


_DIAGNOSTIC_HEADER = re.compile(
    r"^\[(?P<path>.*):(?P<line>\d+):(?P<column>\d+)\]::"
    r"(?P<severity>error|warning): (?P<message>.*)$"
)
_MEMBER_COMPLETION = re.compile(
    r"(?P<alias>[^\W\d]\w*|_\w*)\.(?P<prefix>(?:[^\W\d]\w*|_\w*)?)$",
    re.UNICODE,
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


def _codepoint_column(line: str, utf16_column: int) -> int:
    units = 0
    for index, character in enumerate(line):
        if units >= utf16_column:
            return index
        units += 2 if ord(character) > 0xFFFF else 1
    return len(line)


def _completion_alias(spec: str) -> str:
    alias = spec.replace("\\", "/").rsplit("/", 1)[-1].rsplit(":", 1)[-1]
    return alias[:-3] if alias.lower().endswith(".rv") else alias


def _completion_import_path(importer_path: str, spec: str) -> str:
    resolved = resolve_module_path(importer_path, spec)
    if ":" not in spec or Path(resolved).is_file():
        return resolved

    prefix, remainder = spec.split(":", 1)
    parts = [part for part in prefix.replace(".", "/").split("/") if part]
    parts.extend(part for part in remainder.split("/") if part)
    if not parts or parts[-1].lower().endswith(".rv"):
        relative_parts = parts
    else:
        relative_parts = [*parts[:-1], f"{parts[-1]}.rv"]
    roots = [Path(__file__).resolve().parent.parent, *Path(importer_path).parents]
    for root in roots:
        candidate = root.joinpath(*relative_parts)
        if candidate.is_file():
            return str(candidate)
    return resolved


def _completion_items(
    text: str, path: str, position: object
) -> list[dict[str, object]]:
    if not isinstance(position, dict):
        return []
    line_number = position.get("line")
    character = position.get("character")
    if (
        not isinstance(line_number, int)
        or isinstance(line_number, bool)
        or not isinstance(character, int)
        or isinstance(character, bool)
        or line_number < 0
        or character < 0
    ):
        return []

    lines = text.splitlines(keepends=True)
    if line_number >= len(lines):
        return []
    line = lines[line_number].rstrip("\r\n")
    column = _codepoint_column(line, character)
    match = _MEMBER_COMPLETION.search(line[:column])
    if match is None:
        return []

    line_start = sum(len(part) for part in lines[:line_number])
    cursor = line_start + column
    sanitized = text[: line_start + match.start()] + "0" + text[cursor:]
    source = SourceFile(path, sanitized)
    try:
        root = parse(parser(source))
    except SystemExit:
        return []

    alias = match.group("alias")
    imported_path: str | None = None
    declaration = root.a if root is not None else None
    while declaration is not None:
        actual = declaration
        if actual.ast_type == AstType.PUBLIC_MODIFIER:
            actual = actual.a
        if actual.ast_type == AstType.IMPORT_DECLARATION:
            spec = decode_string(actual.a.value)
            imported_alias = (
                actual.b.value if actual.b is not None else _completion_alias(spec)
            )
            if imported_alias == alias:
                imported_path = _completion_import_path(path, spec)
                break
        declaration = declaration.next

    if imported_path is None:
        return []
    try:
        imported_text = Path(imported_path).read_text(encoding="utf-8")
    except FileNotFoundError:
        return []
    imported_source = SourceFile(imported_path, imported_text)
    try:
        imported_root = parse(parser(imported_source))
    except SystemExit:
        return []

    prefix = match.group("prefix")
    items: list[dict[str, object]] = []
    declaration = imported_root.a if imported_root is not None else None
    while declaration is not None:
        if declaration.ast_type == AstType.PUBLIC_MODIFIER:
            exported = declaration.a
            kind = 0
            name: str | None = None
            detail = ""
            if exported.ast_type == AstType.FN_DECLARATION:
                kind, name, detail = 3, exported.a.value, f"fn {exported.a.value}"
            elif exported.ast_type == AstType.STRUCT_DECLARATION:
                kind, name, detail = 22, exported.a.value, f"struct {exported.a.value}"
            elif exported.ast_type == AstType.UNION_DECLARATION:
                kind, name, detail = 10, exported.a.value, f"union {exported.a.value}"
            elif exported.ast_type in (
                AstType.VAR_DECLARATION,
                AstType.CONST_DECLARATION,
            ):
                kind = 6
                initializer = exported.a
                while initializer is not None:
                    name = initializer.a.value
                    if name.startswith(prefix):
                        items.append(
                            {
                                "label": name,
                                "kind": kind,
                                "detail": f"variable {name}",
                                "sortText": name,
                            }
                        )
                    initializer = initializer.next
                declaration = declaration.next
                continue
            if name is not None and name.startswith(prefix):
                items.append(
                    {
                        "label": name,
                        "kind": kind,
                        "detail": detail,
                        "sortText": name,
                    }
                )
        declaration = declaration.next
    return items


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
                    "completionProvider": {"triggerCharacters": ["."]},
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
        if method == "textDocument/completion":
            text_document = params.get("textDocument")
            position = params.get("position")
            if (
                not isinstance(text_document, dict)
                or not isinstance(text_document.get("uri"), str)
                or not isinstance(position, dict)
            ):
                raise ValueError("textDocument and position are required")
            uri = text_document["uri"]
            document = self.documents.get(uri)
            if document is None:
                return {"isIncomplete": False, "items": []}
            return {
                "isIncomplete": False,
                "items": _completion_items(
                    document.text, _path_from_uri(uri), position
                ),
            }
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
