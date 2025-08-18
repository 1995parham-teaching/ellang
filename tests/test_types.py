import pytest

from ellang.types import (
    BOOL_ARRAY_TYPE,
    BOOL_TYPE,
    FLOAT_ARRAY_TYPE,
    FLOAT_TYPE,
    INT_ARRAY_TYPE,
    INT_TYPE,
    STRING_TYPE,
    VOID_TYPE,
    BaseType,
    FunctionType,
    Type,
    TypeChecker,
    parse_type_string,
)


class TestType:
    """Test cases for the Type class."""

    def test_basic_type_creation(self):
        """Test creation of basic types."""
        int_type = Type(BaseType.INT)
        assert int_type.base_type == BaseType.INT
        assert not int_type.is_array
        assert not int_type.is_pointer
        assert not int_type.is_const

    def test_array_type_creation(self):
        """Test creation of array types."""
        int_array = Type(BaseType.INT, is_array=True, array_size=10)
        assert int_array.base_type == BaseType.INT
        assert int_array.is_array
        assert int_array.array_size == 10

    def test_pointer_type_creation(self):
        """Test creation of pointer types."""
        int_ptr = Type(BaseType.INT, is_pointer=True)
        assert int_ptr.base_type == BaseType.INT
        assert int_ptr.is_pointer

    def test_const_type_creation(self):
        """Test creation of const types."""
        const_int = Type(BaseType.INT, is_const=True)
        assert const_int.base_type == BaseType.INT
        assert const_int.is_const

    def test_type_string_representation(self):
        """Test string representation of types."""
        assert str(Type(BaseType.INT)) == "int"
        assert str(Type(BaseType.FLOAT)) == "float"
        assert str(Type(BaseType.BOOL)) == "bool"
        assert str(Type(BaseType.STRING)) == "string"

        assert str(Type(BaseType.INT, is_array=True, array_size=10)) == "int[10]"
        assert str(Type(BaseType.INT, is_array=True)) == "int[]"
        assert str(Type(BaseType.INT, is_pointer=True)) == "int*"
        assert str(Type(BaseType.INT, is_const=True)) == "const int"
        assert str(Type(BaseType.INT, is_const=True, is_pointer=True)) == "const int*"

    def test_type_equality(self):
        """Test type equality comparison."""
        int1 = Type(BaseType.INT)
        int2 = Type(BaseType.INT)
        float1 = Type(BaseType.FLOAT)

        assert int1 == int2
        assert int1 != float1

        # Array types
        int_arr1 = Type(BaseType.INT, is_array=True, array_size=10)
        int_arr2 = Type(BaseType.INT, is_array=True, array_size=10)
        int_arr3 = Type(BaseType.INT, is_array=True, array_size=20)

        assert int_arr1 == int_arr2
        assert int_arr1 != int_arr3
        assert int1 != int_arr1

    def test_type_compatibility(self):
        """Test type compatibility for assignments."""
        int_type = Type(BaseType.INT)
        float_type = Type(BaseType.FLOAT)
        bool_type = Type(BaseType.BOOL)

        # Same types are compatible
        assert int_type.is_compatible_with(int_type)
        assert float_type.is_compatible_with(float_type)

        # Numeric compatibility
        assert int_type.is_compatible_with(float_type)
        assert float_type.is_compatible_with(int_type)

        # Bool can be assigned from int
        assert bool_type.is_compatible_with(int_type)

        # Arrays
        int_arr1 = Type(BaseType.INT, is_array=True, array_size=10)
        int_arr2 = Type(BaseType.INT, is_array=True, array_size=10)
        int_arr3 = Type(BaseType.INT, is_array=True)  # Dynamic size

        assert int_arr1.is_compatible_with(int_arr2)
        assert int_arr1.is_compatible_with(int_arr3)
        assert int_arr3.is_compatible_with(int_arr1)

    def test_type_casting(self):
        """Test type casting capabilities."""
        int_type = Type(BaseType.INT)
        float_type = Type(BaseType.FLOAT)
        bool_type = Type(BaseType.BOOL)
        string_type = Type(BaseType.STRING)

        # Numeric types can be cast to each other
        assert int_type.can_cast_to(float_type)
        assert float_type.can_cast_to(int_type)
        assert int_type.can_cast_to(bool_type)
        assert bool_type.can_cast_to(int_type)

        # String cannot be cast to numeric
        assert not string_type.can_cast_to(int_type)
        assert not int_type.can_cast_to(string_type)

    def test_c_type_generation(self):
        """Test C type generation."""
        assert Type(BaseType.INT).get_c_type() == "int"
        assert Type(BaseType.FLOAT).get_c_type() == "double"
        assert Type(BaseType.BOOL).get_c_type() == "int"
        assert Type(BaseType.STRING).get_c_type() == "char*"
        assert Type(BaseType.INT, is_pointer=True).get_c_type() == "int*"

    def test_size_calculation(self):
        """Test type size calculation."""
        assert Type(BaseType.INT).size_in_bytes() == 4
        assert Type(BaseType.FLOAT).size_in_bytes() == 8
        assert Type(BaseType.BOOL).size_in_bytes() == 4
        assert Type(BaseType.STRING).size_in_bytes() == 8  # Pointer size

        # Array sizes
        int_arr = Type(BaseType.INT, is_array=True, array_size=10)
        assert int_arr.size_in_bytes() == 40  # 4 * 10

        # Pointer size
        int_ptr = Type(BaseType.INT, is_pointer=True)
        assert int_ptr.size_in_bytes() == 8


