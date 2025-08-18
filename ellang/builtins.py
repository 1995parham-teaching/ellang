"""
Built-in functions and types for ellang compiler.
Provides standard library functions like string operations, I/O, math functions, etc.
"""

from .gen.qr import QuadRuple
from .types import BaseType, FunctionType, Type


class BuiltinFunction:
    """Represents a built-in function."""

    def __init__(
        self,
        name: str,
        func_type: FunctionType,
        c_name: str = None,
        generates_code: bool = False,
        code_generator=None,
    ):
        self.name = name
        self.func_type = func_type
        self.c_name = c_name or name  # C function name (for mapping)
        self.generates_code = generates_code  # True if needs special code generation
        self.code_generator = code_generator  # Custom code generation function

    def generate_call_code(self, args: list[str], result: str = None) -> list[QuadRuple]:
        """Generate code for calling this builtin function."""
        if self.code_generator:
            return self.code_generator(args, result)
        else:
            # Standard function call
            code = []
            if result:
                code.append(
                    QuadRuple(
                        operator="call", arg_one=self.c_name, arg_two=",".join(args), result=result
                    )
                )
            else:
                code.append(
                    QuadRuple(
                        operator="call", arg_one=self.c_name, arg_two=",".join(args), result=""
                    )
                )
            return code


def _strlen_codegen(args: list[str], result: str) -> list[QuadRuple]:
    """Generate code for strlen function."""
    return [QuadRuple(operator="strlen", arg_one=args[0], arg_two="", result=result)]


def _strcat_codegen(args: list[str], result: str) -> list[QuadRuple]:
    """Generate code for string concatenation."""
    return [QuadRuple(operator="strcat", arg_one=args[0], arg_two=args[1], result=result)]


def _strcmp_codegen(args: list[str], result: str) -> list[QuadRuple]:
    """Generate code for string comparison."""
    return [QuadRuple(operator="strcmp", arg_one=args[0], arg_two=args[1], result=result)]


def _strcpy_codegen(args: list[str], result: str) -> list[QuadRuple]:
    """Generate code for string copy."""
    return [QuadRuple(operator="strcpy", arg_one=args[0], arg_two=args[1], result=result)]


def _substr_codegen(args: list[str], result: str) -> list[QuadRuple]:
    """Generate code for substring operation."""
    return [
        QuadRuple(operator="substr", arg_one=args[0], arg_two=f"{args[1]},{args[2]}", result=result)
    ]


def _sin_codegen(args: list[str], result: str) -> list[QuadRuple]:
    """Generate code for sin function."""
    return [QuadRuple(operator="sin", arg_one=args[0], arg_two="", result=result)]


def _cos_codegen(args: list[str], result: str) -> list[QuadRuple]:
    """Generate code for cos function."""
    return [QuadRuple(operator="cos", arg_one=args[0], arg_two="", result=result)]


def _sqrt_codegen(args: list[str], result: str) -> list[QuadRuple]:
    """Generate code for sqrt function."""
    return [QuadRuple(operator="sqrt", arg_one=args[0], arg_two="", result=result)]


def _pow_codegen(args: list[str], result: str) -> list[QuadRuple]:
    """Generate code for power function."""
    return [QuadRuple(operator="pow", arg_one=args[0], arg_two=args[1], result=result)]


def _abs_codegen(args: list[str], result: str) -> list[QuadRuple]:
    """Generate code for absolute value function."""
    return [QuadRuple(operator="abs", arg_one=args[0], arg_two="", result=result)]


def _input_codegen(args: list[str], result: str) -> list[QuadRuple]:
    """Generate code for input function."""
    if args:  # input with prompt
        return [QuadRuple(operator="input", arg_one=args[0], arg_two="", result=result)]
    else:  # input without prompt
        return [QuadRuple(operator="input", arg_one="", arg_two="", result=result)]


