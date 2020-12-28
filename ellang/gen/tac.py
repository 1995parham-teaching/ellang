class TAC:
    """
    Tripe Address Code is stored on parser expressions.
    it contains the information for generating intermediate code.
    """

    def __init__(self, value: str = "", code: str = "", place: str = ""):
        self.value = value
        self.code = code
        self.place = place

    def get_value(self) -> str:
        if self.value == "":
            return self.place
        return self.value