class TestFunctionType:
    """Test cases for the FunctionType class."""

    def test_function_type_creation(self):
        """Test creation of function types."""
        func_type = FunctionType(
            return_type=Type(BaseType.INT),
            parameter_types=[Type(BaseType.INT), Type(BaseType.FLOAT)],
            parameter_names=["x", "y"],
        )

        assert func_type.return_type.base_type == BaseType.INT
        assert len(func_type.parameter_types) == 2
        assert func_type.parameter_names == ["x", "y"]

    def test_function_type_string_representation(self):
        """Test string representation of function types."""
        func_type = FunctionType(
            return_type=Type(BaseType.INT),
            parameter_types=[Type(BaseType.INT), Type(BaseType.FLOAT)],
            parameter_names=["x", "y"],
        )

        expected = "(x: int, y: float) -> int"
        assert str(func_type) == expected

    def test_function_call_compatibility(self):
        """Test function call argument compatibility."""
        func_type = FunctionType(
            return_type=Type(BaseType.INT),
            parameter_types=[Type(BaseType.INT), Type(BaseType.FLOAT)],
            parameter_names=["x", "y"],
        )

        # Compatible arguments
        args1 = [Type(BaseType.INT), Type(BaseType.FLOAT)]
        assert func_type.is_compatible_call(args1)

        # Compatible with numeric conversion
        args2 = [Type(BaseType.FLOAT), Type(BaseType.INT)]
        assert func_type.is_compatible_call(args2)

        # Wrong number of arguments
        args3 = [Type(BaseType.INT)]
        assert not func_type.is_compatible_call(args3)

        # Incompatible types
        args4 = [Type(BaseType.STRING), Type(BaseType.FLOAT)]
        assert not func_type.is_compatible_call(args4)


class TestTypeChecker:
    """Test cases for the TypeChecker class."""

    def setup_method(self):
        """Set up test fixtures."""
        self.checker = TypeChecker()

    def test_arithmetic_operations(self):
        """Test type checking for arithmetic operations."""
        int_type = Type(BaseType.INT)
        float_type = Type(BaseType.FLOAT)

        # Int + Int = Int
        result = self.checker.check_binary_operation(int_type, '+', int_type)
        assert result == int_type

        # Int + Float = Float
        result = self.checker.check_binary_operation(int_type, '+', float_type)
        assert result == float_type

        # Float + Int = Float
        result = self.checker.check_binary_operation(float_type, '+', int_type)
        assert result == float_type

    def test_comparison_operations(self):
        """Test type checking for comparison operations."""
        int_type = Type(BaseType.INT)
        float_type = Type(BaseType.FLOAT)
        bool_type = Type(BaseType.BOOL)

        # Int < Int = Bool
        result = self.checker.check_binary_operation(int_type, '<', int_type)
        assert result == bool_type

        # Int == Float = Bool
        result = self.checker.check_binary_operation(int_type, '==', float_type)
        assert result == bool_type

    def test_logical_operations(self):
        """Test type checking for logical operations."""
        bool_type = Type(BaseType.BOOL)
        int_type = Type(BaseType.INT)

        # Bool and Bool = Bool
        result = self.checker.check_binary_operation(bool_type, 'and', bool_type)
        assert result == bool_type

        # Int and Bool should fail
        result = self.checker.check_binary_operation(int_type, 'and', bool_type)
        assert result is None
        assert len(self.checker.errors) > 0

    def test_unary_operations(self):
        """Test type checking for unary operations."""
        int_type = Type(BaseType.INT)
        bool_type = Type(BaseType.BOOL)

        # -Int = Int
        result = self.checker.check_unary_operation('-', int_type)
        assert result == int_type

        # not Bool = Bool
        result = self.checker.check_unary_operation('not', bool_type)
        assert result == bool_type

    def test_assignment_checking(self):
        """Test assignment type checking."""
        int_type = Type(BaseType.INT)
        float_type = Type(BaseType.FLOAT)
        string_type = Type(BaseType.STRING)

        # Compatible assignment
        assert self.checker.check_assignment(int_type, int_type)
        assert self.checker.check_assignment(float_type, int_type)

        # Incompatible assignment
        assert not self.checker.check_assignment(int_type, string_type)

    def test_array_access_checking(self):
        """Test array access type checking."""
        int_array = Type(BaseType.INT, is_array=True)
        int_type = Type(BaseType.INT)
        string_type = Type(BaseType.STRING)

        # Valid array access
        result = self.checker.check_array_access(int_array, int_type)
        assert result == int_type

        # Invalid index type
        result = self.checker.check_array_access(int_array, string_type)
        assert result is None

        # Non-array access
        result = self.checker.check_array_access(int_type, int_type)
        assert result is None

    def test_function_call_checking(self):
        """Test function call type checking."""
        func_type = FunctionType(
            return_type=Type(BaseType.INT),
            parameter_types=[Type(BaseType.INT), Type(BaseType.FLOAT)],
            parameter_names=["x", "y"],
        )

        # Valid call
        args = [Type(BaseType.INT), Type(BaseType.FLOAT)]
        assert self.checker.check_function_call(func_type, args)

        # Invalid call
        args = [Type(BaseType.STRING), Type(BaseType.FLOAT)]
        assert not self.checker.check_function_call(func_type, args)


