import enum

from compiler.position import Position
from compiler.scope import Allocation, Variable
from compiler.typetag import ArrayType, ResultType, TypeTag

class AstType(enum.Enum):
    IDN                  = enum.auto()
    INT                  = enum.auto()
    NUM                  = enum.auto()
    STR                  = enum.auto()
    BOOL                 = enum.auto()
    NULL                 = enum.auto()
    SIZEOF               = enum.auto()
    # Primary
    PARENTHESIZED        = enum.auto()
    ARRAY                = enum.auto()
    STRUCT_LITERAL       = enum.auto()  # `Type { field = value }` (struct or union)
    NEW                  = enum.auto()  # `new Type { ... }`
    FIELD_INITIALIZER    = enum.auto()  # `field = value` inside a literal
    # Member, Index, Call
    MEMBER               = enum.auto()
    INDEX                = enum.auto()
    CALL                 = enum.auto()
    CAST                 = enum.auto()
    TERNARY              = enum.auto()

    # Postfix
    POSTINC              = enum.auto()
    POSTDEC              = enum.auto()
    # Unary
    UNARYNOT             = enum.auto()
    UNARYPLUS            = enum.auto()
    UNARYMINUS           = enum.auto()
    UNARYPLUS2           = enum.auto()
    UNARYMINUS2          = enum.auto()
    UNARYADDRESS         = enum.auto()
    UNARYDEREFERENCE     = enum.auto()
    # Binary
    BINMUL               = enum.auto()
    BINDIV               = enum.auto()
    BINMOD               = enum.auto()
    BINADD               = enum.auto()
    BINSUB               = enum.auto()
    BINLSHFT             = enum.auto()
    BINRSHFT             = enum.auto()
    BINLT                = enum.auto()
    BINLTE               = enum.auto()
    BINGT                = enum.auto()
    BINGTE               = enum.auto()
    BINEQ                = enum.auto()
    BINNEQ               = enum.auto()
    BINAND               = enum.auto()
    BINOR                = enum.auto()
    BINXOR               = enum.auto()
    LOGAND               = enum.auto()
    LOGOR                = enum.auto()
    # Assignment
    ASSSIM               = enum.auto()
    ASSMUL               = enum.auto()
    ASSDIV               = enum.auto()
    ASSMOD               = enum.auto()
    ASSADD               = enum.auto()
    ASSSUB               = enum.auto()
    ASSLSHFT             = enum.auto()
    ASSRSHFT             = enum.auto()
    ASSAND               = enum.auto()
    ASSOR                = enum.auto()
    ASSXOR               = enum.auto()
    # Types
    SIGNED_INT            = enum.auto()
    UNSIGNED_INT          = enum.auto()
    FLOAT                 = enum.auto()
    DOUBLE                = enum.auto()
    CHAR                  = enum.auto()
    VOID                  = enum.auto()
    POINTER_TYPE          = enum.auto()
    ARRAY_TYPE            = enum.auto()
    GENERIC_TYPE          = enum.auto()
    RESULT_TYPE           = enum.auto()
    # Top-level
    C_FUNCTION_PROTOTYPE = enum.auto()
    INCLUDE_DECLARATION  = enum.auto()
    IMPORT_DECLARATION   = enum.auto()
    STRUCT_DECLARATION    = enum.auto()
    UNION_DECLARATION     = enum.auto()
    FN_DECLARATION        = enum.auto()
    PUBLIC_MODIFIER       = enum.auto()
    VARIABLE_INITIALIZER  = enum.auto()
    VAR_DECLARATION       = enum.auto()
    LET_DECLARATION       = enum.auto()
    CONST_DECLARATION     = enum.auto()
    # Statement
    BLOCK_STATEMENT       = enum.auto()
    IF_STATEMENT          = enum.auto()
    SWITCH_STATEMENT      = enum.auto()
    SWITCH_CASE           = enum.auto()
    FOR_STATEMENT         = enum.auto()
    WHILE_STATEMENT       = enum.auto()
    DO_WHILE_STATEMENT    = enum.auto()
    CONTINUE_STATEMENT    = enum.auto()
    BREAK_STATEMENT       = enum.auto()
    RETURN_STATEMENT      = enum.auto()
    EMPTY_STATEMENT       = enum.auto()
    EXPRESSION_STATEMENT = enum.auto()
    # Program
    PROGRAM              = enum.auto()

def is_terminal_expression(ast_type: AstType) -> bool:
    return ast_type in {
        AstType.IDN,
        AstType.INT,
        AstType.NUM,
        AstType.STR,
        AstType.BOOL,
        AstType.NULL,
    }

def is_postfix_expression(ast_type: AstType) -> bool:
    return ast_type in {
        AstType.POSTINC,
        AstType.POSTDEC
    }

