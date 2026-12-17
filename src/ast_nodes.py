# --- start AI code ---
"""AST node classes (Lab 2 expressions, Labs 4-6 statements, final: functions).

Each node only stores what is needed to print or execute it.
"""


# ------------------------------ Expressions ------------------------------
class Expr:
    pass


class Literal(Expr):
    def __init__(self, value):
        self.value = value          # float, str, bool, or None (nil)


class Grouping(Expr):
    def __init__(self, expression):
        self.expression = expression


class Unary(Expr):
    def __init__(self, operator, right):
        self.operator = operator    # Token: - or !
        self.right = right


class Binary(Expr):
    def __init__(self, left, operator, right):
        self.left = left
        self.operator = operator    # Token
        self.right = right


class Logical(Expr):
    """'and' / 'or'. Separate from Binary because it short-circuits."""

    def __init__(self, left, operator, right):
        self.left = left
        self.operator = operator
        self.right = right


class Variable(Expr):
    def __init__(self, name):
        self.name = name            # IDENTIFIER token


class Assign(Expr):
    def __init__(self, name, value):
        self.name = name            # IDENTIFIER token
        self.value = value


class Call(Expr):
    def __init__(self, callee, paren, arguments):
        self.callee = callee        # any expression that evaluates to a function
        self.paren = paren          # closing ')' token, used for error lines
        self.arguments = arguments  # list of Expr


# ------------------------------ Statements -------------------------------
class Stmt:
    pass


class Expression(Stmt):
    def __init__(self, expression):
        self.expression = expression


class Print(Stmt):
    def __init__(self, expression):
        self.expression = expression


class Let(Stmt):
    def __init__(self, name, initializer):
        self.name = name                # IDENTIFIER token
        self.initializer = initializer  # Expr or None


class Block(Stmt):
    def __init__(self, statements):
        self.statements = statements


class If(Stmt):
    def __init__(self, condition, then_branch, else_branch):
        self.condition = condition
        self.then_branch = then_branch
        self.else_branch = else_branch  # Stmt or None


class While(Stmt):
    def __init__(self, condition, body):
        self.condition = condition
        self.body = body


class Function(Stmt):
    def __init__(self, name, params, body):
        self.name = name        # IDENTIFIER token
        self.params = params    # list of IDENTIFIER tokens
        self.body = body        # list of Stmt


class Return(Stmt):
    def __init__(self, keyword, value):
        self.keyword = keyword  # 'return' token, used for error lines
        self.value = value      # Expr or None
# --- end AI code ---
