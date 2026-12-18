# Lab 3 Report: Parser

> **AI disclosure:** This report and the interpreter code were drafted with AI assistance (Claude). AI-written code is marked with `--- start AI code ---` / `--- end AI code ---` comments, as the course AI policy requires.

## Expression grammar

```
expression → equality ;
equality   → comparison ( ( "!=" | "==" ) comparison )* ;
comparison → term ( ( ">" | ">=" | "<" | "<=" ) term )* ;
term       → factor ( ( "-" | "+" ) factor )* ;
factor     → unary ( ( "/" | "*" | "%" ) unary )* ;
unary      → ( "!" | "-" ) unary | primary ;
primary    → NUMBER | STRING | IDENTIFIER | "true" | "false" | "nil" | "(" expression ")" ;
```

**Change since Lab 2:** `primary` also accepts an `IDENTIFIER` (a variable name such as `a`). Later labs add assignment, `and`/`or` and calls between `expression` and `equality`. The full grammar is in the README.

### Precedence and associativity (lowest to highest)

| Level | Operators | Associativity |
|---|---|---|
| Equality | `==` `!=` | left |
| Comparison | `>` `>=` `<` `<=` | left |
| Term | `+` `-` | left |
| Factor | `*` `/` `%` | left |
| Unary | `!` `-` | right |
| Primary | literals, names, `( )` | n/a |

Each level is one method in `src/parser.py`. Left-associative levels use a loop in which the tree built so far becomes the left operand of the next operator, so `1 - 2 - 3` becomes `((1 - 2) - 3)`. Unary calls itself, so `--12` becomes `(- (- 12))`.

## Design choices relative to Lox

- **`%`** is parsed at the same level as `*` and `/`.
- **Each expression ends with `;`.** `--ast` mode parses a whole program: every line is an expression statement printed as `(; ...)`, and a file can hold several test expressions. Trailing tokens are not ignored: anything after a complete expression that isn't `;` is reported as an error (see `1 2;` below).
- **Error recovery:** after a syntax error the parser skips ahead to the next `;` and continues, so one run reports every error. No AST is printed if there is any error.

## Setup and running

Python 3.8 or newer, no other packages.

```bash
python3 src/sprig.py --ast path/to/file.sprig   # source-file mode: print the AST
python3 src/sprig.py --ast                      # interactive mode: print the AST of each line
python3 test/run_tests.py                       # run every test
```

## Test cases

### 1. Precedence, associativity and grouping (`test/lab3/precedence.sprig`)

**Input:**
```
// args: --ast
1 + 2 * 3 - 4;
6 / 3 - 1;
1 - 2 - 3;
-(-5) * !true;
--12;
a == 42 < 42 + -42 / 2;
(1 + 2) * (3 % 2);
"str" != nil == false;
```

**Actual output:**
```
(; (- (+ 1 (* 2 3)) 4))
(; (- (/ 6 3) 1))
(; (- (- 1 2) 3))
(; (* (- (group (- 5))) (! true)))
(; (- (- 12)))
(; (== a (< 42 (+ 42 (/ (- 42) 2)))))
(; (* (group (+ 1 2)) (group (% 3 2))))
(; (== (!= "str" nil) false))
```

| Input | What it tests | Expected | Matches |
|---|---|---|---|
| `1 + 2 * 3 - 4;` | `*` binds tighter than `+`, and `+ -` are left-associative | `(+ 1 (* 2 3))` inside `(- ... 4)` | Yes |
| `6 / 3 - 1;` | `/` before `-` | `(- (/ 6 3) 1)` | Yes |
| `1 - 2 - 3;` | left associativity | `(- (- 1 2) 3)` | Yes |
| `-(-5) * !true;` | unary operators and grouping | `(* (- (group (- 5))) (! true))` | Yes |
| `--12;` | unary is right-recursive | `(- (- 12))` | Yes |
| `a == 42 < 42 + -42 / 2;` | every level at once, with a variable | `==` at the top, then `<`, then `+`, then `/` | Yes |
| `(1 + 2) * (3 % 2);` | parentheses override precedence, and `%` | `(* (group (+ 1 2)) (group (% 3 2)))` | Yes |
| `"str" != nil == false;` | string, `nil`, `false`, and equality associativity | `(== (!= "str" nil) false)` | Yes |

### 2. Syntax errors (`test/lab3/syntax_errors.sprig`)

**Input:**
```
// args: --ast
(123 + 456;
123 + 455 -;
* 3;
1 2;
print (1 + 2));
```

**Actual output:**
```
[line 2] Error at ';': Expect ')' after expression.
[line 3] Error at ';': Expect expression.
[line 4] Error at '*': Expect expression.
[line 5] Error at '2': Expect ';' after expression.
[line 6] Error at ')': Expect ';' after value.
```

| Line | Input | Cause of the error | Matches |
|---|---|---|---|
| 2 | `(123 + 456;` | Unmatched parenthesis: `)` is missing before `;` | Yes |
| 3 | `123 + 455 -;` | Missing right operand after `-` | Yes |
| 4 | `* 3;` | Missing left operand: an expression can't start with `*` | Yes |
| 5 | `1 2;` | Unexpected trailing token: after `1` the parser expects `;` but finds `2` | Yes |
| 6 | `print (1 + 2));` | Extra `)`: the statement ends after the first `)` and the second one is unexpected | Yes |

Every error is reported with its line and the token where it happened, and no AST is printed.

### 3. Interactive mode and recovery (`test/lab3/repl_ast.repl`)

**Input (typed into `python3 src/sprig.py --ast`):**
```
// args: --ast
1 + 2 * 3;
(1 + 2;
-4 * (2 - 1);
```

**Actual output:**
```
Sprig REPL. Press Ctrl-C to exit.
> > (; (+ 1 (* 2 3)))
> [line 1] Error at ';': Expect ')' after expression.
> (; (* (- 4) (group (- 2 1))))
> 
Bye!
```

**Expected:** the AST for line 2, an unmatched-parenthesis error for line 3, and the AST for line 4. **Matches:** yes, the prompt keeps working after the error. (Each prompt line is numbered 1, and the first input line is a comment that prints nothing.)

## Syntax tree for `1 + 2 * 3;`

This tree follows the full grammar of the finished language, so it includes the assignment, `or`, `and` and call levels that later labs add between `expression` and `primary`.

```
exprStmt
├── expression
│   └── assignment
│       └── logic_or
│           └── logic_and
│               └── equality
│                   └── comparison
│                       └── term
│                           ├── factor ── unary ── call ── primary ── NUMBER 1
│                           ├── "+"
│                           └── factor
│                               ├── unary ── call ── primary ── NUMBER 2
│                               ├── "*"
│                               └── unary ── call ── primary ── NUMBER 3
└── ";"
```

**Printed AST:** `(; (+ 1 (* 2 3)))`

**How they match:** the syntax tree has a node for every grammar rule the parser passed through. The AST keeps only the nodes that do something. The chain from `expression` down to `term` has one child at each step, so it disappears. The `term` node with `+` becomes `(+ 1 ...)`. The second `factor`, which holds `2 * 3`, becomes the right child `(* 2 3)`. Because `2 * 3` sits deeper in the tree, it is grouped first, which is why `*` has higher precedence than `+`.

## Known limitations

- None. All tests pass.
