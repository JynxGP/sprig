# Lab 5 Report: Variables

> **AI disclosure:** This report and the interpreter code were drafted with AI assistance (Claude). AI-written code is marked with `--- start AI code ---` / `--- end AI code ---` comments, as the course AI policy requires.

## What was added

```
program     → declaration* EOF ;
declaration → letDecl | statement ;
letDecl     → "let" IDENTIFIER ( "=" expression )? ";" ;
statement   → exprStmt | printStmt | block ;
block       → "{" declaration* "}" ;
expression  → assignment ;
assignment  → IDENTIFIER "=" assignment | equality ;
primary     → ... | IDENTIFIER ;
```

Sprig uses `let` where Lox uses `var`.

### Environment

Variables are stored in an `Environment` (`src/environment.py`): a dictionary of names and values, plus a link to the enclosing environment. Each block `{ ... }` creates a new environment whose parent is the current one, and it is discarded when the block ends.

- **Declaring** a variable adds it to the current environment.
- **Reading or assigning** a variable looks in the current environment first, then the parent, and so on out to the global environment.

This gives lexical block scope, where an inner variable shadows an outer one with the same name.

## Design choices

| Situation | Sprig's choice | Reason |
|---|---|---|
| Using a variable before it is declared | Runtime error: `Undefined variable 'x'.` | The check happens at runtime, as in Lox, so a function can refer to another function that is declared later in the file. |
| Declaration without an initializer (`let x;`) | The variable holds `nil` | Simple and predictable, as in Lox. |
| Redeclaring a variable (`let x = 1; let x = 2;`) | Allowed; the new declaration replaces the old value | Convenient in the interactive prompt, where you may want to redefine something. |
| Assigning to an undeclared variable | Runtime error | Assignment never creates a variable, so a typo can't silently create a new one. |
| Assignment | An expression that returns the assigned value, right-associative | `a = b = 7` sets both, as in C and Lox. |

## Setup and running

Python 3.8 or newer, no other packages.

```bash
python3 src/sprig.py test/lab5/scope.sprig
python3 test/run_tests.py
```

## Declaration, access and assignment (`test/lab5/variables.sprig`)

**Input:**
```
// Declaration, access, assignment.
let breakfast = "bagels";
print breakfast;
breakfast = "beignets";
print breakfast;

// Missing initializer -> nil.
let empty;
print empty;

// Redeclaration is allowed.
let x = 1;
let x = 2;
print x;

// Assignment is an expression and is right-associative.
let p;
let q;
p = q = 7;
print p;
print q;
print p = 8;

// Inner blocks can write to outer variables.
let day = "Monday";
{
  day = "Tuesday";
}
print day;

// Using a variable before it is declared is a runtime error.
print later;
let later = "too late";
```

**Output:**
```
bagels
beignets
nil
2
7
7
8
Tuesday
[line 32] Runtime error: Undefined variable 'later'.
```

**Explanation:** `breakfast` is declared, read, reassigned and read again. `empty` has no initializer, so it prints `nil`. Redeclaring `x` replaces 1 with 2. `p = q = 7` assigns right to left, and `print p = 8` prints the value of the assignment. The inner block changes the outer `day`, because assignment finds the variable in the enclosing environment. Finally, reading `later` before its declaration stops the program with a runtime error.

## Block scope (`test/lab5/scope.sprig`)

**Input:**
```
let a = "global a";
let b = "global b";
let c = "global c";
{
  let a = "outer a";
  let b = "outer b";
  {
    let a = "inner a";
    print a;
    print b;
    print c;
  }
  print a;
  print b;
  print c;
}
print a;
print b;
print c;
```

**Output:**
```
inner a
outer b
global c
outer a
outer b
global c
global a
global b
global c
```

**Explanation:**
- **Inside the innermost block**, `a` is that block's own `inner a`. That block declares no `b`, so the lookup goes one level out and finds `outer b`. Neither inner block declares `c`, so the lookup reaches the global `c`.
- **Back in the outer block**, the innermost environment is gone, so `a` is `outer a` again. `b` is still `outer b`, and `c` is still global.
- **At the top level**, both block environments are gone, so all three are the global values.

## Errors

### Invalid assignment targets and unmatched `{` (`test/lab5/syntax_errors.sprig`)

**Input:**
```
let a = 1;
let b = 2;
a + b = 3;
(a) = 3;
let = 5;
{
  print a;
```

**Output:**
```
[line 3] Error at '=': Invalid assignment target.
[line 4] Error at '=': Invalid assignment target.
[line 5] Error at '=': Expect variable name after 'let'.
[line 7] Error at end: Expect '}' after block.
```

- Line 3: `a + b` is not a variable name, so it can't be assigned to.
- Line 4: `(a)` is a grouping, not a variable name, so it is also an invalid target.
- Line 5: `let` must be followed by a name.
- Line 7: the block opened on line 6 is never closed, so the parser reaches the end of the file while still expecting `}`.

### Unmatched `}` (`test/lab5/unmatched_close.sprig`)

**Input:**
```
print "start";
}
print "end";
```

**Output:**
```
[line 2] Error at '}': Unmatched '}'.
```

### Assigning to a variable that is out of scope (`test/lab5/assign_undeclared.sprig`)

**Input:**
```
{
  let inner = 1;
}
inner = 2;
```

**Output:**
```
[line 4] Runtime error: Undefined variable 'inner'.
```

`inner` only existed inside the block, so assigning to it afterward is a runtime error.

## Known limitations

- None. All tests pass.