def _random_codegen(args: list[str], result: str) -> list[QuadRuple]:
    """Generate code for random function."""
    if len(args) == 2:  # random(min, max)
        return [QuadRuple(operator="random_range", arg_one=args[0], arg_two=args[1], result=result)]
    else:  # random()
        return [QuadRuple(operator="random", arg_one="", arg_two="", result=result)]


# Define all built-in functions
BUILTIN_FUNCTIONS = {
    # String functions
    "strlen": BuiltinFunction(
        "strlen",
        FunctionType(Type(BaseType.INT), [Type(BaseType.STRING)], ["s"]),
        generates_code=True,
        code_generator=_strlen_codegen,
    ),
    "strcat": BuiltinFunction(
        "strcat",
        FunctionType(
            Type(BaseType.STRING), [Type(BaseType.STRING), Type(BaseType.STRING)], ["s1", "s2"]
        ),
        generates_code=True,
        code_generator=_strcat_codegen,
    ),
    "strcmp": BuiltinFunction(
        "strcmp",
        FunctionType(
            Type(BaseType.INT), [Type(BaseType.STRING), Type(BaseType.STRING)], ["s1", "s2"]
        ),
        generates_code=True,
        code_generator=_strcmp_codegen,
    ),
    "strcpy": BuiltinFunction(
        "strcpy",
        FunctionType(Type(BaseType.STRING), [Type(BaseType.STRING)], ["s"]),
        generates_code=True,
        code_generator=_strcpy_codegen,
    ),
    "substr": BuiltinFunction(
        "substr",
        FunctionType(
            Type(BaseType.STRING),
            [Type(BaseType.STRING), Type(BaseType.INT), Type(BaseType.INT)],
            ["s", "start", "length"],
        ),
        generates_code=True,
        code_generator=_substr_codegen,
    ),
    # Math functions
    "sin": BuiltinFunction(
        "sin",
        FunctionType(Type(BaseType.FLOAT), [Type(BaseType.FLOAT)], ["x"]),
        c_name="sin",
        generates_code=True,
        code_generator=_sin_codegen,
    ),
    "cos": BuiltinFunction(
        "cos",
        FunctionType(Type(BaseType.FLOAT), [Type(BaseType.FLOAT)], ["x"]),
        c_name="cos",
        generates_code=True,
        code_generator=_cos_codegen,
    ),
    "sqrt": BuiltinFunction(
        "sqrt",
        FunctionType(Type(BaseType.FLOAT), [Type(BaseType.FLOAT)], ["x"]),
        c_name="sqrt",
        generates_code=True,
        code_generator=_sqrt_codegen,
    ),
    "pow": BuiltinFunction(
        "pow",
        FunctionType(
            Type(BaseType.FLOAT), [Type(BaseType.FLOAT), Type(BaseType.FLOAT)], ["base", "exp"]
        ),
        c_name="pow",
        generates_code=True,
        code_generator=_pow_codegen,
    ),
    "abs": BuiltinFunction(
        "abs",
        FunctionType(Type(BaseType.INT), [Type(BaseType.INT)], ["x"]),
        c_name="abs",
        generates_code=True,
        code_generator=_abs_codegen,
    ),
    "fabs": BuiltinFunction(
        "fabs",
        FunctionType(Type(BaseType.FLOAT), [Type(BaseType.FLOAT)], ["x"]),
        c_name="fabs",
        generates_code=True,
        code_generator=_abs_codegen,
    ),
    # I/O functions
    "input": BuiltinFunction(
        "input",
        FunctionType(Type(BaseType.STRING), [], []),  # Can be called with or without prompt
        generates_code=True,
        code_generator=_input_codegen,
    ),
    "input_prompt": BuiltinFunction(
        "input_prompt",
        FunctionType(Type(BaseType.STRING), [Type(BaseType.STRING)], ["prompt"]),
        generates_code=True,
        code_generator=_input_codegen,
    ),
    # Utility functions
    "random": BuiltinFunction(
        "random",
        FunctionType(Type(BaseType.INT), [], []),
        generates_code=True,
        code_generator=_random_codegen,
    ),
    "random_range": BuiltinFunction(
        "random_range",
        FunctionType(Type(BaseType.INT), [Type(BaseType.INT), Type(BaseType.INT)], ["min", "max"]),
        generates_code=True,
        code_generator=_random_codegen,
    ),
    # Type conversion functions
    "int": BuiltinFunction(
        "int", FunctionType(Type(BaseType.INT), [Type(BaseType.FLOAT)], ["x"]), c_name="(int)"
    ),
    "float": BuiltinFunction(
        "float", FunctionType(Type(BaseType.FLOAT), [Type(BaseType.INT)], ["x"]), c_name="(double)"
    ),
    "str": BuiltinFunction(
        "str", FunctionType(Type(BaseType.STRING), [Type(BaseType.INT)], ["x"]), c_name="int_to_str"
    ),
    "str_float": BuiltinFunction(
        "str_float",
        FunctionType(Type(BaseType.STRING), [Type(BaseType.FLOAT)], ["x"]),
        c_name="float_to_str",
    ),
}


