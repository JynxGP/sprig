# --- start AI code ---
"""Shared error reporting for every stage of the Sprig interpreter.

Every stage (scanner, parser, interpreter) reports through these functions,
so messages always contain a line number, where the error happened, and why.
"""
import sys

from tokens import TokenType

had_error = False          # lexical or syntax error (static errors)
had_runtime_error = False  # error while executing


class SprigRuntimeError(Exception):
    """A runtime error in the user's Sprig program (never a Python error)."""

    def __init__(self, token, message):
        super().__init__(message)
        self.token = token
        self.message = message


def reset():
    global had_error, had_runtime_error
    had_error = False
    had_runtime_error = False


def _report(line, where, message):
    global had_error
    print(f"[line {line}] Error{where}: {message}", file=sys.stderr)
    had_error = True


def lexical_error(line, message):
    _report(line, "", message)


def syntax_error(token, message):
    if token.type == TokenType.EOF:
        _report(token.line, " at end", message)
    else:
        _report(token.line, f" at '{token.lexeme}'", message)


def runtime_error(error):
    global had_runtime_error
    print(f"[line {error.token.line}] Runtime error: {error.message}", file=sys.stderr)
    had_runtime_error = True
# --- end AI code ---
