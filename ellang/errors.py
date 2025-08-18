"""
Error handling module for ellang compiler.
Provides structured error reporting with source location information.
"""

import enum


class ErrorType(enum.Enum):
    """Types of errors that can occur during compilation."""

    LEXICAL = "lexical"
    SYNTAX = "syntax"
    SEMANTIC = "semantic"
    TYPE = "type"
    SCOPE = "scope"
    CODEGEN = "codegen"
    WARNING = "warning"


class CompilerError(Exception):
    """Base class for all compiler errors."""

    def __init__(
        self,
        message: str,
        error_type: ErrorType,
        line: int | None = None,
        column: int | None = None,
        filename: str | None = None,
        source_line: str | None = None,
    ):
        self.message = message
        self.error_type = error_type
        self.line = line
        self.column = column
        self.filename = filename
        self.source_line = source_line
        super().__init__(self.format_error())

    def format_error(self) -> str:
        """Format error message with location information."""
        parts = []

        # Add location info
        if self.filename:
            parts.append(f"{self.filename}")

        if self.line is not None:
            if parts:
                parts.append(f":{self.line}")
            else:
                parts.append(f"line {self.line}")

            if self.column is not None:
                parts.append(f":{self.column}")

        location = "".join(parts)
        if location:
            location += ": "

        # Add error type and message
        result = f"{location}{self.error_type.value} error: {self.message}"

        # Add source line if available
        if self.source_line and self.line is not None:
            result += f"\n  {self.line:4d} | {self.source_line}"
            if self.column is not None:
                result += f"\n       | {' ' * (self.column - 1)}^"

        return result


class LexicalError(CompilerError):
    """Error during lexical analysis."""

    def __init__(self, message: str, **kwargs):
        super().__init__(message, ErrorType.LEXICAL, **kwargs)


class SyntaxError(CompilerError):
    """Error during syntax analysis."""

    def __init__(self, message: str, **kwargs):
        super().__init__(message, ErrorType.SYNTAX, **kwargs)


class SemanticError(CompilerError):
    """Error during semantic analysis."""

    def __init__(self, message: str, **kwargs):
        super().__init__(message, ErrorType.SEMANTIC, **kwargs)


class TypeError(CompilerError):
    """Type-related error."""

    def __init__(self, message: str, **kwargs):
        super().__init__(message, ErrorType.TYPE, **kwargs)


class ScopeError(CompilerError):
    """Scope-related error (undefined variables, redefinition, etc.)."""

    def __init__(self, message: str, **kwargs):
        super().__init__(message, ErrorType.SCOPE, **kwargs)


class CodeGenError(CompilerError):
    """Error during code generation."""

    def __init__(self, message: str, **kwargs):
        super().__init__(message, ErrorType.CODEGEN, **kwargs)


class Warning(CompilerError):
    """Compiler warning."""

    def __init__(self, message: str, **kwargs):
        super().__init__(message, ErrorType.WARNING, **kwargs)


class ErrorCollector:
    """Collects and manages compilation errors and warnings."""

    def __init__(self):
        self.errors: list[CompilerError] = []
        self.warnings: list[Warning] = []
        self.max_errors = 10
        self.source_lines: list[str] = []
        self.filename: str | None = None

    def set_source(self, source: str, filename: str | None = None):
        """Set source code for better error reporting."""
        self.source_lines = source.split('\n')
        self.filename = filename

    def get_source_line(self, line_num: int) -> str | None:
        """Get source line by line number (1-based)."""
        if 1 <= line_num <= len(self.source_lines):
            return self.source_lines[line_num - 1]
        return None

    def add_error(self, error: CompilerError):
        """Add an error to the collection."""
        # Add source line context if not already present
        if error.line and not error.source_line:
            error.source_line = self.get_source_line(error.line)

        if not error.filename and self.filename:
            error.filename = self.filename

        if isinstance(error, Warning):
            self.warnings.append(error)
        else:
            self.errors.append(error)

        # Stop compilation if too many errors
        if len(self.errors) >= self.max_errors:
            raise TooManyErrors(f"Too many errors ({self.max_errors}), stopping compilation")

    def lexical_error(self, message: str, line: int | None = None, column: int | None = None):
        """Add a lexical error."""
        error = LexicalError(message, line=line, column=column)
        self.add_error(error)

    def syntax_error(self, message: str, line: int | None = None, column: int | None = None):
        """Add a syntax error."""
        error = SyntaxError(message, line=line, column=column)
        self.add_error(error)

    def semantic_error(self, message: str, line: int | None = None, column: int | None = None):
        """Add a semantic error."""
        error = SemanticError(message, line=line, column=column)
        self.add_error(error)

    def type_error(self, message: str, line: int | None = None, column: int | None = None):
        """Add a type error."""
        error = TypeError(message, line=line, column=column)
        self.add_error(error)

    def scope_error(self, message: str, line: int | None = None, column: int | None = None):
        """Add a scope error."""
        error = ScopeError(message, line=line, column=column)
        self.add_error(error)

    def codegen_error(self, message: str, line: int | None = None, column: int | None = None):
        """Add a code generation error."""
        error = CodeGenError(message, line=line, column=column)
        self.add_error(error)

    def warning(self, message: str, line: int | None = None, column: int | None = None):
        """Add a warning."""
        warning = Warning(message, line=line, column=column)
        self.add_error(warning)

    def has_errors(self) -> bool:
        """Check if there are any errors."""
        return len(self.errors) > 0

    def has_warnings(self) -> bool:
        """Check if there are any warnings."""
        return len(self.warnings) > 0

    def get_error_count(self) -> int:
        """Get the number of errors."""
        return len(self.errors)

    def get_warning_count(self) -> int:
        """Get the number of warnings."""
        return len(self.warnings)

    def print_all(self):
        """Print all errors and warnings."""
        for error in self.errors:
            print(f"Error: {error}")

        for warning in self.warnings:
            print(f"Warning: {warning}")

        if self.has_errors() or self.has_warnings():
            print(f"\n{self.get_error_count()} error(s), {self.get_warning_count()} warning(s)")

    def clear(self):
        """Clear all errors and warnings."""
        self.errors.clear()
        self.warnings.clear()


class TooManyErrors(Exception):
    """Raised when too many errors have been encountered."""

    pass


# Global error collector instance
error_collector = ErrorCollector()
