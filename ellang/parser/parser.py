import ply.yacc as yacc

from ..lexer import Lexer
from ..gen.tac import TAC
from ..gen.codegenerator import CodeGenerator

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
        ("right", "UMINUS"),
        ("left", "NOT"),
        ("nonassoc", "CONDITION"),
        ("nonassoc", "ELSE", "ELSEIF"),
    )

    def __init__(self):
        self.code_generator = CodeGenerator()

    def p_program(self, p):
        "program : declist MAIN LRB RRB block"
        code = self.code_generator.intermediate_code_return(
            self.code_generator.statement_from_block(p[5])
        )
        print(code)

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
        p[0] = p[1]

    def p_iddec(self, p):
        """iddec : lvalue
        | lvalue ASSIGN exp"""
        if len(p) == 2:
            p[0] = TAC(place=p[1], value="0")
        else:
            p[0] = TAC(place=p[1], value=p[3].get_value())

    def p_idlist(self, p):
        """idlist : iddec
        | idlist COMMA iddec"""
        if len(p) == 2:
            p[0] = [p[1]]
        else:
            p[0] = [*p[1], p[3]]

    def p_vardec(self, p):
        """vardec : idlist COLON type SEMICOLON"""
        for id in p[1]:
            self.code_generator.new_var(id.place, id.get_value(), p[3])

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
        p[0] = p[2]

    def p_stmtlist(self, p):
        """stmtlist : stmtlist stmt
        | empty"""
        if len(p) == 2:
            p[0] = []
        else:
            p[0] = [*p[1], p[2]]

    def p_lvalue(self, p):
        """lvalue : ID
        | ID dimention"""
        if len(p) == 2:
            p[0] = p[1]
        else:
            p[0] = p[1]
            for d in p[2]:
                p[0] += f"[{d}]"

    def p_dimension(self, p):
        """dimention : LSB exp RSB
        | dimention LSB exp RSB"""
        if len(p) == 4:
            c = self.code_generator.cast(p[2].get_value(), "int")
            p[0] = [c]
        else:
            c = self.code_generator.cast(p[3].get_value(), "int")
            p[0] = [*p[1], c]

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
        | WHILE LRB exp RRB stmt
        | vardec"""
        if len(p) == 3:
            p[0] = p[1]

        print("p_stmt")

    def p_stmt_block(self, p):
        """stmt : block"""
        p[0] = self.code_generator.statement_from_block(p[1])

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
        | ID LRB explist RRB
        | ID LRB RRB
        | SUB exp %prec UMINUS
        | NOT exp
        | lvalue"""

        if len(p) == 2:
            p[0] = p[1]
        elif len(p) == 3:
            p[0] = self.code_generator.not_(p[1], p[2])
        elif len(p) == 4:
            if p[1] == "(":
                p[0] = self.code_generator.enclose(p[2])
            else:
                p[0] = self.code_generator.arithmetic(p[1], p[2], p[3])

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
        if len(p) == 2:
            p[0] = [p[1]]
        else:
            p[0] = [*p[1], p[3]]

    def p_empty(self, p):
        "empty :"
        print("p_empty")

    def p_error(self, p):
        print(p.value)
        raise Exception("Syntax error at", p)

    def build(self, **kwargs):
        return yacc.yacc(module=self, **kwargs)
