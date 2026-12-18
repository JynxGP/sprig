# Lab 2 Report: AST Printer

> **AI disclosure:** This report and the interpreter code were drafted with AI assistance (Claude). AI-written code is marked with `--- start AI code ---` / `--- end AI code ---` comments, as the course AI policy requires.

## Expression grammar

```
expression → equality ;
equality   → comparison ( ( "!=" | "==" ) comparison )* ;
comparison → term ( ( ">" | ">=" | "<" | "<=" ) term )* ;
term       → factor ( ( "-" | "+" ) factor )* ;
factor     → unary ( ( "/" | "*" | "%" ) unary )* ;
unary      → ( "!" | "-" ) unary | primary ;
primary    → NUMBER | STRING | "true" | "false" | "nil" | "(" expression ")" ;
```

**Operators:** binary `+ - * / %`, comparison `< <= > >=`, equality `== !=`, unary `-` (negate) and `!` (not), and grouping with parentheses.

**Literal types:** numbers (`42`, `3.14`), strings (`"hi"`), booleans (`true`, `false`) and `nil`.

## AST classes (`src/ast_nodes.py`)

| Class | Fields | Example |
|---|---|---|
| `Literal` | `value` | `123`, `"hi"`, `true`, `nil` |
| `Grouping` | `expression` | `(1 + 2)` |
| `Unary` | `operator`, `right` | `-x`, `!true` |
| `Binary` | `left`, `operator`, `right` | `1 + 2` |

Operators are stored as `Token` objects reused from Lab 1, so a node keeps its line number for error messages.

## Design choices relative to Lox

- **The `%` operator** is added at the same precedence as `*` and `/`.
- **Strings are printed with quotes** (`"42"`), so a string and a number are told apart in the output.
- **Whole numbers print without `.0`**: `Literal(123.0)` prints as `123`.
- **The printer chooses a method by the node's class name** (`visit_Binary`, `visit_Unary`, ...). This does the same job as Lox's visitor pattern with less code in Python.

## Setup and running

Python 3.8 or newer, no other packages.

```bash
python3 test/lab2/test_ast_printer.py    # build and print the hard-coded ASTs
python3 test/run_tests.py                # run every test, including this one
```

## Test cases

The test program builds each tree by hand from the AST classes, prints it, and shows `PASS` when the output matches the expected string.

**Test program (`test/lab2/test_ast_printer.py`):**
```python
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
```

**Actual output:**
```
PASS  (* (- 123) (group 45.67))
PASS  (== (! true) (!= "hi" nil))
PASS  (>= (- (+ 1 (* 2 3)) (/ (% 4 5) 6)) false)
PASS  (<= (group (group (< 1 2))) (group (> 3 4)))
```

| # | Purpose | Expression | Expected output | Matches |
|---|---|---|---|---|
| 1 | The example from the lab: unary, binary, grouping and number literals | `-123 * (45.67)` | `(* (- 123) (group 45.67))` | Yes |
| 2 | Every literal type, and `==`, `!=`, `!` | `!true` == (`"hi" != nil` as one sub-tree, no group node) | `(== (! true) (!= "hi" nil))` | Yes |
| 3 | Arithmetic nesting, `+ - * / %` and `>=` | `1 + 2 * 3 - 4 % 5 / 6 >= false` | `(>= (- (+ 1 (* 2 3)) (/ (% 4 5) 6)) false)` | Yes |
| 4 | `< <= >`, and a group nested inside a group | `((1 < 2)) <= (3 > 4)` | `(<= (group (group (< 1 2))) (group (> 3 4)))` | Yes |

Together these cover every expression class (`Literal`, `Grouping`, `Unary`, `Binary`), every literal type (number, string, `true`, `false`, `nil`) and every operator. Each printed string shows the tree's shape: every node is `(operator children...)`, so the nesting of the parentheses is the nesting of the tree.

## Known limitations

- None. All four cases pass.
