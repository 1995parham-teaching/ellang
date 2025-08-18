from __future__ import annotations

import enum
import io
from typing import Any

from ..errors import error_collector
from ..types import BaseType, FunctionType, Type


class SymbolKind(enum.Enum):
    VARIABLE = "variable"
    FUNCTION = "function"
    PARAMETER = "parameter"
    CONSTANT = "constant"


class ScopeType(enum.Enum):
    GLOBAL = "global"
    FUNCTION = "function"
    BLOCK = "block"
    LOOP = "loop"


class Symbol:
    """Represents a symbol in the symbol table."""

    def __init__(
        self,
        name: str,
        symbol_type: Type,
        kind: SymbolKind,
        line: int | None = None,
        value: Any = None,
    ):
        self.name = name
        self.type = symbol_type
        self.kind = kind
        self.line = line  # Line where symbol was declared
        self.value = value  # For constants
        self.is_used = False
        self.is_initialized = False
        self.meta: dict[str, Any] = {}

    def __str__(self) -> str:
        return f"{self.name}: {self.type} ({self.kind.value})"


class SymbolTable:
    """
    Enhanced symbol table with type information and better scope management.

    Features:
    - Type-aware symbol storage
    - Nested scope support
    - Symbol usage tracking
    - Function signature storage
    - Constant folding support
    - Better error reporting
    """

    scope_seq = 0

    def __init__(self, parent: SymbolTable | None, scope_type: ScopeType, name: str = ""):
        self.symbols: dict[str, Symbol] = {}
        self.functions: dict[str, FunctionType] = {}
        self.parent = parent
        self.scope_type = scope_type
        self.temp_id_generator = self._temp_id_generator()
        self.children: list[SymbolTable] = []

        # Scope naming
        if name == "":
            if scope_type == ScopeType.GLOBAL:
                self.name = "global"
            else:
                self.name = f"scope_{SymbolTable.scope_seq}"
                SymbolTable.scope_seq += 1
        else:
            self.name = name

        # Add to parent's children
        if parent:
            parent.children.append(self)

        # Function-specific attributes
        self.return_type: Type | None = None
        self.parameters: list[Symbol] = []
        self.return_label: str | None = None

    def __str__(self) -> str:
        """
        Print symbol table into a string with enhanced formatting.
        """
        output = io.StringIO("")
        self._print_scope(output, 0)
        return output.getvalue()

    def _print_scope(self, output: io.StringIO, indent: int):
        """Recursively print scope and its children."""
        indent_str = "  " * indent
        output.write(f"{indent_str}> {self.name} ({self.scope_type.value}):\n")

        # Print symbols
        for symbol in self.symbols.values():
            qn = self.get_symbol_name(symbol.name)
            status = ""
            if not symbol.is_used and symbol.kind == SymbolKind.VARIABLE:
                status = " [unused]"
            if not symbol.is_initialized and symbol.kind == SymbolKind.VARIABLE:
                status += " [uninitialized]"

            output.write(f"{indent_str}  {qn}: {symbol.type}{status}\n")

        # Print functions
        for func_name, func_type in self.functions.items():
            output.write(f"{indent_str}  {func_name}: {func_type}\n")

        # Print children
        for child in self.children:
            child._print_scope(output, indent + 1)

    @staticmethod
    def _temp_id_generator():
        seq = 0
        while True:
            yield f"_T{seq}"
            seq += 1

    def new_temp(self, var_type: Type = None) -> str:
        """
        Create a new temporary variable and insert it into symbol table.
        """
        if var_type is None:
            var_type = Type(BaseType.INT)

        temp_id = next(self.temp_id_generator)
        symbol = Symbol(temp_id, var_type, SymbolKind.VARIABLE)
        symbol.is_initialized = True  # Temps are always initialized
        self.symbols[temp_id] = symbol
        return temp_id

    def declare_variable(
        self, var_id: str, var_type: Type, line: int | None = None, is_const: bool = False
    ) -> bool:
        """Declare a new variable. Returns True if successful."""
        if var_id in self.symbols:
            error_collector.scope_error(
                f"Variable '{var_id}' already declared in this scope", line=line
            )
            return False

        kind = SymbolKind.CONSTANT if is_const else SymbolKind.VARIABLE
        symbol = Symbol(var_id, var_type, kind, line)
        self.symbols[var_id] = symbol
        return True

    def declare_parameter(self, param_id: str, param_type: Type, line: int | None = None) -> bool:
        """Declare a function parameter."""
        if param_id in self.symbols:
            error_collector.scope_error(f"Parameter '{param_id}' already declared", line=line)
            return False

        symbol = Symbol(param_id, param_type, SymbolKind.PARAMETER, line)
        symbol.is_initialized = True  # Parameters are initialized by caller
        self.symbols[param_id] = symbol
        self.parameters.append(symbol)
        return True

    def declare_function(
        self, func_id: str, func_type: FunctionType, line: int | None = None
    ) -> bool:
        """Declare a function."""
        if func_id in self.functions:
            error_collector.scope_error(f"Function '{func_id}' already declared", line=line)
            return False

        self.functions[func_id] = func_type
        return True

    def get_parent_function(self) -> SymbolTable | None:
        """
        Return the first parent symbol table that has the function type.
        This is useful for recursive function calls.
        """
        current = self
        while current.scope_type != ScopeType.FUNCTION:
            if current.parent is not None:
                current = current.parent
            else:
                return None
        return current

    def flatten(self) -> list[tuple[str, str]]:
        """
        Create a flat list of variables with bottom-up approach.
        This is useful for function calling mechanisms.
        Returns list of (qualified_name, c_type_string) tuples.
        """
        variables: list[tuple[str, str]] = []

        def collect_variables(scope: SymbolTable, visited: set[SymbolTable]):
            if scope in visited or scope.name == "global":
                return
            visited.add(scope)

            # Collect variables from this scope
            for symbol in scope.symbols.values():
                if symbol.kind in [SymbolKind.VARIABLE, SymbolKind.PARAMETER]:
                    qn = scope.get_symbol_name(symbol.name)
                    c_type = symbol.type.get_c_type()
                    if symbol.type.is_array:
                        c_type += "*"
                    variables.append((qn, c_type))

            # Collect from children
            for child in scope.children:
                collect_variables(child, visited)

            # Collect from parent (except global)
            if scope.parent and scope.parent.scope_type != ScopeType.GLOBAL:
                collect_variables(scope.parent, visited)

        collect_variables(self, set())
        return variables

    def lookup_symbol(self, symbol_name: str) -> Symbol | None:
        """
        Find symbol in symbol table hierarchy.
        Returns the Symbol object if found, None otherwise.
        """
        current = self
        while current is not None:
            if symbol_name in current.symbols:
                symbol = current.symbols[symbol_name]
                symbol.is_used = True  # Mark as used
                return symbol
            current = current.parent
        return None

    def lookup_function(self, func_name: str) -> FunctionType | None:
        """
        Find function in symbol table hierarchy.
        """
        current = self
        while current is not None:
            if func_name in current.functions:
                return current.functions[func_name]
            current = current.parent
        return None

    def get_symbol_type(self, symbol_name: str) -> Type:
        """
        Find symbol type from symbol table hierarchy.
        Raises KeyError if not found.
        """
        symbol = self.lookup_symbol(symbol_name)
        if symbol is None:
            raise KeyError(f"Symbol '{symbol_name}' not found")
        return symbol.type

    def get_symbol_name(self, symbol_name: str, dimension: str = "") -> str:
        """
        Get fully qualified name for the given symbol.
        Includes array dimension if provided.
        """
        if not isinstance(symbol_name, str):
            return str(symbol_name)

        # Find which scope contains the symbol
        current = self
        while current is not None:
            if symbol_name in current.symbols:
                rest = ""
                if dimension != "":
                    rest += f"[{dimension}]"
                return current.generate_symbol_name(symbol_name) + rest
            current = current.parent

        raise KeyError(f"Symbol '{symbol_name}' not found")

    def set_symbol_initialized(self, symbol_name: str) -> bool:
        """Mark a symbol as initialized. Returns True if successful."""
        symbol = self.lookup_symbol(symbol_name)
        if symbol is None:
            return False
        symbol.is_initialized = True
        return True

    def is_symbol_initialized(self, symbol_name: str) -> bool:
        """Check if a symbol is initialized."""
        symbol = self.lookup_symbol(symbol_name)
        return symbol is not None and symbol.is_initialized

    def generate_symbol_name(self, name: str) -> str:
        """
        Generate fully qualified name based on symbol table hierarchy.
        """
        parts = []
        current = self
        while current is not None:
            parts.append(current.name)
            current = current.parent

        # Reverse to get root-to-leaf order
        parts.reverse()
        parts.append(name)
        return "_".join(parts)

    def check_unused_symbols(self):
        """Check for unused symbols and emit warnings."""
        for symbol in self.symbols.values():
            if (
                not symbol.is_used
                and symbol.kind == SymbolKind.VARIABLE
                and not symbol.name.startswith("_T")
            ):  # Skip temporaries
                error_collector.warning(
                    f"Variable '{symbol.name}' declared but never used", line=symbol.line
                )

        # Check children recursively
        for child in self.children:
            child.check_unused_symbols()
