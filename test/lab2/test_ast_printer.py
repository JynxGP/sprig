# --- start AI code ---
"""Lab 2: build ASTs by hand and print them."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "src"))

from ast_nodes import Binary, Grouping, Literal, Unary  # noqa: E402
from ast_printer import AstPrinter  # noqa: E402
from tokens import Token, TokenType as T  # noqa: E402


def tok(type_, lexeme):
    return Token(type_, lexeme, None, 1)


cases = [
    # 1. The lecture example: unary, binary, grouping, number literals.
    ("(* (- 123) (group 45.67))",
     Binary(Unary(tok(T.MINUS, "-"), Literal(123.0)), tok(T.STAR, "*"), Grouping(Literal(45.67)))),
    # 2. Every literal type: string, true, false, nil, with == and !.
    ('(== (! true) (!= "hi" nil))',
     Binary(Unary(tok(T.BANG, "!"), Literal(True)), tok(T.EQUAL_EQUAL, "=="),
            Binary(Literal("hi"), tok(T.BANG_EQUAL, "!="), Literal(None)))),
    # 3. Nested arithmetic and comparison: 1 + 2 * 3 - 4 % 5 / 6 >= false
    ("(>= (- (+ 1 (* 2 3)) (/ (% 4 5) 6)) false)",
     Binary(Binary(Binary(Literal(1.0), tok(T.PLUS, "+"),
                          Binary(Literal(2.0), tok(T.STAR, "*"), Literal(3.0))),
                   tok(T.MINUS, "-"),
                   Binary(Binary(Literal(4.0), tok(T.PERCENT, "%"), Literal(5.0)),
                          tok(T.SLASH, "/"), Literal(6.0))),
            tok(T.GREATER_EQUAL, ">="), Literal(False))),
    # 4. Remaining comparisons and nested groups: ((1 < 2)) <= (3 > 4)
    ("(<= (group (group (< 1 2))) (group (> 3 4)))",
     Binary(Grouping(Grouping(Binary(Literal(1.0), tok(T.LESS, "<"), Literal(2.0)))),
            tok(T.LESS_EQUAL, "<="),
            Grouping(Binary(Literal(3.0), tok(T.GREATER, ">"), Literal(4.0))))),
]

printer = AstPrinter()
for expected, tree in cases:
    actual = printer.print(tree)
    status = "PASS" if actual == expected else "FAIL"
    print(f"{status}  {actual}")
# --- end AI code ---
