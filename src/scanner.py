# --- start AI code ---
r"""Scanner (Lab 1): turns source text into a list of tokens.

Lexical grammar (regular expressions):
    NUMBER      [0-9]+(\.[0-9]+)?
    STRING      "[^"]*"            (may span lines)
    IDENTIFIER  [a-zA-Z_][a-zA-Z_0-9]*
Comments: // to end of line, and /* ... */ block comments, which may nest.
"""
import errors
from tokens import KEYWORDS, Token, TokenType

SINGLE_CHAR = {
    "(": TokenType.LEFT_PAREN,
    ")": TokenType.RIGHT_PAREN,
    "{": TokenType.LEFT_BRACE,
    "}": TokenType.RIGHT_BRACE,
    ",": TokenType.COMMA,
    "-": TokenType.MINUS,
    "+": TokenType.PLUS,
    ";": TokenType.SEMICOLON,
    "*": TokenType.STAR,
    "%": TokenType.PERCENT,
}

# Characters that may be followed by '=' to form a two-character token.
WITH_EQUAL = {
    "!": (TokenType.BANG, TokenType.BANG_EQUAL),
    "=": (TokenType.EQUAL, TokenType.EQUAL_EQUAL),
    "<": (TokenType.LESS, TokenType.LESS_EQUAL),
    ">": (TokenType.GREATER, TokenType.GREATER_EQUAL),
}


class Scanner:
    def __init__(self, source):
        self.source = source
        self.tokens = []
        self.start = 0    # first character of the lexeme being scanned
        self.current = 0  # character being looked at
        self.line = 1

    def scan_tokens(self):
        while not self.is_at_end():
            self.start = self.current
            self.scan_token()
        # EOF is reported on the line of the last real token, not on a trailing
        # empty line, so "Error at end" points at the line the user wrote.
        eof_line = self.tokens[-1].line if self.tokens else self.line
        self.tokens.append(Token(TokenType.EOF, "", None, eof_line))
        return self.tokens

    # One turn of the loop scans one token.
    def scan_token(self):
        c = self.advance()
        if c in SINGLE_CHAR:
            self.add_token(SINGLE_CHAR[c])
        elif c in WITH_EQUAL:
            single, double = WITH_EQUAL[c]
            self.add_token(double if self.match("=") else single)  # one-char lookahead
        elif c == "/":
            if self.match("/"):
                while self.peek() != "\n" and not self.is_at_end():
                    self.advance()          # comments produce no token
            elif self.match("*"):
                self.block_comment()
            else:
                self.add_token(TokenType.SLASH)
        elif c in " \r\t":
            pass
        elif c == "\n":
            self.line += 1
        elif c == '"':
            self.string()
        elif c.isdigit():
            self.number()
        elif c.isalpha() or c == "_":
            self.identifier()
        else:
            errors.lexical_error(self.line, f"Unexpected character '{c}'.")

    def block_comment(self):
        # Nesting needs a counter, which is why this is not a regular language.
        start_line = self.line
        depth = 1
        while depth > 0:
            if self.is_at_end():
                errors.lexical_error(start_line, "Unterminated block comment.")
                return
            if self.peek() == "/" and self.peek_next() == "*":
                self.advance(); self.advance()
                depth += 1
            elif self.peek() == "*" and self.peek_next() == "/":
                self.advance(); self.advance()
                depth -= 1
            else:
                if self.advance() == "\n":
                    self.line += 1

    def string(self):
        start_line = self.line
        while self.peek() != '"' and not self.is_at_end():
            if self.peek() == "\n":
                self.line += 1
            self.advance()
        if self.is_at_end():
            errors.lexical_error(start_line, "Unterminated string.")
            return
        self.advance()  # closing "
        value = self.source[self.start + 1:self.current - 1]  # literal value has no quotes
        self.add_token(TokenType.STRING, value)

    def number(self):
        while self.peek().isdigit():
            self.advance()
        # A '.' is part of the number only if a digit follows it.
        if self.peek() == "." and self.peek_next().isdigit():
            self.advance()
            while self.peek().isdigit():
                self.advance()
        # All numbers are stored as floats (like Lox: one number type).
        self.add_token(TokenType.NUMBER, float(self.source[self.start:self.current]))

    def identifier(self):
        # Maximal munch: read the whole word before checking for keywords,
        # so "order" is an identifier and not the keyword "or" + "der".
        while self.peek().isalnum() or self.peek() == "_":
            self.advance()
        text = self.source[self.start:self.current]
        self.add_token(KEYWORDS.get(text, TokenType.IDENTIFIER))

    # ---- helpers ----
    def is_at_end(self):
        return self.current >= len(self.source)

    def advance(self):
        c = self.source[self.current]
        self.current += 1
        return c

    def match(self, expected):
        if self.is_at_end() or self.source[self.current] != expected:
            return False
        self.current += 1
        return True

    def peek(self):
        return "\0" if self.is_at_end() else self.source[self.current]

    def peek_next(self):
        if self.current + 1 >= len(self.source):
            return "\0"
        return self.source[self.current + 1]

    def add_token(self, type_, literal=None):
        text = self.source[self.start:self.current]
        self.tokens.append(Token(type_, text, literal, self.line))
# --- end AI code ---
