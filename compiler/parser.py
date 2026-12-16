import re
import string
from typing import Callable, Literal, NoReturn, Optional

from compiler.ast import Ast, AstType, ast_binary, ast_block_statement, ast_break_statement, ast_continue_statement, ast_empty_statement, ast_postfix, ast_return_statement, ast_terminal, ast_member, ast_index, ast_call, ast_cast, ast_ternary, ast_array, ast_parenthesized, ast_expression_statement, ast_program, ast_unary, ast_variable_initializer, ast_variable_declaration, ast_function_declaration, ast_struct_declaration, ast_union_declaration, ast_public_modifier, ast_pointer_type, ast_array_type, ast_generic_type, ast_if_statement, ast_for_statement, ast_while_statement, ast_do_while_statement, ast_switch_statement, ast_switch_case, ast_import_statement, ast_include_statement, ast_c_function_proto, ast_struct_literal, ast_field_initializer, ast_new, ast_sizeof, ast_result_type
from compiler.error import raise_compile_error
from compiler.keyword import KEY_BREAK, KEY_CONTINUE, KEY_FALSE, KEY_FN, KEY_INCLUDE, KEY_LINK, KEY_STRUCT, KEY_UNION, KEY_PUB, KEY_VAR, KEY_LET, KEY_CONST, KEY_RETURN, KEY_NULL, KEY_TRUE, KEY_IF, KEY_ELSE, KEY_SWITCH, KEY_CASE, KEY_DEFAULT, KEY_FOR, KEY_WHILE, KEY_DO, KEY_IMPORT, KEY_AS, KEY_I8, KEY_I16, KEY_I32, KEY_I64, KEY_U8, KEY_U16, KEY_U32, KEY_U64, KEY_USIZE, KEY_F32, KEY_F64, KEY_BOOL, KEY_CHAR, KEY_STR, KEY_VOID, KEY_NEW, KEY_SIZEOF, is_keyword
from compiler.position import Position
from compiler.source_file import SourceFile
from compiler.token import Token, TokenType


#[private]
class Parser:
    """
    Parser state: a cursor over the source content plus a single token of lookahead.
    The content and its length are cached to avoid repeated attribute lookups.
    """

    __slots__ = (
        "source_file",
        "content",
        "length",
        "index",
        "position",
        "lookahead",
        "link_libraries",
        "module_name",
        "module_root_path",
    )

    def __init__(self, source_file: SourceFile):
        self.source_file:SourceFile = source_file
        self.content:str = source_file.content
        self.length:int = len(source_file.content)
        self.index:int = 0
        self.position:Position = Position(0, 0)
        self.lookahead:Token = None
        self.link_libraries: list[str] = []
        self.module_name: str | None = None
        self.module_root_path: str | None = None


# Longest operators first so that maximal munch works.
_OPERATORS = (
    "...", "<<=", ">>=", "==", "!=", "<=", ">=",
    "&&", "||", "->", "=>", "+=",
    "-=", "*=", "/=", "%=", "&=", "|=",
    "^=", "<<", ">>", "++", "--", "+",
    "-", "*", "/", "%", "=", "<",
    ">", "!", "&", "|", "^", "~",
    ".", ",", ";", ":", "?", "(",
    ")", "[", "]", "{", "}",
)

# Constant time operator lookup; maximal munch tries the longest slice first.
_OPERATOR_SET = frozenset(_OPERATORS)
_MAX_OPERATOR_LENGTH = max(len(op) for op in _OPERATORS)

_ESCAPES = frozenset({"n", "t", "r", "v", "f", "0", "\\", "'", '"'})

_HEX_DIGITS = frozenset("0123456789abcdefABCDEF")

# ASCII fast paths for the identifier checks; anything above 0x7f falls back to str.isidentifier().
_ASCII_IDENTIFIER_START = frozenset(string.ascii_letters + "_")
_ASCII_IDENTIFIER_PART = frozenset(string.ascii_letters + string.digits + "_")

# Pre-compiled runs let the scanners consume whole stretches of input in a single step.
_WHITESPACE_RUN = re.compile(r"[ \t\r\n\f\v]+")
_DIGIT_RUN = re.compile(r"[0-9_]*")

# Digits accepted after a radix prefix (0x / 0b / 0o), underscores are separators.
_RADIX_RUNS = {
    "x": re.compile(r"[0-9a-fA-F_]*"),
    "b": re.compile(r"[01_]*"),
    "o": re.compile(r"[0-7_]*"),
}

# Plain string content: everything except the closing quote, a backslash or a newline.
_STRING_RUNS = {
    '"': re.compile(r'[^"\\\n]*'),
    "'": re.compile(r"[^'\\\n]*"),
}

# Human readable token kinds for error messages.
_TOKEN_TYPE_NAMES: dict[TokenType, str] = {
    TokenType.IDN: "identifier",
    TokenType.STR: "string",
    TokenType.INT: "integer",
    TokenType.NUM: "number",
    TokenType.KEY: "keyword",
    TokenType.SYM: "symbol",
    TokenType.EOF: "end of file",
}


#[private]
def _is_identifier_start(rune: str) -> bool:
    if rune in _ASCII_IDENTIFIER_START:
        return True
    return rune > "\x7f" and len(rune) == 1 and rune.isidentifier()

#[private]
def _is_identifier_part(rune: str) -> bool:
    if rune in _ASCII_IDENTIFIER_PART:
        return True
    return rune > "\x7f" and len(rune) == 1 and ("a" + rune).isidentifier()

#[private]
def _is_numeric(rune: str) -> bool:
    # ASCII only: str.isdigit() would also accept characters such as '²'.
    # An empty rune (end of input) is never numeric.
    return len(rune) == 1 and "0" <= rune <= "9"


# ---------------------------------------------------------------------------
# Low level cursor helpers
# ---------------------------------------------------------------------------

#[private]
def _mark(p: Parser) -> Position:
    """Snapshot the current position (Position is mutable, so never share it)."""
    return Position(p.position.line, p.position.column)

#[private]
def _peek(p: Parser, offset: int = 0) -> str:
    """Return the rune at index + offset, or '' at end of input."""
    i = p.index + offset
    return p.content[i] if i < p.length else ""

#[private]
def _advance(p: Parser) -> str:
    """Consume one rune, keeping line / column in sync."""
    rune = p.content[p.index]
    p.index += 1
    if rune == '\n':
        p.position.line += 1
        p.position.column = 0
    else:
        p.position.column += 1
    return rune

