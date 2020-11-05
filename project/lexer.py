import ply.lex as lex


class Lexer:
    reserved = {
        'int': 'INTEGER',
        'float': 'FLOAT',
        'bool': 'BOOLEAN',
        'fun': 'FUNCTION',
        'print': 'PRINT',
        'return': 'RETURN',
        'main': 'MAIN',
        'if': 'IF',
        'else': 'ELSE',
        'elseif': 'ELSEIF',
        'while': 'WHILE',
        'on': 'ON',
        'where': 'WHERE',
        'for': 'FOR',
        'and': 'AND',
        'or': 'OR',
        'not': 'NOT',
        'in': 'IN',
    }

    tokens = [
                 'ID',
                 'INTEGERNUMBER',
                 'FLOATNUMBER',
                 'TRUE',
                 'FALSE',
                 'ASSIGN',
                 'SUM',
                 'SUB',
                 'MUL',
                 'DIV',
                 'MOD',
                 'GT',
                 'GE',
                 'LT',
                 'LE',
                 'EQ',
                 'NE',
                 'LCB',
                 'RCB',
                 'LRB',
                 'RRB',
                 'LSB',
                 'RSB',
                 'SEMICOLON',
                 'COMMA',
                 'COLON',
                 'ERROR',
             ] + list(reserved.values())

    t_ASSIGN = r'='
    t_SUM = r'\+'
    t_SUB = r'-'
    t_MUL = r'\*'
    t_DIV = r'/'
    t_MOD = r'%'
    t_GT = r'>'
    t_GE = r'>='
    t_LT = r'<'
    t_LE = r'<='
    t_EQ = r'=='
    t_NE = r'!='
    t_LCB = r'{'
    t_RCB = r'}'
    t_LRB = r'\('
    t_RRB = r'\)'
    t_LSB = r'\['
    t_RSB = r']'
    t_SEMICOLON = r';'
    t_COMMA = r','
    t_COLON = r':'
    t_ignore = ' \t'

    def t_newline(self, t):
        r'\n+'
        t.lexer.lineno += len(t.value)

    def t_error(self, t):
        print("Illegal character '%s'", t.value[0])
        t.lexer.skip(1)

    def t_ILLEGAL(self, t):
        r'\d+[a-zA-Z_]+'
        print("ERROR, ID starting with digit")

    def t_ILLEGALOPERATOR(self, t):
        r'[\%\/\+\-\*](\s*[\%\/\+\-\*]+)+'
        print("ERROR, Operators beside each other")

    def t_ID(self, t):
        r'[a-z_][a-zA-Z_0-9]*'
        t.type = self.reserved.get(t.value, 'ID')
        return t

    def t_ILLEGALNUMBER(self, t):
        r'\d{1,9}\.\d*\.\d*'
        print("ERROR, more than one point in a float number")

    def t_LONGNUMBER(self, t):
        r'\d{10}[0-9.]*'
        print("ERROR, long number")

    def t_TRUE(self, t):
        r'True'
        return t

    def t_FALSE(self, t):
        r'False'
        return t

    def t_ILLEGALID(self, t):
        r'[A-Z][0-9a-zA-Z_]*'
        print("ERROR, ID staring with capital letter")

    def t_FLOATNUMBER(self, t):
        r'\d{1,9}\.\d+'
        t.value = float(t.value)
        return t

    # - and + before number ??
    def t_INTEGERNUMBER(self, t):
        r'\d{1,9}'
        t.value = int(t.value)
        return t

    def build(self, **kwargs):
        self.lexer = lex.lex(module=self, **kwargs)

    def test(self, data):
        self.lexer.input(data)
        for tok in self.lexer:
            print(tok)
        # while True:
        #     tok = self.lexer.token()
        #     if not tok:
        #         break  # No more input
        #     print(tok.type, tok.value, tok.lineno, tok.lexpos)