def is_unary_expression(ast_type: AstType) -> bool:
    return ast_type in {
        AstType.UNARYNOT,
        AstType.UNARYPLUS,
        AstType.UNARYMINUS,
        AstType.UNARYPLUS2,
        AstType.UNARYMINUS2,
        AstType.UNARYADDRESS,
        AstType.UNARYDEREFERENCE,
    }

def is_binary_expression(ast_type: AstType) -> bool:
    return ast_type in {
        AstType.BINMUL,
        AstType.BINDIV,
        AstType.BINMOD,
        AstType.BINADD,
        AstType.BINSUB,
        AstType.BINLSHFT,
        AstType.BINRSHFT,
        AstType.BINLT,
        AstType.BINLTE,
        AstType.BINGT,
        AstType.BINGTE,
        AstType.BINEQ,
        AstType.BINNEQ,
        AstType.BINAND,
        AstType.BINOR,
        AstType.BINXOR,
        AstType.LOGAND,
        AstType.LOGOR,
    }

def is_binary_assignment(ast_type: AstType) -> bool:
    return ast_type in {
        AstType.ASSSIM,
        AstType.ASSMUL,
        AstType.ASSDIV,
        AstType.ASSMOD,
        AstType.ASSADD,
        AstType.ASSSUB,
        AstType.ASSLSHFT,
        AstType.ASSRSHFT,
        AstType.ASSAND,
        AstType.ASSOR,
        AstType.ASSXOR,
    }

def get_operator_by_type(ast_type: AstType) -> str:
    assert (
        is_binary_expression(ast_type)
        or is_binary_assignment(ast_type)
        or is_unary_expression(ast_type)
        or is_postfix_expression(ast_type)
    ), f"Unknown operator for AST type: {ast_type}"
    return {
        AstType.POSTINC: "++",
        AstType.POSTDEC: "--",
        AstType.UNARYNOT: "!",
        AstType.UNARYPLUS: "+",
        AstType.UNARYMINUS: "-",
        AstType.UNARYPLUS2: "++",
        AstType.UNARYMINUS2: "--",
        AstType.UNARYADDRESS: "&",
        AstType.UNARYDEREFERENCE: "*",
        AstType.BINMUL: "*",
        AstType.BINDIV: "/",
        AstType.BINMOD: "%",
        AstType.BINADD: "+",
        AstType.BINSUB: "-",
        AstType.BINLSHFT: "<<",
        AstType.BINRSHFT: ">>",
        AstType.BINLT: "<",
        AstType.BINLTE: "<=",
        AstType.BINGT: ">",
        AstType.BINGTE: ">=",
        AstType.BINEQ: "==",
        AstType.BINNEQ: "!=",
        AstType.BINAND: "&",
        AstType.BINOR: "|",
        AstType.BINXOR: "^",
        AstType.LOGAND: "&&",
        AstType.LOGOR: "||",
        AstType.ASSSIM: "=",
        AstType.ASSMUL: "*=",
        AstType.ASSDIV: "/=",
        AstType.ASSMOD: "%=",
        AstType.ASSADD: "+=",
        AstType.ASSSUB: "-=",
        AstType.ASSLSHFT: "<<=",
        AstType.ASSRSHFT: ">>=",
        AstType.ASSAND: "&=",
        AstType.ASSOR: "|=",
        AstType.ASSXOR: "^=",
    }[ast_type]

class Ast:

    def __init__(self, ast_type: AstType, position: Position):
        self.ast_type = ast_type
        self.position = position
        self.value: int | float | str | None = None
        self.data_type: TypeTag | None = None
        self.a: Ast | None = None
        self.b: Ast | None = None
        self.c: Ast | None = None
        self.d: Ast | None = None
        self.next: Ast | None = None

        # Runtime properties
        self.folded: bool = False
        self.address_of: bool = False
        self.is_const: bool = False
        self.imported_member: bool = False
        self.is_public: bool = False
        self.helper: str | None = None
        self.has_construct: bool = False
        self.variadic: bool = False
        self.generic_type_guard: str | None = None
        self.generic_function_guard: str | None = None
        self.generic_parameters: Ast | None = None
        self.generic_arguments: Ast | None = None
        self.has_dynamic: bool = True
        self.result_wrap: bool = False
        self.result_is_error: bool = False
        self.array_types: list[object] = []
        self.array_get_types: list[tuple[ArrayType, ResultType]] = []
        self.array_set_types: list[ArrayType] = []
        self.include_headers: list[str] = []
        self.include_aliases: list[tuple[str, str]] = []
        self.c_alias: str | None = None
        self.variable: Variable | None = None
        self.allocation: Allocation | None = None
        self.error_call: bool = False
        self.panic_call: bool = False
        self.array_helper: str | None = None
        self.c_type_override: str | None = None
        self.panic_used: bool = False

    def __str__(self):
        if is_terminal_expression(self.ast_type):
            return f"({self.ast_type.name}: {self.value})"

        if is_postfix_expression(self.ast_type):
            opt = get_operator_by_type(self.ast_type)
            return f"({opt}: {self.a.__str__()})"

        if is_unary_expression(self.ast_type):
            opt = get_operator_by_type(self.ast_type)
            return f"({opt}: {self.a.__str__()})"
        
        if is_binary_expression(self.ast_type):
            opt = get_operator_by_type(self.ast_type)
            return f"({opt}: {self.a.__str__()}, {self.b.__str__()})"

        if self.ast_type == AstType.STRUCT_LITERAL:
            fields = []
            current = self.b
            while current is not None:
                fields.append(current.__str__())
                current = current.next
            return f"(STRUCT_LITERAL {self.a.value}: {', '.join(fields)})"

        if self.ast_type == AstType.FIELD_INITIALIZER:
            return f"({self.a.value} = {self.b.__str__()})"

        if self.ast_type == AstType.NEW:
            return f"(NEW: {self.a.__str__()})"

        if self.ast_type == AstType.PROGRAM:
            buffer = []
            current = self.a
            while current is not None:
                buffer.append(current.__str__())
                current = current.next
            return f"(PROGRAM: {','.join(buffer)})"
        
        return super().__str__()

