
from typetag import TypeTag


class Parameter:

    def __init__(self, name: str, type_tag: TypeTag):
        self.name = name
        self.type_tag = type_tag

class Function:

    def __init__(self, name: str):
        self.name = name
        self.return_type: TypeTag = None
        self.parameters: list[Parameter] = []
        self.code_buffer: list[str] = []