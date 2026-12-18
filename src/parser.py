"""Recursive descent parser (Labs 3-6 + functions): tokens -> AST.

Each grammar rule is one method. Lowest precedence is at the top.

program     -> declaration* EOF ;
declaration -> fnDecl | letDecl | statement ;
fnDecl      -> "fn" IDENTIFIER "(" parameters? ")" block ;
parameters  -> IDENTIFIER ( "," IDENTIFIER )* ;
letDecl     -> "let" IDENTIFIER ( "=" expression )? ";" ;
statement   -> exprStmt | printStmt | block | ifStmt
             | whileStmt | forStmt | returnStmt ;
exprStmt    -> expression ";" ;
printStmt   -> "print" expression ";" ;
block       -> "{" declaration* "}" ;
ifStmt      -> "if" "(" expression ")" statement ( "else" statement )? ;
whileStmt   -> "while" "(" expression ")" statement ;
forStmt     -> "for" "(" ( letDecl | exprStmt | ";" )
               expression? ";" expression? ")" statement ;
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
primary     -> NUMBER | STRING | "true" | "false" | "nil"
             | IDENTIFIER | "(" expression ")" ;
"""
import ast_nodes as ast
import errors
from tokens import TokenType as T


class ParseError(Exception):
    pass


# Keywords that start a new statement: safe places to resume after an error.
SYNC_KEYWORDS = {T.FN, T.LET, T.FOR, T.IF, T.WHILE, T.PRINT, T.RETURN}


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.current = 0
        self.function_depth = 0   # used to reject 'return' outside a function

    def parse(self):
        statements = []
        while not self.is_at_end():
            stmt = self.declaration()
            if stmt is not None:
                statements.append(stmt)
        return statements

    # ------------------------------ declarations ------------------------------
    def declaration(self):
        start = self.current
        try:
            if self.match(T.FN):
                return self.function_declaration()
            if self.match(T.LET):
                return self.let_declaration()
            return self.statement()
        except ParseError:
            # Panic mode: skip tokens until a statement boundary, then keep going
            # so we can report more errors without cascading ones.
            if self.current == start:
                self.advance()        # always make progress (no infinite loop)
            self.synchronize()
            return None
# --- start AI code ---
    def function_declaration(self):
        name = self.consume(T.IDENTIFIER, "Expect function name after 'fn'.")
        self.consume(T.LEFT_PAREN, "Expect '(' after function name.")
        params = []
        if not self.check(T.RIGHT_PAREN):
            params.append(self.consume(T.IDENTIFIER, "Expect parameter name."))
            while self.match(T.COMMA):
                params.append(self.consume(T.IDENTIFIER, "Expect parameter name."))
        self.consume(T.RIGHT_PAREN, "Expect ')' after parameters.")
        self.consume(T.LEFT_BRACE, "Expect '{' before function body.")
        self.function_depth += 1
        try:
            body = self.block()
        finally:
            self.function_depth -= 1
        return ast.Function(name, params, body)

    def let_declaration(self):
        name = self.consume(T.IDENTIFIER, "Expect variable name after 'let'.")
        initializer = None
        if self.match(T.EQUAL):
            initializer = self.expression()
        self.consume(T.SEMICOLON, "Expect ';' after variable declaration.")
        return ast.Let(name, initializer)
# --- end AI code ---
    # ------------------------------- statements -------------------------------
    def statement(self):
        if self.match(T.PRINT):
            return self.print_statement()
        if self.match(T.LEFT_BRACE):
            return ast.Block(self.block())
        if self.match(T.IF):
            return self.if_statement()
        if self.match(T.WHILE):
            return self.while_statement()
        if self.match(T.FOR):
            return self.for_statement()
        if self.match(T.RETURN):
            return self.return_statement()
        if self.check(T.RIGHT_BRACE):
            raise self.error(self.peek(), "Unmatched '}'.")
        return self.expression_statement()

    def print_statement(self):
        value = self.expression()
        self.consume(T.SEMICOLON, "Expect ';' after value.")
        return ast.Print(value)

    def expression_statement(self):
        expr = self.expression()
        self.consume(T.SEMICOLON, "Expect ';' after expression.")
        return ast.Expression(expr)

    def block(self):
        statements = []
        while not self.check(T.RIGHT_BRACE) and not self.is_at_end():
            stmt = self.declaration()
            if stmt is not None:
                statements.append(stmt)
        self.consume(T.RIGHT_BRACE, "Expect '}' after block.")
        return statements

    def body_statement(self, keyword):
        # The body of if/while/for is a *statement*, not a declaration.
        # "if (x) let y = 1;" is rejected, like in C and Lox.
        if self.check(T.LET) or self.check(T.FN):
            raise self.error(self.peek(),
                             f"A declaration can't be the body of '{keyword}'; wrap it in braces.")
        return self.statement()

    def if_statement(self):
        self.consume(T.LEFT_PAREN, "Expect '(' after 'if'.")
        condition = self.expression()
        self.consume(T.RIGHT_PAREN, "Expect ')' after if condition.")
        then_branch = self.body_statement("if")
        else_branch = None
        # Dangling else: the innermost 'if' grabs the 'else' because this check
        # runs as soon as its own then-branch is parsed.
        if self.match(T.ELSE):
            else_branch = self.body_statement("else")
        return ast.If(condition, then_branch, else_branch)

    def while_statement(self):
        self.consume(T.LEFT_PAREN, "Expect '(' after 'while'.")
        condition = self.expression()
        self.consume(T.RIGHT_PAREN, "Expect ')' after condition.")
        body = self.body_statement("while")
        return ast.While(condition, body)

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

    def return_statement(self):
        keyword = self.previous()
        if self.function_depth == 0:
            self.error(keyword, "Can't return from top-level code.")  # report, keep parsing
        value = None
        if not self.check(T.SEMICOLON):
            value = self.expression()
        self.consume(T.SEMICOLON, "Expect ';' after return value.")
        return ast.Return(keyword, value)
