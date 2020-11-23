from project.tac import TAC


class CodeGenerator:

    def __init__(self):
        self.tempCount = 0

    def new_temp(self):
        temp = "T" + str(self.tempCount)
        self.tempCount += 1
        return temp

    def generate_arithmetic_code(self, p):
        if len(p) == 2:
            p[0] = p[1]
        elif p[2] == '+':
            p[0] = TAC()
            p[0].place = self.new_temp()
            p[0].code = p[0].place + " = "
            p[0].code += p[1].get_value() + " " + p[2] + " " + p[3].get_value()

            print(p[0].code)
