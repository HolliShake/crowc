



class TypeTag:

    def __init__(self, name: str, c: str):
        self.name = name
        self.c = c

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

class StructType(TypeTag):

    class StructField:
        def __init__(self, name: str, type_tag: TypeTag):
            self.name: str = name
            self.type_tag: TypeTag = type_tag

    def __init__(self, module_name: str, name: str, fields: list[StructField]):
        super().__init__(name, module_name + "_" + name)
        self.fields: list[StructType.StructField] = fields

    