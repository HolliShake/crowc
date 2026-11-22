

KEY_STRUCT  = "struct"
KEY_UNION   = "union"
KEY_FN      = "fn"
KEY_PUB     = "pub"
KEY_VAR     = "var"
KEY_LET     = "let"
KEY_CONST   = "const"
KEY_IF      = "if"
KEY_ELSE    = "else"
KEY_SWITCH  = "switch"
KEY_CASE    = "case"
KEY_DEFAULT = "default"
KEY_FOR     = "for"
KEY_WHILE   = "while"
KEY_DO      = "do"
KEY_CONTINUE = "continue"
KEY_BREAK    = "break"
KEY_RETURN   = "return"
KEY_TRUE    = "true"
KEY_FALSE   = "false"
KEY_NULL    = "null"


def is_keyword(value: str) -> bool:
    return value in {KEY_STRUCT, KEY_UNION, KEY_FN, KEY_PUB, KEY_VAR, KEY_LET, KEY_CONST, KEY_IF, KEY_ELSE, KEY_SWITCH, KEY_CASE, KEY_DEFAULT, KEY_FOR, KEY_WHILE, KEY_DO, KEY_CONTINUE, KEY_BREAK, KEY_RETURN, KEY_TRUE, KEY_FALSE, KEY_NULL}