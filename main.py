"""
ellang main, execute the ellang compiler based on given file.
"""

import sys

from ellang.lexer import Lexer
from ellang.parser import Parser

if len(sys.argv) > 1:
    INPUT_FILE = sys.argv[1]
else:
    print("please enter the filename")
    sys.exit(1)

file = open(INPUT_FILE)
data = file.read()
file.close()

lexer = Lexer()
lexer.build()

parser = Parser().build()
result = parser.parse(data)

if result is not None:
    c_file = open("out/main.c", "w+")
    c_file.write(result)
    c_file.close()
