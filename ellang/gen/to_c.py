import io
import pathlib
from typing import List
from .qr import QuadRuple
from .symtable import SymbolTable


class ToC:
    def __init__(
        self, quadruples: List[QuadRuple], root_symtable: SymbolTable
    ):
        self.quadruples = quadruples
        self.root_symtable = root_symtable

    @staticmethod
    def _stack(output: io.StringIO):
        """
        includes the stack implementation for function calling.
        please note that in the real assembly you have access to stack
        but here we need to implement it by hand.
        """

        output.write("// ***************************************** \n")
        output.write("// stack implementation for function calling\n")
        output.write("\n\n")

        path = pathlib.Path(__file__).parent / "resources/stack.c"
        with path.open() as file:
            output.write(file.read())

        output.write("\n\n")
        output.write("// ***************************************** \n")

    @staticmethod
    def _arrays(output: io.StringIO):
        """
        includes the arrays implementation for function calling.
        in the real world languages are using the heap from the operating system
        but in the world of AUT Compiler Course we need to implement it on the
        imaginary segment.
        """

        output.write("// ***************************************** \n")
        output.write("// dynamic array implementation\n")
        output.write("\n\n")

        path = pathlib.Path(__file__).parent / "resources/array.c"
        with path.open() as file:
            output.write(file.read())

        output.write("\n\n")
        output.write("// ***************************************** \n")

    @staticmethod
    def _includes(output: io.StringIO):
        """
        c includes
        """
        output.write("#include <stdio.h>\n")
        output.write("#include <setjmp.h>\n")
        output.write("\n\n")

    @staticmethod
    def replace_forward_labels(
        quadruples: List[QuadRuple], to_replace: List[str], target: str
    ):
        """
        Replace labels on forward jump, because this function is called with the new list of quadruples
        so it doesn't contain the next instruction at the replacement phase.
        In the code generation phase the backward labels are created without problem.
        """
        for qr in quadruples:
            if qr.operator == "goto" and qr.arg_one in to_replace:
                qr.arg_one = target

    def _remove_unused_statements(self):
        """
        In the code generation phase there are some unused statements
        that must be removed.
        These statements are jump place holders and can be merged
        with their next statements.
        """
        clean_quadruples: List[QuadRuple] = []
        to_replace: List[str] = []

        for qr in self.quadruples:
            if qr.operator == "":
                to_replace.append(qr.label)
            else:
                if len(to_replace) != 0:
                    actual_label = (
                        to_replace[0] if qr.label == "" else qr.label
                    )
                    qr.label = actual_label
                    self.replace_forward_labels(
                        clean_quadruples, to_replace, actual_label
                    )
                    to_replace = []
                clean_quadruples.append(qr)
        self.quadruples = clean_quadruples

    def to_c(self):
        # print the root symbol table
        print(self.root_symtable)

        output = io.StringIO()

        self._remove_unused_statements()

        self._includes(output)

        self._stack(output)
        self._arrays(output)

        # variable declarations based on BFS on symbol tables
        # queue is the BFS queue
        output.write("// variable declarations\n")
        queue = []
        queue.append(self.root_symtable)
        while bool(queue):
            current_symtable = queue.pop()
            for symbol, value in current_symtable.symbols.items():
                if isinstance(value, str):
                    # get the fully qualified name
                    qn = current_symtable.get_symbol_name(symbol)

                    # the variable is array or not
                    if (
                        symbol in current_symtable.meta
                        and "is_array" in current_symtable.meta[symbol]
                    ):
                        output.write(f"{value}* {qn};\n")
                    else:
                        output.write(f"{value} {qn};\n")
                elif isinstance(value, SymbolTable):
                    queue.append(value)
        output.write("\n\n")

        # main
        output.write("int main(){\n")

        # create main stack with the added stack codes
        output.write(
            "\t// main stack instance that is used for calling functions\n"
        )
        output.write("\tstruct stack ell_stack;\n")
        output.write("\tell_stack = stack_create();\n")
        output.write("\n\n")

        # create main array segment with the added array codes
        output.write(
            "\t// main array segment instance that is used for dynamic arrays\n"
        )
        output.write("\tstruct arrays ell_arrays;\n")
        output.write("\tell_arrays = arrays_create();\n")
        output.write("\n\n")

        # QuadRuples to code
        for qr in self.quadruples:
            output.write("\t" + qr.to_c() + "\n")

        output.write("}\n")
        return output.getvalue()
