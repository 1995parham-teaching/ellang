# ------------------------------------------------------------
# tokenizer for a simple expression evaluator for
# numbers and +,-,*,/
# ------------------------------------------------------------
import ply.lex as lex
import ply.yacc as yacc
from past.builtins import raw_input


class MyLexer:
    def __init__(self):
        self.num_count = 0

    reserved = {
        'if': 'IF',
        'then': 'THEN',
        'else': 'ELSE',
        'while': 'WHILE',
    }

    # List of token names. This is always required
    tokens = [
                 'NUMBER',
                 'PLUS',
                 'MINUS',
                 'TIMES',
                 'DIVIDE',
                 'LPAREN',
                 'RPAREN',
                 'ID',
                 'COMMENT',
             ] + list(reserved.values())

    literals = "{}"

    # Regular expression rules for tokens
    t_PLUS = r'\+'
    t_MINUS = r'-'
    t_TIMES = r'\*'
    t_DIVIDE = r'/'
    t_LPAREN = r'\('
    t_RPAREN = r'\)'
    t_ignore_COMMENT = r'\#.*'

    # A regular expression rule with some action code
    # Matches numbers and converts the string into a Python integer
    # t is an instance of LexToken
    def t_NUMBER(self, t):
        r'\d+'
        self.num_count += 1
        t.value = int(t.value)
        return t

    def t_ID(self, t):
        r'[a-zA-Z_][a-zA-Z_0-9]*'
        t.type = self.reserved.get(t.value, 'ID')  # Check for reserved words
        return t

    # def t_COMMENT(t):
    #     r'\#.*'
    #     pass
    #     # No return value. Token discarded

    def t_lbrace(self, t):
        r'\{'
        t.type = '{'  # Set token type to the expected literal
        return t

    # Define a rule so we can track line numbers
    def t_newline(self, t):
        r'\n+'
        t.lexer.lineno += len(t.value)

    # A string containing ignored characters (spaces and tabs)
    t_ignore = ' \t'

    # Error handling rule
    def t_error(self, t):
        print("Illegal character '%s'", t.value[0])
        t.lexer.skip(1)  # Skip ahead one character

    # Build the lexer
    def build(self, **kwargs):
        self.lexer = lex.lex(module=self, **kwargs)

    # Test it output
    def test(self, data):
        # Give the lexer some input
        self.lexer.input(data)
        # Tokenize
        while True:
            tok = self.lexer.token()  # Returns a LexToken instance or None in case of end of the file
            if not tok:
                break  # No more input
            print(tok.type, tok.value, tok.lineno, tok.lexpos)

        # for tok in lexer:
        #     print(tok)


# Build the lexer and try it out
data = '''
if 3 + 4 * 10
  + -20 *2 then price
  # this is a comment
  hi {}{{
'''

m = MyLexer()
m.build()
m.test(data)


class MyParser:
    # Get the token map from the lexer. This is required.
    tokens = m.tokens

    def __init__(self):
        pass

    def p_expression_plus(self, p):
        'expression : expression PLUS term'
        #    ^            ^       ^     ^
        #   p[0]         p[1]    p[2]  p[3]
        p[0] = p[1] + p[3]

    def p_expression_minus(self, p):
        'expression : expression MINUS term'
        p[0] = p[1] - p[3]

    def p_expression_term(self, p):
        'expression : term'
        p[0] = p[1]

    def p_times_div_operators(self, p):
        '''term : term TIMES factor
                | term DIVIDE factor'''
        if p[2] == '*':
            p[0] = p[1] * p[3]
        elif p[2] == '/':
            p[0] = p[1] / p[3]

    def p_term_factor(self, p):
        'term : factor'
        p[0] = p[1]

    def p_factor_num(self, p):
        'factor : NUMBER'
        p[0] = p[1]

    def p_factor_expr(self, p):
        'factor : LPAREN expression RPAREN'
        p[0] = p[2]

    # Error rule for syntax errors
    def p_error(self, p):
        print("Syntax error in input")

    def p_empty(self, p):
        'empty :'
        pass

    # def p_optitem(self, p):
    #     'optitem : item'
    #     '        | empty'

    # Build the parser
    def build(self, **kwargs):
        self.parser = yacc.yacc(module=self, **kwargs)

    # Test it output
    def test(self):
        while True:
            try:
                s = raw_input('calc > ')
            except EOFError:
                break
            if not s: continue
            result = self.parser.parse(s)
            print(result)


parser = MyParser()
parser.build()
parser.test()


class AmbiguousGrammarParser:
    # Get the token map from the lexer. This is required.
    tokens = m.tokens

    # This specifies that PLUS/MINUS have the same precedence level and are left-associative
    # Tokens are ordered from lowest to highest precedence
    precedence = (
        ('left', 'PLUS', 'MINUS'),
        ('left', 'TIMES', 'DIVIDE'),
    )

    def __init__(self):
        pass

    def p_expression(self, p):
        '''expression : expression PLUS expression
                      | expression MINUS expression
                      | expression TIMES expression
                      | expression DIVIDE expression
                      | NUMBER'''
