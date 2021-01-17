import io
from typing import List, Optional
from ellang.gen.symtable import SymbolTable

from .tac import Elseif, Rel, TAC, LValue, Param
from .qr import QuadRuple
from .to_c import ToC


class CodeGenerator:
    """
    Generate C code with parser.
    Note that this class is useful in parser.
    """

    def __init__(self):
        self.to_c: ToC
        self.symtables: List[SymbolTable] = [
            SymbolTable(parent=None, type="scope", name="root")
        ]
        self._label_count: int = 0
        self.output = io.StringIO()

    def new_temp(self, var_type="int") -> str:
        t = self.symtables[-1].new_temp(var_type)
        return self.symtables[-1].get_symbol_name(t)

    def new_label(self) -> str:
        self._label_count += 1
        return f"L_{self._label_count}"

    def new_var(self, id: LValue, value: TAC, type: str) -> TAC:
        """
        define new variable in symbol table and also create the required codes.
        """
        p = TAC()

        # it isn't an array
        if id.size == "":
            p.code.extend(value.code)
            self.symtables[-1].insert_variable(id.id, type)
            p.code.append(
                QuadRuple(
                    operator="=",
                    arg_one=value.get_value(),
                    arg_two="",
                    result=self.symtables[-1].get_symbol_name(id.id),
                )
            )
        # it is an array
        else:
            p.code.extend(id.code)
            p.code.extend(value.code)
            self.symtables[-1].insert_variable(id.id, type)
            self.symtables[-1].insert_meta(id.id, "is_array", True)
            self.symtables[-1].insert_meta(id.id, "size", id.size)

            size = f"{id.size} * sizeof({type})"

            p.code.append(
                QuadRuple(
                    operator="malloc",
                    arg_one=size,
                    arg_two="",
                    result=self.symtables[-1].get_symbol_name(id.id),
                )
            )

        return p

    def if_else(
        self, stmt_if: TAC, stmt_else: Optional[TAC], condition: TAC
    ) -> TAC:
        p = TAC()

        if stmt_else is None:
            stmt_else = TAC()
            stmt_else.code.append(
                QuadRuple(operator="", arg_one="", arg_two="", result="")
            )

        l_true = (
            self.new_label()
            if stmt_if.code[0].label == ""
            else stmt_if.code[0].label
        )
        l_false = (
            self.new_label()
            if stmt_else.code[0].label == ""
            else stmt_else.code[0].label
        )
        l_noop = self.new_label()

        p.code.extend(condition.code)
        p.code.append(
            QuadRuple(
                operator="if", arg_one=condition.place, arg_two="", result=""
            )
        )
        p.code.append(
            QuadRuple(operator="goto", arg_one=l_true, arg_two="", result="")
        )
        p.code.append(
            QuadRuple(operator="goto", arg_one=l_false, arg_two="", result="")
        )
        stmt_if.code[0].label = l_true
        p.code.extend(stmt_if.code)
        p.code.append(
            QuadRuple(operator="goto", arg_one=l_noop, arg_two="", result="")
        )
        stmt_else.code[0].label = l_false
        p.code.extend(stmt_else.code)
        p.code.append(
            QuadRuple(
                operator="", arg_one="", arg_two="", result="", label=l_noop
            )
        )

        return p

    def while_(self, stmt: TAC, expression: TAC) -> TAC:
        p = TAC()

        if len(expression.code) == 0:
            expression.code.append(
                QuadRuple(operator="", arg_one="", arg_two="", result="")
            )

        l_start = (
            self.new_label()
            if expression.code[0].label == ""
            else expression.code[0].label
        )
        l_stmt = (
            self.new_label()
            if stmt.code[0].label == ""
            else stmt.code[0].label
        )
        l_condition = self.new_label()

        expression.code[0].label = l_start
        p.code.extend(expression.code)
        p.code.append(
            QuadRuple(
                operator="goto", arg_one=l_condition, arg_two="", result=""
            )
        )
        stmt.code[0].label = l_stmt
        p.code.extend(stmt.code)
        p.code.append(
            QuadRuple(operator="goto", arg_one=l_start, arg_two="", result="")
        )
        p.code.append(
            QuadRuple(
                operator="if",
                arg_one=expression.place,
                arg_two="",
                result="",
                label=l_condition,
            )
        )
        p.code.append(
            QuadRuple(operator="goto", arg_one=l_stmt, arg_two="", result="")
        )

        return p

    def for_(
        self, stmt: TAC, initiation: TAC, condition: TAC, step: TAC
    ) -> TAC:
        p = TAC()

        if len(condition.code) == 0:
            condition.code.append(
                QuadRuple(operator="", arg_one="", arg_two="", result="")
            )

        l_start = (
            self.new_label()
            if condition.code[0].label == ""
            else condition.code[0].label
        )
        l_stmt = (
            self.new_label()
            if stmt.code[0].label == ""
            else stmt.code[0].label
        )
        l_condition = self.new_label()

        p.code.extend(initiation.code)
        condition.code[0].label = l_start
        p.code.extend(condition.code)
        p.code.append(
            QuadRuple(
                operator="goto", arg_one=l_condition, arg_two="", result=""
            )
        )
        stmt.code[0].label = l_stmt
        p.code.extend(stmt.code)
        p.code.extend(step.code)
        p.code.append(
            QuadRuple(operator="goto", arg_one=l_start, arg_two="", result="")
        )
        p.code.append(
            QuadRuple(
                operator="if",
                arg_one=condition.place,
                arg_two="",
                result="",
                label=l_condition,
            )
        )
        p.code.append(
            QuadRuple(operator="goto", arg_one=l_stmt, arg_two="", result="")
        )

        return p

    def for_in(self, id: str, arr: str, stmt: TAC) -> TAC:
        len_ = self.new_temp()
        index = self.new_temp()

        arr_ = self.symtables[-1].get_symbol_name(arr)
        arr_type = self.symtables[-1].get_symbol_type(arr)
        arr_index = self.symtables[-1].get_symbol_name(arr, index)
        id = self.symtables[-1].get_symbol_name(id)

        init = TAC()
        init.code.append(
            QuadRuple(
                operator="len", arg_one=arr_, arg_two=arr_type, result=len_
            )
        )

        condition = self._relative(arg_one=index, operator="<", arg_two=len_)

        step = TAC()
        step.code.append(
            QuadRuple(operator="+", arg_one=index, arg_two="1", result=index)
        )

        stmt.code.insert(
            0,
            QuadRuple(operator="=", arg_one=arr_index, arg_two="", result=id),
        )

        return self.for_(stmt, init, condition, step)

    def func_start(self, name: str):
        s = SymbolTable(self.symtables[-1], "function", name)
        # return_label will use for jumping into the longjmp instruction
        s.header["return_label"] = self.new_label()

        self.symtables.append(s)

        # storage for getting back to the caller
        return_env = self.new_temp("jmp_buf")
        s.header["return_env"] = return_env

    def func_end(
        self, params: List[Param], stmt: TAC, return_type: str = "void"
    ) -> TAC:
        # check here to have more information about setjmp and longjmp
        # https://www.tutorialspoint.com/c_standard_library/c_macro_setjmp.htm

        # please note that parameters are defined in their time of declaration

        s = self.symtables[-1]
        s.header["return_type"] = return_type
        return_env = s.header["return_env"]
        self.symtables.pop()
        self.symtables[-1].insert_procedure(s)

        p = TAC()

        label = s.name

        # the jump environment is above the parameters in stack
        # this will be used to getting back
        p.code.append(
            QuadRuple(
                operator="pop",
                arg_one="jmp_buf",
                arg_two="",
                result=return_env,
            )
        )

        for param in params:
            p.code.append(
                QuadRuple(
                    operator="pop",
                    arg_one=param.type,
                    arg_two="",
                    result=s.get_symbol_name(param.id),
                )
            )

        p.code.extend(stmt.code)

        p.code.append(
            QuadRuple(
                operator="longjmp",
                arg_one=return_env,
                arg_two="1378",
                result="",
                label=s.header["return_label"],
            )
        )

        p.code[0].label = label

        return p

    def func_call(self, name: str, args: List[TAC]) -> TAC:
        # find the function symbol table in following cases:
        # recursive call
        # normal call
        s = self.symtables[-1].get_parent_function()
        if s.name != name:
            s = self.symtables[0].symbols[name]

        variables = self.symtables[-1].flatten()

        p = TAC()

        for (var_name, var_type) in variables:
            p.code.append(
                QuadRuple(
                    operator="push",
                    arg_one=var_name,
                    arg_two=var_type,
                    result="",
                )
            )

        p.place = self.new_temp()

        for arg in args:
            p.code.extend(arg.code)
            p.code.append(
                QuadRuple(
                    operator="push",
                    arg_one=arg.get_value(),
                    arg_two="int",  # TODO: get the value type from symbol table
                    result="",
                )
            )

        # here if we want to jump then the result of setjmp is not equal to 1378
        # so we need to setup the way for jump and because there isn't any {  }
        # in the generated code we use the same ifs multiple times.
        t1 = self.new_temp("int")
        t2 = self.new_temp("jmp_buf")
        p.code.append(
            QuadRuple(
                operator="setjmp",
                arg_one=t2,
                arg_two="",
                result=t1,
            )
        )
        p.code.append(
            QuadRuple(
                operator="if",
                arg_one=f"{t1} != 1378",
                arg_two="",
                result="",
            )
        )
        p.code.append(
            QuadRuple(
                operator="push",
                arg_one=t2,
                arg_two="jmp_buf",
                result="",
            )
        )
        p.code.append(
            QuadRuple(
                operator="if",
                arg_one=f"{t1} != 1378",
                arg_two="",
                result="",
            )
        )
        p.code.append(
            QuadRuple(operator="goto", arg_one=name, arg_two="", result="")
        )

        # return int by default, TODO: it must changed because it
        # handles the recursion case.
        if s.header.get("return_type", "int") != "void":
            p.code.append(
                QuadRuple(
                    operator="pop",
                    arg_one=s.header.get("return_type", "int"),
                    arg_two="",
                    result=p.place,
                )
            )

        for (var_name, var_type) in reversed(variables):
            p.code.append(
                QuadRuple(
                    operator="pop",
                    arg_one=var_type,
                    arg_two="",
                    result=var_name,
                )
            )

        return p

    def return_(self, exp: TAC) -> TAC:
        p = TAC()

        s = self.symtables[-1].get_parent_function()

        t = self.new_temp()

        p.code.extend(exp.code)
        p.code.append(
            QuadRuple(
                operator="=", arg_one=exp.get_value(), arg_two="", result=t
            )
        )
        p.code.append(
            QuadRuple(
                operator="push",
                arg_one=t,
                arg_two="int",  # TODO: get the value type from symbol table
                result="",
            )
        )
        p.code.append(
            QuadRuple(
                operator="goto",
                arg_one=s.header["return_label"],
                arg_two="",
                result="",
            )
        )

        return p

    def scope_start(self):
        self.symtables.append(
            SymbolTable(parent=self.symtables[-1], type="scope")
        )

    def scope_end(self):
        s = self.symtables.pop()
        self.symtables[-1].insert_scope(s)

    @staticmethod
    def statement_from_block(block: List[TAC]) -> TAC:
        p = TAC()
        for stmt in block:
            p.code.extend(stmt.code)
        return p

    def assignment(self, id: LValue, expression: TAC) -> TAC:
        p = TAC()
        p.code.extend(expression.code)
        name = self.symtables[-1].get_symbol_name(id.id, id.size)
        p.code.append(
            QuadRuple(
                operator="=",
                arg_one=expression.get_value(),
                arg_two="",
                result=name,
            )
        )
        p.place = name
        return p

    def print_(self, id: str, newline: bool = False) -> TAC:
        p = TAC()
        name = self.symtables[-1].get_symbol_name(id)
        type = self.symtables[-1].get_symbol_type(id)
        p.code.append(
            QuadRuple(
                operator="println" if newline else "print",
                arg_one=name,
                arg_two=type,
                result="",
            )
        )
        return p

    def where_on(self, on: TAC, cases: List[Elseif]) -> TAC:
        p = TAC()

        p.code.extend(on.code)

        l_noop = self.new_label()

        for case in cases:
            # please note that in the grammer conditions only contain constant so there is no code
            p.code.append(
                QuadRuple(
                    operator="if",
                    arg_one=f"{on.get_value()} == {case.condition.get_value()}",
                    arg_two="",
                    result="",
                )
            )

            if len(case.stmt.code) == 0:
                case.stmt.code.append(
                    QuadRuple(operator="", arg_one="", arg_two="", result="")
                )
            l_case = (
                self.new_label()
                if case.stmt.code[0].label == ""
                else case.stmt.code[0].label
            )
            case.stmt.code[0].label = l_case

            p.code.append(
                QuadRuple(
                    operator="goto", arg_one=l_case, arg_two="", result=""
                )
            )

        for case in cases:
            p.code.extend(case.stmt.code)
            p.code.append(
                QuadRuple(
                    operator="goto", arg_one=l_noop, arg_two="", result=""
                )
            )

        p.code.append(
            QuadRuple(
                operator="", arg_one="", arg_two="", result="", label=l_noop
            )
        )

        return p

    def variable(self, id: LValue) -> TAC:
        """
        Make a lvalue usable as an expression.
        If the lvalue as the array form we need to generate code also.
        """
        p = TAC()
        p.code.extend(id.code)
        p.place = self.symtables[-1].get_symbol_name(id.id, id.size)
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

        p.code.append(
            QuadRuple(
                operator=operator,
                arg_one=arg_one.get_value(),
                arg_two=arg_two.get_value(),
                result=result,
            )
        )
        return p

    def and_(self, arg_one: TAC, arg_two: TAC) -> TAC:
        p = TAC()
        p.code.extend(arg_one.code)
        p.code.extend(arg_two.code)
        p.place = self.new_temp()

        l_true = self.new_label()
        l_noop = self.new_label()

        p.code.append(
            QuadRuple(
                operator="if",
                arg_one=arg_one.get_value(),
                arg_two="",
                result="",
            )
        )
        p.code.append(
            QuadRuple(
                operator="if",
                arg_one=arg_two.get_value(),
                arg_two="",
                result="",
            )
        )
        p.code.append(
            QuadRuple(operator="goto", arg_one=l_true, arg_two="", result="")
        )

        p.code.append(
            QuadRuple(
                operator="=",
                arg_one="0",
                arg_two="",
                result=p.place,
            )
        )
        p.code.append(
            QuadRuple(operator="goto", arg_one=l_noop, arg_two="", result="")
        )
        p.code.append(
            QuadRuple(
                operator="=",
                arg_one="1",
                arg_two="",
                result=p.place,
                label=l_true,
            )
        )
        p.code.append(
            QuadRuple(
                operator="",
                arg_one="",
                arg_two="",
                result=p.place,
                label=l_noop,
            )
        )

        return p

    def or_(self, arg_one: TAC, arg_two: TAC) -> TAC:
        p = TAC()
        p.code.extend(arg_one.code)
        p.code.extend(arg_two.code)
        p.place = self.new_temp()

        l_true = self.new_label()
        l_noop = self.new_label()

        p.code.append(
            QuadRuple(
                operator="if",
                arg_one=arg_one.get_value(),
                arg_two="",
                result="",
            )
        )
        p.code.append(
            QuadRuple(operator="goto", arg_one=l_true, arg_two="", result="")
        )

        p.code.append(
            QuadRuple(
                operator="if",
                arg_one=arg_two.get_value(),
                arg_two="",
                result="",
            )
        )
        p.code.append(
            QuadRuple(operator="goto", arg_one=l_true, arg_two="", result="")
        )

        p.code.append(
            QuadRuple(
                operator="=",
                arg_one="0",
                arg_two="",
                result=p.place,
            )
        )
        p.code.append(
            QuadRuple(operator="goto", arg_one=l_noop, arg_two="", result="")
        )
        p.code.append(
            QuadRuple(
                operator="=",
                arg_one="1",
                arg_two="",
                result=p.place,
                label=l_true,
            )
        )
        p.code.append(
            QuadRuple(
                operator="",
                arg_one="",
                arg_two="",
                result=p.place,
                label=l_noop,
            )
        )

        return p

    def relative(self, rel: Rel) -> TAC:
        p = TAC()

        for operand in rel.operands:
            p.code.extend(operand.code)

        rel_results: List[str] = []
        for index, operator in enumerate(rel.operators):
            r = self._relative(
                rel.operands[index].get_value(),
                operator,
                rel.operands[index + 1].get_value(),
            )
            p.code.extend(r.code)
            rel_results.append(r.place)

        if len(rel_results) == 1:
            p.place = rel_results[0]

            return p

        a = self.and_(TAC(rel_results[0]), TAC(rel_results[1]))
        p.code.extend(a.code)
        p.place = a.place
        for rel_result in rel_results[2:]:
            a = self.and_(TAC(p.place), TAC(rel_result))
            p.code.extend(a.code)
            p.place = a.place
        return p

    def _relative(self, arg_one: str, operator: str, arg_two: str) -> TAC:
        p = TAC()
        p.place = self.new_temp()
        result = p.place

        l_true = self.new_label()
        l_false = self.new_label()
        l_noop = self.new_label()

        p.code.append(
            QuadRuple(
                operator="if",
                arg_one=f"{arg_one} {operator} {arg_two}",
                arg_two="",
                result="",
            )
        )
        p.code.append(
            QuadRuple(operator="goto", arg_one=l_true, arg_two="", result="")
        )
        p.code.append(
            QuadRuple(operator="goto", arg_one=l_false, arg_two="", result="")
        )
        p.code.append(
            QuadRuple(
                operator="=",
                arg_one="1",
                arg_two="",
                result=result,
                label=l_true,
            )
        )
        p.code.append(
            QuadRuple(
                operator="goto",
                arg_one=l_noop,
                arg_two="",
                result="",
            )
        )
        p.code.append(
            QuadRuple(
                operator="=",
                arg_one="0",
                arg_two="",
                result=result,
                label=l_false,
            )
        )
        p.code.append(
            QuadRuple(
                operator="",
                arg_one="",
                arg_two="",
                result="",
                label=l_noop,
            )
        )

        return p

    def intermediate_code(self, program: TAC) -> str:
        """
        Close the main in generated code
        """
        self.to_c = ToC(program.code, self.symtables[0])
        return self.to_c.to_c()

    def len_(self, arr: LValue) -> TAC:
        p = TAC()

        id = self.symtables[-1].get_symbol_name(arr.id, arr.size)
        type = self.symtables[-1].get_symbol_type(arr.id)

        p.place = self.new_temp()
        p.code.extend(arr.code)
        p.code.append(
            QuadRuple(operator="len", arg_one=id, arg_two=type, result=p.place)
        )

        return p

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
