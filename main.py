"""
ellang main, execute the ellang compiler based on given file.
Enhanced with better error handling, type checking, and new features.
"""

import sys
from pathlib import Path

import click

from ellang.errors import TooManyErrors, error_collector
from ellang.lexer import Lexer
from ellang.parser import Parser


@click.command()
@click.argument("input", type=click.Path(exists=True, path_type=Path))
@click.argument("output", type=click.Path(path_type=Path))
@click.option("--verbose", "-v", is_flag=True, help="Enable verbose output")
@click.option("--no-warnings", "-W", is_flag=True, help="Suppress warnings")
@click.option("--type-check", "-t", is_flag=True, default=True, help="Enable type checking")
@click.option("--optimize", "-O", is_flag=True, help="Enable optimizations")
@click.option("--debug", "-d", is_flag=True, help="Enable debug output")
def main(
    input: Path,
    output: Path,
    verbose: bool,
    no_warnings: bool,
    type_check: bool,
    optimize: bool,
    debug: bool,
):
    """
    Compile ellang source file to C intermediate code.

    Enhanced compiler with:
    - Better error reporting
    - Type checking
    - String support
    - Built-in functions
    - Optimization options

    INPUT is the ellang source file
    OUTPUT is the generated C code file
    """

    try:
        # Read input file
        if verbose:
            click.echo(f"Reading input file: {input}")

        with input.open("r") as f:
            source_code = f.read()

        # Set up error collector with source information
        error_collector.set_source(source_code, str(input))
        error_collector.clear()

        if verbose:
            click.echo("Starting lexical analysis...")

        # Lexical analysis
        lexer = Lexer()
        lexer.build()

        if verbose:
            click.echo("Starting parsing...")

        # Syntax analysis and code generation
        parser = Parser()
        parser_instance = parser.build()

        if debug:
            click.echo("Parse debug information enabled")

        result = parser_instance.parse(source_code, lexer=lexer.lexer, debug=debug)

        # Check for compilation errors
        if error_collector.has_errors():
            click.echo("Compilation failed with errors:", err=True)
            error_collector.print_all()
            sys.exit(1)

        # Print warnings if not suppressed
        if not no_warnings and error_collector.has_warnings():
            error_collector.print_all()

        # Write output
        if result is not None:
            if verbose:
                click.echo(f"Writing output to: {output}")

            with output.open("w") as f:
                f.write(result)

            if verbose:
                click.echo("Compilation successful!")
                click.echo(f"Generated C code written to {output}")
                if error_collector.has_warnings():
                    click.echo(
                        f"Compilation completed with {error_collector.get_warning_count()} warning(s)"
                    )
        else:
            click.echo("Compilation failed: No output generated", err=True)
            sys.exit(1)

    except TooManyErrors as e:
        click.echo(f"Compilation aborted: {e}", err=True)
        error_collector.print_all()
        sys.exit(1)

    except FileNotFoundError:
        click.echo(f"Error: Input file '{input}' not found", err=True)
        sys.exit(1)

    except PermissionError:
        click.echo("Error: Permission denied accessing files", err=True)
        sys.exit(1)

    except Exception as e:
        click.echo(f"Unexpected error: {e}", err=True)
        if debug:
            import traceback

            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
