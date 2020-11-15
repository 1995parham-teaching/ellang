import ply.yacc as yacc
from past.builtins import raw_input

from project.lexer import Lexer

m = Lexer()
m.build()


class Parser:
    tokens = m.tokens

    # https://en.cppreference.com/w/c/language/operator_precedence
    precedence = (
        ('left', 'GT', 'LT', 'NE', 'EQ', 'LE', 'GE'),
        ('left', 'ASSIGN'),
        ('left', 'OR'),
        ('left', 'AND'),
        ('left', 'SUM', 'SUB'),
        ('left', 'MUL', 'DIV', 'MOD'),
    )

    # def __init__(self, tokenss):
    #     tokens = tokenss

    def p_program(self, p):
        # 'program : declist MAIN LRB RRB block'
        'program : MAIN LRB RRB block'
        print("p_program")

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
    #               # | NUMBER''


    # def p_declist(self, p):
    #     '''declist : dec
    #                | declist dec
    #                | empty'''
    #
    #     print("p_declist")
    #
    # def p_dec(self, p):
    #     '''dec : vardec
    #            | funcdec'''
    #     print("p_dec")

    def p_type(self, p):
        '''type : INTEGER
                | FLOAT
                | BOOLEAN'''
        print("p_type")
    #     p[0] = p[1]

    def p_iddec(self, p):
        '''iddec : lvalue
                 | lvalue LSB exp RSB
                 | lvalue ASSIGN exp'''
        print("p_iddec")
    #     if len(p) == 2:
    #         p[0] = p[1]
    #     elif len(p) == 4:
    #         p[1] = p[3]


    def p_idlist(self, p):
        '''idlist : iddec
                  | idlist COMMA iddec'''
        print("p_idlist")

    def p_vardec(self, p):
        '''vardec : idlist COLON type SEMICOLON'''
        print("p_vardec")

    # def p_funcdec(self, p):
    #     '''funcdec : FUNCTION ID LRB paramdecs RRB COLON type block
    #                | FUNCTION ID LRB paramdecs RRB block'''
    #     print("p_funcdec")
    #
    # def p_paramdecs(self, p):
    #     '''paramdecs : paramdecslist
    #                  | empty'''
    #     print("p_paramdecs")
    #
    # def p_paramdecslist(self, p):
    #     '''paramdecslist : paramdec
    #                      | paramdecslist COMMA paramdec'''
    #     print("p_paramdecslist")
    #
    # def p_paramdec(self, p):
    #     ''' paramdec : ID COLON type
    #                  | ID LSB RSB COLON type'''
    #     print("p_paramdec")

    def p_block(self, p):
        '''block : LCB stmtlist RCB'''
        print("p_block")

    def p_stmtlist(self, p):
        '''stmtlist : stmtlist stmt
                    | empty'''
        print("p_stmtlist")

    # This causes a shift reduce warning
    # lvalue -> ID LSB exp RSB
    # or
    # lvalue -> ID
    # then
    # iddec - > lvalue LSB exp RSB
    # the shifting is the best and correct way so I just don't do anything and let the warning stay
    def p_lvalue(self, p):
        '''lvalue : ID
                  | ID LSB exp RSB'''
        print("p_lvalue")

    # def p_case(self, p):
    #     '''case : WHERE const COLON stmtlist'''
    #     print("p_case")
    #
    # def p_cases(self, p):
    #     '''cases : case
    #             | cases case
    #             | empty'''
    #     print("p_cases")
    #
    def p_stmt(self, p):
        '''stmt : exp SEMICOLON
                | vardec
                | FOR LRB exp SEMICOLON exp SEMICOLON exp RRB stmt'''
    #     '''stmt : RETURN exp SEMICOLON
    #             | exp SEMICOLON
    #             | block
    #             | vardec
    #             | WHILE LRB exp RRB stmt
    #             | ON LRB exp RRB LCB cases RCB SEMICOLON
    #             | FOR LRB ID IN ID RRB stmt
    #             | IF LRB exp RRB stmt elseiflist
    #             | IF LRB exp RRB stmt elseiflist ELSE stmt
    #             | PRINT LRB ID RRB'''
        print("p_stmt")

    # def p_elseiflist(self, p):
    #     '''elseiflist : ELSEIF LRB exp RRB stmt
    #                   | elseiflist ELSEIF LRB exp RRB stmt
    #                   | empty'''
    #     print("p_elseiflist")

    def p_relopexp(self, p):
        '''relopexp : exp GT exp
                    | exp LT exp
                    | exp NE exp
                    | exp EQ exp
                    | exp LE exp
                    | exp GE exp'''

    #     '''relopexp : exp relop exp
    #                 | relopexp relop exp'''
        print("p_relopexp")

    def p_exp(self, p):
        '''exp : lvalue ASSIGN exp
               | const
               | exp AND exp
               | exp OR exp
               | exp SUM exp
               | exp SUB exp
               | exp MUL exp
               | exp DIV exp
               | exp MOD exp
               | lvalue
               | relopexp
               | LRB exp RRB'''
    #
    #            | ID LRB explist RRB
    #
    #            | ID LRB RRB
    #            | SUB exp
    #            | NOT exp'''
        print("p_exp")

    def p_const(self, p):
        '''const : INTEGERNUMBER
                 | FLOATNUMBER
                 | TRUE
                 | FALSE'''
        print("p_const")
    #     print(p[1])
    #     # p[0] = p[1]
    #

    # def p_explist(self, p):
    #     '''explist : exp
    #                | explist COMMA exp'''
    #     print("p_explist")

    def p_empty(self, p):
        'empty :'
        print("p_empty")
        pass

    def p_error(self, p):
        print("Syntax error in input")

    def build(self, **kwargs):
        self.parser = yacc.yacc(module=self, **kwargs)

    def test(self):
        # f = open("../test3.txt")
        # s = f.read()
        # result = self.parser.parse(s)
        # print(result)
        while True:
            try:
                s = raw_input('calc > ')
            except EOFError:
                break
            if not s: continue
            result = self.parser.parse(s)
            print(result)

# -4*(3-5)

parser = Parser()
parser.build()
parser.test()
