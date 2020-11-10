import sys
from project.lexer import Lexer
from project.parser import Parser

try:
    input_file = sys.argv[1]
except:
    input_file = 'test1.txt'

file = open(input_file)
data = file.read()
file.close()

lexer = Lexer()
lexer.build()
# lexer.test(data)

parser = Parser(lexer.tokens)
parser.build()
parser.test()
