import ply.yacc as yacc
from project.lexer import Lexer
from project.tac import TAC
from project.codegenerator import CodeGenerator

m = Lexer()
m.build()


class Parser:
    tokens = m.tokens

    # https://en.cppreference.com/w/c/language/operator_precedence
    precedence = (
        ("left", "GT", "LT", "NE", "EQ", "LE", "GE"),
        ("right", "ASSIGN"),
        ("left", "OR"),
        ("left", "AND"),
        ("left", "SUM", "SUB"),
        ("left", "MUL", "DIV", "MOD"),
        ('right', 'UMINUS'),
        ("left", "NOT"),
        ("nonassoc", "CONDITION"),
        ("nonassoc", "ELSE", "ELSEIF"),
    )

    def __init__(self):
        self.codeGenerator = CodeGenerator()
    #     self.tempCount = 0

    def p_program(self, p):
        "program : declist MAIN LRB RRB block"
        self.codeGenerator.intermediate_code_return()
        print("p_program")

    # program → declist

    # def p_expression_plus(self, p):
    #     'expression : expression PLUS term'
    #     #    ^            ^       ^     ^
    #     #   p[0]         p[1]    p[2]  p[3]
    #     p[0] = p[1] + p[3]

    def p_declist(self, p):
        """declist : declist dec
        | empty"""

        print("p_declist")

    def p_dec(self, p):
        """dec : vardec
        | funcdec"""
        print("p_dec")

    def p_type(self, p):
        """type : INTEGER
        | FLOAT
        | BOOLEAN"""
        print("p_type")

    #     p[0] = p[1]

    def p_iddec(self, p):
        """iddec : lvalue
        | lvalue ASSIGN exp"""
        print("p_iddec")

    #     if len(p) == 2:
    #         p[0] = p[1]
    #     elif len(p) == 4:
    #         p[1] = p[3]

    def p_idlist(self, p):
        """idlist : iddec
        | idlist COMMA iddec"""
        print("p_idlist")

    def p_vardec(self, p):
        """vardec : idlist COLON type SEMICOLON"""
        print("p_vardec")

    def p_funcdec(self, p):
        """funcdec : FUNCTION ID LRB paramdecs RRB COLON type block
        | FUNCTION ID LRB paramdecs RRB block"""
        print("p_funcdec")

    def p_paramdecs(self, p):
        """paramdecs : paramdecslist
        | empty"""
        print("p_paramdecs")

    def p_paramdecslist(self, p):
        """paramdecslist : paramdec
        | paramdecslist COMMA paramdec"""
        print("p_paramdecslist")

    def p_paramdec(self, p):
        """paramdec : ID COLON type
        | ID LSB RSB COLON type"""
        print("p_paramdec")

    def p_block(self, p):
        """block : LCB stmtlist RCB"""
        print("p_block")

    def p_stmtlist(self, p):
        """stmtlist : stmtlist stmt
        | empty"""
        print("p_stmtlist")

    def p_lvalue(self, p):
        """lvalue : ID
        | ID dimention"""
        print("p_lvalue")

    # let's see if I can handle multi dimension array
    def p_dimension(self, p):
        """dimention : LSB exp RSB
        | dimention LSB exp RSB"""

    def p_case(self, p):
        """case : WHERE const COLON stmtlist"""
        print("p_case")

    def p_cases(self, p):
        """cases : cases case
        | empty"""
        print("p_cases")

    def p_stmt(self, p):
        """stmt : exp SEMICOLON
        | FOR LRB exp SEMICOLON exp SEMICOLON exp RRB stmt
        | IF LRB exp RRB stmt elseiflist %prec CONDITION
        | PRINT LRB ID RRB SEMICOLON
        | IF LRB exp RRB stmt elseiflist ELSE stmt
        | FOR LRB ID IN ID RRB stmt
        | RETURN exp SEMICOLON
        | ON LRB exp RRB LCB cases RCB SEMICOLON
        | block
        | WHILE LRB exp RRB stmt
        | vardec"""

        print("p_stmt")

    def p_elseiflist(self, p):
        """elseiflist : empty
        | elseiflist ELSEIF LRB exp RRB stmt"""
        print("p_elseiflist")

    def p_exp(self, p):
        """exp : lvalue ASSIGN exp
        | const
        | exp AND exp
        | exp OR exp
        | exp SUM exp
        | exp SUB exp
        | exp MUL exp
        | exp DIV exp
        | exp MOD exp
        | exp GT exp
        | exp LT exp
        | exp NE exp
        | exp EQ exp
        | exp LE exp
        | exp GE exp
        | LRB exp RRB
        | lvalue LRB explist RRB
        | lvalue LRB RRB
        | SUB exp %prec UMINUS
        | NOT exp
        | lvalue"""

        if len(p) == 2:
            p[0] = p[1]
        elif len(p) == 3:
            self.codeGenerator.generate_not(p)
        else:
            self.codeGenerator.generate_arithmetic_code(p)

        print("p_exp")

    def p_const(self, p):
        """const : INTEGERNUMBER
        | FLOATNUMBER
        | TRUE
        | FALSE"""
        print("p_const")
        p[0] = TAC()
        if p[1] == "True":
            p[1] = 1
        elif p[1] == "False":
            p[1] = 0
        p[0].value = str(p[1])

    def p_explist(self, p):
        """explist : exp
        | explist COMMA exp"""
        print("p_explist")

    def p_empty(self, p):
        "empty :"
        print("p_empty")
        pass

    # def new_temp(self):
    #     temp = "T" + str(self.tempCount)
    #     self.tempCount += 1
    #     return temp

    def p_error(self, p):
        print(p.value)
        raise Exception("Syntax error at", p)

    def build(self, **kwargs):
        self.parser = yacc.yacc(module=self, **kwargs)

    def test(self):
        # f = open("../test3.txt")
        # s = f.read()
        # result = self.parser.parse(s)
        # print(result)
        while True:
            try:
                s = input("calc > ")
            except EOFError:
                break
            if not s:
                continue
            result = self.parser.parse(s)
            print(result)


parser = Parser()
parser.build()
parser.test()
