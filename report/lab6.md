# Lab 6 Report: Control Flow

> **AI disclosure:** This report and the interpreter code were drafted with AI assistance (Claude). AI-written code is marked with `--- start AI code ---` / `--- end AI code ---` comments, as the course AI policy requires.

## What was added

```
statement → exprStmt | printStmt | block | ifStmt | whileStmt | forStmt ;
ifStmt    → "if" "(" expression ")" statement ( "else" statement )? ;
whileStmt → "while" "(" expression ")" statement ;
forStmt   → "for" "(" ( letDecl | exprStmt | ";" ) expression? ";" expression? ")" statement ;
assignment → IDENTIFIER "=" assignment | logic_or ;
logic_or  → logic_and ( "or" logic_and )* ;
logic_and → equality ( "and" equality )* ;
```

In conditions, `nil`, `false` and `0` count as false, and everything else counts as true.

## Setup and running

Python 3.8 or newer, no other packages.

```bash
python3 src/sprig.py test/lab6/control_flow.sprig
python3 src/sprig.py --ast test/lab6/for_desugar.sprig
python3 test/run_tests.py
```

## Working examples: if, while, for, and/or (`test/lab6/control_flow.sprig`)

**Input:**
```
// if / else
let n = 7;
if (n > 5) print "big"; else print "small";
if (n < 5) print "small";
else {
  print "not small";
}

// while
let i = 0;
while (i < 3) {
  print i;
  i = i + 1;
}

// for (desugared to while)
for (let j = 0; j < 3; j = j + 1) print j * 10;

// for with an existing variable and empty clauses
let k = 0;
for (k = 5; k < 7;) {
  print k;
  k = k + 1;
}

// Fibonacci check point from lecture
let a = 0;
let temp;
for (let b = 1; a < 100; b = temp + b) {
  print a;
  temp = a;
  a = b;
}

// Dangling else: the else belongs to the nearest if.
if (true) if (false) print "inner then"; else print "inner else";
if (false) if (true) print "A"; else print "B";
print "after dangling else";

// and / or return the operand that decided the result (short-circuit).
print "hi" or 2;
print nil or "yes";
print 1 and 2;
print false and undefinedVariable;  // right side never evaluated
print n > 5 and n < 10 or n == 0;
```

**Output:**
```
big
not small
0
1
2
0
10
20
5
6
0
1
1
2
3
5
8
13
21
34
55
89
inner else
after dangling else
hi
yes
2
false
true
```

The output maps to the program like this:
- **if/else:** `big`, then `not small`.
- **while:** `0 1 2`.
- **for:** `0 10 20`, then `5 6` from the loop with an empty increment clause.
- **Fibonacci for loop from the lecture:** `0 1 1 2 3 5 8 13 21 34 55 89`.
- **Dangling else:** `inner else`, followed by nothing for the second `if` (explained below).
- **and/or:** the remaining lines.

## A declaration as the body of an `if`

The body of `if`, `else`, `while` and `for` must be a **statement**, not a **declaration**. A `let` without braces would create a variable in a scope that ends immediately, which is almost certainly a mistake, so Sprig makes it a syntax error with a clear message. To declare a variable inside an `if`, wrap it in braces: `if (monday) { let beverage = "espresso"; }`.

```
let monday = true;
if (monday) let beverage = "espresso";
```

Output (line 2 of `test/lab6/syntax_errors.sprig`):
```
[line 2] Error at 'let': A declaration can't be the body of 'if'; wrap it in braces.
```

## The dangling else

An `else` always belongs to the **nearest** `if`. The parser checks for `else` right after it finishes an `if`'s then-branch, so the innermost `if` claims it first.

```
if (true) if (false) print "inner then"; else print "inner else";
if (false) if (true) print "A"; else print "B";
```

Output: `inner else` for the first line, and nothing for the second. In the second line the `else` belongs to the inner `if (true)`. The outer `if (false)` has no `else`, so neither `A` nor `B` is printed.

## Syntax errors with parentheses (`test/lab6/syntax_errors.sprig`)

