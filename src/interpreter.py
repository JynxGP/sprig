"""Tree-walk interpreter: executes statements and evaluates expressions.

Values are represented with Python objects:
    number -> float, string -> str, true/false -> bool, nil -> None,
    function -> SprigFunction / NativeFunction
"""
import sys
import time

import ast_nodes as ast
import errors
from ast_printer import format_number
from environment import Environment
from errors import SprigRuntimeError
from tokens import TokenType as T


# ------------------------------ helper rules ------------------------------
def is_number(value):
    return type(value) is float


def type_name(value):
    if value is None:
        return "nil"
    if type(value) is bool:
        return "bool"
    if type(value) is float:
        return "number"
    if type(value) is str:
        return "string"
    if isinstance(value, SprigCallable):
        return "function"
    return "unknown"


def is_truthy(value):
    """Sprig truthiness: nil, false and 0 are false; everything else is true."""
    if value is None or value is False:
        return False
    if is_number(value) and value == 0:
        return False
    return True


def is_equal(a, b):
    # No coercion for == : values of different types are never equal.
    # (Needed in Python because 1.0 == True is True there.)
    if type(a) is not type(b):
        return False
    return a == b


def stringify(value):
    if value is None:
        return "nil"
    if value is True:
        return "true"
    if value is False:
        return "false"
    if is_number(value):
        return format_number(value)
    return str(value)


def to_number(operator, value):
    """Boolean -> Number coercion for arithmetic: true is 1, false is 0."""
    if is_number(value):
        return value
    if type(value) is bool:
        return 1.0 if value else 0.0
    raise SprigRuntimeError(operator, f"Operand must be a number, got {type_name(value)}.")


# ------------------------------- functions --------------------------------
class ReturnSignal(Exception):
    """Raised by a return statement and caught by SprigFunction.call().

    This unwinds every nested while/if/block the return is inside of.
    """

    def __init__(self, value):
        super().__init__()
        self.value = value


class NativeError(Exception):
    """Raised by native functions; turned into a Sprig runtime error."""


class SprigCallable:
    def arity(self):
        raise NotImplementedError

    def call(self, interpreter, arguments):
        raise NotImplementedError

# --- start AI code ---
class SprigFunction(SprigCallable):
    def __init__(self, declaration, closure):
        self.declaration = declaration  # the Function AST node
        self.closure = closure          # environment where the function was DEFINED

    def arity(self):
        return len(self.declaration.params)

    def call(self, interpreter, arguments):
        # A fresh environment for every call (so recursion works); its parent is
        # the closure, not the caller (lexical scope).
        environment = Environment(self.closure)
        for param, argument in zip(self.declaration.params, arguments):
            environment.define(param.lexeme, argument)
        try:
            interpreter.execute_block(self.declaration.body, environment)
        except ReturnSignal as signal:
            return signal.value
        return None  # no return statement -> nil

    def __str__(self):
        return f"<fn {self.declaration.name.lexeme}>"


class NativeFunction(SprigCallable):
    def __init__(self, name, arity, function):
        self.name = name
        self._arity = arity
        self.function = function

    def arity(self):
        return self._arity

    def call(self, interpreter, arguments):
        return self.function(*arguments)

    def __str__(self):
        return f"<native fn {self.name}>"


def _native_error(message):
    raise NativeError(stringify(message))


NATIVES = [
    NativeFunction("clock", 0, lambda: time.time()),
    NativeFunction("type", 1, type_name),
    NativeFunction("str", 1, stringify),
    NativeFunction("error", 1, _native_error),
]


