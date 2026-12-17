# --- start AI code ---
"""AST printer (Lab 2): prints a tree in Lisp form, e.g. (* (- 123) (group 45.67)).

Every node becomes "(name child child ...)", so the printed string maps to
exactly one tree and shows the precedence the parser chose.
"""
import ast_nodes as ast


def format_number(value):
    if value.is_integer() and abs(value) < 1e16:
        return str(int(value))
    return repr(value)


class AstPrinter:
    def print(self, node):
        method = getattr(self, "visit_" + type(node).__name__)
        return method(node)

    def parenthesize(self, name, *parts):
        inner = " ".join(self.print(p) if isinstance(p, (ast.Expr, ast.Stmt)) else p
                         for p in parts)
        return f"({name} {inner})" if inner else f"({name})"

    # ---- expressions ----
    def visit_Literal(self, node):
        v = node.value
        if v is None:
            return "nil"
        if v is True:
            return "true"
        if v is False:
            return "false"
        if isinstance(v, float):
            return format_number(v)
        return f'"{v}"'          # quotes show 42 and "42" are different

    def visit_Grouping(self, node):
        return self.parenthesize("group", node.expression)

    def visit_Unary(self, node):
        return self.parenthesize(node.operator.lexeme, node.right)

    def visit_Binary(self, node):
        return self.parenthesize(node.operator.lexeme, node.left, node.right)

    def visit_Logical(self, node):
        return self.parenthesize(node.operator.lexeme, node.left, node.right)

    def visit_Variable(self, node):
        return node.name.lexeme

    def visit_Assign(self, node):
        return self.parenthesize("=", node.name.lexeme, node.value)

    def visit_Call(self, node):
        return self.parenthesize("call", node.callee, *node.arguments)

    # ---- statements ----
    def visit_Expression(self, node):
        return self.parenthesize(";", node.expression)

    def visit_Print(self, node):
        return self.parenthesize("print", node.expression)

    def visit_Let(self, node):
        if node.initializer is None:
            return self.parenthesize("let", node.name.lexeme)
        return self.parenthesize("let", node.name.lexeme, node.initializer)

    def visit_Block(self, node):
        return self.parenthesize("block", *node.statements)

    def visit_If(self, node):
        if node.else_branch is None:
            return self.parenthesize("if", node.condition, node.then_branch)
        return self.parenthesize("if-else", node.condition, node.then_branch, node.else_branch)

    def visit_While(self, node):
        return self.parenthesize("while", node.condition, node.body)

    def visit_Function(self, node):
        params = "(" + " ".join(p.lexeme for p in node.params) + ")"
        return self.parenthesize("fn", node.name.lexeme, params, *node.body)

    def visit_Return(self, node):
        if node.value is None:
            return "(return)"
        return self.parenthesize("return", node.value)
# --- end AI code ---
