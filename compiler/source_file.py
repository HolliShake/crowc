

class SourceFile:
    def __init__(self, path: str, content: str):
        self.path = path
        self.content = content
        self.size:int = len(content)

    def __repr__(self):
        return f"SourceFile(path={self.path}, content={self.content}, size={self.size})"