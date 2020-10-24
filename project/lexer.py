import ply.lex as lex


class Lexer:
    reserved = {
        'int': 'INTEGER',
        'float': 'FLOAT',
        'bool': 'BOOLEAN',
        'void': 'VOID',
        'fun': 'FUNCTION',
        'True': 'TRUE',
        'False': 'FALSE',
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
                 'RCB'
                 'LRB',
                 'RRB',
                 'LSB',
                 'RSB',
                 'SEMICOLON',
                 'COMMA'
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

    def t_NUMBER(self, t):
        r'\d+'
        self.num_count += 1
        t.value = int(t.value)
        return t

    def t_ID(self, t):
        r'[a-zA-Z_][a-zA-Z_0-9]*'
        t.type = self.reserved.get(t.value, 'ID')  # Check for reserved words
        return t
