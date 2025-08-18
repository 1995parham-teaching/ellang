# Ellang Programming Language ([Elahe Language](https://github.com/1995parham/ellang.git)) 🚀

**Enhanced Compiler with Advanced Features**

- [Overview](#overview)
- [New Features](#new-features)
- [Installation](#installation)
- [Usage](#usage)
- [Language Reference](#language-reference)
- [Examples](#examples)
- [Development](#development)
- [Original Documentation](#original-documentation)
- [References](#references)

## Overview

Ellang is an educational programming language compiler built with Python using PLY (Python Lex-Yacc). This enhanced version includes significant improvements over the original implementation, featuring better error handling, type checking, string support, built-in functions, and comprehensive testing infrastructure.

### Key Improvements

- **Enhanced Type System**: Comprehensive type checking with support for int, float, bool, string, and arrays
- **Better Error Handling**: Detailed error messages with source location information
- **String Support**: Full string literal and manipulation capabilities
- **Built-in Functions**: Mathematical, string manipulation, I/O, and utility functions
- **Improved Symbol Tables**: Type-aware symbol management with scope tracking
- **Testing Infrastructure**: Comprehensive test suite with good coverage
- **Enhanced CLI**: Verbose output, warnings control, and better error reporting

![](.images/compiler-meme.png)

## New Features

### 🎯 Enhanced Type System
- **Strong Type Checking**: Comprehensive type validation during compilation
- **Multiple Types**: Support for `int`, `float`, `bool`, `string`, and arrays
- **Type Inference**: Automatic type deduction where possible
- **Array Support**: Multi-dimensional array declarations and operations

### 🔧 Built-in Functions
- **String Operations**: `strlen()`, `strcat()`, `strcmp()`, `strcpy()`, `substr()`
- **Mathematical Functions**: `sin()`, `cos()`, `sqrt()`, `pow()`, `abs()`
- **I/O Functions**: Enhanced `print()`, `println()`, `input()`
- **Utility Functions**: `random()`, `len()`, type conversion functions

### 🛡️ Error Handling
- **Detailed Error Messages**: Line numbers, column positions, and source context
- **Error Categories**: Lexical, syntax, semantic, type, and scope errors
- **Warning System**: Non-fatal warnings for potential issues
- **Error Recovery**: Continue compilation after non-fatal errors

### 🧪 Testing Infrastructure
- **Comprehensive Test Suite**: Unit tests for all major components
- **Code Coverage**: Detailed coverage reporting
- **CI Integration**: Automated testing with GitHub Actions
- **Example Programs**: Various sample programs demonstrating features

## Installation

### Prerequisites
- Python 3.12 or higher
- uv (recommended) or pip

### Using uv (Recommended)
```bash
git clone https://github.com/MohammadrezaAmani/ellang.git
cd ellang
uv sync --all-groups
```

### Using pip
```bash
git clone https://github.com/MohammadrezaAmani/ellang.git
cd ellang
pip install -e .
```

## Usage

### Basic Compilation
```bash
# Compile an ellang program
uv run python main.py input.ell output.c

# Or if installed globally
ellang input.ell output.c
```

### Advanced Options
```bash
# Verbose output
ellang input.ell output.c --verbose

# Enable type checking (default)
ellang input.ell output.c --type-check

# Suppress warnings
ellang input.ell output.c --no-warnings

# Debug mode
ellang input.ell output.c --debug
```

### Running Tests
```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=ellang

# Run specific test file
uv run pytest tests/test_lexer.py
```

## Language Reference

### Variable Declarations
```ellang
// Global variable declarations
name: string;
age, height: int;
scores[10]: int;

// Local declarations in functions
main() {
    local_var: int;
    local_var = 42;
}
```

### Data Types
```ellang
// Basic types
number: int;        // Integer
price: float;       // Floating point
is_active: bool;    // Boolean
message: string;    // String (new!)

// Arrays
numbers[100]: int;
names[50]: string;
```

### Control Flow
```ellang
// Conditional statements
if (condition) {
    // statements
} else {
    // statements
}

// Loops
for (i = 0; i < 10; i = i + 1) {
    println(i);
}

while (condition) {
    // statements
}

// Pattern matching
on (value) {
    where 1: println("One");
    where 2: println("Two");
};
```

### Functions
```ellang
// Function definition
function factorial(n: int): int {
    if (n <= 1) {
        return 1;
    }
    return n * factorial(n - 1);
}

// Function call
result = factorial(5): int;
```

### Built-in Functions
```ellang
// String operations
len = strlen("hello"): int;
text = strcat("Hello", " World"): string;

// Math functions
value = sqrt(16.0): float;
angle = sin(3.14159): float;

// I/O operations
println("Hello, World!");
input_text = input("Enter name: "): string;

// Utility functions
random_num = random(): int;
```

## Examples

### Hello World
```ellang
main() {
    println("Hello, World!");
}
```

### Fibonacci Sequence
```ellang
function fibonacci(n: int): int {
    if (n <= 1) {
        return n;
    }
    return fibonacci(n - 1) + fibonacci(n - 2);
}

main() {
    i: int;
    for (i = 0; i < 10; i = i + 1) {
        result = fibonacci(i): int;
        println(result);
    }
}
```

### String Processing
```ellang
main() {
    name: string;
    greeting: string;

    name = "Alice";
    greeting = strcat("Hello, ", name);
    println(greeting);

    length = strlen(name): int;
    println(length);
}
```

### Array Operations
```ellang
numbers[10]: int;

main() {
    i: int;

    // Initialize array
    for (i = 0; i < 10; i = i + 1) {
        numbers[i] = i * i;
    }

    // Print array
    for (i in numbers) {
        println(i);
    }

    // Array length
    size = len(numbers): int;
    println(size);
}
```

## Development

### Project Structure
```
ellang/
├── ellang/              # Main compiler package
│   ├── lexer/          # Lexical analysis
│   ├── parser/         # Syntax analysis
│   ├── gen/            # Code generation
│   ├── types.py        # Type system
│   ├── errors.py       # Error handling
│   └── builtins.py     # Built-in functions
├── tests/              # Test suite
├── sample/             # Example programs
└── docs/              # Documentation
```

### Contributing
1. Fork the repository
2. Create a feature branch
3. Add tests for new features
4. Ensure all tests pass
5. Submit a pull request

### Running Development Tools
```bash
# Format code
uv run ruff format

# Lint code
uv run ruff check

# Type checking
uv run mypy ellang/

# Run tests with coverage
uv run pytest --cov=ellang --cov-report=html
```

## Original Documentation

### 101 - Learning Journey

The original project started as a learning exercise to understand compiler construction. The 101 folder contains the initial simple calculator implementation that supports basic arithmetic operations.

### Tokenizer (Lexical Analysis)

The lexer is the first phase of compilation, responsible for breaking the source code into tokens. Our enhanced lexer includes:

#### Enhanced Features
- **String Literals**: Support for quoted strings with escape sequences
- **Compound Operators**: `+=`, `-=`, `++`, `--`
- **Better Error Reporting**: Line and column information for all errors
- **Comment Support**: Both single-line `//` and multi-line `/* */` comments
- **Extended Keywords**: `string`, `const`, `struct`, `break`, `continue`

#### Token Types
```python
tokens = [
    'ID', 'INTEGERNUMBER', 'FLOATNUMBER', 'STRINGLITERAL',
    'TRUE', 'FALSE', 'ASSIGN', 'SUM', 'SUB', 'MUL', 'DIV',
    'GT', 'GE', 'LT', 'LE', 'EQ', 'NE', 'INCREMENT', 'DECREMENT',
    'PLUSASSIGN', 'MINUSASSIGN', 'DOT', 'ARROW',
    # ... and more
]
```

#### Reserved Words
The lexer maintains a dictionary of reserved words that are automatically converted to their corresponding token types:

```python
reserved = {
    'int': 'INTEGER', 'float': 'FLOAT', 'bool': 'BOOLEAN', 'string': 'STRING',
    'function': 'FUNCTION', 'if': 'IF', 'else': 'ELSE', 'while': 'WHILE',
    'for': 'FOR', 'return': 'RETURN', 'print': 'PRINT', 'println': 'PRINTLN',
    # ... and more
}
```

#### Error Handling
The enhanced lexer provides detailed error information:
- **Line Numbers**: Track current line for error reporting
- **Column Numbers**: Calculate column position for precise error location
- **Error Recovery**: Continue tokenizing after errors when possible
- **Descriptive Messages**: Clear error messages for common mistakes

### Parser (Syntax Analysis)

The parser takes the tokens from the lexer and builds an Abstract Syntax Tree (AST) while generating intermediate code. Our enhanced parser includes significant improvements:

#### Enhanced Features
- **Type-Aware Parsing**: Integration with the type system for better error detection
- **Enhanced Print Statements**: Accept expressions, not just identifiers
- **Better Error Messages**: More descriptive syntax error reporting
- **Improved Grammar**: Support for new language constructs

#### Grammar Overview
The parser uses LALR(1) parsing with carefully defined precedence rules:

```python
precedence = (
    ('right', 'ASSIGN'),
    ('left', 'OR'),
    ('left', 'AND'),
    ('nonassoc', 'RELEXP'),
    ('left', 'GT', 'LT', 'NE', 'EQ', 'LE', 'GE'),
    ('left', 'SUM', 'SUB'),
    ('left', 'MUL', 'DIV', 'MOD'),
    ('right', 'UMINUS'),
    ('left', 'NOT'),
)
```

#### Key Grammar Rules

**Program Structure**:
```
program : declist MAIN LRB RRB block
```

**Variable Declarations**:
```
vardec : idlist COLON type SEMICOLON
idlist : iddec | idlist COMMA iddec
iddec : lvalue | lvalue ASSIGN exp
```

**Function Definitions**:
```
funcdec : FUNCTION ID LRB paramdecs RRB COLON type block
        | FUNCTION ID LRB paramdecs RRB block
```

**Expressions**:
```
exp : lvalue ASSIGN exp
    | const
    | exp SUM exp
    | exp SUB exp
    | exp MUL exp
    | exp DIV exp
    | exp AND exp
    | exp OR exp
    | LRB exp RRB
    | SUB exp %prec UMINUS
    | NOT exp
```

#### Error Recovery
The enhanced parser provides better error reporting:
- **Location Information**: Line and column numbers for syntax errors
- **Context Information**: Shows the problematic token and its context
- **Recovery Strategies**: Attempts to continue parsing after errors when possible

#### Symbol Table Integration
The parser works closely with the enhanced symbol table system:
- **Scope Management**: Automatic scope creation and destruction
- **Type Checking**: Validates types during parsing
- **Symbol Resolution**: Resolves variable and function references
- **Error Detection**: Catches undefined variables and duplicate declarations

## References

- https://www.csd.uwo.ca/~mmorenom/CS447/Lectures/IntermediateCode.html/node4.html
- https://www.csd.uwo.ca/~mmorenom/CS447/Lectures/IntermediateCode.html/node7.html