#[private]
def _advance_to(p: Parser, end: int) -> None:
    """Consume everything up to (not including) `end` in one step, keeping line / column in sync."""
    if end <= p.index:
        return
    segment = p.content[p.index:end]
    newlines = segment.count('\n')
    if newlines:
        p.position.line += newlines
        p.position.column = len(segment) - segment.rfind('\n') - 1
    else:
        p.position.column += len(segment)
    p.index = end

#[private]
def _skip_trivia(p: Parser) -> None:
    """Skip whitespace, // line comments and /* block comments */."""
    while p.index < p.length:
        whitespace = _WHITESPACE_RUN.match(p.content, p.index)
        if whitespace is not None:
            _advance_to(p, whitespace.end())
            continue

        if p.content[p.index] != '/':
            break

        following = _peek(p, 1)
        if following == '/':
            end = p.content.find('\n', p.index)
            _advance_to(p, p.length if end < 0 else end)
        elif following == '*':
            start_position = _mark(p)
            end = p.content.find('*/', p.index + 2)
            if end < 0:
                raise_compile_error(p.source_file, "unterminated block comment", start_position)
            _advance_to(p, end + 2)  # includes the closing */
        else:
            break


# ---------------------------------------------------------------------------
# Token scanners
# ---------------------------------------------------------------------------

#[private]
def _next_identifier(p: Parser) -> Token:
    start_index = p.index
    start_position = _mark(p)
    end = start_index
    while end < p.length and _is_identifier_part(p.content[end]):
        end += 1
    _advance_to(p, end)
    value = p.content[start_index:end]
    if is_keyword(value):
        return Token(TokenType.KEY, value, start_position)
    return Token(TokenType.IDN, value, start_position)

#[private]
def _scan_digits(p: Parser) -> None:
    """Consume decimal digits and '_' separators."""
    _advance_to(p, _DIGIT_RUN.match(p.content, p.index).end())

#[private]
def _next_number(p: Parser) -> Token:
    start_index = p.index
    start_position = _mark(p)
    is_float = False

    prefix = _peek(p, 1).lower()
    if _peek(p) == '0' and prefix in _RADIX_RUNS:
        _advance_to(p, p.index + 2)
        digits_start = p.index
        _advance_to(p, _RADIX_RUNS[prefix].match(p.content, digits_start).end())
        if not p.content[digits_start:p.index].strip('_'):
            raise_compile_error(
                p.source_file,
                f"missing digits after '{p.content[start_index:digits_start]}' prefix",
                start_position,
            )
    else:
        _scan_digits(p)
        # fractional part: only if a digit follows the dot (so `1..2` and `1.foo` work)
        if _peek(p) == '.' and _is_numeric(_peek(p, 1)):
            is_float = True
            _advance(p)
            _scan_digits(p)
        # exponent
        if _peek(p) in ('e', 'E'):
            sign = 1 if _peek(p, 1) in ('+', '-') else 0
            if _is_numeric(_peek(p, 1 + sign)):
                is_float = True
                _advance_to(p, p.index + 1 + sign)
                _scan_digits(p)

    # A literal such as `12abc` or `0x1g` is malformed, not two adjacent tokens.
    if _is_identifier_part(_peek(p)):
        end = p.index
        while end < p.length and _is_identifier_part(p.content[end]):
            end += 1
        raise_compile_error(
            p.source_file,
            f"invalid numeric literal '{p.content[start_index:end]}'",
            start_position,
        )

    value = p.content[start_index:p.index]
    if value.endswith('_'):
        raise_compile_error(p.source_file, "numeric literal cannot end with an underscore", start_position)
    return Token(TokenType.NUM if is_float else TokenType.INT, value, start_position)

#[private]
def _next_string(p: Parser) -> Token:
    start_index = p.index
    start_position = _mark(p)
    quote = _advance(p)
    plain_run = _STRING_RUNS[quote]
    terminated = False

    while p.index < p.length:
        # Plain characters are consumed in one step; only the quote, a backslash
        # or a newline can stop the run.
        _advance_to(p, plain_run.match(p.content, p.index).end())
        if p.index >= p.length:
            break

        rune = p.content[p.index]
        if rune == '\\':
            escape_position = _mark(p)
            _advance(p)
            if p.index >= p.length or p.content[p.index] == '\n':
                break  # unterminated: reported below
            escaped = _advance(p)
            if escaped in ('u', 'U'):
                digits = 4 if escaped == 'u' else 8
                codepoint = 0
                for _ in range(digits):
                    digit = _peek(p)
                    if digit not in _HEX_DIGITS:
                        raise_compile_error(
                            p.source_file,
                            f"invalid unicode escape sequence, expected {digits} hexadecimal digits",
                            escape_position,
                        )
                    codepoint = codepoint * 16 + int(digit, 16)
                    _advance(p)
                if codepoint > 0x10FFFF or 0xD800 <= codepoint <= 0xDFFF:
                    raise_compile_error(
                        p.source_file,
                        "unicode escape is not a valid unicode scalar value",
                        escape_position,
                    )
            elif escaped not in _ESCAPES:
                raise_compile_error(
                    p.source_file,
                    f"invalid escape sequence '\\{escaped}'",
                    escape_position,
                )
        elif rune == quote:
            _advance(p)
            terminated = True
            break
        else:
            break  # newline: strings may not span lines, reported below

    if not terminated:
        raise_compile_error(p.source_file, "unterminated string literal", start_position)

    value = p.content[start_index:p.index]
    return Token(TokenType.STR, value, start_position)

#[private]
def _next_operator(p: Parser) -> Token:
    start_position = _mark(p)
    for size in range(min(_MAX_OPERATOR_LENGTH, p.length - p.index), 0, -1):
        op = p.content[p.index:p.index + size]
        if op in _OPERATOR_SET:
            _advance_to(p, p.index + size)  # operators never contain a newline
            return Token(TokenType.SYM, op, start_position)
    rune = _peek(p)
    raise_compile_error(p.source_file, f"unexpected character {rune!r}", start_position)

#[private]
def _next_token(p: Parser) -> Token:
    _skip_trivia(p)

    if p.index >= p.length:
        return Token(TokenType.EOF, "", _mark(p))

    rune = p.content[p.index]
    if _is_identifier_start(rune):
        return _next_identifier(p)
    if _is_numeric(rune):
        return _next_number(p)
    if rune in ('"', "'"):
        return _next_string(p)
    return _next_operator(p)

#[private]
def _tokenize(p: Parser) -> list[Token]:
    """Convenience: run the tokenizer to completion (EOF token included)."""
    tokens = []
    while True:
        token = _next_token(p)
        tokens.append(token)
        if token.ttype == TokenType.EOF:
            return tokens