# ------------------------------- interpreter -------------------------------
class Interpreter:
    def __init__(self):
        self.globals = Environment()
        self.environment = self.globals
        for native in NATIVES:
            self.globals.define(native.name, native)

    def interpret(self, statements, echo=False):
        """Run a program. In the REPL (echo=True) a lone expression shows its value."""
        try:
            if echo and len(statements) == 1 and isinstance(statements[0], ast.Expression):
                value = self.evaluate(statements[0].expression)
                if value is not None:
                    print(stringify(value))
                return
            for statement in statements:
                self.execute(statement)
        except SprigRuntimeError as error:
            errors.runtime_error(error)
        except RecursionError:
            print("Runtime error: Stack overflow (recursion too deep).", file=sys.stderr)
            errors.had_runtime_error = True

    def execute(self, stmt):
        getattr(self, "visit_" + type(stmt).__name__)(stmt)

    def evaluate(self, expr):
        return getattr(self, "visit_" + type(expr).__name__)(expr)

    def execute_block(self, statements, environment):
        previous = self.environment
        try:
            self.environment = environment
            for statement in statements:
                self.execute(statement)
        finally:
            self.environment = previous  # always restore, even on error/return

    # ------------------------------- statements -------------------------------
    def visit_Expression(self, stmt):
        self.evaluate(stmt.expression)

    def visit_Print(self, stmt):
        print(stringify(self.evaluate(stmt.expression)))

    def visit_Let(self, stmt):
        value = None  # missing initializer -> nil
        if stmt.initializer is not None:
            value = self.evaluate(stmt.initializer)
        self.environment.define(stmt.name.lexeme, value)

    def visit_Block(self, stmt):
        self.execute_block(stmt.statements, Environment(self.environment))

    def visit_If(self, stmt):
        if is_truthy(self.evaluate(stmt.condition)):
            self.execute(stmt.then_branch)
        elif stmt.else_branch is not None:
            self.execute(stmt.else_branch)

    def visit_While(self, stmt):
        while is_truthy(self.evaluate(stmt.condition)):
            self.execute(stmt.body)

    def visit_Function(self, stmt):
        # Declaring a function creates a function object that captures the
        # current environment, and binds it to the name.
        function = SprigFunction(stmt, self.environment)
        self.environment.define(stmt.name.lexeme, function)

    def visit_Return(self, stmt):
        value = None
        if stmt.value is not None:
            value = self.evaluate(stmt.value)
        raise ReturnSignal(value)

    # ------------------------------ expressions -------------------------------
    def visit_Literal(self, expr):
        return expr.value

    def visit_Grouping(self, expr):
        return self.evaluate(expr.expression)

    def visit_Variable(self, expr):
        return self.environment.get(expr.name)

    def visit_Assign(self, expr):
        value = self.evaluate(expr.value)
        self.environment.assign(expr.name, value)
        return value  # assignment is an expression: print a = 2; prints 2

    def visit_Logical(self, expr):
        left = self.evaluate(expr.left)
        # Short-circuit: return the operand itself, not true/false.
        if expr.operator.type == T.OR:
            if is_truthy(left):
                return left
        else:
            if not is_truthy(left):
                return left
        return self.evaluate(expr.right)

    def visit_Unary(self, expr):
        right = self.evaluate(expr.right)
        if expr.operator.type == T.MINUS:
            return -to_number(expr.operator, right)
        return not is_truthy(right)  # '!'
# --- end AI code ---
    def visit_Binary(self, expr):
        # Operands are evaluated left to right.
        left = self.evaluate(expr.left)
        right = self.evaluate(expr.right)
        op = expr.operator
        t = op.type

        if t == T.EQUAL_EQUAL:
            return is_equal(left, right)
        if t == T.BANG_EQUAL:
            return not is_equal(left, right)

        if t == T.PLUS:
            if type(left) is str and type(right) is str:
                return left + right                   # string concatenation
            if type(left) is str or type(right) is str:
                raise SprigRuntimeError(op, "Operands of '+' must be two numbers or two strings.")

        a = self.number_operand(op, left)
        b = self.number_operand(op, right)
        if t == T.PLUS:
            return a + b
        if t == T.MINUS:
            return a - b
        if t == T.STAR:
            return a * b
        if t == T.SLASH:
            if b == 0:
                raise SprigRuntimeError(op, "Division by zero.")
            return a / b
        if t == T.PERCENT:
            if b == 0:
                raise SprigRuntimeError(op, "Modulo by zero.")
            return a % b
        if t == T.GREATER:
            return a > b
        if t == T.GREATER_EQUAL:
            return a >= b
        if t == T.LESS:
            return a < b
        if t == T.LESS_EQUAL:
            return a <= b
        raise SprigRuntimeError(op, "Unknown operator.")
# --- start AI code ---
    def number_operand(self, op, value):
        if is_number(value) or type(value) is bool:
            return to_number(op, value)
        raise SprigRuntimeError(op, f"Operands of '{op.lexeme}' must be numbers, got {type_name(value)}.")

    def visit_Call(self, expr):
        # 1. evaluate the callee  2. evaluate the arguments (left to right)
        callee = self.evaluate(expr.callee)
        arguments = [self.evaluate(argument) for argument in expr.arguments]

        if not isinstance(callee, SprigCallable):
            raise SprigRuntimeError(expr.paren, f"Can only call functions, got {type_name(callee)}.")
        if len(arguments) != callee.arity():
            raise SprigRuntimeError(
                expr.paren, f"Expected {callee.arity()} arguments but got {len(arguments)}.")
        # 3. new environment + parameters  4. run the body  (inside call())
        try:
            return callee.call(self, arguments)
        except NativeError as error:
            raise SprigRuntimeError(expr.paren, str(error))
# --- end AI code ---
