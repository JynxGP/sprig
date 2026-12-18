# Lab 1 Report: Scanning

> **AI disclosure:** This report and the interpreter code were drafted with AI assistance (Claude). AI-written code is marked with `--- start AI code ---` / `--- end AI code ---` comments, as the course AI policy requires.

## The language: Sprig

Sprig is a small, dynamically typed language with C-style syntax, based on Lox. Source files use the `.sprig` extension.

### Regular expressions

| Token | Regular expression | Examples |
|---|---|---|
| Number literal | `[0-9]+(\.[0-9]+)?` | `42`, `3.14`, `0.5` |
| String literal | `"[^"]*"` (may span lines) | `"hello"`, `""` |
| Identifier | `[a-zA-Z_][a-zA-Z_0-9]*` | `count`, `_under`, `score2` |

### Token types

- **Single character:** `( ) { } , - + ; / * %`
- **One or two characters:** `! != = == < <= > >=`
- **Literals:** `IDENTIFIER`, `STRING`, `NUMBER`
- **Keywords:** `and else false fn for if let nil or print return true while`
- **End of file:** `EOF`

### Whitespace and comments

Spaces, tabs and carriage returns are skipped. A newline is skipped but increases the line counter. `//` starts a comment that runs to the end of the line. `/* ... */` is a block comment, and block comments can nest. Comments produce no tokens.

### Design choices relative to Lox

| Topic | Lox | Sprig |
|---|---|---|
| Variable keyword | `var` | `let` |
| Function keyword | `fun` | `fn` |
| Remainder operator | none | `%` |
| Block comments | none | `/* */`, nestable |
| Classes | `class`, `this`, `super` | not supported, so not reserved |
| Numbers | one type (double) | one type (Python `float`) |
| `7.` | number `7`, then `.` | lexical error, because Sprig has no `.` token |

Each token stores its type, lexeme (the raw text), literal value (the Python value used by the interpreter, or `null`) and line number. Errors for the end of the file are reported on the line of the last real token, not on a trailing empty line.

## Setup and running

Sprig needs Python 3.8 or newer and no other packages.

```bash
python3 src/sprig.py --tokens path/to/file.sprig   # source-file mode: print tokens
python3 src/sprig.py --tokens                      # interactive mode: print tokens for each line
python3 test/run_tests.py                          # run every test and compare with saved output
```

Test inputs are in `test/lab1/`. Each `.expected` file next to a test holds its expected output.

## Test cases

### 1. Every token type (`test/lab1/all_tokens.sprig`)

**Purpose:** Check that every operator, literal type, keyword and comment style scans correctly. Edge cases: `order` must be an identifier and not the keyword `or` (maximal munch), `""` is an empty string, `"123"` is a string and not a number, and a nested block comment is skipped completely.

**Input:**
```
// args: --tokens
// Every token type in Sprig.
( ) { } , - + ; / * %
! != = == < <= > >=
myVar _under score2 order
"hello" "" "123"
42 3.14 0.5
and else false fn for if let nil or print return true while
/* block comment
   /* nested block comment */
   still a comment */
```

**Expected:** one token for each item, with number literals as floats (`42.0`), string literals without quotes, keywords with their own types, `order` as `IDENTIFIER`, no tokens for comments, and a final `EOF`.

**Actual output:**
```
[line 3] LEFT_PAREN     '('          null
[line 3] RIGHT_PAREN    ')'          null
[line 3] LEFT_BRACE     '{'          null
[line 3] RIGHT_BRACE    '}'          null
[line 3] COMMA          ','          null
[line 3] MINUS          '-'          null
[line 3] PLUS           '+'          null
[line 3] SEMICOLON      ';'          null
[line 3] SLASH          '/'          null
[line 3] STAR           '*'          null
[line 3] PERCENT        '%'          null
[line 4] BANG           '!'          null
[line 4] BANG_EQUAL     '!='         null
[line 4] EQUAL          '='          null
[line 4] EQUAL_EQUAL    '=='         null
[line 4] LESS           '<'          null
[line 4] LESS_EQUAL     '<='         null
[line 4] GREATER        '>'          null
[line 4] GREATER_EQUAL  '>='         null
[line 5] IDENTIFIER     'myVar'      null
[line 5] IDENTIFIER     '_under'     null
[line 5] IDENTIFIER     'score2'     null
[line 5] IDENTIFIER     'order'      null
[line 6] STRING         '"hello"'    'hello'
[line 6] STRING         '""'         ''
[line 6] STRING         '"123"'      '123'
[line 7] NUMBER         '42'         42.0
[line 7] NUMBER         '3.14'       3.14
[line 7] NUMBER         '0.5'        0.5
[line 8] AND            'and'        null
[line 8] ELSE           'else'       null
[line 8] FALSE          'false'      null
[line 8] FN             'fn'         null
[line 8] FOR            'for'        null
[line 8] IF             'if'         null
[line 8] LET            'let'        null
[line 8] NIL            'nil'        null
[line 8] OR             'or'         null
[line 8] PRINT          'print'      null
[line 8] RETURN         'return'     null
[line 8] TRUE           'true'       null
[line 8] WHILE          'while'      null
[line 8] EOF            ''           null
```

**Result:** Matches.

### 2. Lexical errors (`test/lab1/lexical_errors.sprig`)

**Purpose:** Check the error messages for unexpected characters (`@`, `#`), a number ending in a dot (`7.`) and an unterminated string. The scanner should report every error with its line number, not stop at the first one.

**Input:**
```
// args: --tokens
let a = 1 @ 2;
let b = #;
let c = 7.;
let s = "never closed;
```

**Expected:** errors on lines 2, 3, 4 and 5, and no token list.

**Actual output:**
```
[line 2] Error: Unexpected character '@'.
[line 3] Error: Unexpected character '#'.
[line 4] Error: Unexpected character '.'.
[line 5] Error: Unterminated string.
```

**Result:** Matches.

### 3. Unterminated block comment (`test/lab1/unterminated_comment.sprig`)

**Purpose:** Check a nested comment whose outer part is never closed. The inner `*/` closes only the inner comment.

**Input:**
```
// args: --tokens
print 1;
/* outer /* inner */
   the outer comment is never closed
```

**Expected:** an "Unterminated block comment" error on line 3, where the comment starts.

**Actual output:**
```
[line 3] Error: Unterminated block comment.
```

**Result:** Matches.

### 4. Interactive mode and recovery (`test/lab1/repl_recovery.repl`)

**Purpose:** Check that interactive mode keeps working after a lexical error. The lines are typed into the prompt (`python3 src/sprig.py`).

**Input (typed line by line):**
```
print "before";
print 1 $ 2;
print "unterminated;
print "still works";
```

**Expected:** `before`, then an error for `$`, then an unterminated-string error, then `still works`.

**Actual output:**
```
Sprig REPL. Press Ctrl-C to exit.
> before
> [line 1] Error: Unexpected character '$'.
> [line 1] Error: Unterminated string.
> still works
> 
Bye!
```

**Result:** Matches. The prompt keeps running after both errors.

## Extra credit request: nested block comments

Block comments can nest: `/* a /* b */ c */` is one comment. A regular expression can't match nested comments, so the scanner keeps a depth counter: `/*` adds one, `*/` subtracts one, and the comment ends when the counter reaches zero. This makes it safe to comment out a block of code that already contains a comment. Test 1 shows a nested comment being skipped, and test 3 shows the error when the outer comment is never closed.

## Known limitations

- Strings have no escape sequences (`\n`, `\"`).
- Numbers can't be written in scientific notation (`1e5`) or start with a dot (`.5`).
- All tests pass.
