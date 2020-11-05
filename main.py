import sys
from project.lexer import Lexer

try:
    input_file = sys.argv[1]
    print(input_file)
except:
    input_file = 'test1.txt'

file = open(input_file)
data = file.read()
file.close()

lexer = Lexer()
lexer.build()
lexer.test(data)
