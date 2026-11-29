



class TypeTag:

    def __init__(self, name: str, c: str):
        self.name:str = name
        self.c:str = c

        # TypeDef?
        self.type_tag: TypeTag | None = None

        # Struct | Union fields
        self.fields: list[StructType.StructField] | None = None

        # Function?
        self.return_type: TypeTag | None = None
        self.param_types: list[FunctionType.FunctionParam] | None = None

        # Array | Pointer
        self.element_type: TypeTag | None = None

    def C(self) -> str:
        return self.c


class I8(TypeTag):
    def __init__(self):
        super().__init__("i8", "int8_t")

class I16(TypeTag):
    def __init__(self):
        super().__init__("i16", "int16_t")

class I32(TypeTag):
    def __init__(self):
        super().__init__("i32", "int32_t")

class I64(TypeTag):
    def __init__(self):
        super().__init__("i64", "int64_t")

class U8(TypeTag):
    def __init__(self):
        super().__init__("u8", "uint8_t")

class U16(TypeTag):
    def __init__(self):
        super().__init__("u16", "uint16_t")

class U32(TypeTag):
    def __init__(self):
        super().__init__("u32", "uint32_t")

class U64(TypeTag):
    def __init__(self):
        super().__init__("u64", "uint64_t")

class F32(TypeTag):
    def __init__(self):
        super().__init__("f32", "float")

class F64(TypeTag):
    def __init__(self):
        super().__init__("f64", "double")

class Bool(TypeTag):
    def __init__(self):
        super().__init__("bool", "bool")

class Str(TypeTag):
    def __init__(self):
        super().__init__("str", "char*")

class Void(TypeTag):
    def __init__(self):
        super().__init__("void", "void")


class FunctionType(TypeTag):

    class FunctionParam:
        def __init__(self, name: str, type_tag: TypeTag):
            self.name: str = name
            self.type_tag: TypeTag = type_tag

    def __init__(self, return_type: TypeTag, param_types: list[FunctionParam]):
        super().__init__("fn", "fn")
        self.return_type: TypeTag = return_type
        self.param_types: list[FunctionType.FunctionParam] = param_types


class TypeDef(TypeTag):

    def __init__(self, name: str, type_tag: TypeTag):
        super().__init__(name, name)
        self.type_tag: TypeTag = type_tag

class StructType(TypeTag):

    class StructField:
        def __init__(self, name: str, type_tag: TypeTag):
            self.name: str = name
            self.type_tag: TypeTag = type_tag


    def __init__(self, module_name: str, name: str, fields: list[StructField]):
        super().__init__(name, module_name + "_" + name)
        self.fields: list[StructType.StructField] = fields

class UnionType(TypeTag):

    class UnionField:
        def __init__(self, name: str, type_tag: TypeTag):
            self.name: str = name
            self.type_tag: TypeTag = type_tag

    def __init__(self, module_name: str, name: str, fields: list[UnionField]):
        super().__init__(name, module_name + "_" + name)
        self.fields: list[UnionType.UnionField] = fields


class PointerType(TypeTag):

    def __init__(self, element_type: TypeTag):
        super().__init__("ptr", element_type.C() + "*")
        self.element_type: TypeTag = element_type