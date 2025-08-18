"""
Enhanced type system for ellang compiler.
Provides type definitions, type checking, and type inference.
"""

import dataclasses
from enum import Enum


class BaseType(Enum):
    """Basic types supported by ellang."""

    INT = "int"
    FLOAT = "float"
    BOOL = "bool"
    VOID = "void"
    STRING = "string"


@dataclasses.dataclass
class Type:
    """Represents a type in the ellang type system."""

    base_type: BaseType
    is_array: bool = False
    array_size: int | None = None
    is_pointer: bool = False
    is_const: bool = False

    def __str__(self) -> str:
        """String representation of the type."""
        result = self.base_type.value

        if self.is_const:
            result = f"const {result}"

        if self.is_pointer:
            result = f"{result}*"

        if self.is_array:
            if self.array_size is not None:
                result = f"{result}[{self.array_size}]"
            else:
                result = f"{result}[]"

        return result

    def __eq__(self, other) -> bool:
        """Check type equality."""
        if not isinstance(other, Type):
            return False
        return (
            self.base_type == other.base_type
            and self.is_array == other.is_array
            and self.array_size == other.array_size
            and self.is_pointer == other.is_pointer
        )

    def is_compatible_with(self, other: 'Type') -> bool:
        """Check if this type is compatible with another for assignment."""
        if self == other:
            return True

        # Special cases for numeric compatibility
        if (
            self.base_type in [BaseType.INT, BaseType.FLOAT]
            and other.base_type in [BaseType.INT, BaseType.FLOAT]
            and not self.is_array
            and not other.is_array
        ):
            return True

        # Bool can be assigned from int
        if (
            self.base_type == BaseType.BOOL
            and other.base_type == BaseType.INT
            and not self.is_array
            and not other.is_array
        ):
            return True

        # Array compatibility (same base type, compatible sizes)
        if self.is_array and other.is_array and self.base_type == other.base_type:
            if self.array_size is None or other.array_size is None:
                return True
            return self.array_size == other.array_size

        return False

    def can_cast_to(self, other: 'Type') -> bool:
        """Check if this type can be explicitly cast to another."""
        if self.is_compatible_with(other):
            return True

        # Numeric types can usually be cast to each other
        if (
            self.base_type in [BaseType.INT, BaseType.FLOAT, BaseType.BOOL]
            and other.base_type in [BaseType.INT, BaseType.FLOAT, BaseType.BOOL]
            and not self.is_array
            and not other.is_array
        ):
            return True

        return False

    def get_c_type(self) -> str:
        """Get the corresponding C type."""
        c_types = {
            BaseType.INT: "int",
            BaseType.FLOAT: "double",
            BaseType.BOOL: "int",  # Use int for bool in C
            BaseType.VOID: "void",
            BaseType.STRING: "char*",
        }

        result = c_types[self.base_type]

        if self.is_pointer:
            result = f"{result}*"

        return result

    def size_in_bytes(self) -> int:
        """Get the size of this type in bytes."""
        sizes = {
            BaseType.INT: 4,
            BaseType.FLOAT: 8,
            BaseType.BOOL: 4,  # Use int size for bool
            BaseType.VOID: 0,
            BaseType.STRING: 8,  # Pointer size
        }

        base_size = sizes[self.base_type]

        if self.is_pointer:
            return 8  # Pointer size

        if self.is_array and self.array_size:
            return base_size * self.array_size

        return base_size


@dataclasses.dataclass
class FunctionType:
    """Represents a function type."""

    return_type: Type
    parameter_types: list[Type]
    parameter_names: list[str]

    def __str__(self) -> str:
        params = []
        for name, ptype in zip(self.parameter_names, self.parameter_types, strict=False):
            params.append(f"{name}: {ptype}")
        param_str = ", ".join(params)
        return f"({param_str}) -> {self.return_type}"

    def is_compatible_call(self, arg_types: list[Type]) -> bool:
        """Check if argument types are compatible with this function."""
        if len(arg_types) != len(self.parameter_types):
            return False

        for arg_type, param_type in zip(arg_types, self.parameter_types, strict=False):
            if not arg_type.is_compatible_with(param_type):
                return False

        return True


