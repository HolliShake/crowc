
class Position:
    def __init__(self, line: int, column: int):
        self.line = line
        self.column = column

    def __repr__(self):
        return f"Position(line={self.line}, column={self.column})"