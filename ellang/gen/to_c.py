import io
from typing import List
from .qr import QuadRuple
from .symtable import SymbolTable


class ToC:
    def __init__(
        self, quadruples: List[QuadRuple], root_symtable: SymbolTable
    ):
        self.quadruples = quadruples
        self.root_symtable = root_symtable

    def to_c(self):
        output = io.StringIO()

        # c includes
        output.write("#include <stdio.h>\n")
        output.write("#include <stdlib.h>\n")
        output.write("#include <setjmp.h>\n")
        output.write("\n\n")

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

        # QuadRuples to code
        for qr in self.quadruples:
            output.write("\t" + qr.to_c() + "\n")

        output.write("}\n")
        return output.getvalue()
