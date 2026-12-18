# Lab 4 Report: Statements

> **AI disclosure:** This report and the interpreter code were drafted with AI assistance (Claude). AI-written code is marked with `--- start AI code ---` / `--- end AI code ---` comments, as the course AI policy requires.

## What was added

```
program    → statement* EOF ;
statement  → exprStmt | printStmt ;
exprStmt   → expression ";" ;
printStmt  → "print" expression ";" ;
```

- **Expression statement:** evaluates the expression and discards the result, for example `4 + 2;`.
- **Print statement:** evaluates the expression and prints its value. Whole numbers print without `.0`, and `nil`, `true` and `false` print as words.

### Panic-mode error recovery

When the parser finds a syntax error it reports it, then enters panic mode. It skips tokens until it reaches a statement boundary: just after a `;`, or just before a keyword that starts a statement (`print`, `let`, `fn`, `if`, `while`, `for`, `return`). Then it continues parsing normally. One run reports every syntax error instead of only the first, without a cascade of false errors. If any syntax error was found, the program is not run.

## Setup and running

Python 3.8 or newer, no other packages.

```bash
python3 src/sprig.py test/lab4/errors.sprig       # run a file
python3 src/sprig.py                              # interactive mode
python3 test/run_tests.py                         # run every test
```

## Test case 1: syntax errors (`test/lab4/errors.sprig`)

**Input:**
```
"one"
true;
print 2 +
```

**Output:**
```
[line 2] Error at 'true': Expect ';' after expression.
[line 3] Error at end: Expect expression.
```

**Explanation:** line 1 is missing its `;`, so the parser reports the error at the next token, `true`, on line 2. Panic mode then skips to the `;` after `true` and resumes. Line 3 ends before the right operand of `+`, so the second error is "Expect expression" at the end of the file. Both errors are reported in one run, and nothing is executed.

## Test case 2: statements (`test/lab4/statements.sprig`)

**Input:**
```
4 + 2;
print "one";
print true;
print 1 + 2;
print nil;
```

**Output:**
```
one
true
3
nil
```

**Explanation:** `4 + 2;` is an expression statement, so it is evaluated but prints nothing. Each `print` statement prints one value.

## Additional tests

### Expression evaluation (`test/lab4/evaluation.sprig`)

Shows evaluation from the midterm, including Sprig's Boolean → Number conversion in arithmetic (`true` is 1, `false` is 0) and that `==` never converts types.

```
// Expression evaluation (midterm), including Boolean <-> Number coercion.
print 1 + 2 * 3;
print 10 / 4;
print 7 % 3;
print "con" + "cat";
print true + 1;          // true is 1 in arithmetic
print false * 5;         // false is 0
print -true;
print !0;                // 0 is falsy
print !"";               // empty string is truthy
print 1 == true;         // == never coerces
print 123 == "123";
print nil == nil;
print 3 < 5;
print 1 / 0;
```

**Output:**
```
7
2.5
1
concat
2
0
-1
true
false
false
false
true
true
[line 15] Runtime error: Division by zero.
```

### Runtime error (`test/lab4/runtime_type_error.sprig`)

A runtime error stops the program and reports the line and the reason, without a Python traceback.

```
print "before";
print 3 / -"muffin";
print "never printed";
```

**Output:**
```
before
[line 2] Runtime error: Operand must be a number, got string.
```

## Known limitations

- None. All tests pass.
