# --- start AI code ---
"""Environment (Lab 5): where variables live.

Each environment is a dictionary plus a link to its enclosing (parent)
environment. Blocks and function calls create a new environment; looking up
a name walks outward through the parents until the global environment.
"""
from errors import SprigRuntimeError


class Environment:
    def __init__(self, enclosing=None):
        self.values = {}
        self.enclosing = enclosing

    def define(self, name, value):
        # Redeclaring a name in the same scope is allowed (like Lox); it is
        # convenient in the interactive prompt.
        self.values[name] = value

    def get(self, name_token):
        env = self
        while env is not None:
            if name_token.lexeme in env.values:
                return env.values[name_token.lexeme]
            env = env.enclosing
        # Checked at runtime (dynamic reference check), so functions can refer
        # to functions declared later in the file.
        raise SprigRuntimeError(name_token, f"Undefined variable '{name_token.lexeme}'.")

    def assign(self, name_token, value):
        env = self
        while env is not None:
            if name_token.lexeme in env.values:
                env.values[name_token.lexeme] = value
                return
            env = env.enclosing
        # Assignment never creates a variable; you must declare it with 'let'.
        raise SprigRuntimeError(name_token, f"Undefined variable '{name_token.lexeme}'.")
# --- end AI code ---