def get_builtin_function(name: str) -> BuiltinFunction | None:
    """Get a built-in function by name."""
    return BUILTIN_FUNCTIONS.get(name)


def is_builtin_function(name: str) -> bool:
    """Check if a name is a built-in function."""
    return name in BUILTIN_FUNCTIONS


def get_all_builtin_functions() -> dict[str, BuiltinFunction]:
    """Get all built-in functions."""
    return BUILTIN_FUNCTIONS.copy()


def get_builtin_function_names() -> list[str]:
    """Get names of all built-in functions."""
    return list(BUILTIN_FUNCTIONS.keys())


# C runtime functions that need to be included
C_RUNTIME_FUNCTIONS = """
// Ellang runtime functions
#include <string.h>
#include <math.h>
#include <stdlib.h>
#include <time.h>

// String functions
char* ell_strcat(const char* s1, const char* s2) {
    size_t len1 = strlen(s1);
    size_t len2 = strlen(s2);
    char* result = malloc(len1 + len2 + 1);
    strcpy(result, s1);
    strcat(result, s2);
    return result;
}

char* ell_substr(const char* s, int start, int length) {
    int len = strlen(s);
    if (start < 0 || start >= len || length <= 0) {
        char* empty = malloc(1);
        empty[0] = '\\0';
        return empty;
    }

    if (start + length > len) {
        length = len - start;
    }

    char* result = malloc(length + 1);
    strncpy(result, s + start, length);
    result[length] = '\\0';
    return result;
}

char* ell_strcpy(const char* s) {
    char* result = malloc(strlen(s) + 1);
    strcpy(result, s);
    return result;
}

// I/O functions
char* ell_input(const char* prompt) {
    if (prompt && strlen(prompt) > 0) {
        printf("%s", prompt);
    }

    char* buffer = malloc(1024);
    if (fgets(buffer, 1024, stdin)) {
        // Remove newline if present
        size_t len = strlen(buffer);
        if (len > 0 && buffer[len-1] == '\\n') {
            buffer[len-1] = '\\0';
        }
        return buffer;
    }

    buffer[0] = '\\0';
    return buffer;
}

// Random functions
void ell_init_random() {
    static int initialized = 0;
    if (!initialized) {
        srand(time(NULL));
        initialized = 1;
    }
}

int ell_random() {
    ell_init_random();
    return rand();
}

int ell_random_range(int min, int max) {
    ell_init_random();
    if (min >= max) return min;
    return min + rand() % (max - min);
}

// Type conversion functions
char* int_to_str(int x) {
    char* buffer = malloc(32);
    sprintf(buffer, "%d", x);
    return buffer;
}

char* float_to_str(double x) {
    char* buffer = malloc(32);
    sprintf(buffer, "%g", x);
    return buffer;
}
"""