# ---------------------------------------------------------------------------
# Parser helpers
# ---------------------------------------------------------------------------

#[private]
def _describe_token(token: Token) -> str:
    """Describe a token for error messages."""
    if token.ttype == TokenType.EOF:
        return "end of file"
    return f"'{token.value}'"

#[private]
def _raise_expected(p: Parser, what: str) -> NoReturn:
    """Report what was expected and what was found instead, at the offending token."""
    raise_compile_error(
        p.source_file,
        f"expected {what}, found {_describe_token(p.lookahead)}",
        p.lookahead.position,
    )

#[private]
def _check(p: Parser, expected: TokenType | str) -> bool:
    token = p.lookahead
    if isinstance(expected, TokenType):
        return token.ttype == expected
    return (
        token.value == expected and
        (token.ttype == TokenType.SYM or token.ttype == TokenType.KEY)
    )

#[private]
def _check_multiple(p: Parser, expected: tuple[TokenType | str, ...]) -> bool:
    for e in expected:
        if _check(p, e):
            return True
    return False

#[private]
def _consume(p: Parser) -> Token:
    """Return the current lookahead token and move on to the next one."""
    token = p.lookahead
    p.lookahead = _next_token(p)
    return token

#[private]
def _expect(p: Parser, expected: TokenType | str) -> None:
    if _check(p, expected):
        p.lookahead = _next_token(p)
        return
    # Report where the offending token starts, not where the scanner stopped.
    if isinstance(expected, TokenType):
        _raise_expected(p, _TOKEN_TYPE_NAMES.get(expected, expected.name.lower()))
    _raise_expected(p, f"'{expected}'")

_OPERATOR_AST_TYPES: dict[str, AstType] = {
    "*": AstType.BINMUL,
    "/": AstType.BINDIV,
    "%": AstType.BINMOD,
    "+": AstType.BINADD,
    "-": AstType.BINSUB,
    "<<": AstType.BINLSHFT,
    ">>": AstType.BINRSHFT,
    "<": AstType.BINLT,
    "<=": AstType.BINLTE,
    ">": AstType.BINGT,
    ">=": AstType.BINGTE,
    "==": AstType.BINEQ,
    "!=": AstType.BINNEQ,
    "&": AstType.BINAND,
    "|": AstType.BINOR,
    "^": AstType.BINXOR,
    "&&": AstType.LOGAND,
    "||": AstType.LOGOR,
    "=": AstType.ASSSIM,
    "*=": AstType.ASSMUL,
    "/=": AstType.ASSDIV,
    "%=": AstType.ASSMOD,
    "+=": AstType.ASSADD,
    "-=": AstType.ASSSUB,
    "<<=": AstType.ASSLSHFT,
    ">>=": AstType.ASSRSHFT,
    "&=": AstType.ASSAND,
    "|=": AstType.ASSOR,
    "^=": AstType.ASSXOR,
}

_UNARY_AST_TYPES: dict[str, AstType] = {
    "!": AstType.UNARYNOT,
    "+": AstType.UNARYPLUS,
    "++": AstType.UNARYPLUS2,
    "-": AstType.UNARYMINUS,
    "--": AstType.UNARYMINUS2,
    "&": AstType.UNARYADDRESS,
    "*": AstType.UNARYDEREFERENCE,
}

_UNARY_OPERATORS = tuple(_UNARY_AST_TYPES)

_POSTFIX_AST_TYPES: dict[str, AstType] = {
    "++": AstType.POSTINC,
    "--": AstType.POSTDEC,
}

_POSTFIX_OPERATORS = tuple(_POSTFIX_AST_TYPES)

_LITERAL_AST_TYPES: dict[TokenType, AstType] = {
    TokenType.INT: AstType.INT,
    TokenType.NUM: AstType.NUM,
}

_TYPE_AST_TYPES: dict[str, AstType] = {
    KEY_I8: AstType.SIGNED_INT,
    KEY_I16: AstType.SIGNED_INT,
    KEY_I32: AstType.SIGNED_INT,
    KEY_I64: AstType.SIGNED_INT,
    KEY_U8: AstType.UNSIGNED_INT,
    KEY_U16: AstType.UNSIGNED_INT,
    KEY_U32: AstType.UNSIGNED_INT,
    KEY_U64: AstType.UNSIGNED_INT,
    KEY_USIZE: AstType.UNSIGNED_INT,
    KEY_F32: AstType.FLOAT,
    KEY_F64: AstType.DOUBLE,
    KEY_BOOL: AstType.BOOL,
    KEY_CHAR: AstType.CHAR,
    KEY_STR: AstType.STR,
    KEY_VOID: AstType.VOID,
}

_DECLARATION_AST_TYPES: dict[str, AstType] = {
    KEY_VAR: AstType.VAR_DECLARATION,
    KEY_LET: AstType.LET_DECLARATION,
    KEY_CONST: AstType.CONST_DECLARATION,
}

#[private]
def _get_ast_type_by_opt(opt: str) -> AstType:
    if opt not in _OPERATOR_AST_TYPES:
        raise ValueError(f"unknown operator: {opt}")
    return _OPERATOR_AST_TYPES[opt]

#[private]
#[template]
def _parse_binary(
    p: Parser,
    operator: tuple[str, ...],
    left_callback: Callable[[Parser], Optional[Ast]],
    right_callback: Callable[[Parser], Optional[Ast]],
    assoc: Literal["ltr", "rtl"] = "ltr",
) -> Optional[Ast]:
    lhs = left_callback(p)
    if lhs is None:
        return None

    while _check_multiple(p, operator):
        opt = p.lookahead.value
        opt_position = p.lookahead.position
        _expect(p, opt)

        rhs = right_callback(p)
        if rhs is None:
            _raise_expected(p, f"expression after '{opt}'")

        lhs = ast_binary(
            _get_ast_type_by_opt(opt),
            opt_position,
            left=lhs,
            right=rhs
        )

        # Right associative operators recurse through right_callback, which has
        # already consumed the whole chain, so looping again would be redundant.
        if assoc == "rtl":
            break

    return lhs

#[private]
#[template]
def _parse_list(
    p: Parser,
    element_callback: Callable[[Parser], Optional[Ast]],
    delimiter: str | None = None,
    what: str = "element",
) -> Optional[Ast]:
    head: Optional[Ast] = None
    tail: Optional[Ast] = None
    expecting_element = False
    while True:
        item = element_callback(p)
        if item is None:
            if expecting_element:
                _raise_expected(p, f"{what} after '{delimiter}'")
            break
        if tail is None:
            head = item
        else:
            tail.next = item

        tail = item

        if delimiter is not None:
            if not _check(p, delimiter):
                break
            _expect(p, delimiter)
            expecting_element = True
    return head


