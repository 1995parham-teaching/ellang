from __future__ import annotations

import dataclasses
from typing import List
from .qr import QuadRuple


@dataclasses.dataclass
class Rel:
    """
    Rel store information for the chain of relative operations e.g. 1 <= 2 <= 3
    """

    operators: List[str]
    operands: List[TAC]


@dataclasses.dataclass
class Param:
    """
    Param stores function parameters in the parser.
    """

    id: str
    type: str


class LValue:
    """
    Left Value can be ID or ID with dimensions so we need a container to
    store its dimensions besides the the expressions that
    evalutes the dimentions.
    """

    def __init__(
        self,
        id: str = "",
        code: List[QuadRuple] = None,
        size: str = "",
    ):
        self.id = id
        if code is None:
            self.code = []
        else:
            self.code = code
        self.size = size

    def get_value(self) -> str:
        """
        return the value of lvalue.
        this function also considers the dimnensions.
        """
        result = self.id
        if self.size != "":
            result += f"[{self.size}]"
        return result


class TAC:
    """
    Tripe Address Code is stored on parser expressions.
    it contains the information for generating intermediate code.

    `stmt` only contains code
    `exp` contains code and a place for the result
    `block` contains an array of `stmt`s
    """

    def __init__(
        self, value: str = "", code: List[QuadRuple] = None, place: str = ""
    ):
        self.value = value
        if code is None:
            self.code = []
        else:
            self.code = code
        self.place = place

    def get_value(self) -> str:
        if self.value == "":
            return self.place
        return self.value


class Elseif:
    """
    elseif list in the grammer contains the information about the elsif clauses but there must be the
    way for carring these information to the if clause and this is the way.
    """

    def __init__(self, condition: TAC, stmt: TAC):
        self.condition = condition
        self.stmt = stmt
