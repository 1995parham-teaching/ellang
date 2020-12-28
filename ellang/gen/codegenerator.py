import io

from .tac import TAC


class CodeGenerator:
    """
    Generate C code with parser.
    Note that this class is useful in parser.
    """

    def __init__(self):
        self._temp_count: int = 0
        self.output = io.StringIO()
        self.output.write("#include <stdio.h>\nint main() {\n")

    def new_temp(self) -> str:
        """
        create new temporary variable and print its definition.
        """
        var = f"_T{self._temp_count}"
        self.output.write("double " + var + ";\n")
        self._temp_count += 1
        return var

    def new_var(self, id: str, value: str, type: str):
        self.output.write(f"{type} {id} = {value};\n")

    def cast(self, value: str, type: str) -> str:
        """
        Cast the given value into the given type.
        please consider that it allocates a temp variable.
        """
        var = f"_T{self._temp_count}"
        self.output.write(f"{type} {var} = ({type}) {value};\n")
        self._temp_count += 1
        return var

    def generate_arithmetic_code(self, p):
        """
        Generate arithmatic code based on given parser expression.
        p[1] = first operand
        p[2] = operator
        p[3] = second operand

        Please note that in the next states we will use the place parameter
        to access the expression results.
        """
        p[0] = TAC()
        p[0].place = self.new_temp()
        p[0].code = p[0].place + " = "
        if p[2] == "and":
            if p[1].get_value() == "0" or p[3].get_value() == "0":
                p[0].code += "0"
            else:
                p[0].code += "1"
        elif p[2] == "or":
            if p[1].get_value() != "0" or p[3].get_value() != "0":
                p[0].code += "1"
            else:
                p[0].code += "0"
        else:
            p[0].code += p[1].get_value() + " " + p[2] + " " + p[3].get_value()

        self.output.write(p[0].code + ";\n")

    def intermediate_code_return(self) -> str:
        """
        Close the main in generated code
        """
        self.output.write("return 0;\n}")
        return self.output.getvalue()

    def generate_not(self, p):
        """
        Generate not/negative code based on given parser expression.
        p[1] = not/negative operator
        p[2] = operator
        """
        p[0] = TAC()
        p[0].place = self.new_temp()
        p[0].code = p[0].place + " = "
        if p[1] == "not":
            p[1] = "!"
        p[0].code += p[1] + " " + p[2].get_value()

        self.output.write(p[0].code + ";\n")