def ast_terminal(ast_type: AstType, position: Position, value: int | float | str | None) -> Ast:
    node = Ast(ast_type, position)
    node.value = value
    return node

def ast_parenthesized(position: Position, expr: Ast) -> Ast:
    node = Ast(AstType.PARENTHESIZED, position)
    node.a = expr
    return node

def ast_array(position: Position, head: Ast | None) -> Ast:
    node = Ast(AstType.ARRAY, position)
    node.a = head
    return node

def ast_struct_literal(position: Position, type_name: Ast, fields: Ast | None) -> Ast:
    node = Ast(AstType.STRUCT_LITERAL, position)
    node.a = type_name
    node.b = fields
    return node

def ast_field_initializer(position: Position, name: Ast, value: Ast) -> Ast:
    node = Ast(AstType.FIELD_INITIALIZER, position)
    node.a = name
    node.b = value
    return node

def ast_new(position: Position, literal: Ast) -> Ast:
    node = Ast(AstType.NEW, position)
    node.a = literal
    return node

def ast_sizeof(position: Position, type_node: Ast) -> Ast:
    node = Ast(AstType.SIZEOF, position)
    node.a = type_node
    return node

def ast_member(obj: Ast, member: Ast) -> Ast:
    node = Ast(AstType.MEMBER, obj.position)
    node.a = obj
    node.b = member
    return node

def ast_index(obj: Ast, index: Ast) -> Ast:
    node = Ast(AstType.INDEX, obj.position)
    node.a = obj
    node.b = index
    return node

def ast_call(callee: Ast, args: Ast) -> Ast:
    node = Ast(AstType.CALL, callee.position)
    node.a = callee
    node.b = args
    return node


def ast_cast(position: Position, expression: Ast, target_type: Ast) -> Ast:
    node = Ast(AstType.CAST, position)
    node.a = expression
    node.b = target_type
    return node


def ast_ternary(
    position: Position,
    condition: Ast,
    when_true: Ast,
    when_false: Ast,
) -> Ast:
    node = Ast(AstType.TERNARY, position)
    node.a = condition
    node.b = when_true
    node.c = when_false
    return node


def ast_postfix(ast_type: AstType, position: Position, operand: Ast) -> Ast:
    node = Ast(ast_type, position)
    node.a = operand
    return node

def ast_unary(ast_type: AstType, position: Position, operand: Ast) -> Ast:
    node = Ast(ast_type, position)
    node.a = operand
    return node

def ast_binary(ast_type: AstType, position: Position, left: Ast, right: Ast) -> Ast:
    node = Ast(ast_type, position)
    node.a = left
    node.b = right
    return node

def ast_variable_initializer(position: Position, name: Ast, vtype: Ast, value: Ast | None) -> Ast:
    node = Ast(AstType.VARIABLE_INITIALIZER, position)
    node.a = name
    node.b = vtype
    node.c = value
    return node

def ast_variable_declaration(ast_type: AstType, position: Position, head: Ast) -> Ast:
    node = Ast(ast_type, position)
    node.a = head
    return node

def ast_import_statement(position: Position, module_name: Ast, alias: Ast | None) -> Ast:
    node = Ast(AstType.IMPORT_DECLARATION, position)
    node.a = module_name
    node.b = alias
    return node


def ast_include_statement(
    position: Position,
    file_name: Ast,
    prototypes: Ast | None,
    link_library: Ast | None = None,
) -> Ast:
    node = Ast(AstType.INCLUDE_DECLARATION, position)
    node.a = file_name
    node.b = prototypes
    node.c = link_library
    return node


