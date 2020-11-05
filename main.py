from project.lexer import Lexer

file = open('test.txt')
data = file.read()
file.close()

lexer = Lexer()
lexer.build()
lexer.test(data)
