from .lexer import MyLexer

# Build the lexer and try it out
data = """
if 3 + 4 * 10
  + -20 *2 then price
  # this is a comment
  hi {}{{
"""

m = MyLexer()
m.build()
m.test(data)