#[private]
def _link_ast_nodes(nodes: list[Ast]) -> Ast | None:
    if not nodes:
        return None
    for current, following in zip(nodes, nodes[1:]):
        current.next = following
    nodes[-1].next = None
    return nodes[0]


# ---------------------------------------------------------------------------
# Expressions
# ---------------------------------------------------------------------------

#[private]
def _parse_identifier(p: Parser, optional: bool = False) -> Optional[Ast]:
    if not _check(p, TokenType.IDN):
        if optional:
            return None
        _raise_expected(p, "identifier")
    token = _consume(p)
    return ast_terminal(AstType.IDN, token.position, token.value)

#[private]
def _parse_string(p: Parser, optional: bool = False) -> Optional[Ast]:
    if not _check(p, TokenType.STR):
        if optional:
            return None
        _raise_expected(p, "string")
    token = _consume(p)
    return ast_terminal(AstType.STR, token.position, token.value)

#[private]
def _parse_terminal(p: Parser) -> Optional[Ast]:
    token = p.lookahead
    ttype = token.ttype

    if ttype == TokenType.IDN:
        return _parse_identifier(p)
    if ttype == TokenType.STR:
        return _parse_string(p)

    if ttype in _LITERAL_AST_TYPES:
        ast_type = _LITERAL_AST_TYPES[ttype]
    elif ttype == TokenType.KEY and (token.value == KEY_TRUE or token.value == KEY_FALSE):
        ast_type = AstType.BOOL
    elif ttype == TokenType.KEY and token.value == KEY_NULL:
        ast_type = AstType.NULL
    else:
        # Any other keyword (let, return, ...) is not an expression.
        return None

    _consume(p)
    return ast_terminal(ast_type, token.position, token.value)

#[private]
def _parse_primary(p: Parser) -> Optional[Ast]:
    if _check(p, "("):
        return _parse_parentheses(p)

    if _check(p, "["):
        return _parse_array(p)

    if _check(p, KEY_SIZEOF):
        pos = p.lookahead.position
        _expect(p, KEY_SIZEOF)
        _expect(p, "(")
        type_node = _parse_type(p)
        _expect(p, ")")
        return ast_sizeof(pos, type_node)

    if _check(p, KEY_NEW):
        return _parse_new(p)

    # A name directly followed by `{` starts a struct or union literal.
    if _check(p, TokenType.IDN):
        name = _parse_identifier(p)
        if _check(p, "."):
            _expect(p, ".")
            member = _parse_identifier(p, optional=False)
            name = ast_member(name, member)
            if _check(p, "<") and _generic_call_ahead(p):
                name.generic_arguments = _parse_generic_arguments(p)
        if _check(p, "<") and _generic_literal_ahead(p):
            name = _parse_generic_type(p, name)
        if _check(p, "{"):
            return _parse_struct_literal(p, name)
        return name

    return _parse_terminal(p)

#[private]
def _parse_new(p: Parser) -> Ast:
    """Parse `new Type { field = value, ... }`."""
    pos = p.lookahead.position
    _expect(p, KEY_NEW)
    type_name = _parse_named_type(p)
    return ast_new(pos, _parse_struct_literal(p, type_name))

#[private]
def _parse_struct_literal(p: Parser, type_name: Ast) -> Ast:
    """Parse the `{ field = value, ... }` that follows a type name.

    The list may be empty, and may end with a trailing comma.
    """
    names: set[str] = set()

    #[internal_helper]
    def _parse_field_initializer(p: Parser) -> Ast:
        name = _parse_identifier(p, optional=False)
        if name.value in names:
            raise_compile_error(
                p.source_file, f"duplicate field '{name.value}'", name.position
            )
        names.add(name.value)
        _expect(p, "=")
        value = _parse_expression(p, optional=False)
        return ast_field_initializer(name.position, name, value)

    _expect(p, "{")
    head: Optional[Ast] = None
    tail: Optional[Ast] = None

    # _parse_list is not used because it rejects a trailing delimiter.
    while not _check(p, "}"):
        field = _parse_field_initializer(p)
        if tail is None:
            head = field
        else:
            tail.next = field
        tail = field

        if not _check(p, ","):
            break
        _expect(p, ",")

    _expect(p, "}")
    return ast_struct_literal(type_name.position, type_name, head)

#[private]
def _parse_parentheses(p: Parser) -> Ast:
    pos = p.lookahead.position
    _expect(p, "(")
    expr = _parse_expression(p, optional=False)
    _expect(p, ")")
    return ast_parenthesized(pos, expr)

#[private]
def _parse_array(p: Parser) -> Ast:
    pos = p.lookahead.position
    _expect(p, "[")
    head = _parse_list(p, _parse_expression, delimiter=",", what="expression")
    _expect(p, "]")
    return ast_array(pos, head)

#[private]
def _parse_argument(p: Parser) -> Optional[Ast]:
    return _parse_expression(p, optional=True)

#[private]
def _parse_member_or_call(p: Parser) -> Optional[Ast]:
    node = _parse_primary(p)
    if node is None:
        return None

    while _check_multiple(p, expected=(".", "[", "(")):
        if _check(p, "."):
            _expect(p, ".")
            member = _parse_identifier(p, optional=False)
            node = ast_member(node, member)
            if _check(p, "<") and _generic_call_ahead(p):
                node.generic_arguments = _parse_generic_arguments(p)
        elif _check(p, "["):
            _expect(p, "[")
            index = _parse_expression(p, optional=False)
            _expect(p, "]")
            node = ast_index(node, index)
        elif _check(p, "("):
            _expect(p, "(")
            args = _parse_list(p, _parse_argument, delimiter=",", what="argument")
            _expect(p, ")")
            node = ast_call(node, args)

    return node

#[private]
def _parse_postfix(p: Parser) -> Optional[Ast]:
    node = _parse_member_or_call(p)
    if node is None:
        return None

    if _check_multiple(p, _POSTFIX_OPERATORS):
        opt = p.lookahead.value
        _expect(p, opt)
        node = ast_postfix(_POSTFIX_AST_TYPES[opt], node.position, node)

    return node