class TypeChecker:
    """Provides type checking functionality."""

    def __init__(self):
        self.errors: list[str] = []

    def check_binary_operation(self, left: Type, operator: str, right: Type) -> Type | None:
        """Check binary operation and return result type."""
        # Arithmetic operations
        if operator in ['+', '-', '*', '/', '%']:
            if (
                left.base_type in [BaseType.INT, BaseType.FLOAT]
                and right.base_type in [BaseType.INT, BaseType.FLOAT]
                and not left.is_array
                and not right.is_array
            ):

                # Result is float if either operand is float
                if left.base_type == BaseType.FLOAT or right.base_type == BaseType.FLOAT:
                    return Type(BaseType.FLOAT)
                else:
                    return Type(BaseType.INT)
            else:
                self.errors.append(f"Invalid operands for {operator}: {left} and {right}")
                return None

        # Comparison operations
        elif operator in ['<', '<=', '>', '>=', '==', '!=']:
            if (
                left.base_type in [BaseType.INT, BaseType.FLOAT, BaseType.BOOL]
                and right.base_type in [BaseType.INT, BaseType.FLOAT, BaseType.BOOL]
                and not left.is_array
                and not right.is_array
            ):
                return Type(BaseType.BOOL)
            else:
                self.errors.append(f"Invalid operands for {operator}: {left} and {right}")
                return None

        # Logical operations
        elif operator in ['and', 'or']:
            if (
                left.base_type == BaseType.BOOL
                and right.base_type == BaseType.BOOL
                and not left.is_array
                and not right.is_array
            ):
                return Type(BaseType.BOOL)
            else:
                self.errors.append(f"Invalid operands for {operator}: {left} and {right}")
                return None

        else:
            self.errors.append(f"Unknown operator: {operator}")
            return None

    def check_unary_operation(self, operator: str, operand: Type) -> Type | None:
        """Check unary operation and return result type."""
        if operator == '-':
            if operand.base_type in [BaseType.INT, BaseType.FLOAT] and not operand.is_array:
                return operand
            else:
                self.errors.append(f"Invalid operand for unary -: {operand}")
                return None

        elif operator in ['not', '!']:
            if operand.base_type == BaseType.BOOL and not operand.is_array:
                return Type(BaseType.BOOL)
            else:
                self.errors.append(f"Invalid operand for {operator}: {operand}")
                return None

        else:
            self.errors.append(f"Unknown unary operator: {operator}")
            return None

    def check_assignment(self, target: Type, source: Type) -> bool:
        """Check if assignment is valid."""
        if target.is_compatible_with(source):
            return True
        else:
            self.errors.append(f"Cannot assign {source} to {target}")
            return False

    def check_array_access(self, array_type: Type, index_type: Type) -> Type | None:
        """Check array access and return element type."""
        if not array_type.is_array:
            self.errors.append(f"Cannot index non-array type: {array_type}")
            return None

        if index_type.base_type != BaseType.INT or index_type.is_array:
            self.errors.append(f"Array index must be int, got: {index_type}")
            return None

        # Return element type
        return Type(
            base_type=array_type.base_type,
            is_pointer=array_type.is_pointer,
            is_const=array_type.is_const,
        )

    def check_function_call(self, func_type: FunctionType, arg_types: list[Type]) -> bool:
        """Check function call arguments."""
        if not func_type.is_compatible_call(arg_types):
            expected = [str(pt) for pt in func_type.parameter_types]
            actual = [str(at) for at in arg_types]
            self.errors.append(
                f"Function call argument mismatch. Expected: ({', '.join(expected)}), "
                f"got: ({', '.join(actual)})"
            )
            return False
        return True


# Predefined types for convenience
INT_TYPE = Type(BaseType.INT)
FLOAT_TYPE = Type(BaseType.FLOAT)
BOOL_TYPE = Type(BaseType.BOOL)
VOID_TYPE = Type(BaseType.VOID)
STRING_TYPE = Type(BaseType.STRING)

# Array types
INT_ARRAY_TYPE = Type(BaseType.INT, is_array=True)
FLOAT_ARRAY_TYPE = Type(BaseType.FLOAT, is_array=True)
BOOL_ARRAY_TYPE = Type(BaseType.BOOL, is_array=True)


def parse_type_string(type_str: str) -> Type:
    """Parse a type string into a Type object."""
    type_str = type_str.strip()

    # Handle const
    is_const = False
    if type_str.startswith("const "):
        is_const = True
        type_str = type_str[6:]

    # Handle arrays
    is_array = False
    array_size = None
    if '[' in type_str:
        base_part, array_part = type_str.split('[', 1)
        type_str = base_part.strip()
        is_array = True

        array_part = array_part.rstrip(']').strip()
        if array_part:
            try:
                array_size = int(array_part)
            except ValueError:
                pass  # Dynamic size array

    # Handle pointers
    is_pointer = False
    if type_str.endswith('*'):
        is_pointer = True
        type_str = type_str[:-1].strip()

    # Parse base type
    base_type_map = {
        'int': BaseType.INT,
        'float': BaseType.FLOAT,
        'bool': BaseType.BOOL,
        'void': BaseType.VOID,
        'string': BaseType.STRING,
    }

    base_type = base_type_map.get(type_str)
    if base_type is None:
        raise ValueError(f"Unknown type: {type_str}")

    return Type(
        base_type=base_type,
        is_array=is_array,
        array_size=array_size,
        is_pointer=is_pointer,
        is_const=is_const,
    )
