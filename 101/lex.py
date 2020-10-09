# ------------------------------------------------------------
# tokenizer for a simple expression evaluator for
# numbers and +,-,*,/
# ------------------------------------------------------------
import ply.lex as lex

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

# Regular experession rules for tokens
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
def t_NUMBER(t):
    r'\d+'
    t.value = int(t.value)
    return t


def t_ID(t):
    r'[a-zA-Z_][a-zA-Z_0-9]*'
    t.type = reserved.get(t.value, 'ID')  # Check for reserved words
    return t


# def t_COMMENT(t):
#     r'\#.*'
#     pass
#     # No return value. Token discarded

def t_lbrace(t):
    r'\{'
    t.type = '{'  # Set token type to the expected literal
    return t


# Define a rule so we can track line numbers
def t_newline(t):
    r'\n+'
    t.lexer.lineno += len(t.value)


# A string containing ignored characters (spaces and tabs)
t_ignore = ' \t'


# Error handling rule
def t_error(t):
    print("Illegal character '%s'", t.value[0])
    t.lexer.skip(1)  # Skip ahead one character


# Build the lexer
lexer = lex.lex()

# Test it out
data = '''
if 3 + 4 * 10
  + -20 *2 then price
  # this is a comment
  hi {}{{
'''

# Give the lexer some input
lexer.input(data)

# Tokenize
while True:
    tok = lexer.token()
    if not tok:
        break  # No more input
    print(tok.type, tok.value, tok.lineno, tok.lexpos)

# for tok in lexer:
#     print(tok)
