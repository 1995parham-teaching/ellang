"""
ellang main, execute the ellang compiler based on given file.
"""

import io
import click

from ellang.lexer import Lexer
from ellang.parser import Parser


@click.command()
@click.argument("input", type=click.File("r"))
@click.argument("output", type=click.File("w"))
def main(input: io.TextIOBase, output: io.TextIOBase):
    """
    main parse the ellang file with ply then report the intermediate code in c.

    INPUT is the ellang file

    OUTPUT is the intermediate code in c for INPUT
    """

    data = input.read()
    input.close()

    lexer = Lexer()
    lexer.build()

    parser = Parser().build()
    result = parser.parse(data)

    if result is not None:
        output.write(result)
        output.close()


if __name__ == "__main__":
    main()
