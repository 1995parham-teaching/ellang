import ply.lex as lex

from ..errors import error_collector


class Lexer:
    reserved = {
        "int": "INTEGER",
        "float": "FLOAT",
        "bool": "BOOLEAN",
        "string": "STRING",
        "function": "FUNCTION",
        "print": "PRINT",
        "println": "PRINTLN",
        "return": "RETURN",
        "len": "LEN",
        "main": "MAIN",
        "if": "IF",
        "else": "ELSE",
        "elseif": "ELSEIF",
        "while": "WHILE",
        "on": "ON",
        "where": "WHERE",
        "for": "FOR",
        "and": "AND",
        "or": "OR",
        "not": "NOT",
        "in": "IN",
        "const": "CONST",
        "struct": "STRUCT",
        "break": "BREAK",
        "continue": "CONTINUE",
    }

    tokens = [
        "ID",
        "INTEGERNUMBER",
        "FLOATNUMBER",
        "STRINGLITERAL",
        "TRUE",
        "FALSE",
        "ASSIGN",
        "SUM",
        "SUB",
        "MUL",
        "DIV",
        "MOD",
        "GT",
        "GE",
        "LT",
        "LE",
        "EQ",
        "NE",
        "LCB",
        "RCB",
        "LRB",
        "RRB",
        "LSB",
        "RSB",
        "SEMICOLON",
        "COMMA",
        "COLON",
        "DOT",
        "ARROW",
        "INCREMENT",
        "DECREMENT",
        "PLUSASSIGN",
        "MINUSASSIGN",
    ] + list(reserved.values())

    # Compound assignment operators (must come before simple operators)
    t_PLUSASSIGN = r"\+="
    t_MINUSASSIGN = r"-="
    t_INCREMENT = r"\+\+"
    t_DECREMENT = r"--"

    # Simple operators
    t_ASSIGN = r"="
    t_SUM = r"\+"
    t_SUB = r"-"
    t_MUL = r"\*"
    t_DIV = r"/"
    t_MOD = r"%"
    t_GT = r">"
    t_GE = r">="
    t_LT = r"<"
    t_LE = r"<="
    t_EQ = r"=="
    t_NE = r"!="
    t_LCB = r"{"
    t_RCB = r"}"
    t_LRB = r"\("
    t_RRB = r"\)"
    t_LSB = r"\["
    t_RSB = r"]"
    t_SEMICOLON = r";"
    t_COMMA = r","
    t_COLON = r":"
    t_DOT = r"\."
    t_ARROW = r"->"
    t_ignore = " \t"

    def t_newline(self, t):
        r"\n+"
        t.lexer.lineno += len(t.value)

    def t_COMMENT(self, t):
        r"//.*"
        pass  # No return value. Token discarded

    def t_MULTILINECOMMENT(self, t):
        r"/\*(.|\n)*?\*/"
        t.lexer.lineno += t.value.count('\n')
        pass  # No return value. Token discarded

    def t_STRINGLITERAL(self, t):
        r'"([^"\\]|\\.)*"'
        # Process escape sequences
        t.value = t.value[1:-1]  # Remove quotes
        t.value = t.value.replace('\\"', '"')
        t.value = t.value.replace('\\\\', '\\')
        t.value = t.value.replace('\\n', '\n')
        t.value = t.value.replace('\\t', '\t')
        t.value = t.value.replace('\\r', '\r')
        return t

    def t_error(self, t):
        error_collector.lexical_error(
            f"Illegal character '{t.value[0]}'", line=t.lexer.lineno, column=self._find_column(t)
        )
        t.lexer.skip(1)

    def t_ILLEGAL(self, t):
        r"\d+[a-zA-Z_]+"
        error_collector.lexical_error(
            "ID starting with digit", line=t.lexer.lineno, column=self._find_column(t)
        )

    # Removed overly broad illegal operator check that was interfering with normal operators

    def t_ID(self, t):
        r"[a-zA-Z_][a-zA-Z_0-9]*"
        t.type = self.reserved.get(t.value, "ID")
        return t

    def t_ILLEGALNUMBER(self, t):
        r"\d{1,9}\.\d*\.\d*"
        error_collector.lexical_error(
            "More than one point in a float number",
            line=t.lexer.lineno,
            column=self._find_column(t),
        )

    def t_LONGNUMBER(self, t):
        r"\d{10}[0-9.]*"
        error_collector.lexical_error(
            "Number too long", line=t.lexer.lineno, column=self._find_column(t)
        )

    def t_TRUE(self, t):
        r"True"
        return t

    def t_FALSE(self, t):
        r"False"
        return t

    def t_ILLEGALID(self, t):
        r"[A-Z][0-9a-zA-Z_]*"
        # Allow uppercase identifiers - this was too restrictive
        t.type = self.reserved.get(t.value, "ID")
        return t

    def t_FLOATNUMBER(self, t):
        r"\d{1,9}\.\d+"
        t.value = float(t.value)
        return t

    # - and + before number ??
    def t_INTEGERNUMBER(self, t):
        r"\d{1,9}"
        try:
            t.value = int(t.value)
        except ValueError:
            error_collector.lexical_error(
                f"Invalid integer literal: {t.value}",
                line=t.lexer.lineno,
                column=self._find_column(t),
            )
            t.value = 0
        return t

    def _find_column(self, token):
        """Find the column of a token."""
        if not hasattr(self, '_input_text'):
            return None

        line_start = self._input_text.rfind('\n', 0, token.lexpos) + 1
        return (token.lexpos - line_start) + 1

    def input(self, data):
        """Override input to store the text for column calculation."""
        self._input_text = data
        self.lexer.input(data)

    def token(self):
        """Get the next token."""
        return self.lexer.token()

    def build(self, **kwargs):
        self.lexer = lex.lex(module=self, **kwargs)
        return self
