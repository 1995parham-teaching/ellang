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
            return (
                f"{self.result} = len({self.arg_one}, sizeof({self.arg_two}));"
            )

        if self.operator == "memset":
            pass

        if self.operator == "print":
            if self.arg_two in ["float", "double"]:
                return f'printf("%g", {self.arg_one});'
            return f'printf("%d", {self.arg_one});'

        if self.operator == "println":
            if self.arg_two in ["float", "double"]:
                return f'printf("%g\\n", {self.arg_one});'
            return f'printf("%d\\n", {self.arg_one});'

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

        raise TypeError("invalid type of operation")
