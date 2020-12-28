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
parser.parse(data)