#[private]
def _parse_unary(p: Parser) -> Optional[Ast]:
    if _check_multiple(p, _UNARY_OPERATORS):
        opt = p.lookahead.value
        opt_position = p.lookahead.position
        _expect(p, opt)
        operand = _parse_unary(p)
        if operand is None:
            _raise_expected(p, f"operand after '{opt}'")
        node = ast_unary(_UNARY_AST_TYPES[opt], opt_position, operand)
    else:
        node = _parse_postfix(p)

    while node is not None and _check(p, KEY_AS):
        cast_position = p.lookahead.position
        _expect(p, KEY_AS)
        node = ast_cast(cast_position, node, _parse_type(p))

    return node

#[private]
def _parse_multiplicative(p: Parser) -> Optional[Ast]:
    return _parse_binary(
        p,
        operator=("*", "/", "%"),
        left_callback=_parse_unary,
        right_callback=_parse_unary,
        assoc="ltr"
    )

#[private]
def _parse_additive(p: Parser) -> Optional[Ast]:
    return _parse_binary(
        p,
        operator=("+", "-"),
        left_callback=_parse_multiplicative,
        right_callback=_parse_multiplicative,
        assoc="ltr"
    )

#[private]
def _parse_shift(p: Parser) -> Optional[Ast]:
    return _parse_binary(
        p,
        operator=("<<", ">>"),
        left_callback=_parse_additive,
        right_callback=_parse_additive,
        assoc="ltr"
    )

#[private]
def _parse_relational(p: Parser) -> Optional[Ast]:
    return _parse_binary(
        p,
        operator=("<", "<=", ">", ">="),
        left_callback=_parse_shift,
        right_callback=_parse_shift,
        assoc="ltr"
    )

#[private]
def _parse_equality(p: Parser) -> Optional[Ast]:
    return _parse_binary(
        p,
        operator=("==", "!="),
        left_callback=_parse_relational,
        right_callback=_parse_relational,
        assoc="ltr"
    )

#[private]
def _parse_bitwise_and(p: Parser) -> Optional[Ast]:
    return _parse_binary(
        p,
        operator=("&",),
        left_callback=_parse_equality,
        right_callback=_parse_equality,
        assoc="ltr"
    )

#[private]
def _parse_bitwise_xor(p: Parser) -> Optional[Ast]:
    return _parse_binary(
        p,
        operator=("^",),
        left_callback=_parse_bitwise_and,
        right_callback=_parse_bitwise_and,
        assoc="ltr"
    )

#[private]
def _parse_bitwise_or(p: Parser) -> Optional[Ast]:
    return _parse_binary(
        p,
        operator=("|",),
        left_callback=_parse_bitwise_xor,
        right_callback=_parse_bitwise_xor,
        assoc="ltr"
    )

#[private]
def _parse_logical_and(p: Parser) -> Optional[Ast]:
    return _parse_binary(
        p,
        operator=("&&",),
        left_callback=_parse_bitwise_or,
        right_callback=_parse_bitwise_or,
        assoc="ltr"
    )

#[private]
def _parse_logical_or(p: Parser) -> Optional[Ast]:
    return _parse_binary(
        p,
        operator=("||",),
        left_callback=_parse_logical_and,
        right_callback=_parse_logical_and,
        assoc="ltr"
    )

#[private]
def _parse_ternary(p: Parser) -> Optional[Ast]:
    condition = _parse_logical_or(p)
    if condition is None:
        return None
    if not _check(p, "?"):
        return condition

    position = p.lookahead.position
    _expect(p, "?")
    when_true = _parse_expression(p, optional=False)
    _expect(p, ":")
    when_false = _parse_ternary(p)
    if when_false is None:
        _raise_expected(p, "false expression after ':'")
    return ast_ternary(position, condition, when_true, when_false)


#[private]
def _parse_assignment(p: Parser) -> Optional[Ast]:
    return _parse_binary(
        p,
        operator=("=", "*=", "/=", "%=", "+=", "-=", "<<=", ">>=", "&=", "|=", "^="),
        left_callback=_parse_ternary,
        right_callback=_parse_assignment,
        assoc="rtl"
    )

#[private]
def _parse_expression(p: Parser, optional: bool = True) -> Optional[Ast]:
    node = _parse_assignment(p)
    if not optional and node is None:
        _raise_expected(p, "expression")
    return node

#[private]
def _parse_required_expression(p: Parser) -> Ast:
    return _parse_expression(p, optional=False)

#[private]
def _parse_type(p: Parser) -> Ast:
    #[internal_helper]
    def _basic_type(p: Parser) -> Ast:
        token = p.lookahead
        if token.ttype == TokenType.IDN:
            return _parse_named_type(p)
        if token.ttype == TokenType.KEY and token.value in _TYPE_AST_TYPES:
            _consume(p)
            return ast_terminal(_TYPE_AST_TYPES[token.value], token.position, token.value)

        _raise_expected(p, "type")


    if _check(p, KEY_CONST):
        _expect(p, KEY_CONST)

    if _check(p, "!"):
        position = p.lookahead.position
        _expect(p, "!")
        return ast_result_type(position, _parse_type(p))

    if _check(p, "*"):
        ptpos = p.lookahead.position
        depth = 0
        while _check(p, "*"):
            depth += 1
            _expect(p, "*")
        pointer_of_type = _basic_type(p)
        return ast_pointer_type(ptpos, depth, pointer_of_type)

    elif _check(p, "["):
        arpos = p.lookahead.position
        _expect(p, "[")
        const_size = _parse_expression(p, optional=False)
        _expect(p, "]")
        array_of_type = _parse_type(p)
        return ast_array_type(arpos, const_size, array_of_type)

    return _basic_type(p)


#[private]
def _parse_named_type(p: Parser) -> Ast:
    base = _parse_identifier(p, optional=False)
    if _check(p, "."):
        _expect(p, ".")
        base = ast_member(base, _parse_identifier(p, optional=False))
    if _check(p, "<"):
        return _parse_generic_type(p, base)
    return base

#[private]
def _parse_generic_arguments(p: Parser) -> Ast:
    _expect(p, "<")
    arguments: list[Ast] = [_parse_type(p)]
    while _check(p, ","):
        _expect(p, ",")
        arguments.append(_parse_type(p))
    _parse_generic_close(p)
    return _link_ast_nodes(arguments)

#[private]
def _parse_generic_parameters(p: Parser) -> Ast:
    _expect(p, "<")
    parameters: list[Ast] = []
    names: set[str] = set()
    while True:
        parameter = _parse_identifier(p, optional=False)
        if parameter.value in names:
            raise_compile_error(
                p.source_file,
                f"duplicate type parameter '{parameter.value}'",
                parameter.position,
            )
        names.add(parameter.value)
        parameters.append(parameter)
        if not _check(p, ","):
            break
        _expect(p, ",")
    _parse_generic_close(p)
    return _link_ast_nodes(parameters)


