import dataclasses


@dataclasses.dataclass
class QuadRuple:
    """
    QuadRuple is the intermediate code that must be converted to C at the end.
    It will be stored in the code property of the triple address codes.

    label: result = arg_one operator arg_two
    """

    operator: str
    arg_one: str
    arg_two: str
    result: str
    label: str = ""

    def to_c(self) -> str:
        """
        Generate c code based on its fields
        """
        if self.label != "":
            return f"{self.label}: {self._to_c()}"
        return self._to_c()

    def _to_c(self) -> str:
        if self.operator == "":
            return "0;"

        if self.operator == "if":
            return f"if ( {self.arg_one} )"

        if self.operator == "goto":
            return f"goto {self.arg_one};"

        if self.operator in ["-", "!"] and self.arg_two == "":
            return f"{self.result} = {self.operator}{self.arg_one};"

        if self.operator in [
            "+",
            "-",
            "*",
            "/",
            "%",
        ]:
            return f"{self.result} = {self.arg_one} {self.operator} {self.arg_two};"

        if self.operator == "=":
            return f"{self.result} = {self.arg_one};"

        if self.operator == "rand":
            return f"{self.result} = rand();"

        if self.operator == "malloc":
            return f"{self.result} = define(&ell_arrays, {self.arg_one});"

        if self.operator == "len":
            return f"{self.result} = len({self.arg_one}, sizeof({self.arg_two}));"

        if self.operator == "memset":
            pass

        if self.operator == "print":
            if self.arg_two in ["float", "double"]:
                return f'printf("%g", {self.arg_one});'
            elif self.arg_two == "string" or self.arg_two == "char*":
                return f'printf("%s", {self.arg_one});'
            return f'printf("%d", {self.arg_one});'

        if self.operator == "println":
            if self.arg_two in ["float", "double"]:
                return f'printf("%g\\n", {self.arg_one});'
            elif self.arg_two == "string" or self.arg_two == "char*":
                return f'printf("%s\\n", {self.arg_one});'
            return f'printf("%d\\n", {self.arg_one});'

        # String operations
        if self.operator == "strlen":
            return f"{self.result} = strlen({self.arg_one});"

        if self.operator == "strcat":
            return f"{self.result} = ell_strcat({self.arg_one}, {self.arg_two});"

        if self.operator == "strcmp":
            return f"{self.result} = strcmp({self.arg_one}, {self.arg_two});"

        if self.operator == "strcpy":
            return f"{self.result} = ell_strcpy({self.arg_one});"

        if self.operator == "substr":
            args = self.arg_two.split(',')
            return f"{self.result} = ell_substr({self.arg_one}, {args[0]}, {args[1]});"

        # Math operations
        if self.operator == "sin":
            return f"{self.result} = sin({self.arg_one});"

        if self.operator == "cos":
            return f"{self.result} = cos({self.arg_one});"

        if self.operator == "sqrt":
            return f"{self.result} = sqrt({self.arg_one});"

        if self.operator == "pow":
            return f"{self.result} = pow({self.arg_one}, {self.arg_two});"

        if self.operator == "abs":
            return f"{self.result} = abs({self.arg_one});"

        # I/O operations
        if self.operator == "input":
            if self.arg_one:
                return f"{self.result} = ell_input({self.arg_one});"
            else:
                return f"{self.result} = ell_input(\"\");"

        # Random operations
        if self.operator == "random":
            return f"{self.result} = ell_random();"

        if self.operator == "random_range":
            return f"{self.result} = ell_random_range({self.arg_one}, {self.arg_two});"

        # Function calls
        if self.operator == "call":
            if self.result:
                return f"{self.result} = {self.arg_one}({self.arg_two});"
            else:
                return f"{self.arg_one}({self.arg_two});"

        # Stack operations
        if self.operator == "push":
            return f"stack_push(&ell_stack, &{self.arg_one}, sizeof({self.arg_two}));"

        if self.operator == "pop":
            if self.result != "":
                return f"stack_pop(&ell_stack, &{self.result}, sizeof({self.arg_one}));"
            else:
                return f"stack_pop(&ell_stack, NULL, sizeof({self.arg_one}));"

        if self.operator == "setjmp":
            return f"{self.result} = setjmp({self.arg_one});"

        if self.operator == "longjmp":
            return f"longjmp({self.arg_one}, {self.arg_two});"

        if self.operator == "return":
            return "return 0;"

        if self.operator == "//":
            return f"// {self.arg_one}"

        # String literals
        if self.operator == "str_literal":
            return f"{self.result} = \"{self.arg_one}\";"

        raise TypeError(f"invalid type of operation: {self.operator}")
