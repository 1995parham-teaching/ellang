import ply.yacc as yacc


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens

    def p_program(self, p):
        'program : declist MAIN LRB RRB block'
    # program → declist
    # main()
    # block

    # def p_expression_plus(self, p):
    #     'expression : expression PLUS term'
    #     #    ^            ^       ^     ^
    #     #   p[0]         p[1]    p[2]  p[3]
    #     p[0] = p[1] + p[3]

    # '''expression : expression PLUS expression
    #               | expression MINUS expression
    #               | expression TIMES expression
    #               | expression DIVIDE expression
    #               # | NUMBER'''
    def p_declist(self, p):
        '''declist : dec
                   | declist dec
                   | empty'''

    def p_dec(self, p):
        '''dec : vardec
               | funcdec'''

    

    def p_empty(p):
        'empty :'
        pass