#[private]
def _parse_generic_close(p: Parser) -> None:
    if _check(p, ">"):
        _expect(p, ">")
        return
    if _check(p, ">>"):
        token = p.lookahead
        p.index -= 1
        p.position = Position(token.position.line, token.position.column + 1)
        p.lookahead = Token(TokenType.SYM, ">", token.position)
        _expect(p, ">")
        return
    _raise_expected(p, "'>'")


#[private]
def _parse_generic_type(p: Parser, base: Ast) -> Ast:
    pos = p.lookahead.position
    return ast_generic_type(pos, base, _parse_generic_arguments(p))

#[private]
def _generic_call_ahead(p: Parser) -> bool:
    """Distinguish `method<Args>(...)` from a comparison expression."""
    saved_index = p.index
    saved_position = Position(p.position.line, p.position.column)
    saved_lookahead = p.lookahead
    try:
        if not _check(p, "<"):
            return False
        _expect(p, "<")
        depth = 1
        while depth and p.lookahead.ttype != TokenType.EOF:
            token = _consume(p)
            if token.value == "<":
                depth += 1
            elif token.value == ">":
                depth -= 1
            elif token.value == ">>":
                depth -= 2
        return depth <= 0 and _check(p, "(")
    finally:
        p.index = saved_index
        p.position = saved_position
        p.lookahead = saved_lookahead


#[private]
def _generic_literal_ahead(p: Parser) -> bool:
    """Distinguish `Type<Args> {}` from a comparison expression."""
    saved_index = p.index
    saved_position = Position(p.position.line, p.position.column)
    saved_lookahead = p.lookahead
    try:
        if not _check(p, "<"):
            return False
        _expect(p, "<")
        depth = 1
        while depth and p.lookahead.ttype != TokenType.EOF:
            token = _consume(p)
            if token.value == "<":
                depth += 1
            elif token.value == ">":
                depth -= 1
            elif token.value == ">>":
                depth -= 2
        return depth <= 0 and _check(p, "{")
    finally:
        p.index = saved_index
        p.position = saved_position
        p.lookahead = saved_lookahead


# ---------------------------------------------------------------------------
# Statements
# ---------------------------------------------------------------------------

#[private]
def _parse_top_level_statement(p: Parser) -> Optional[Ast]:
    if _check(p, KEY_IMPORT):
        return _parse_import_statement(p)
    elif _check(p, KEY_INCLUDE):
        return _parse_include_statement(p)
    elif _check(p, KEY_PUB):
        modifier_position = p.lookahead.position
        _expect(p, KEY_PUB)
        if not _check_multiple(p, (KEY_STRUCT, KEY_UNION, KEY_FN, KEY_VAR, KEY_CONST)):
            _raise_expected(
                p,
                f"'{KEY_STRUCT}', '{KEY_UNION}', '{KEY_FN}', '{KEY_VAR}' or "
                f"'{KEY_CONST}' after '{KEY_PUB}'",
            )
        return ast_public_modifier(modifier_position, _parse_top_level_statement(p))
    elif _check(p, KEY_STRUCT):
        return _parse_struct_declaration(p)
    elif _check(p, KEY_UNION):
        return _parse_union_declaration(p)
    elif _check(p, KEY_FN):
        return _parse_function_declaration(p)
    elif _check(p, KEY_VAR) or _check(p, KEY_CONST):
        return _parse_variable_declaration(p, p.lookahead.value)

    # Any other statement, including `let`, blocks, `if` and loops.
    return _parse_block_level_statement(p)

#[private]
def _parse_import_statement(p: Parser) -> Ast:
    pos = p.lookahead.position
    _expect(p, KEY_IMPORT)
    module_name = _parse_string(p, optional=False)
    alias = None
    if _check(p, KEY_AS):
        _expect(p, KEY_AS)
        alias = _parse_identifier(p, optional=False)
    _expect(p, ";")
    return ast_import_statement(pos, module_name, alias)

#[private]
def _parse_include_statement(p: Parser) -> Ast:
    #[internal_helper]
    def _parse_function_parameter(p: Parser) -> Optional[Ast]:
        pos = p.lookahead.position
        if p.lookahead.value == "...":
            return None
        # optional: an absent name simply ends the (possibly empty) parameter list.
        name = _parse_identifier(p, optional=True)
        if name is None:
            return None
        _expect(p, ":")
        if _check(p, KEY_CONST):
            _expect(p, KEY_CONST)
        param_type = _parse_type(p)
        return ast_variable_initializer(pos, name, param_type, None)

    #[internal_helper]
    def _parse_variable_declaration(p: Parser, keyword: str) -> Ast:
        pos = p.lookahead.position
        _expect(p, keyword)

        ast_type = _DECLARATION_AST_TYPES[keyword]

        #[internal_helper]
        def parse_initializer(p: Parser) -> Ast:
            # Declarations always need at least one name, and a name after every ',',
            # so a missing identifier is an error here rather than the end of the list.
            initializer_pos = p.lookahead.position
            vname = _parse_identifier(p, optional=False)
            _expect(p, ":")
            vtype = _parse_type(p)
            return ast_variable_initializer(initializer_pos, vname, vtype, None)

        initializers = _parse_list(p, parse_initializer, delimiter=",", what="declaration")
        _expect(p, ";")
        return ast_variable_declaration(ast_type, pos, initializers)

    #[internal_helper]
    def _parse_c_function_proto(p: Parser) -> Ast:
        fnpos = p.lookahead.position
        _expect(p, KEY_FN)
        fnname = _parse_identifier(p, optional=False)
        _expect(p, "(")
        fn_param_head = _parse_function_parameter(p)
        fn_param_tail = fn_param_head
        while fn_param_tail is not None and _check(p, ","):
            _expect(p, ",")
            param = _parse_function_parameter(p)
            if param is None:
                break
            if fn_param_head is None:
                fn_param_head = param
            else:
                fn_param_tail.next = param
            fn_param_tail = param
        fnparam = fn_param_head
        variadict = p.lookahead.value == "..."
        if variadict:
            _expect(p, "...")
        _expect(p, ")")
        _expect(p, ":")
        return_type = _parse_type(p)
        c_alias = None
        if _check(p, KEY_AS):
            _expect(p, KEY_AS)
            c_alias = _parse_identifier(p, optional=False).value
        _expect(p, ";")
        return ast_c_function_proto(
            fnpos,
            fnname,
            fnparam,
            return_type,
            variadict,
            c_alias,
        )

    #[internal_helper]
    def _parse_include_body(p: Parser) -> Ast:
        if _check(p, KEY_VAR) or _check(p, KEY_CONST):
            return _parse_variable_declaration(p, p.lookahead.value)
        elif _check(p, KEY_FN):
            return _parse_c_function_proto(p)
        return None
   
    pos = p.lookahead.position
    _expect(p, KEY_INCLUDE)
    file_name = _parse_string(p, optional=False)
    link_library = None
    if _check(p, KEY_LINK):
        _expect(p, KEY_LINK)
        link_library = _parse_string(p, optional=False)
    _expect(p, "{")
    prototypes = _parse_list(p, _parse_include_body, what="C prototype") 
    _expect(p, "}")
    return ast_include_statement(pos, file_name, prototypes, link_library)

