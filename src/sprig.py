# --- start AI code ---
"""Sprig entry point.

Usage:
    python src/sprig.py                       interactive prompt (REPL)
    python src/sprig.py program.sprig         run a source file
    python src/sprig.py -i program.sprig      run a file, then open the REPL with its functions
    python src/sprig.py --tokens [file]       only scan: print the tokens        (Lab 1)
    python src/sprig.py --ast [file]          scan + parse: print the AST        (Labs 2-3)
"""
import re
import sys

import errors
from ast_printer import AstPrinter
from interpreter import Interpreter
from parser import Parser
from scanner import Scanner

# A line that is only a number or a quoted string, e.g. 97, -3, 3.14, "42"
SHORTCUT = re.compile(r'^\s*(-?\d+(\.\d+)?|"[^"]*")\s*$')

USAGE = "Usage: python src/sprig.py [--tokens | --ast] [-i] [script.sprig]"


def run(source, interpreter, mode="run", echo=False):
    errors.reset()

    # 1. Scanning: characters -> tokens
    tokens = Scanner(source).scan_tokens()
    if errors.had_error:
        return
    if mode == "tokens":
        for token in tokens:
            print(token)
        return

    # 2. Parsing: tokens -> AST
    statements = Parser(tokens).parse()
    if errors.had_error:
        return  # never print or run a program that has syntax errors
    if mode == "ast":
        printer = AstPrinter()
        for statement in statements:
            print(printer.print(statement))
        return

    # 3. Interpreting: walk the AST
    interpreter.interpret(statements, echo=echo)


def run_file(path, interpreter, mode):
    try:
        with open(path, encoding="utf-8") as f:
            source = f.read()
    except OSError as e:
        print(f"Could not read file '{path}': {e.strerror}", file=sys.stderr)
        sys.exit(66)
    run(source, interpreter, mode)


def run_prompt(interpreter, mode):
    print("Sprig REPL. Press Ctrl-C to exit.")
    while True:
        try:
            line = input("> ")
        except (KeyboardInterrupt, EOFError):
            print("\nBye!")
            return
        # Shortcut for the prime demo: if a check() function is loaded, typing
        # just a value runs check(value) on it.
        match = SHORTCUT.match(line)
        if match and "check" in interpreter.globals.values:
            line = f"check({match.group(1)});"
        # Errors are reported, then the loop continues with the next line.
        run(line, interpreter, mode, echo=True)


def main(argv):
    mode = "run"
    interactive_after = False
    paths = []
    for arg in argv:
        if arg == "--tokens":
            mode = "tokens"
        elif arg == "--ast":
            mode = "ast"
        elif arg == "-i":
            interactive_after = True
        elif arg.startswith("-"):
            print(USAGE)
            sys.exit(64)
        else:
            paths.append(arg)

    if len(paths) > 1 or (interactive_after and not paths):
        print(USAGE)
        sys.exit(64)

    sys.setrecursionlimit(10000)
    interpreter = Interpreter()

    if not paths:
        run_prompt(interpreter, mode)
        return

    run_file(paths[0], interpreter, mode)
    if interactive_after:
        run_prompt(interpreter, mode)
    elif errors.had_error:
        sys.exit(65)
    elif errors.had_runtime_error:
        sys.exit(70)


if __name__ == "__main__":
    main(sys.argv[1:])
# --- end AI code ---