# --- start AI code ---
    # ------------------------------ expressions -------------------------------
    def expression(self):
        return self.assignment()

    def assignment(self):
        # We can't know "a = ..." is an assignment until we reach '=', so parse
        # the left side as a normal expression first, then check it is a variable.
        expr = self.logic_or()
        if self.match(T.EQUAL):
            equals = self.previous()
            value = self.assignment()           # right-recursive: a = b = 1
            if isinstance(expr, ast.Variable):
                return ast.Assign(expr.name, value)
            self.error(equals, "Invalid assignment target.")
        return expr

    def logic_or(self):
        expr = self.logic_and()
        while self.match(T.OR):
            operator = self.previous()
            expr = ast.Logical(expr, operator, self.logic_and())
        return expr

    def logic_and(self):
        expr = self.equality()
        while self.match(T.AND):
            operator = self.previous()
            expr = ast.Logical(expr, operator, self.equality())
        return expr

    def binary_level(self, operand, *operator_types):
        # Shared loop for all left-associative binary levels. The tree from the
        # previous iteration becomes the LEFT operand, so a-b-c is ((a-b)-c).
        expr = operand()
        while self.match(*operator_types):
            operator = self.previous()
            expr = ast.Binary(expr, operator, operand())
        return expr

    def equality(self):
        return self.binary_level(self.comparison, T.BANG_EQUAL, T.EQUAL_EQUAL)

    def comparison(self):
        return self.binary_level(self.term, T.GREATER, T.GREATER_EQUAL, T.LESS, T.LESS_EQUAL)

    def term(self):
        return self.binary_level(self.factor, T.MINUS, T.PLUS)

    def factor(self):
        return self.binary_level(self.unary, T.SLASH, T.STAR, T.PERCENT)

    def unary(self):
        if self.match(T.BANG, T.MINUS):
            operator = self.previous()
            return ast.Unary(operator, self.unary())   # right-associative: --x
        return self.call()

    def call(self):
        expr = self.primary()
        # Loop so f()() works: each call wraps the previous one (left-associative).
        while self.match(T.LEFT_PAREN):
            expr = self.finish_call(expr)
        return expr

    def finish_call(self, callee):
        arguments = []
        if not self.check(T.RIGHT_PAREN):
            arguments.append(self.expression())
            while self.match(T.COMMA):
                arguments.append(self.expression())
        paren = self.consume(T.RIGHT_PAREN, "Expect ')' after arguments.")
        return ast.Call(callee, paren, arguments)

    def primary(self):
        if self.match(T.FALSE):
            return ast.Literal(False)
        if self.match(T.TRUE):
            return ast.Literal(True)
        if self.match(T.NIL):
            return ast.Literal(None)
        if self.match(T.NUMBER, T.STRING):
            return ast.Literal(self.previous().literal)
        if self.match(T.IDENTIFIER):
            return ast.Variable(self.previous())
        if self.match(T.LEFT_PAREN):
            expr = self.expression()
            self.consume(T.RIGHT_PAREN, "Expect ')' after expression.")
            return ast.Grouping(expr)
        raise self.error(self.peek(), "Expect expression.")

    # -------------------------------- helpers ---------------------------------
    def match(self, *types):
        for t in types:
            if self.check(t):
                self.advance()
                return True
        return False

    def consume(self, type_, message):
        if self.check(type_):
            return self.advance()
        raise self.error(self.peek(), message)

    def check(self, type_):
        return not self.is_at_end() and self.peek().type == type_

    def advance(self):
        if not self.is_at_end():
            self.current += 1
        return self.previous()

    def is_at_end(self):
        return self.peek().type == T.EOF

    def peek(self):
        return self.tokens[self.current]

    def previous(self):
        return self.tokens[self.current - 1]

    def error(self, token, message):
        errors.syntax_error(token, message)
        return ParseError()

    def synchronize(self):
        """Skip tokens until the next statement can be parsed safely.

        Stops after a ';', before a statement keyword, or before a '}' that
        closes an enclosing block. A '{ ... }' met while skipping is skipped
        as a whole, so a broken function header does not cause extra errors
        for every statement inside its body.
        """
        depth = 0
        while not self.is_at_end():
            if depth == 0:
                if self.check(T.RIGHT_BRACE):
                    return            # let the enclosing block consume it
                if self.peek().type in SYNC_KEYWORDS:
                    return
            token = self.advance()
            if token.type == T.LEFT_BRACE:
                depth += 1
            elif token.type == T.RIGHT_BRACE:
                depth -= 1
                if depth == 0:
                    return
            elif token.type == T.SEMICOLON and depth == 0:
                return
# --- end AI code ---
