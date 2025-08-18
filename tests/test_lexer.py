from ellang.errors import error_collector
from ellang.lexer import Lexer


class TestLexer:
    """Test cases for the enhanced lexer."""

    def setup_method(self):
        """Set up test fixtures before each test method."""
        self.lexer = Lexer()
        self.lexer.build()
        error_collector.clear()

    def teardown_method(self):
        """Clean up after each test method."""
        error_collector.clear()

    def tokenize(self, text):
        """Helper method to tokenize text and return list of tokens."""
        self.lexer.input(text)
        tokens = []
        while True:
            tok = self.lexer.token()
            if not tok:
                break
            tokens.append((tok.type, tok.value))
        return tokens

    def test_basic_tokens(self):
        """Test basic token recognition."""
        text = "int x = 42;"
        tokens = self.tokenize(text)
        expected = [
            ('INTEGER', 'int'),
            ('ID', 'x'),
            ('ASSIGN', '='),
            ('INTEGERNUMBER', 42),
            ('SEMICOLON', ';'),
        ]
        assert tokens == expected

    def test_keywords(self):
        """Test keyword recognition."""
        text = "if else while for function main"
        tokens = self.tokenize(text)
        expected = [
            ('IF', 'if'),
            ('ELSE', 'else'),
            ('WHILE', 'while'),
            ('FOR', 'for'),
            ('FUNCTION', 'function'),
            ('MAIN', 'main'),
        ]
        assert tokens == expected

    def test_operators(self):
        """Test operator recognition."""
        text = "+ - * / % == != < <= > >= = += -="
        tokens = self.tokenize(text)
        expected = [
            ('SUM', '+'),
            ('SUB', '-'),
            ('MUL', '*'),
            ('DIV', '/'),
            ('MOD', '%'),
            ('EQ', '=='),
            ('NE', '!='),
            ('LT', '<'),
            ('LE', '<='),
            ('GT', '>'),
            ('GE', '>='),
            ('ASSIGN', '='),
            ('PLUSASSIGN', '+='),
            ('MINUSASSIGN', '-='),
        ]
        assert tokens == expected

    def test_increment_decrement(self):
        """Test increment and decrement operators."""
        text = "++ --"
        tokens = self.tokenize(text)
        expected = [('INCREMENT', '++'), ('DECREMENT', '--')]
        assert tokens == expected

    def test_string_literals(self):
        """Test string literal recognition."""
        text = '"hello world" "escaped \\"quotes\\"" "newline\\n"'
        tokens = self.tokenize(text)
        expected = [
            ('STRINGLITERAL', 'hello world'),
            ('STRINGLITERAL', 'escaped "quotes"'),
            ('STRINGLITERAL', 'newline\n'),
        ]
        assert tokens == expected

    def test_numbers(self):
        """Test number recognition."""
        text = "42 3.14159 0 999"
        tokens = self.tokenize(text)
        expected = [
            ('INTEGERNUMBER', 42),
            ('FLOATNUMBER', 3.14159),
            ('INTEGERNUMBER', 0),
            ('INTEGERNUMBER', 999),
        ]
        assert tokens == expected

    def test_boolean_literals(self):
        """Test boolean literal recognition."""
        text = "True False"
        tokens = self.tokenize(text)
        expected = [('TRUE', 'True'), ('FALSE', 'False')]
        assert tokens == expected

    def test_identifiers(self):
        """Test identifier recognition."""
        text = "variable_name _private camelCase CONSTANT_VALUE"
        tokens = self.tokenize(text)
        expected = [
            ('ID', 'variable_name'),
            ('ID', '_private'),
            ('ID', 'camelCase'),
            ('ID', 'CONSTANT_VALUE'),
        ]
        assert tokens == expected

    def test_comments(self):
        """Test comment handling."""
        text = """
        // This is a line comment
        x = 42; // End of line comment
        /* This is a
           multi-line comment */
        y = 24;
        """
        tokens = self.tokenize(text)
        expected = [
            ('ID', 'x'),
            ('ASSIGN', '='),
            ('INTEGERNUMBER', 42),
            ('SEMICOLON', ';'),
            ('ID', 'y'),
            ('ASSIGN', '='),
            ('INTEGERNUMBER', 24),
            ('SEMICOLON', ';'),
        ]
        assert tokens == expected

    def test_delimiters(self):
        """Test delimiter recognition."""
        text = "{ } ( ) [ ] ; , : . ->"
        tokens = self.tokenize(text)
        expected = [
            ('LCB', '{'),
            ('RCB', '}'),
            ('LRB', '('),
            ('RRB', ')'),
            ('LSB', '['),
            ('RSB', ']'),
            ('SEMICOLON', ';'),
            ('COMMA', ','),
            ('COLON', ':'),
            ('DOT', '.'),
            ('ARROW', '->'),
        ]
        assert tokens == expected

    def test_new_keywords(self):
        """Test new keyword recognition."""
        text = "string const struct break continue"
        tokens = self.tokenize(text)
        expected = [
            ('STRING', 'string'),
            ('CONST', 'const'),
            ('STRUCT', 'struct'),
            ('BREAK', 'break'),
            ('CONTINUE', 'continue'),
        ]
        assert tokens == expected

    def test_complex_expression(self):
        """Test tokenization of complex expressions."""
        text = 'name = "John"; age = 25; if (age >= 18) { print("Adult"); }'
        tokens = self.tokenize(text)
        expected = [
            ('ID', 'name'),
            ('ASSIGN', '='),
            ('STRINGLITERAL', 'John'),
            ('SEMICOLON', ';'),
            ('ID', 'age'),
            ('ASSIGN', '='),
            ('INTEGERNUMBER', 25),
            ('SEMICOLON', ';'),
            ('IF', 'if'),
            ('LRB', '('),
            ('ID', 'age'),
            ('GE', '>='),
            ('INTEGERNUMBER', 18),
            ('RRB', ')'),
            ('LCB', '{'),
            ('PRINT', 'print'),
            ('LRB', '('),
            ('STRINGLITERAL', 'Adult'),
            ('RRB', ')'),
            ('SEMICOLON', ';'),
            ('RCB', '}'),
        ]
        assert tokens == expected

    def test_function_definition(self):
        """Test tokenization of function definitions."""
        text = """
        fun factorial(n: int): int {
            if (n <= 1) {
                return 1;
            }
            return n * factorial(n - 1);
        }
        """
        tokens = self.tokenize(text)
        # Check that we get the major tokens without worrying about exact order
        token_types = [t[0] for t in tokens]
        assert 'FUNCTION' in token_types
        assert 'ID' in token_types  # factorial, n
        assert 'INTEGER' in token_types
        assert 'RETURN' in token_types
        assert 'IF' in token_types

    def test_array_syntax(self):
        """Test tokenization of array syntax."""
        text = "arr[10]: int; arr[0] = 42;"
        tokens = self.tokenize(text)
        expected = [
            ('ID', 'arr'),
            ('LSB', '['),
            ('INTEGERNUMBER', 10),
            ('RSB', ']'),
            ('COLON', ':'),
            ('INTEGER', 'int'),
            ('SEMICOLON', ';'),
            ('ID', 'arr'),
            ('LSB', '['),
            ('INTEGERNUMBER', 0),
            ('RSB', ']'),
            ('ASSIGN', '='),
            ('INTEGERNUMBER', 42),
            ('SEMICOLON', ';'),
        ]
        assert tokens == expected

    def test_whitespace_handling(self):
        """Test that whitespace is properly ignored."""
        text1 = "x=42;"
        text2 = "x = 42 ;"
        text3 = "  x   =   42  ;  "

        tokens1 = self.tokenize(text1)
        tokens2 = self.tokenize(text2)
        tokens3 = self.tokenize(text3)

        # All should produce the same tokens
        assert tokens1 == tokens2 == tokens3

    def test_line_counting(self):
        """Test that line numbers are tracked correctly."""
        text = """x = 1;
        y = 2;
        z = 3;"""

        self.lexer.input(text)

        # First token should be at line 1
        tok1 = self.lexer.token()
        assert tok1.lineno == 1

        # Skip to find tokens on other lines
        while True:
            tok = self.lexer.token()
            if not tok:
                break
            if tok.value == 'y':
                assert tok.lineno == 2
            elif tok.value == 'z':
                assert tok.lineno == 3

    def test_error_recovery(self):
        """Test error handling and recovery."""
        text = "x = 42; @ y = 24;"  # @ is illegal character

        tokens = self.tokenize(text)

        # Should still tokenize the valid parts
        assert ('ID', 'x') in tokens
        assert ('INTEGERNUMBER', 42) in tokens
        assert ('ID', 'y') in tokens
        assert ('INTEGERNUMBER', 24) in tokens

        # Should have reported an error
        assert error_collector.has_errors()

    def test_reserved_word_vs_identifier(self):
        """Test that reserved words take precedence over identifiers."""
        text = "if iff ifx"
        tokens = self.tokenize(text)
        expected = [('IF', 'if'), ('ID', 'iff'), ('ID', 'ifx')]
        assert tokens == expected

    def test_escape_sequences_in_strings(self):
        """Test various escape sequences in string literals."""
        text = r'"tab\there" "quote\"here" "backslash\\here" "newline\nhere"'
        tokens = self.tokenize(text)
        expected = [
            ('STRINGLITERAL', 'tab\there'),
            ('STRINGLITERAL', 'quote"here'),
            ('STRINGLITERAL', 'backslash\\here'),
            ('STRINGLITERAL', 'newline\nhere'),
        ]
        assert tokens == expected

    def test_edge_cases(self):
        """Test edge cases and boundary conditions."""
        # Empty input
        tokens = self.tokenize("")
        assert tokens == []

        # Only whitespace
        tokens = self.tokenize("   \t\n  ")
        assert tokens == []

        # Only comments
        tokens = self.tokenize("// just a comment")
        assert tokens == []

        # Single character tokens
        tokens = self.tokenize(";")
        assert tokens == [('SEMICOLON', ';')]

    def test_compound_assignment_precedence(self):
        """Test that compound assignment operators are recognized before simple ones."""
        text = "+= -= + - ++ --"
        tokens = self.tokenize(text)
        expected = [
            ('PLUSASSIGN', '+='),
            ('MINUSASSIGN', '-='),
            ('SUM', '+'),
            ('SUB', '-'),
            ('INCREMENT', '++'),
            ('DECREMENT', '--'),
        ]
        assert tokens == expected
