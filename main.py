
from compiler.source_file import SourceFile
from compiler.parser import parse, parser
from compiler.transformer import transform

file_path = "file.txt"
file_data = ""
with open(file_path, "r", encoding="utf-8") as file:
    file_data = file.read()

file = SourceFile(file_path, file_data)
p = parser(file)
transform(p)
