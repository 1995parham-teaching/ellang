import ply.yacc as yacc
from past.builtins import raw_input

from project.lexer import Lexer

m = Lexer()
m.build()

class Parser:
    tokens = m.tokens
    # def __init__(self, tokenss):
    #     tokens = tokenss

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

    def p_type(self, p):
        '''type : INTEGER
                | FLOAT
                | BOOLEAN'''

    def p_iddec(self, p):
        '''iddec : ID
                 | ID LSB exp RSB
                 | ID ASSIGN exp'''

    def p_idlist(self, p):
        '''idlist : iddec
                  | idlist COMMA iddec'''

    def p_vardec(self, p):
        '''vardec : idlist COLON type SEMICOLON'''

    def p_funcdec(self, p):
        '''funcdec : FUNCTION LRB paramdecs RRB COLON type block
                   | FUNCTION ID LRB paramdecs RRB block'''

    def p_paramdecs(self, p):
        '''paramdecs : paramdecslist
                     | empty'''

    def p_paramdecslist(self, p):
        '''paramdecslist : paramdec
                         | paramdecslist COMMA paramdec'''

    def p_paramdec(self, p):
        ''' paramdec : ID COLON type
                     | ID LSB RSB COLON type'''

    def p_block(self, p):
        '''block : LCB stmtlist RCB'''

    def p_stmtlist(self, p):
        '''stmtlist : stmt
                    | stmtlist stmt
                    | empty'''

    def p_lvalue(self, p):
        '''lvalue : ID
                  | ID LSB exp RSB'''

    def p_case(self, p):
        '''case : WHERE const COLON stmtlist'''

    def p_cases(self, p):
        '''cases : case
                | cases case
                | empty'''

    def p_stmt(self, p):
        '''stmt : RETURN exp SEMICOLON
                | exp SEMICOLON
                | block
                | vardec
                | WHILE LRB exp RRB stmt
                | ON LRB exp RRB LCB cases RCB SEMICOLON
                | FOR LRB exp SEMICOLON exp SEMICOLON exp RRB stmt
                | FOR LRB ID IN ID RRB stmt
                | IF LRB exp RRB stmt elseiflist
                | IF LRB exp RRB stmt elseiflist ELSE stmt
                | PRINT LRB ID RRB'''

    def p_elseiflist(self, p):
        '''elseiflist : ELSEIF LRB exp RRB stmt
                      | elseiflist ELSEIF LRB exp RRB stmt
                      | empty'''

    def p_relopexp(self, p):
        '''relopexp : exp relop exp
                    | relopexp relop exp'''

    def p_exp(self, p):
        '''exp : lvalue ASSIGN exp
               | exp operator exp
               | relopexp
               | const
               | lvalue
               | ID LRB explist RRB
               | LRB exp RRB
               | ID LRB RRB
               | SUB exp
               | NOT exp'''

    def p_operator(self, p):
        '''operator : AND
                    | OR
                    | SUM
                    | SUB
                    | MUL
                    | DIV
                    | MOD'''

    def p_const(self, p):
        '''const : INTEGERNUMBER
                 | FLOATNUMBER
                 | TRUE
                 | FALSE'''

    def p_relop(self, p):
        '''relop : GT
                 | LT
                 | NE
                 | EQ
                 | LE
                 | GE'''

    def p_explist(self, p):
        '''explist : exp
                   | explist COMMA exp'''

    def p_empty(self, p):
        'empty :'
        pass

    def p_error(self, p):
        print("Syntax error in input")

    def build(self, **kwargs):
        self.parser = yacc.yacc(module=self, **kwargs)

    def test(self):
        while True:
            try:
                s = raw_input('calc > ')
            except EOFError:
                break
            if not s: continue
            result = self.parser.parse(s)
            print(result)

parser = Parser()
parser.build()
parser.test()