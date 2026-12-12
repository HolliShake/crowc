"""Type tags: C names, memory layout and type compatibility.

Sizes and alignments are in bytes. They assume a typical 64-bit target:
8-byte pointers, 1-byte `bool`, IEEE 754 `float` / `double`, and natural
alignment. C leaves several of these to the implementation, so change the
constants for other targets, such as 32-bit ones.
"""

from __future__ import annotations

from compiler.keyword import (
    KEY_BOOL,
    KEY_CHAR,
    KEY_F32,
    KEY_F64,
    KEY_FN,
    KEY_STR,
    KEY_USIZE,
    KEY_VOID,
)

POINTER_SIZE = 8
SIZE_T_SIZE = 8
BOOL_SIZE = 1


class TypeTag:

    # Fixed layout of scalar types. None means the type has no fixed size.
    SIZE: int | None = None

    def __init__(self, name: str, c: str):
        self.name: str = name
        self.c: str = c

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
        """The C spelling of the type. Do not use it to compare types."""
        return self.c

    def size(self) -> int:
        if self.SIZE is None:
            raise TypeError(f"type '{self.name}' has no size")
        return self.SIZE

    def align(self) -> int:
        # A scalar is aligned to its own size.
        return self.size()


# ---------------------------------------------------------------------------
# Scalar types
# ---------------------------------------------------------------------------


class IntegerType(TypeTag):

    SIGNED: bool = True

    def __init__(self):
        bits = self.SIZE * 8
        prefix = "i" if self.SIGNED else "u"
        c_prefix = "int" if self.SIGNED else "uint"
        super().__init__(f"{prefix}{bits}", f"{c_prefix}{bits}_t")

    def value_bits(self) -> int:
        """Bits that hold the magnitude, without the sign bit."""
        return self.SIZE * 8 - (1 if self.SIGNED else 0)


class I8(IntegerType):
    SIZE = 1

class I16(IntegerType):
    SIZE = 2

class I32(IntegerType):
    SIZE = 4

class I64(IntegerType):
    SIZE = 8

class U8(IntegerType):
    SIZE = 1
    SIGNED = False

class U16(IntegerType):
    SIZE = 2
    SIGNED = False

class U32(IntegerType):
    SIZE = 4
    SIGNED = False

class U64(IntegerType):
    SIZE = 8
    SIGNED = False


class USize(IntegerType):
    SIZE = SIZE_T_SIZE
    SIGNED = False

    def __init__(self):
        super().__init__()
        self.name = KEY_USIZE
        self.c = "size_t"


class FloatType(TypeTag):

    # Integers with up to this many magnitude bits are stored exactly.
    PRECISION: int


class F32(FloatType):
    SIZE = 4
    PRECISION = 24

    def __init__(self):
        super().__init__(KEY_F32, "float")

class F64(FloatType):
    SIZE = 8
    PRECISION = 53

    def __init__(self):
        super().__init__(KEY_F64, "double")

class Bool(TypeTag):
    SIZE = BOOL_SIZE

    def __init__(self):
        super().__init__(KEY_BOOL, KEY_BOOL)

class Str(TypeTag):
    SIZE = POINTER_SIZE  # size of the `char*`, not of the text

    def __init__(self):
        super().__init__(KEY_STR, "char*")

class Char(TypeTag):
    SIZE = 1

    def __init__(self):
        super().__init__(KEY_CHAR, KEY_CHAR)

class Void(TypeTag):
    def __init__(self):
        super().__init__(KEY_VOID, KEY_VOID)


# ---------------------------------------------------------------------------
# Compound types
# ---------------------------------------------------------------------------


class FunctionType(TypeTag):

    class FunctionParam:
        def __init__(self, name: str, type_tag: TypeTag):
            self.name: str = name
            self.type_tag: TypeTag = type_tag

    def __init__(
        self,
        return_type: TypeTag,
        param_types: list[FunctionParam],
        variadic: bool = False,
    ):
        super().__init__(KEY_FN, KEY_FN)
        self.return_type: TypeTag = return_type
        self.param_types: list[FunctionType.FunctionParam] = param_types
        self.variadic: bool = variadic
        self.is_public: bool = False
        self.generic_parameters: list[str] = []
        self.generic_declaration = None
        self.generic_scope = None
        self.generic_parser = None
        self.generic_module = None
        self.generic_imports = None


class TypeDef(TypeTag):

    def __init__(self, name: str, type_tag: TypeTag):
        super().__init__(name, name)
        self.type_tag: TypeTag = type_tag

    def C(self) -> str:
        # `name` has no module prefix, so use the C name of the real type.
        return self.type_tag.C()

    def size(self) -> int:
        return self.type_tag.size()

    def align(self) -> int:
        return self.type_tag.align()


