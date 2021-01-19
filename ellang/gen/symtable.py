from __future__ import annotations
import enum
import io
from typing import Any, Dict, Optional, List, Set, Tuple


class Type(enum.Enum):
    FUNCTION = "function"
    SCOPE = "scope"


class SymbolTable:
    """
    Provides symbol table, please note that for handling functions
    you need more that one symbol table and the array of symbol tables
    are handled in CodeGenerator class.
    each symbol table have following attributes:
        - symbols: symbols and their type
        - type: the type of symbol table: function, scope
        - header: the meta information about symbol table itself, in case of function it has return_type
        - meta: the meta inforamtion about symbol, in case of arrays it has size and is_array
        - parent
        - temp_id_generator

    | Symbol | Type |
    |:------:|:----:|
    | var_1  | int  |
    """

    scope_seq = 0

    def __init__(
        self, parent: Optional[SymbolTable], type: str, name: str = ""
    ):
        self.symbols: Dict[str, Any] = {}
        self.header = {}
        self.meta: Dict[str, Dict[str, Any]] = {}
        self.parent = parent
        self.temp_id_generator = self._temp_id_generator()
        self.type = type
        self.name: str
        if name == "":
            self.name = f"scp_{SymbolTable.scope_seq}"
            SymbolTable.scope_seq += 1
        else:
            self.name = name

    def __str__(self) -> str:
        """
        Print symbol table into a string.
        """
        output = io.StringIO("")
        queue: List[SymbolTable] = []
        queue.append(self)

        while bool(queue):
            current = queue.pop()

            output.write(f"> {current.name}:\n")
            for symbol, value in current.symbols.items():
                if isinstance(value, str):
                    # get the fully qualified name
                    qn = current.get_symbol_name(symbol)

                    # the variable is array or not
                    if (
                        symbol in current.meta
                        and "is_array" in current.meta[symbol]
                    ):
                        output.write(f"{qn}: {value}*\n")
                    else:
                        output.write(f"{qn}: {value}\n")
                elif isinstance(value, SymbolTable):
                    queue.append(value)

        return output.getvalue()

    @staticmethod
    def _temp_id_generator():
        seq = 0
        while True:
            yield f"_T{seq}"
            seq += 1

    def new_temp(self, var_type: str = "double"):
        """
        Create a new temporary variable and insert it into symbol table.
        """
        temp_id = next(self.temp_id_generator)
        self.symbols[temp_id] = var_type
        return temp_id

    def insert_variable(self, var_id: str, var_type: str):
        self.symbols[var_id] = var_type

    def insert_meta(self, symbol: str, meta_key: str, meta_value):
        if symbol in self.meta:
            self.meta[symbol][meta_key] = meta_value
        else:
            self.meta[symbol] = {meta_key: meta_value}

    def insert_scope(self, scope_table: SymbolTable):
        self.symbols[scope_table.name] = scope_table

    def insert_procedure(self, proc_table: SymbolTable):
        proc_id = proc_table.name
        self.symbols[proc_id] = proc_table

    def get_parent_function(self):
        """
        Return the first parent symbol table that has the function type.
        This useful when function calls itself.
        """
        current = self
        while current.type != "function":
            if current.parent is not None:
                current = current.parent
            else:
                break
        return current

    def flatten(self) -> List[Tuple[str, str]]:
        """
        Create a flat list of variables with bottom-up approach.
        This is useful when you calling this in the in-progress symbol table.
        At the of the parse pahse all symbol tables merge into the root symbol table.
        About the result it contains qn and the variable type.
        """
        queue: List[SymbolTable] = []
        marks: Set[SymbolTable] = set()
        variables: List[Tuple[str, str]] = []

        queue.append(self)
        while bool(queue):
            current = queue.pop()
            if current in marks:
                continue
            if current.name == "root":
                continue
            marks.add(current)

            for symbol, value in current.symbols.items():
                if isinstance(value, str):
                    # get the fully qualified name
                    qn = current.get_symbol_name(symbol)

                    # the variable is array or not
                    if (
                        symbol in current.meta
                        and "is_array" in current.meta[symbol]
                    ):
                        variables.append((qn, f"{value}*"))
                    else:
                        variables.append((qn, value))
                elif isinstance(value, SymbolTable):
                    queue.append(value)

            # we don't need the root scope because global variables
            # doesn't change in function call
            if current.parent is not None:
                queue.append(current.parent)
        return variables

    def get_symbol_type(self, symbol: str):
        """
        Find symbol type from symbol table hierarchy
        """
        current = self
        result = current.symbols.get(symbol, None)
        while result is None:
            if current.parent is not None:
                current = current.parent
            else:
                raise KeyError(symbol)
            result = current.symbols.get(symbol, None)
        return result

    def get_symbol_name(self, symbol, dimension: str = ""):
        """
        Get fully qualified name for your given symbol
        if it exists in symbol table hierarchy.
        Please note that the fully qualified names
        are only for variables and not functions.
        """
        if not isinstance(symbol, str):
            return symbol

        current = self
        result = current.symbols.get(symbol, None)
        while result is None:
            if current.parent is not None:
                current = current.parent
            else:
                raise KeyError(symbol)
            result = current.symbols.get(symbol, None)

        rest = ""
        if dimension != "":
            rest += f"[{dimension}]"

        return current.generate_symbol_name(symbol) + rest

    def get_symbol_meta(self, symbol):
        current = self
        result = current.meta.get(symbol, None)
        while result is None:
            if current.parent is not None:
                current = current.parent
            else:
                raise KeyError(symbol)
            result = current.meta.get(symbol, None)
        return result

    def generate_symbol_name(self, name):
        """
        Generate fully qualified name for your given name
        based on symbol table hierarchy.
        """
        current = self
        while current is not None:
            scope_name = current.name
            name = scope_name + "_" + name
            current = current.parent
        return name