**Input:**
```
let monday = true;
if (monday) let beverage = "espresso";
if monday) print "no paren";
if (monday print "no paren";
while (true print "x";
while true) print "x";
for let i = 0; i < 3; i = i + 1) print i;
for (let i = 0; i < 3; i = i + 1 print i;
for (let i = 0 i < 3; i = i + 1) print i;
print "parser recovered";
```

**Output:**
```
[line 2] Error at 'let': A declaration can't be the body of 'if'; wrap it in braces.
[line 3] Error at 'monday': Expect '(' after 'if'.
[line 4] Error at 'print': Expect ')' after if condition.
[line 5] Error at 'print': Expect ')' after condition.
[line 6] Error at 'true': Expect '(' after 'while'.
[line 7] Error at 'let': Expect '(' after 'for'.
[line 7] Error at ')': Expect ';' after expression.
[line 8] Error at 'print': Expect ')' after for clauses.
[line 9] Error at 'i': Expect ';' after variable declaration.
[line 9] Error at ')': Expect ';' after expression.
```

- Lines 3–6: a missing `(` or `)` around the condition of `if` or `while` is reported at the token where it was expected.
- Lines 7–9: a missing `(`, a missing `)` or a missing `;` in a `for` header. Lines 7 and 9 each show a second error: panic mode resumes at the next statement keyword or `;`, and the leftover part of the broken `for` header is then parsed as a statement of its own. The last line still parses after all these errors.

## for loops via desugaring

**Desugaring** means a convenient piece of syntax is rewritten into simpler syntax the language already supports, so it needs no new interpreter code. A `for` loop has no AST node of its own. The parser rewrites

```
for (init; condition; increment) body
```

into

```
{ init; while (condition) { body; increment; } }
```

The outer block keeps the loop variable from leaking out of the loop. If the condition is left out, it becomes `true`.

**Parsing code (`src/parser.py`, `for_statement`):**
```python
# --- start AI code ---
def for_statement(self):
    # Desugaring: the for loop gets no AST node of its own. It is rewritten
    #   for (init; cond; incr) body
    # into
    #   { init; while (cond) { body; incr; } }
    self.consume(T.LEFT_PAREN, "Expect '(' after 'for'.")

    if self.match(T.SEMICOLON):
        initializer = None
    elif self.match(T.LET):
        initializer = self.let_declaration()
    else:
        initializer = self.expression_statement()

    condition = None
    if not self.check(T.SEMICOLON):
        condition = self.expression()
    self.consume(T.SEMICOLON, "Expect ';' after loop condition.")

    increment = None
    if not self.check(T.RIGHT_PAREN):
        increment = self.expression()
    self.consume(T.RIGHT_PAREN, "Expect ')' after for clauses.")

    body = self.body_statement("for")

    if increment is not None:
        body = ast.Block([body, ast.Expression(increment)])
    if condition is None:
        condition = ast.Literal(True)          # for (;;) loops forever
    body = ast.While(condition, body)
    if initializer is not None:
        body = ast.Block([initializer, body])  # keeps 'i' scoped to the loop
    return body
# --- end AI code ---
```

**The desugared tree** for `for (let i = 0; i < 3; i = i + 1) print i;` (`test/lab6/for_desugar.sprig`, printed with `--ast`):
```
(block (let i 0) (while (< i 3) (block (print i) (; (= i (+ i 1))))))
```

It is a block that holds the `let` and a `while`, and the `while` body holds the `print` followed by the increment.

## Logical operators

```
print n > 5 and n < 10 or n == 0;
```

With `n = 7` this prints `true`. `and` binds tighter than `or`, so it means `(n > 5 and n < 10) or n == 0`.

Both operators short-circuit and return the operand that decided the result, not just `true` or `false`:
- `"hi" or 2` gives `hi`.
- `nil or "yes"` gives `yes`.
- `1 and 2` gives `2`.
- `false and undefinedVariable` gives `false` without ever evaluating the undefined variable.

All of these are in the output above.

## Known limitations

- `break` and `continue` are not supported, so no extra credit is claimed.
- All tests pass.