class GenericParameterType(TypeTag):
    """A method type parameter, replaced with a concrete type at each call."""

    def __init__(self, name: str):
        super().__init__(name, name)


def _round_up(offset: int, alignment: int) -> int:
    return (offset + alignment - 1) // alignment * alignment


def _struct_layout(members: list[tuple[int, int]]) -> tuple[int, int]:
    """Return (size, alignment) for (size, alignment) members in order."""
    offset, alignment = 0, 1

    for size, member_alignment in members:
        offset = _round_up(offset, member_alignment) + size
        alignment = max(alignment, member_alignment)

    # Trailing padding keeps array elements aligned.
    return _round_up(offset, alignment), alignment


# Hidden `bool dynamic` that cgen adds to every struct and union.
_DYNAMIC_FLAG = (BOOL_SIZE, BOOL_SIZE)


class StructType(TypeTag):

    class StructField:
        def __init__(
            self,
            name: str,
            type_tag: TypeTag,
            is_public: bool = False,
        ):
            self.name: str = name
            self.type_tag: TypeTag = type_tag
            self.is_public: bool = is_public


    def __init__(
        self,
        module_name: str,
        name: str,
        fields: list[StructField],
        is_public: bool = False,
        c_name: str | None = None,
    ):
        super().__init__(name, c_name or module_name + "_" + name)
        self.module_name: str = module_name
        self.fields: list[StructType.StructField] = fields

    def _layout(self) -> tuple[int, int]:
        # Computed on demand: `fields` is filled after construction.
        # Methods are stored in `fields` too, but take no space.
        members = [
            (field.type_tag.size(), field.type_tag.align())
            for field in self.fields
            if not isinstance(field, FunctionType)
        ]
        return _struct_layout([*members, _DYNAMIC_FLAG])

    def size(self) -> int:
        return self._layout()[0]

    def align(self) -> int:
        return self._layout()[1]


class ErrorType(StructType):
    def __init__(self):
        fields = [
            StructType.StructField("file", Str(), is_public=True),
            StructType.StructField("message", Str(), is_public=True),
            StructType.StructField("line", I32(), is_public=True),
            StructType.StructField("column", I32(), is_public=True),
        ]
        super().__init__("", "Error", fields, c_name="Error")

    def _layout(self) -> tuple[int, int]:
        return _struct_layout(
            [
                (field.type_tag.size(), field.type_tag.align())
                for field in self.fields
            ] + [_DYNAMIC_FLAG]
        )


class ResultType(StructType):
    def __init__(
        self, result_type: TypeTag, error_type: ErrorType, c_name: str
    ):
        self.result_type = result_type
        self.error_type = error_type
        fields = [
            StructType.StructField("result", result_type, is_public=True),
            StructType.StructField("is_error", Bool(), is_public=True),
            StructType.StructField("error", error_type, is_public=True),
        ]
        super().__init__("", f"!{result_type.name}", fields, c_name=c_name)

    def _layout(self) -> tuple[int, int]:
        return _struct_layout(
            [
                (field.type_tag.size(), field.type_tag.align())
                for field in self.fields
            ]
        )


class UnionType(TypeTag):

    class UnionField:
        def __init__(
            self,
            name: str,
            type_tag: TypeTag,
            is_public: bool = False,
        ):
            self.name: str = name
            self.type_tag: TypeTag = type_tag
            self.is_public: bool = is_public

    def __init__(
        self,
        module_name: str,
        name: str,
        fields: list[UnionField],
        is_public: bool = False,
    ):
        super().__init__(name, module_name + "_" + name)
        self.module_name: str = module_name
        self.fields: list[UnionType.UnionField] = fields

    def _layout(self) -> tuple[int, int]:
        # C output: struct { union { fields }; bool dynamic; }
        # An empty union holds a one-byte placeholder.
        sizes = [field.type_tag.size() for field in self.fields] or [1]
        alignments = [field.type_tag.align() for field in self.fields] or [1]

        alignment = max(alignments)
        union = (_round_up(max(sizes), alignment), alignment)
        return _struct_layout([union, _DYNAMIC_FLAG])

    def size(self) -> int:
        return self._layout()[0]

    def align(self) -> int:
        return self._layout()[1]


class PointerType(TypeTag):

    SIZE = POINTER_SIZE

    def __init__(self, element_type: TypeTag):
        super().__init__("ptr", element_type.C() + "*")
        self.element_type: TypeTag = element_type


def pointer_type(element_type: TypeTag) -> PointerType:
    return PointerType(element_type)


def dereference_type(pointer: TypeTag) -> TypeTag:
    if not isinstance(pointer, PointerType):
        raise TypeError(f"cannot dereference non-pointer type '{pointer.name}'")
    return pointer.element_type


