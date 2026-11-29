
from compiler.source_file import SourceFile
from compiler.parser import parse, parser
from compiler.transformer import Transformer, transform
from compiler.cgen import generate

file_path = "file.txt"
file_data = ""
with open(file_path, "r", encoding="utf-8") as file:
    file_data = file.read()

file = SourceFile(file_path, file_data)
p = parser(file)

old_visitor = Transformer.visitor

def my_visitor(p, t, s, ast):
    return old_visitor(p, t, s, ast)

Transformer.visitor = my_visitor


print(generate(p))