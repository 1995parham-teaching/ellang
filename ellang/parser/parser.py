import ply.yacc as yacc

from ..lexer import Lexer
from ..gen.tac import Elseif, Param, Rel, TAC, LValue
from ..gen.qr import QuadRuple
from ..gen.codegenerator import CodeGenerator

m = Lexer()
m.build()


class Parser:
    tokens = m.tokens

    # https://en.cppreference.com/w/c/language/operator_precedence
    precedence = (
        ("right", "ASSIGN"),
        ("left", "OR"),
        ("left", "AND"),
        ("nonassoc", "RELEXP"),
        ("nonassoc", "RELOP"),
        ("left", "GT", "LT", "NE", "EQ", "LE", "GE"),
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
        block = self.code_generator.statement_from_block(p[5])

        # we add dynamic property to distinguish variables from functions
        vardecs = []
        funcdecs = []
        for dec in p[1]:
            if dec.dec_type == "func":
                funcdecs.append(dec)
            else:
                vardecs.append(dec)

        vardec = self.code_generator.statement_from_block(vardecs)
        funcdec = self.code_generator.statement_from_block(funcdecs)

        program = TAC()
        program.code.extend(vardec.code)
        program.code.extend(block.code)
        program.code.append(QuadRuple("return", "", "", ""))
        program.code.extend(funcdec.code)

        p[0] = self.code_generator.intermediate_code(program)

    # program → declist

    # def p_expression_plus(self, p):
    #     'expression : expression PLUS term'
    #     #    ^            ^       ^     ^
    #     #   p[0]         p[1]    p[2]  p[3]
    #     p[0] = p[1] + p[3]

    @staticmethod
    def p_declist(p):
        """declist : declist dec
        | empty"""
        if len(p) == 2:
            p[0] = []
        else:
            p[0] = [*p[1], p[2]]

    @staticmethod
    def p_dec_vardec(p):
        """dec : vardec"""
        p[0] = p[1]
        p[0].dec_type = "var"

    @staticmethod
    def p_dec_fundec(p):
        """dec : funcdec"""
        p[0] = p[1]
        p[0].dec_type = "func"

    @staticmethod
    def p_type(p):
        """type : INTEGER
        | FLOAT
        | BOOLEAN"""
        # convert the types into c compatible types
        if p[1] == "int" or p[1] == "bool":
            p[0] = "int"
        else:
            p[0] = "double"

    @staticmethod
    def p_iddec(p):
        """iddec : lvalue
        | lvalue ASSIGN exp"""
        if len(p) == 2:
            p[0] = TAC(place=p[1], value="0")
        else:
            p[0] = TAC(place=p[1], value=p[3].get_value(), code=p[3].code)

    @staticmethod
    def p_idlist(p):
        """idlist : iddec
        | idlist COMMA iddec"""
        if len(p) == 2:
            p[0] = [p[1]]
        else:
            p[0] = [*p[1], p[3]]

    def p_vardec(self, p):
        """vardec : idlist COLON type SEMICOLON"""
        p[0] = TAC()
        for id in p[1]:
            p[0].code.extend(
                self.code_generator.new_var(id.place, id, p[3]).code
            )

    def p_funcdec_start(self, p):
        """funcdec_start : FUNCTION ID"""
        self.code_generator.func_start(name=p[2])
        p[0] = p[2]

    def p_funcdec(self, p):
        """funcdec : funcdec_start LRB paramdecs RRB COLON type block
        | funcdec_start LRB paramdecs RRB block"""
        return_type = "void"
        block = p[5]
        params = p[3]
        if len(p) == 8:
            return_type = p[6]
            block = p[7]

        p[0] = self.code_generator.func_end(
            params,
            self.code_generator.statement_from_block(block),
            return_type,
        )

    @staticmethod
    def p_paramdecs(p):
        """paramdecs : paramdecslist
        | empty"""
        if p[1] is not None:
            p[0] = p[1]
        else:
            p[0] = []

    @staticmethod
    def p_paramdecslist(p):
        """paramdecslist : paramdec
        | paramdecslist COMMA paramdec"""
        if len(p) == 2:
            p[0] = [p[1]]
        else:
            p[0] = [*p[1], p[3]]

    @staticmethod
    def p_paramdec(p):
        """paramdec : ID COLON type
        | ID LSB RSB COLON type"""
        if len(p) == 4:
            p[0] = Param(id=p[1], type=p[3])
        else:
            p[0] = Param(id=p[1], type=f"{p[5]}*")

    @staticmethod
    def p_block(p):
        """block : LCB scope_start stmtlist scope_end RCB"""
        p[0] = p[3]

    @staticmethod
    def p_stmtlist(p):
        """stmtlist : stmtlist stmt
        | empty"""
        if len(p) == 2:
            p[0] = []
        else:
            p[0] = [*p[1], p[2]]

    @staticmethod
    def p_lvalue(p):
        """lvalue : ID
        | ID dimention"""
        if len(p) == 2:
            p[0] = LValue(id=p[1])
        else:
            if len(p[2]) > 1:
                raise ValueError(
                    "ellang doesn't support multi dimentional arrays"
                )
            p[0] = LValue(id=p[1])

            d = p[2][0]
            p[0].size = d.get_value()
            p[0].code.extend(d.code)

    @staticmethod
    def p_dimension(p):
        """dimention : LSB exp RSB
        | dimention LSB exp RSB"""
        if len(p) == 4:
            p[0] = [p[2]]
        else:
            p[0] = [*p[1], p[3]]

    def p_case(self, p):
        """case : WHERE const COLON stmtlist"""
        p[0] = Elseif(
            condition=p[2], stmt=self.code_generator.statement_from_block(p[4])
        )

    @staticmethod
    def p_cases(p):
        """cases : cases case
        | empty"""
        if len(p) == 3:
            p[0] = [*p[1], p[2]]
        else:
            p[0] = []

    @staticmethod
    def p_stmt(p):
        """stmt : exp SEMICOLON"""
        p[0] = p[1]

    def p_stmt_for_in(self, p):
        """stmt : FOR LRB ID IN ID RRB stmt"""
        p[0] = self.code_generator.for_in(p[3], p[5], p[7])

    def p_stmt_case(self, p):
        """stmt : ON LRB exp RRB LCB cases RCB SEMICOLON"""
        p[0] = self.code_generator.where_on(p[3], p[6])

    def p_stmt_return(self, p):
        """stmt : RETURN exp SEMICOLON"""
        p[0] = self.code_generator.return_(p[2])

    def p_stmt_if(self, p):
        """
        stmt : IF LRB exp RRB stmt elseiflist %prec CONDITION
        | IF LRB exp RRB stmt elseiflist ELSE stmt
        """
        if len(p) == 7:
            stmt = None
        else:
            stmt = p[8]
        # reverse traverse of elseif list
        for e in p[6][::-1]:
            stmt = self.code_generator.if_else(e.stmt, stmt, e.condition)
        p[0] = self.code_generator.if_else(p[5], stmt, p[3])

    def p_stmt_for(self, p):
        """stmt : FOR LRB exp SEMICOLON exp SEMICOLON exp RRB stmt"""
        p[0] = self.code_generator.for_(p[9], p[3], p[5], p[7])

    @staticmethod
    def p_stmt_vardec(p):
        """stmt : vardec"""
        p[0] = p[1]

    def p_stmt_print(self, p):
        """stmt : PRINT LRB ID RRB SEMICOLON"""
        p[0] = self.code_generator.print_(p[3])

    def p_stmt_println(self, p):
        """stmt : PRINTLN LRB ID RRB SEMICOLON"""
        p[0] = self.code_generator.print_(p[3], True)

    def p_stmt_while(self, p):
        """stmt : WHILE LRB exp RRB stmt"""
        p[0] = self.code_generator.while_(p[5], p[3])

    def p_stmt_block(self, p):
        """stmt : block"""
        p[0] = self.code_generator.statement_from_block(p[1])

    @staticmethod
    def p_elseiflist(p):
        """elseiflist : empty
        | elseiflist ELSEIF LRB exp RRB stmt"""
        if len(p) == 2:
            p[0] = []
        else:
            e = Elseif(p[4], p[6])
            p[0] = [*p[1], e]

    def p_exp(self, p):
        """exp : lvalue ASSIGN exp
        | const
        | exp SUM exp
        | exp SUB exp
        | exp MUL exp
        | exp DIV exp
        | exp MOD exp
        | LRB exp RRB
        | SUB exp %prec UMINUS
        | NOT exp"""

        if len(p) == 2:
            p[0] = p[1]
        elif len(p) == 3:
            p[0] = self.code_generator.not_(p[1], p[2])
        elif len(p) == 4:
            if p[1] == "(":
                p[0] = self.code_generator.enclose(p[2])
            elif p[2] == "=":
                p[0] = self.code_generator.assignment(p[1], p[3])
            else:
                p[0] = self.code_generator.arithmetic(p[1], p[2], p[3])

    def p_exp_and(self, p):
        """exp : exp AND exp"""
        p[0] = self.code_generator.and_(p[1], p[3])

    def p_exp_or(self, p):
        """exp : exp OR exp"""
        p[0] = self.code_generator.or_(p[1], p[3])

    @staticmethod
    def p_relexp(p):
        """relexp : relexp GT exp %prec RELOP
        | relexp LT exp %prec RELOP
        | relexp NE exp %prec RELOP
        | relexp EQ exp %prec RELOP
        | relexp LE exp %prec RELOP
        | relexp GE exp %prec RELOP
        """
        p[1].operators.append(p[2])
        p[1].operands.append(p[3])
        p[0] = p[1]

    @staticmethod
    def p_exp_relative(p):
        """relexp : exp GT exp
        | exp LT exp
        | exp NE exp
        | exp EQ exp
        | exp LE exp
        | exp GE exp
        """
        p[0] = Rel(operands=[p[1], p[3]], operators=[p[2]])

    def p_exp_relexp(self, p):
        """exp : relexp %prec RELEXP"""
        rels = []
        for i, op in enumerate(p[1].operators):
            rels.append(
                self.code_generator.relative(
                    p[1].operands[i], op, p[1].operands[i + 1]
                )
            )

        if len(rels) == 1:
            p[0] = rels[0]
        else:
            p[0] = self.code_generator.and_(rels[0], rels[1])
            for rel in rels[2:]:
                p[0] = self.code_generator.and_(p[0], rel)

    def p_exp_len(self, p):
        """exp : LEN LRB lvalue RRB"""
        p[0] = self.code_generator.len_(p[3])

    def p_exp_funcall(self, p):
        """exp : ID LRB explist RRB
        | ID LRB RRB
        """
        if len(p) == 4:
            args = []
        else:
            args = p[3]
        p[0] = self.code_generator.func_call(p[1], args)

    def p_exp_value(self, p):
        """exp : lvalue"""
        p[0] = self.code_generator.variable(p[1])

    @staticmethod
    def p_const(p):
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

    @staticmethod
    def p_explist(p):
        """explist : exp
        | explist COMMA exp"""
        if len(p) == 2:
            p[0] = [p[1]]
        else:
            p[0] = [*p[1], p[3]]

    def p_scope_start(self, p):
        "scope_start : empty"
        self.code_generator.scope_start()

    def p_scope_end(self, p):
        "scope_end : empty"
        self.code_generator.scope_end()

    @staticmethod
    def p_empty(p):
        "empty :"
        print("p_empty")

    def p_error(self, p):
        print(p.value)
        raise Exception("Syntax error at", p)

    def build(self, **kwargs):
        return yacc.yacc(module=self, **kwargs)
