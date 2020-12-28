"""
ellang main, execute the ellang compiler based on given file.
"""

import sys

from ellang.lexer import Lexer
from ellang.parser import Parser

INPUT_FILE = "test.txt"
if len(sys.argv) > 1:
    INPUT_FILE = sys.argv[1]

file = open(INPUT_FILE)
data = file.read()
file.close()

lexer = Lexer()
lexer.build()
# lexer.test(data)

parser = Parser()
parser.build()
parser.test()