def ast_c_function_proto(
    position: Position,
    name: Ast,
    params: Ast | None,
    return_type: Ast,
    variadic: bool = False,
    c_alias: str | None = None,
) -> Ast:
    node = Ast(AstType.C_FUNCTION_PROTOTYPE, position)
    node.a = name
    node.b = params
    node.c = return_type
    node.variadic = variadic
    node.c_alias = c_alias
    return node

def ast_pointer_type(position: Position, depth: int, pointee_type: Ast) -> Ast:
    node = Ast(AstType.POINTER_TYPE, position)
    node.value = depth
    node.a = pointee_type
    return node

def ast_array_type(position: Position, size: Ast | None, element_type: Ast) -> Ast:
    node = Ast(AstType.ARRAY_TYPE, position)
    node.a = size
    node.b = element_type
    return node

def ast_result_type(position: Position, result_type: Ast) -> Ast:
    node = Ast(AstType.RESULT_TYPE, position)
    node.a = result_type
    return node

def ast_struct_declaration(
    position: Position,
    name: Ast,
    fields: Ast | None,
    type_parameters: Ast | None = None,
) -> Ast:
    node = Ast(AstType.STRUCT_DECLARATION, position)
    node.a = name
    node.b = fields
    node.c = type_parameters
    return node


def ast_generic_type(position: Position, name: Ast, arguments: Ast | None) -> Ast:
    node = Ast(AstType.GENERIC_TYPE, position)
    node.a = name
    node.b = arguments
    return node


def ast_union_declaration(position: Position, name: Ast, fields: Ast | None) -> Ast:
    node = Ast(AstType.UNION_DECLARATION, position)
    node.a = name
    node.b = fields
    return node

def ast_function_declaration(
    position: Position,
    name: Ast,
    params: Ast | None,
    return_type: Ast,
    body: Ast | None,
    generic_parameters: Ast | None = None,
) -> Ast:
    node = Ast(AstType.FN_DECLARATION, position)
    node.a = name
    node.b = params
    node.c = return_type
    node.d = body
    node.generic_parameters = generic_parameters
    return node

def ast_public_modifier(position: Position, declaration: Ast) -> Ast:
    node = Ast(AstType.PUBLIC_MODIFIER, position)
    node.a = declaration
    return node

def ast_block_statement(position: Position, first: Ast) -> Ast:
    node = Ast(AstType.BLOCK_STATEMENT, position)
    node.a = first
    return node

def ast_if_statement(
    position: Position,
    condition: Ast,
    then_branch: Ast,
    else_branch: Ast | None,
) -> Ast:
    node = Ast(AstType.IF_STATEMENT, position)
    node.a = condition
    node.b = then_branch
    node.c = else_branch
    return node

def ast_switch_statement(position: Position, expression: Ast, cases: Ast | None, default_case: Ast | None) -> Ast:
    node = Ast(AstType.SWITCH_STATEMENT, position)
    node.a = expression
    node.b = cases
    node.c = default_case
    return node

def ast_switch_case(position: Position, case_head: Ast, case_body: Ast) -> Ast:
    node = Ast(AstType.SWITCH_CASE, position)
    node.a = case_head
    node.b = case_body
    return node

def ast_for_statement(
    position: Position,
    init: Ast | None,
    condition: Ast | None,
    mutation: Ast | None,
    body: Ast,
) -> Ast:
    node = Ast(AstType.FOR_STATEMENT, position)
    node.a = init
    node.b = condition
    node.c = mutation
    node.d = body
    return node

def ast_while_statement(position: Position, condition: Ast, body: Ast) -> Ast:
    node = Ast(AstType.WHILE_STATEMENT, position)
    node.a = condition
    node.b = body
    return node

def ast_do_while_statement(position: Position, body: Ast, condition: Ast) -> Ast:
    node = Ast(AstType.DO_WHILE_STATEMENT, position)
    node.a = body
    node.b = condition
    return node

def ast_continue_statement(position: Position) -> Ast:
    node = Ast(AstType.CONTINUE_STATEMENT, position)
    return node

def ast_break_statement(position: Position) -> Ast:
    node = Ast(AstType.BREAK_STATEMENT, position)
    return node

def ast_return_statement(position: Position, expr: Ast | None) -> Ast:
    node = Ast(AstType.RETURN_STATEMENT, position)
    node.a = expr
    return node

def ast_empty_statement(position: Position) -> Ast:
    node = Ast(AstType.EMPTY_STATEMENT, position)
    return node

def ast_expression_statement(position: Position, expr: Ast) -> Ast:
    node = Ast(AstType.EXPRESSION_STATEMENT, position)
    node.a = expr
    return node

def ast_program(position: Position, first: Ast) -> Ast:
    node = Ast(AstType.PROGRAM, position)
    node.a = first
    return node