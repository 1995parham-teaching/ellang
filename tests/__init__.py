"""
Test package for ellang compiler.

This package contains comprehensive tests for all components of the ellang compiler:
- Lexical analysis (lexer)
- Syntax analysis (parser)
- Type system
- Symbol table management
- Code generation
- Error handling
- Built-in functions
- Integration tests

Test Structure:
- test_lexer.py: Tests for tokenization and lexical analysis
- test_parser.py: Tests for syntax analysis and parsing
- test_types.py: Tests for the type system and type checking
- test_symtable.py: Tests for symbol table management
- test_codegen.py: Tests for code generation
- test_errors.py: Tests for error handling and reporting
- test_builtins.py: Tests for built-in functions
- test_integration.py: End-to-end integration tests

Usage:
    pytest tests/                    # Run all tests
    pytest tests/test_lexer.py      # Run lexer tests only
    pytest tests/ -v                # Verbose output
    pytest tests/ --cov=ellang     # With coverage
"""

__version__ = "0.2.0"
__author__ = "Parham Alvani"
