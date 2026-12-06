
KEY_INITIALIZER = "initializer"
KEY_DYNAMIC     = "dynamic"  # reserved for struct and union
KEY_INCLUDE     = "include"
KEY_LINK        = "link"
KEY_IMPORT      = "import"
KEY_AS          = "as"
KEY_STRUCT      = "struct"
KEY_UNION       = "union"
KEY_FN          = "fn"
KEY_PUB         = "pub"
KEY_VAR         = "var"
KEY_LET         = "let"
KEY_CONST       = "const"
KEY_IF          = "if"
KEY_ELSE        = "else"
KEY_SWITCH      = "switch"
KEY_CASE        = "case"
KEY_DEFAULT     = "default"
KEY_FOR         = "for"
KEY_WHILE       = "while"
KEY_DO          = "do"
KEY_CONTINUE    = "continue"
KEY_BREAK       = "break"
KEY_RETURN      = "return"
KEY_TRUE        = "true"
KEY_FALSE       = "false"
KEY_NULL        = "null"
KEY_NEW         = "new"
KEY_SIZEOF      = "sizeof"
KEY_I8          = "i8"
KEY_I16         = "i16"
KEY_I32         = "i32"
KEY_I64         = "i64"
KEY_U8          = "u8"
KEY_U16         = "u16"
KEY_U32         = "u32"
KEY_U64         = "u64"
KEY_USIZE       = "usize"
KEY_F32         = "f32"
KEY_F64         = "f64"
KEY_BOOL        = "bool"
KEY_CHAR        = "char"
KEY_STR         = "str"
KEY_VOID        = "void"


def is_keyword(value: str) -> bool:
    return value in {
        KEY_INITIALIZER, KEY_DYNAMIC, KEY_INCLUDE, KEY_LINK, KEY_IMPORT, KEY_AS, KEY_STRUCT, KEY_UNION, KEY_FN, KEY_PUB, KEY_VAR, KEY_LET, KEY_CONST,
        KEY_IF, KEY_ELSE, KEY_SWITCH, KEY_CASE, KEY_DEFAULT, KEY_FOR, KEY_WHILE,
        KEY_DO, KEY_CONTINUE, KEY_BREAK, KEY_RETURN, KEY_TRUE, KEY_FALSE,
        KEY_NULL, KEY_NEW, KEY_SIZEOF, KEY_I8, KEY_I16, KEY_I32, KEY_I64, KEY_U8, KEY_U16, KEY_U32,
        KEY_U64, KEY_USIZE, KEY_F32, KEY_F64, KEY_BOOL, KEY_CHAR, KEY_STR, KEY_VOID
    }