from project.tac import TAC


class CodeGenerator:

    def __init__(self):
        self.tempCount = 0
        self.f = open("intermediate.c", "w")
        self.f.write("#include <stdio.h>\nint main() {\n")

    def new_temp(self):
        temp = "T" + str(self.tempCount)
        self.f.write("double " + temp + ";\n")
        self.tempCount += 1
        return temp

    def generate_arithmetic_code(self, p):
        p[0] = TAC()
        p[0].place = self.new_temp()
        p[0].code = p[0].place + " = "
        p[0].code += p[1].get_value() + " " + p[2] + " " + p[3].get_value()

        self.f.write(p[0].code + ";\n")

    def intermediate_code_return(self):
        self.f.write("return 0;\n}")
