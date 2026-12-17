# Sprig

Sprig is a small, dynamically typed language with C-like syntax, implemented as a
tree-walk interpreter in Python for CIS 343. It is based on Lox (*Crafting Interpreters*).

> **AI disclosure (course AI policy):** the interpreter source in `src/`, the test
> runner, the examples, and the test programs in `test/` were written with AI
> assistance (Claude). Python files and examples are wrapped in
> `# --- start AI code ---` / `# --- end AI code ---` (or `//` for Sprig files).
> Test input files are left unmarked so their error line numbers match the outputs.

## Setup and running

Requires Python 3.8+ and no other packages.

```bash
python src/sprig.py                        # interactive prompt (Ctrl-C to exit)
python src/sprig.py examples/prime.sprig   # run a file
python src/sprig.py -i examples/prime.sprig  # run a file, then keep its functions in the prompt
python src/sprig.py --tokens file.sprig    # Lab 1: print tokens only
python src/sprig.py --ast file.sprig       # Labs 2-3: print the AST only
python test/run_tests.py                   # run every test (24 tests)
```

## Final presentation

* **Prime demo:** `python src/sprig.py -i examples/prime.sprig`, then type
  `isPrime(3.14);`, `isPrime(0);`, `isPrime(-3);`, `isPrime("42");` or any number.
* **Key topic, While Statement:** `examples/count.sprig`

```bash
python src/sprig.py --tokens examples/count.sprig   # scanning
python src/sprig.py --ast examples/count.sprig      # parsing
python src/sprig.py examples/count.sprig            # interpreting -> 1 2 3 done
```

## Lexical grammar

| Token | Regular expression |
|---|---|
| NUMBER | `[0-9]+(\.[0-9]+)?` |
| STRING | `"[^"]*"` (may span lines) |
| IDENTIFIER | `[a-zA-Z_][a-zA-Z_0-9]*` |

Operators: `( ) { } , - + ; / * % ! != = == < <= > >=`
Keywords: `and else false fn for if let nil or print return true while`
Comments: `// line` and `/* block */`; block comments can nest.

## Syntactic grammar

```
program     -> declaration* EOF ;
declaration -> fnDecl | letDecl | statement ;
fnDecl      -> "fn" IDENTIFIER "(" parameters? ")" block ;
parameters  -> IDENTIFIER ( "," IDENTIFIER )* ;
letDecl     -> "let" IDENTIFIER ( "=" expression )? ";" ;
statement   -> exprStmt | printStmt | block | ifStmt | whileStmt | forStmt | returnStmt ;
exprStmt    -> expression ";" ;
printStmt   -> "print" expression ";" ;
block       -> "{" declaration* "}" ;
ifStmt      -> "if" "(" expression ")" statement ( "else" statement )? ;
whileStmt   -> "while" "(" expression ")" statement ;
forStmt     -> "for" "(" ( letDecl | exprStmt | ";" ) expression? ";" expression? ")" statement ;
returnStmt  -> "return" expression? ";" ;

expression  -> assignment ;
assignment  -> IDENTIFIER "=" assignment | logic_or ;
logic_or    -> logic_and ( "or" logic_and )* ;
logic_and   -> equality ( "and" equality )* ;
equality    -> comparison ( ( "!=" | "==" ) comparison )* ;
comparison  -> term ( ( ">" | ">=" | "<" | "<=" ) term )* ;
term        -> factor ( ( "-" | "+" ) factor )* ;
factor      -> unary ( ( "/" | "*" | "%" ) unary )* ;
unary       -> ( "!" | "-" ) unary | call ;
call        -> primary ( "(" arguments? ")" )* ;
arguments   -> expression ( "," expression )* ;
primary     -> NUMBER | STRING | "true" | "false" | "nil" | IDENTIFIER | "(" expression ")" ;
```

Precedence, lowest first: assignment (right), `or`, `and`, `== !=`, `< <= > >=`, `+ -`,
`* / %`, unary `! -` (right), call. All binary operators are left-associative.

## Design choices (differences from Lox in **bold**)

| Topic | Sprig |
|---|---|
| Keywords | **`let`** declares variables, **`fn`** declares functions. No classes. |
| Operators | **`%` modulo** added (needed for the prime check) |
| Comments | `//` and **nested `/* */` block comments** |
| Numbers | one number type (Python float); `7.` and `.5` are not allowed |
| Truthiness | `nil`, `false` **and `0`** are false; everything else is true |
| Coercion | **booleans become numbers in arithmetic** (`true + 1` is 2); strings never coerce; `==` never coerces (`1 == true` is false) |
| `+` | numbers add; two strings concatenate; mixing them is a runtime error |
| Evaluation order | operands left to right; `and`/`or` short-circuit and return the deciding operand |
| Variable without initializer | holds `nil` |
| Redeclaration | allowed (handy in the interactive prompt) |
| Use before declaration | runtime error `Undefined variable` (checked at runtime so functions can call functions declared later) |
| Assignment | an expression, right-associative (`a = b = 1`); target must be a variable; never creates a variable |
| Scope | lexical (static) block scope; inner declarations shadow outer ones |
| `if (x) let y = 1;` | **syntax error with a clear message**: the body of `if`/`while`/`for` must be a statement, not a declaration |
| Dangling else | `else` belongs to the nearest `if` |
| `for` | desugared into a `while` loop inside a block |
| Functions | first-class values, closures, recursion; wrong argument count is a runtime error; no `return` gives `nil`; **`return` outside a function is a syntax error** |
| Native functions | `clock()`, **`type(x)`**, **`str(x)`**, **`error(message)`** |
| Interactive prompt | **shows the value of a lone expression** (`isPrime(7);` prints `true`); **`-i` loads a file first** |

## Error handling

* **Lexical** (`[line N] Error: ...`): unexpected character, unterminated string,
  unterminated block comment. Scanning continues to report every error.
* **Syntax** (`[line N] Error at 'token': ...`): panic-mode recovery skips to the next
  `;`, statement keyword, or block boundary and keeps parsing to report more errors.
  A program with any static error is never run.
* **Runtime** (`[line N] Runtime error: ...`): type errors, division/modulo by zero,
  undefined variables, calling a non-function, wrong argument count, `error()`.
  The program stops; the interactive prompt keeps going.

Python exceptions are never shown to the user.

## Project layout

```
src/sprig.py         entry point: file mode, REPL, --tokens, --ast, -i
src/tokens.py        TokenType, keywords, Token
src/scanner.py       Lab 1: characters -> tokens
src/ast_nodes.py     AST node classes (expressions and statements)
src/ast_printer.py   Lab 2: AST -> (lisp form)
src/parser.py        Labs 3-6 + functions: recursive descent, panic-mode recovery
src/environment.py   Lab 5: variables and scope chain
src/interpreter.py   evaluation, statements, functions, closures, natives
src/errors.py        shared error reporting
examples/            prime.sprig (demo), add.sprig (key topic)
test/labN/, test/final/   tests with .expected outputs; test/run_tests.py runs them all
```
