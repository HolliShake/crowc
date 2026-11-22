

KEY_STRUCT  = "struct"
KEY_UNION   = "union"
KEY_FN      = "fn"
KEY_IF      = "if"
KEY_ELSE    = "else"
KEY_SWITCH  = "switch"
KEY_CASE    = "case"
KEY_DEFAULT = "default"
KEY_FOR     = "for"
KEY_WHILE   = "while"
KEY_DO      = "do"
KEY_TRUE    = "true"
KEY_FALSE   = "false"
KEY_NULL    = "null"


def is_keyword(value: str) -> bool:
    return value in {KEY_STRUCT, KEY_UNION, KEY_FN, KEY_IF, KEY_ELSE, KEY_SWITCH, KEY_CASE, KEY_DEFAULT, KEY_FOR, KEY_WHILE, KEY_DO, KEY_TRUE, KEY_FALSE, KEY_NULL}