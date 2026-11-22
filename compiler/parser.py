from typing import Callable, Literal, Optional

from compiler.ast import Ast, AstType, ast_binary, ast_terminal
from compiler.error import raise_compile_error
from compiler.keyword import KEY_FALSE, KEY_NULL, KEY_TRUE, is_keyword
from compiler.position import Position
from compiler.source_file import SourceFile
from compiler.token import Token, TokenType


#[private]
class _parser:
    """
    """

    def __init__(self, source_file: SourceFile):
        self.source_file:SourceFile = source_file
        self.next_rune:str = None
        self.index:int = 0
        self.position:Position = Position(0, 0)
        self.lookahead:Token = None


# Longest operators first so that maximal munch works.
_OPERATORS = (
    "<<=", ">>=", "==", "!=", "<=", ">=",
    "&&", "||", "->", "=>", "::", "+=",
    "-=", "*=", "/=", "%=", "&=", "|=",
    "^=", "<<", ">>", "+", "-", "*",
    "/", "%", "=", "<", ">", "!",
    "&", "|", "^", "~", ".", ",",
    ";", ":", "?", "(", ")", "[",
    "]", "{", "}",
)

_ESCAPES = {"n", "t", "r", "0", "\\", "'", '"'}


#[private]
def _is_identifier_start(rune: str) -> bool:
    return len(rune) == 1 and rune.isidentifier()

#[private]
def _is_identifier_part(rune: str) -> bool:
    return len(rune) == 1 and ("a" + rune).isidentifier()

#[private]
def _is_numeric(rune: str) -> bool:
    return rune.isdigit()

#[private]
def _is_whitespace(rune: str) -> bool:
    return rune in " \t\r\n\f\v"


# ---------------------------------------------------------------------------
# Low level cursor helpers
# ---------------------------------------------------------------------------

#[private]
def _peek(p: _parser, offset: int = 0) -> str:
    """Return the rune at index + offset, or '' at end of input."""
    i = p.index + offset
    return p.source_file.content[i] if i < len(p.source_file.content) else ""

#[private]
def _advance(p: _parser) -> str:
    """Consume one rune, keeping line / column in sync."""
    rune = p.source_file.content[p.index]
    p.index += 1
    if rune == '\n':
        p.position.line += 1
        p.position.column = 0
    else:
        p.position.column += 1
    return rune

#[private]
def _skip_trivia(p: _parser) -> None:
    """Skip whitespace, // line comments and /* block comments */."""
    while p.index < len(p.source_file.content):
        rune = _peek(p)
        if _is_whitespace(rune):
            _advance(p)
        elif rune == '/' and _peek(p, 1) == '/':
            while p.index < len(p.source_file.content) and _peek(p) != '\n':
                _advance(p)
        elif rune == '/' and _peek(p, 1) == '*':
            _advance(p)
            _advance(p)
            while p.index < len(p.source_file.content) and not (_peek(p) == '*' and _peek(p, 1) == '/'):
                _advance(p)
            if p.index < len(p.source_file.content):  # consume closing */
                _advance(p)
                _advance(p)
        else:
            break


# ---------------------------------------------------------------------------
# Token scanners
# ---------------------------------------------------------------------------

#[private]
def _next_identifier(p: _parser) -> Token:
    start_index = p.index
    start_position = Position(p.position.line, p.position.column)
    while p.index < len(p.source_file.content) and _is_identifier_part(p.source_file.content[p.index]):
        _advance(p)
    value = p.source_file.content[start_index:p.index]
    if is_keyword(value):
        return Token(TokenType.KEY, value, start_position)
    return Token(TokenType.IDN, value, start_position)

#[private]
def _next_number(p: _parser) -> Token:
    start_index = p.index
    start_position = Position(p.position.line, p.position.column)
    is_float = False

    if _peek(p) == '0' and _peek(p, 1) in ('x', 'X', 'b', 'B', 'o', 'O'):
        _advance(p)
        _advance(p)
        while _is_identifier_part(_peek(p)):  # hex digits, underscores
            _advance(p)
    else:
        while _is_numeric(_peek(p)) or _peek(p) == '_':
            _advance(p)
        # fractional part: only if a digit follows the dot (so `1..2` and `1.foo` work)
        if _peek(p) == '.' and _is_numeric(_peek(p, 1)):
            is_float = True
            _advance(p)
            while _is_numeric(_peek(p)) or _peek(p) == '_':
                _advance(p)
        # exponent
        if _peek(p) in ('e', 'E'):
            sign = 1 if _peek(p, 1) in ('+', '-') else 0
            if _is_numeric(_peek(p, 1 + sign)):
                is_float = True
                for _ in range(1 + sign):
                    _advance(p)
                while _is_numeric(_peek(p)) or _peek(p) == '_':
                    _advance(p)

    value = p.source_file.content[start_index:p.index]
    return Token(TokenType.NUM if is_float else TokenType.INT, value, start_position)

