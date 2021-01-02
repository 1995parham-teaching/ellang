import io
from typing import List
from .qr import QuadRuple


class ToC:
    def __init__(self, quadruples: List[QuadRuple]):
        self.quadruples = quadruples

    def to_c(self):
        output = io.StringIO()

        # c includes
        output.write("#include <stdio.h>\n")
        output.write("#include <stdlib.h>\n")
        output.write("#include <setjmp.h>\n")

        # main
        output.write("int main(){\n")

        # QuadRuples to code
        for qr in self.quadruples:
            output.write("\t" + qr.to_c() + "\n")

        output.write("}\n")
        return output.getvalue()