class ArrayType(TypeTag):
    """A fixed-size array with value semantics, wrapped in a struct by cgen.

    struct Array_<element>_<length> {
        <element> elements[<length>];
        size_t capacity;  // always <length>
        size_t index;     // number of elements in use
    };
    """

    def __init__(self, element_type: TypeTag, length: int):
        # The size is part of the name because it changes the layout.
        # `__` is reserved, so `__ptr` cannot clash with a user type.
        element = element_type.C().replace("*", "__ptr")
        super().__init__(
            f"[{length}]{element_type.name}", f"Array_{element}_{length}"
        )
        self.element_type: TypeTag = element_type
        self.length: int = length

    def _layout(self) -> tuple[int, int]:
        elements = (self.element_type.size() * self.length, self.element_type.align())
        size_t = (SIZE_T_SIZE, SIZE_T_SIZE)
        return _struct_layout([elements, size_t, size_t])  # capacity, index

    def size(self) -> int:
        return self._layout()[0]

    def align(self) -> int:
        return self._layout()[1]


# ---------------------------------------------------------------------------
# Compatibility
# ---------------------------------------------------------------------------


def _unwrap(type_tag: TypeTag) -> TypeTag:
    while isinstance(type_tag, TypeDef):
        type_tag = type_tag.type_tag
    return type_tag


def same_type(left: TypeTag, right: TypeTag) -> bool:
    """Return True if both tags describe exactly the same type."""
    left, right = _unwrap(left), _unwrap(right)

    if type(left) is not type(right):
        return False

    if isinstance(left, (StructType, UnionType)):
        # The C name includes the module, so equal local names stay distinct.
        return left.c == right.c

    if isinstance(left, FunctionType):
        return (
            same_type(left.return_type, right.return_type)
            and len(left.param_types) == len(right.param_types)
            and all(
                same_type(a.type_tag, b.type_tag)
                for a, b in zip(left.param_types, right.param_types)
            )
        )

    if isinstance(left, ArrayType):
        return left.length == right.length and same_type(
            left.element_type, right.element_type
        )

    if left.element_type is not None or right.element_type is not None:
        return (
            left.name == right.name
            and left.element_type is not None
            and right.element_type is not None
            and same_type(left.element_type, right.element_type)
        )

    return left.name == right.name


def can_cast(source: TypeTag, target: TypeTag) -> bool:
    """Return whether an explicit cast between these types is supported."""
    source, target = _unwrap(source), _unwrap(target)
    source_arithmetic = isinstance(source, (IntegerType, FloatType, Bool, Char))
    target_arithmetic = isinstance(target, (IntegerType, FloatType, Bool, Char))
    source_integral = isinstance(source, (IntegerType, Bool, Char))
    target_integral = isinstance(target, (IntegerType, Bool, Char))
    source_pointer = isinstance(source, (PointerType, Str))
    target_pointer = isinstance(target, (PointerType, Str))

    return (
        (source_arithmetic and target_arithmetic)
        or (source_pointer and target_pointer)
        or (source_pointer and target_integral)
        or (source_integral and target_pointer)
    )


def can_store(dst: TypeTag, src: TypeTag) -> bool:
    """Return True if every value of `src` can be stored in `dst` without loss.

    This checks types only. Literals that fit a narrower type, and `null`,
    must be adapted to the destination type before calling it.
    """
    dst, src = _unwrap(dst), _unwrap(src)

    if isinstance(dst, Void) or isinstance(src, Void):
        return False  # there is no value to store

    if isinstance(dst, IntegerType):
        if not isinstance(src, IntegerType):
            return False
        if src.SIGNED and not dst.SIGNED:
            return False  # negative values would be lost
        return src.value_bits() <= dst.value_bits()

    if isinstance(dst, FloatType):
        if isinstance(src, FloatType):
            return src.size() <= dst.size()
        if isinstance(src, IntegerType):
            return src.value_bits() <= dst.PRECISION
        return False

    if isinstance(dst, Str):
        if isinstance(src, Str):
            return True
        if isinstance(src, PointerType):
            return isinstance(
                _unwrap(src.element_type),
                (Void, Char),
            )

    if isinstance(dst, PointerType):
        # `*void` accepts any pointer, including a `str`.
        if isinstance(_unwrap(dst.element_type), Void):
            return isinstance(src, (PointerType, Str))
        if isinstance(src, Str) and isinstance(
            _unwrap(dst.element_type), Char
        ):
            return True
        # C accepts a `void*` wherever an object pointer is expected.
        if isinstance(src, PointerType) and isinstance(
            _unwrap(src.element_type), Void
        ):
            return isinstance(dst.element_type, (IntegerType, Char, StructType, UnionType, Void))
        # Pointees must match exactly: widening them would misread memory.
        return isinstance(src, PointerType) and same_type(dst, src)

    return same_type(dst, src)