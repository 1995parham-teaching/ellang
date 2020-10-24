from project.lexer import Lexer

file = open('project/test.txt')
data = file.read()
file.close()

lexer = Lexer()
lexer.build()
lexer.test(data)