#[private]
def _next_string(p: _parser) -> Token:
    start_index = p.index
    start_position = Position(p.position.line, p.position.column)
    quote = _advance(p)
    terminated = False

    while p.index < len(p.source_file.content):
        rune = _peek(p)
        if rune == '\\':
            escape_position = Position(p.position.line, p.position.column)
            _advance(p)
            if p.index < len(p.source_file.content):
                escaped = _advance(p)
                if escaped in ('u', 'U'):
                    digits = 4 if escaped == 'u' else 8
                    codepoint = 0
                    for _ in range(digits):
                        digit = _peek(p)
                        if not digit or digit not in "0123456789abcdefABCDEF":
                            raise_compile_error(
                                p.source_file,
                                "Invalid Unicode escape sequence",
                                escape_position,
                            )
                        codepoint = codepoint * 16 + int(digit, 16)
                        _advance(p)
                    if escaped == 'U' and codepoint > 0x10FFFF:
                        raise_compile_error(
                            p.source_file,
                            "Unicode escape is outside the valid code point range",
                            escape_position,
                        )
        elif rune == quote:
            _advance(p)
            terminated = True
            break
        elif rune == '\n':
            break  # unterminated: strings may not span lines
        else:
            _advance(p)

    if not terminated:
        raise_compile_error(p.source_file, "Unterminated string literal", start_position)

    value = p.source_file.content[start_index:p.index]
    return Token(TokenType.STR, value, start_position)

#[private]
def _next_operator(p: _parser) -> Token:
    start_position = Position(p.position.line, p.position.column)
    for op in _OPERATORS:
        if p.source_file.content.startswith(op, p.index):
            for _ in op:
                _advance(p)
            return Token(TokenType.SYM, op, start_position)
    rune = _peek(p)
    raise_compile_error(p.source_file, f"Unexpected character {rune!r}", start_position)

#[private]
def _next_token(p: _parser) -> Token:
    _skip_trivia(p)

    if p.index >= len(p.source_file.content):
        return Token(TokenType.EOF, "", Position(p.position.line, p.position.column))

    rune = _peek(p)
    if _is_identifier_start(rune):
        return _next_identifier(p)
    if _is_numeric(rune):
        return _next_number(p)
    if rune in ('"', "'"):
        return _next_string(p)
    return _next_operator(p)

#[private]
def _tokenize(p: _parser) -> list:
    """Convenience: run the tokenizer to completion (EOF token included)."""
    tokens = []
    while True:
        token = _next_token(p)
        tokens.append(token)
        if token.ttype == TokenType.EOF:
            return tokens


#[private]
def _check(p: _parser, expected: TokenType | str) -> bool:
    if isinstance(expected, TokenType):
        return p.lookahead.ttype == expected
    return (
        p.lookahead.value == expected and
        (p.lookahead.ttype == TokenType.SYM or p.lookahead.ttype == TokenType.KEY)
    )

def _check_multiple(p: _parser, expected: list[TokenType | str]) -> bool:
    return any(_check(p, e) for e in expected)

#[private]
def _expect(p: _parser, expected: TokenType | str):
    if _check(p, expected):
        p.lookahead = _next_token(p)
        return
    raise_compile_error(p.source_file, f"Expected {expected}", p.position)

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

#[private]
def _get_ast_type_by_opt(opt: str) -> AstType:
    if opt not in _OPERATOR_AST_TYPES:
        raise ValueError(f"Unknown operator: {opt}")
    return _OPERATOR_AST_TYPES[opt]

#[private]
#[template]
def _parse_binary(
    p: _parser,
    operator: tuple[str],
    left_callback: Callable[[_parser], Optional[Ast]],
    right_callback: Callable[[_parser], Optional[Ast]],
    assoc: Literal["ltr", "rtl"] = "ltr",
) -> Optional[Ast]:
    lhs = left_callback(p)
    if lhs is None:
        return None

    while _check_multiple(p, operator):
        opt = p.lookahead.value
        _expect(p, opt)

        rhs = right_callback(p)
        if rhs is None:
            raise_compile_error(p.source_file, f"missing right-hand operand after {opt}", p.position)

        lhs = ast_binary(
            _get_ast_type_by_opt(opt),
            p.position,
            left=lhs,
            right=rhs
        )

    return lhs
    

