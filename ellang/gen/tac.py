from typing import List
from .qr import QuadRuple


class TAC:
    """
    Tripe Address Code is stored on parser expressions.
    it contains the information for generating intermediate code.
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