class TestPredefinedTypes:
    """Test predefined type constants."""

    def test_predefined_constants(self):
        """Test that predefined type constants are correct."""
        assert INT_TYPE.base_type == BaseType.INT
        assert FLOAT_TYPE.base_type == BaseType.FLOAT
        assert BOOL_TYPE.base_type == BaseType.BOOL
        assert VOID_TYPE.base_type == BaseType.VOID
        assert STRING_TYPE.base_type == BaseType.STRING

        assert INT_ARRAY_TYPE.base_type == BaseType.INT
        assert INT_ARRAY_TYPE.is_array

        assert FLOAT_ARRAY_TYPE.base_type == BaseType.FLOAT
        assert FLOAT_ARRAY_TYPE.is_array

        assert BOOL_ARRAY_TYPE.base_type == BaseType.BOOL
        assert BOOL_ARRAY_TYPE.is_array


class TestTypeStringParsing:
    """Test type string parsing functionality."""

    def test_basic_type_parsing(self):
        """Test parsing of basic type strings."""
        assert parse_type_string("int") == Type(BaseType.INT)
        assert parse_type_string("float") == Type(BaseType.FLOAT)
        assert parse_type_string("bool") == Type(BaseType.BOOL)
        assert parse_type_string("string") == Type(BaseType.STRING)
        assert parse_type_string("void") == Type(BaseType.VOID)

    def test_const_type_parsing(self):
        """Test parsing of const types."""
        result = parse_type_string("const int")
        assert result.base_type == BaseType.INT
        assert result.is_const

    def test_pointer_type_parsing(self):
        """Test parsing of pointer types."""
        result = parse_type_string("int*")
        assert result.base_type == BaseType.INT
        assert result.is_pointer

    def test_array_type_parsing(self):
        """Test parsing of array types."""
        # Fixed size array
        result = parse_type_string("int[10]")
        assert result.base_type == BaseType.INT
        assert result.is_array
        assert result.array_size == 10

        # Dynamic size array
        result = parse_type_string("int[]")
        assert result.base_type == BaseType.INT
        assert result.is_array
        assert result.array_size is None

    def test_complex_type_parsing(self):
        """Test parsing of complex type combinations."""
        # const int*
        result = parse_type_string("const int*")
        assert result.base_type == BaseType.INT
        assert result.is_const
        assert result.is_pointer

        # const int[5]
        result = parse_type_string("const int[5]")
        assert result.base_type == BaseType.INT
        assert result.is_const
        assert result.is_array
        assert result.array_size == 5

    def test_whitespace_handling(self):
        """Test that whitespace is handled correctly."""
        assert parse_type_string("  int  ") == Type(BaseType.INT)
        assert parse_type_string("const   int") == Type(BaseType.INT, is_const=True)

    def test_invalid_type_parsing(self):
        """Test parsing of invalid type strings."""
        with pytest.raises(ValueError):
            parse_type_string("invalid_type")

        with pytest.raises(ValueError):
            parse_type_string("")


class TestTypeSystemIntegration:
    """Integration tests for the type system."""

    def test_type_system_workflow(self):
        """Test a complete type system workflow."""
        # Create function type
        func_type = FunctionType(
            return_type=Type(BaseType.FLOAT),
            parameter_types=[Type(BaseType.INT), Type(BaseType.INT)],
            parameter_names=["a", "b"],
        )

        # Check type compatibility
        checker = TypeChecker()

        # Valid function call
        args = [Type(BaseType.INT), Type(BaseType.INT)]
        assert checker.check_function_call(func_type, args)

        # Check return type assignment
        float_var = Type(BaseType.FLOAT)
        assert checker.check_assignment(float_var, func_type.return_type)

        # Check array operations
        int_array = Type(BaseType.INT, is_array=True, array_size=10)
        element_type = checker.check_array_access(int_array, Type(BaseType.INT))
        assert element_type == Type(BaseType.INT)

    def test_error_accumulation(self):
        """Test that type checker accumulates errors properly."""
        checker = TypeChecker()

        # Generate multiple errors
        checker.check_binary_operation(Type(BaseType.STRING), '+', Type(BaseType.INT))
        checker.check_unary_operation('unknown', Type(BaseType.INT))
        checker.check_assignment(Type(BaseType.INT), Type(BaseType.STRING))

        assert len(checker.errors) >= 3