#[private]
def _parse_terminal(p: _parser) -> Ast:
    node = None
    if _check(p, TokenType.IDN):
        node = ast_terminal(AstType.IDN, p.position, p.lookahead.value)
        _expect(p, TokenType.IDN)
    elif _check(p, TokenType.INT):
        node = ast_terminal(AstType.INT, p.position, p.lookahead.value)
        _expect(p, TokenType.INT)
    elif _check(p, TokenType.NUM):
        node = ast_terminal(AstType.NUM, p.position, p.lookahead.value)
        _expect(p, TokenType.NUM)
    elif _check(p, TokenType.STR):
        node = ast_terminal(AstType.STR, p.position, p.lookahead.value)
        _expect(p, TokenType.STR)
    elif _check(p, TokenType.KEY):
        if p.lookahead.value == KEY_TRUE or p.lookahead.value == KEY_FALSE:
            node = ast_terminal(AstType.BOOL, p.position, p.lookahead.value)
            _expect(p, TokenType.KEY)
        elif p.lookahead.value == KEY_NULL:
            node = ast_terminal(AstType.NULL, p.position, p.lookahead.value)
            _expect(p, TokenType.KEY)
  
    return node

#[private]
def _parse_multiplicative(p: _parser) -> Ast:
    return _parse_binary(
        p,
        operator=("*", "/", "%"),
        left_callback=_parse_terminal,
        right_callback=_parse_terminal,
        assoc="ltr"
    )

#[private]
def _parse_additive(p: _parser) -> Ast:
    return _parse_binary(
        p,
        operator=("+", "-"),
        left_callback=_parse_multiplicative,
        right_callback=_parse_multiplicative,
        assoc="ltr"
    )

#[private]
def _parse_shift(p: _parser) -> Ast:
    return _parse_binary(
        p,
        operator=("<<", ">>"),
        left_callback=_parse_additive,
        right_callback=_parse_additive,
        assoc="ltr"
    )

#[private]
def _parse_relational(p: _parser) -> Ast:
    return _parse_binary(
        p,
        operator=("<", "<=", ">", ">="),
        left_callback=_parse_shift,
        right_callback=_parse_shift,
        assoc="ltr"
    )

#[private]
def _parse_equality(p: _parser) -> Ast:
    return _parse_binary(
        p,
        operator=("==", "!="),
        left_callback=_parse_relational,
        right_callback=_parse_relational,
        assoc="ltr"
    )

#[private]
def _parse_bitwise_and(p: _parser) -> Ast:
    return _parse_binary(
        p,
        operator=("&",),
        left_callback=_parse_equality,
        right_callback=_parse_equality,
        assoc="ltr"
    )

#[private]
def _parse_bitwise_or(p: _parser) -> Ast:
    return _parse_binary(
        p,
        operator=("|",),
        left_callback=_parse_bitwise_and,
        right_callback=_parse_bitwise_and,
        assoc="ltr"
    )

#[private]
def _parse_bitwise_xor(p: _parser) -> Ast:
    return _parse_binary(
        p,
        operator=("^",),
        left_callback=_parse_bitwise_or,
        right_callback=_parse_bitwise_or,
        assoc="ltr"
    )

#[private]
def _parse_logical_and(p: _parser) -> Ast:
    return _parse_binary(
        p,
        operator=("&&",),
        left_callback=_parse_bitwise_xor,
        right_callback=_parse_bitwise_xor,
        assoc="ltr"
    )

#[private]
def _parse_logical_or(p: _parser) -> Ast:
    return _parse_binary(
        p,
        operator=("||",),
        left_callback=_parse_logical_and,
        right_callback=_parse_logical_and,
        assoc="ltr"
    )

#[private]
def _parse_assignment(p: _parser) -> Ast:
    return _parse_binary(
        p,
        operator=("=",),
        left_callback=_parse_logical_or,
        right_callback=_parse_assignment,
        assoc="rtl"
    )

#[private]
def _parse_multiplicative_assignment(p: _parser) -> Ast:
    return _parse_binary(
        p,
        operator=("*=", "/=", "%="),
        left_callback=_parse_assignment,
        right_callback=_parse_multiplicative_assignment,
        assoc="rtl"
    )

#[private]
def _parse_additive_assignment(p: _parser) -> Ast:
    return _parse_binary(
        p,
        operator=("+=", "-="),
        left_callback=_parse_multiplicative_assignment,
        right_callback=_parse_additive_assignment,
        assoc="rtl"
    )

#[private]
def _parse_shift_assignment(p: _parser) -> Ast:
    return _parse_binary(
        p,
        operator=("<<=", ">>="),
        left_callback=_parse_additive_assignment,
        right_callback=_parse_shift_assignment,
        assoc="rtl"
    )

#[private]
def _parse_bitwise_assignment(p: _parser) -> Ast:
    return _parse_binary(
        p,
        operator=("&=", "|=", "^="),
        left_callback=_parse_shift_assignment,
        right_callback=_parse_bitwise_assignment,
        assoc="rtl"
    )

#[private]
def _parse_expression(p: _parser) -> Ast:
    return _parse_logical_or(p)

#[public]
def parse(source_file: SourceFile) -> Ast:
    p = _parser(source_file)
    p.lookahead = _next_token(p)
    return _parse_expression(p)