#[private]
def _parse_field_declaration(p: Parser, modifier_position: Optional[Position]) -> Ast:
    """Parse `name: type;` and wrap it in a public modifier when `pub` was seen."""
    field_pos = p.lookahead.position
    field_name = _parse_identifier(p, optional=False)
    _expect(p, ":")
    field_type = _parse_type(p)
    _expect(p, ";")
    field = ast_variable_initializer(field_pos, field_name, field_type, None)
    return ast_public_modifier(modifier_position, field) if modifier_position is not None else field

#[private]
def _parse_struct_declaration(p: Parser) -> Ast:
    #[internal_helper]
    def _parse_struct_field(p: Parser) -> Optional[Ast]:
        modifier_position = p.lookahead.position if _check(p, KEY_PUB) else None
        if modifier_position is not None:
            _expect(p, KEY_PUB)

        # Method
        if _check(p, KEY_FN):
            method = _parse_function_declaration(p, allow_generics=True)
            return ast_public_modifier(modifier_position, method) if modifier_position is not None else method

        # Field
        if _check(p, TokenType.IDN):
            return _parse_field_declaration(p, modifier_position)

        if modifier_position is not None:
            _raise_expected(p, f"field or method after '{KEY_PUB}'")
        return None

    pos = p.lookahead.position
    _expect(p, KEY_STRUCT)
    struct_sname = _parse_identifier(p, optional=False)
    type_parameters = None
    if _check(p, "<"):
        _expect(p, "<")
        parameters: list[Ast] = []
        names: set[str] = set()
        while True:
            parameter = _parse_identifier(p, optional=False)
            if parameter.value in names:
                raise_compile_error(
                    p.source_file,
                    f"duplicate type parameter '{parameter.value}'",
                    parameter.position,
                )
            names.add(parameter.value)
            parameters.append(parameter)
            if not _check(p, ","):
                break
            _expect(p, ",")
        _parse_generic_close(p)
        type_parameters = _link_ast_nodes(parameters)
    _expect(p, "{")
    struct_field = _parse_list(p, _parse_struct_field)
    _expect(p, "}")
    return ast_struct_declaration(
        pos, struct_sname, struct_field, type_parameters
    )

#[private]
def _parse_union_declaration(p: Parser) -> Ast:
    #[internal_helper]
    def _parse_union_field(p: Parser) -> Optional[Ast]:
        modifier_position = p.lookahead.position if _check(p, KEY_PUB) else None
        if modifier_position is not None:
            _expect(p, KEY_PUB)

        if _check(p, KEY_FN):
            raise_compile_error(p.source_file, "unions cannot declare methods", p.lookahead.position)

        # Field
        if _check(p, TokenType.IDN):
            return _parse_field_declaration(p, modifier_position)

        if modifier_position is not None:
            _raise_expected(p, f"field after '{KEY_PUB}'")
        return None

    pos = p.lookahead.position
    _expect(p, KEY_UNION)
    union_uname = _parse_identifier(p, optional=False)
    _expect(p, "{")
    union_field = _parse_list(p, _parse_union_field)
    _expect(p, "}")
    return ast_union_declaration(pos, union_uname, union_field)

#[private]
def _parse_function_declaration(
    p: Parser, allow_generics: bool = False
) -> Ast:
    pos = p.lookahead.position

    #[internal_helper]
    def _parse_function_parameter(p: Parser) -> Optional[Ast]:
        pos = p.lookahead.position
        # optional: an absent name simply ends the (possibly empty) parameter list.
        name = _parse_identifier(p, optional=True)
        if name is None:
            return None
        _expect(p, ":")
        param_type = _parse_type(p)
        return ast_variable_initializer(pos, name, param_type, None)

    _expect(p, KEY_FN)
    fname = _parse_identifier(p, optional=False)
    generic_parameters = None
    if allow_generics and _check(p, "<"):
        generic_parameters = _parse_generic_parameters(p)
    _expect(p, "(")
    params = _parse_list(p, _parse_function_parameter, delimiter=",", what="parameter")
    _expect(p, ")")
    _expect(p, ":")
    ret_type = _parse_type(p)
    _expect(p, "{")
    body = _parse_list(p, _parse_block_level_statement)
    _expect(p, "}")
    return ast_function_declaration(
        pos, fname, params, ret_type, body, generic_parameters
    )

#[private]
def _parse_variable_declaration(p: Parser, keyword: str) -> Ast:
    pos = p.lookahead.position
    _expect(p, keyword)

    ast_type = _DECLARATION_AST_TYPES[keyword]

    #[internal_helper]
    def parse_initializer(p: Parser) -> Ast:
        # Declarations always need at least one name, and a name after every ',',
        # so a missing identifier is an error here rather than the end of the list.
        initializer_pos = p.lookahead.position
        vname = _parse_identifier(p, optional=False)
        _expect(p, ":")
        vtype = _parse_type(p)
        value = None
        if _check(p, "="):
            _expect(p, "=")
            value = _parse_expression(p, optional=False)
        return ast_variable_initializer(initializer_pos, vname, vtype, value)

    initializers = _parse_list(p, parse_initializer, delimiter=",", what="declaration")
    _expect(p, ";")
    return ast_variable_declaration(ast_type, pos, initializers)

