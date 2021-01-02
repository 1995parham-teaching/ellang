import io
from typing import List, Union

from .tac import TAC
from .qr import QuadRuple
from .to_c import ToC


class CodeGenerator:
    """
    Generate C code with parser.
    Note that this class is useful in parser.
    """

    def __init__(self):
        self.to_c: ToC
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

    def statement_from_block(self, block: List[TAC]) -> TAC:
        p = TAC()
        for stmt in block:
            p.code.extend(stmt.code)
        return p

    def enclose(self, expression: TAC) -> TAC:
        """
        Create new expression from an expression
        that is enclosed in paranthesis.
        """
        p = TAC()
        p.code.extend(expression.code)
        p.place = self.new_temp()
        p.code.append(
            QuadRuple(
                operator="=",
                arg_one=expression.get_value(),
                arg_two="",
                result=p.place,
            )
        )
        return p

    def arithmetic(self, arg_one: TAC, operator: str, arg_two: TAC) -> TAC:
        """
        Generate arithmatic code based on given parser expression.
        Please note that in the next states we will use the place parameter
        to access the expression results.
        """
        p = TAC()
        p.code.extend(arg_one.code)
        p.code.extend(arg_two.code)
        p.place = self.new_temp()
        result = p.place
        if operator == "and":
            if arg_one.get_value() == "0" or arg_two.get_value() == "0":
                p.code.append(
                    QuadRuple(
                        operator="=", arg_one="0", arg_two="", result=result
                    )
                )
            else:
                p.code.append(
                    QuadRuple(
                        operator="=", arg_one="1", arg_two="", result=result
                    )
                )
        elif operator == "or":
            if arg_one.get_value() != "0" or arg_two.get_value() != "0":
                p.code.append(
                    QuadRuple(
                        operator="=", arg_one="1", arg_two="", result=result
                    )
                )
            else:
                p.code.append(
                    QuadRuple(
                        operator="=", arg_one="0", arg_two="", result=result
                    )
                )
        else:
            p.code.append(
                QuadRuple(
                    operator=operator,
                    arg_one=arg_one.get_value(),
                    arg_two=arg_two.get_value(),
                    result=result,
                )
            )
        return p

    def intermediate_code_return(self, program: TAC) -> str:
        """
        Close the main in generated code
        """
        program.code.append(QuadRuple("return", "", "", ""))
        self.to_c = ToC(program.code)
        return self.to_c.to_c()

    def not_(self, operator: str, arg: TAC) -> TAC:
        """
        Generate not/negative code based on given parser expression.
        """
        p = TAC()
        p.place = self.new_temp()
        p.code.extend(arg.code)
        if operator == "not":
            operator = "!"
        p.code.append(
            QuadRuple(
                operator=operator,
                arg_one=arg.get_value(),
                arg_two="",
                result=p.place,
            )
        )

        return p