#[private]
def _parse_block_level_statement(p: Parser) -> Optional[Ast]:
    if _check(p, "{"):
        return _parse_block_statement(p)
    elif _check(p, KEY_LET) or _check(p, KEY_CONST):
        return _parse_variable_declaration(p, p.lookahead.value)
    elif _check(p, KEY_IF):
        return _parse_if_statement(p)
    elif _check(p, KEY_SWITCH):
        return _parse_switch_statement(p)
    elif _check(p, KEY_FOR):
        return _parse_for_statement(p)
    elif _check(p, KEY_WHILE):
        return _parse_while_statement(p)
    elif _check(p, KEY_DO):
        return _parse_do_while_statement(p)
    elif _check(p, KEY_CONTINUE):
        return _parse_continue_statement(p)
    elif _check(p, KEY_BREAK):
        return _parse_break_statement(p)
    elif _check(p, KEY_RETURN):
        return _parse_return_statement(p)

    return _parse_expression_statement(p)

#[private]
def _parse_block_statement(p: Parser) -> Ast:
    pos = p.lookahead.position
    _expect(p, "{")
    head = _parse_list(p, _parse_block_level_statement)
    _expect(p, "}")
    return ast_block_statement(pos, head)

#[private]
def _parse_if_statement(p: Parser) -> Ast:
    #[internal_helper]
    def _parse_if_branch(p: Parser) -> Optional[Ast]:
        if _check(p, ":"):
            _expect(p, ":")
            node = _parse_list(p, _parse_required_expression, delimiter=",", what="expression")
            _expect(p, ";")
            return node
        return _parse_block_level_statement(p)

    pos = p.lookahead.position
    _expect(p, KEY_IF)
    _expect(p, "(")
    condition = _parse_expression(p, optional=False)
    _expect(p, ")")
    then_branch = _parse_if_branch(p)
    if then_branch is None:
        _raise_expected(p, "statement after if condition")
    else_branch = None
    if _check(p, KEY_ELSE):
        _expect(p, KEY_ELSE)
        else_branch = _parse_if_branch(p)
        if else_branch is None:
            _raise_expected(p, "statement after else")
    return ast_if_statement(pos, condition, then_branch, else_branch)

#[private]
def _parse_switch_statement(p: Parser) -> Ast:
    pos = p.lookahead.position
    _expect(p, KEY_SWITCH)
    _expect(p, "(")
    expression = _parse_expression(p, optional=False)
    _expect(p, ")")
    _expect(p, "{")
    cases_head = None
    cases_tail = None
    default_case = None
    has_default = False
    while True:
        if _check(p, KEY_CASE):
            case_pos = p.lookahead.position
            _expect(p, KEY_CASE)
            case_expr = _parse_list(p, _parse_required_expression, delimiter=",", what="case expression")
            _expect(p, ":")
            case_body = _parse_list(p, _parse_block_level_statement)
            case_node = ast_switch_case(case_pos, case_expr, case_body)
            if cases_tail is None:
                cases_head = case_node
            else:
                cases_tail.next = case_node
            cases_tail = case_node
        elif _check(p, KEY_DEFAULT):
            if has_default:
                raise_compile_error(p.source_file, "duplicate default case", p.lookahead.position)
            _expect(p, KEY_DEFAULT)
            _expect(p, ":")
            default_case = _parse_list(p, _parse_block_level_statement)
            has_default = True
        else:
            if not _check(p, "}"):
                _raise_expected(p, f"'{KEY_CASE}', '{KEY_DEFAULT}' or '}}'")
            break
    _expect(p, "}")
    return ast_switch_statement(pos, expression, cases_head, default_case)

#[private]
def _parse_for_statement(p: Parser) -> Ast:
    #[internal_helper]
    def _parse_for_init(p: Parser) -> Optional[Ast]:
        if _check(p, KEY_VAR) or _check(p, KEY_LET) or _check(p, KEY_CONST):
            return _parse_variable_declaration(p, p.lookahead.value)
        expr = _parse_expression(p, optional=True)
        _expect(p, ";")
        return expr

    pos = p.lookahead.position
    _expect(p, KEY_FOR)
    _expect(p, "(")
    init = _parse_for_init(p)
    cond = _parse_expression(p, optional=True)
    _expect(p, ";")
    mutt = _parse_expression(p, optional=True)
    _expect(p, ")")
    body = _parse_block_level_statement(p)
    if body is None:
        _raise_expected(p, "statement after for clause")
    return ast_for_statement(pos, init, cond, mutt, body)

#[private]
def _parse_while_statement(p: Parser) -> Ast:
    pos = p.lookahead.position
    _expect(p, KEY_WHILE)
    _expect(p, "(")
    condition = _parse_expression(p, optional=False)
    _expect(p, ")")
    body = _parse_block_level_statement(p)
    if body is None:
        _raise_expected(p, "statement after while condition")
    return ast_while_statement(pos, condition, body)

#[private]
def _parse_do_while_statement(p: Parser) -> Ast:
    pos = p.lookahead.position
    _expect(p, KEY_DO)
    body = _parse_block_level_statement(p)
    if body is None:
        _raise_expected(p, "statement after do")
    _expect(p, KEY_WHILE)
    _expect(p, "(")
    condition = _parse_expression(p, optional=False)
    _expect(p, ")")
    _expect(p, ";")
    return ast_do_while_statement(pos, body, condition)

#[private]
def _parse_continue_statement(p: Parser) -> Ast:
    pos = p.lookahead.position
    _expect(p, KEY_CONTINUE)
    _expect(p, ";")
    return ast_continue_statement(pos)

#[private]
def _parse_break_statement(p: Parser) -> Ast:
    pos = p.lookahead.position
    _expect(p, KEY_BREAK)
    _expect(p, ";")
    return ast_break_statement(pos)

#[private]
def _parse_return_statement(p: Parser) -> Ast:
    pos = p.lookahead.position
    _expect(p, KEY_RETURN)
    expr = _parse_expression(p, optional=True)
    _expect(p, ";")
    return ast_return_statement(pos, expr)

#[private]
def _parse_expression_statement(p: Parser) -> Optional[Ast]:
    pos = p.lookahead.position
    if _check(p, ";"):
        while _check(p, ";"): _expect(p, ";")
        return ast_empty_statement(pos)

    expr = _parse_expression(p, optional=True)
    if expr is None:
        return None
    _expect(p, ";")
    return ast_expression_statement(pos, expr)

#[private]
def _parse_program(p: Parser) -> Ast:
    pos = Position(0, 0)
    head = _parse_list(p, _parse_top_level_statement)
    _expect(p, TokenType.EOF)
    return ast_program(pos, head)

#[public]
def parser(source_file: SourceFile) -> Parser:
    p = Parser(source_file)
    p.lookahead = _next_token(p)
    return p

#[public]
def parse(parser: Parser) -> Ast:
    return _parse_program(parser)