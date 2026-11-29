"""
NexPro Programming Language
Parser
Version 0.5.0
Package 2 - Lesson 2
Author: Probal Dhali
"""

from nexpro.tokens import (
    EOF,
    IDENTIFIER,
    STRING,
    NUMBER,
    ASSIGN,
    COALESCE,
    QUESTION,
    PIPE,
    INTERPOLATION,
    ARROW,
    SAY,
    PLUS,
    MINUS,
    STAR,
    SLASH,
    FLOOR_DIVIDE,
    MODULO,
    POWER,
    LPAREN,
    RPAREN,
    LBRACKET,
    RBRACKET,
    LBRACE,
    RBRACE,
    COLON,
    DOT,
    COMMA,
    FUNCTION,
    RETURN,
    IMPORT,
    END,
    IF,
    ELSE,
    ELIF,
    NULL,
    TRY,
    CATCH,
    THROW,
    WHILE,
    TRUE,
    FALSE,
    EQUAL,
    NOT_EQUAL,
    AND,
    OR,
    NOT,
    LESS,
    LESS_EQUAL,
    GREATER,
    GREATER_EQUAL,
)

from nexpro.ast import (
    Program,
    Expression,
    Assign,
    Pass, GlobalAssign, Spread, Let, Enum,
    Destructure,
    Variable,
    String,
    Number,
    Say,
    Binary,
    Call,
    Function, Class, Interface,
    Record,
    Return,
    Unary,
    Boolean,
    Null,
    If,
    While,
    Match,
    Index,
    ListLiteral, TupleLiteral, Yield,
    ListComprehension,
    DictionaryComprehension,
    Interpolation,
    Import,
    Export,
    Member,
    OptionalMember,
    OptionalIndex,
    Slice,
    Assert,
    Try,
    Throw, Rethrow, ExceptionDeclaration,
    For,
    Break,
    Continue,
    Logical,
    Coalesce,
    Lambda,
    Dictionary,
    SetItem,
)

from nexpro.errors import ParserError


class Parser:

    def __init__(self, tokens, filename=None):

        self.filename = filename
        self.tokens = tokens
        self.position = 0
        self.current = self.tokens[0]
        self.type_aliases = {}
        self.annotation_users = []
        self.type_parameters = ()
        self.in_generator = False
        self.catch_depth = 0

    # ==========================================================
    # Navigation
    # ==========================================================

    def advance(self):
        """Move to next token."""

        if self.position < len(self.tokens) - 1:
            self.position += 1
            self.current = self.tokens[self.position]

        return self.current

    # ==========================================================

    def previous(self):
        """Return previous token."""

        if self.position == 0:
            return None

        return self.tokens[self.position - 1]

    # ==========================================================

    def peek(self):
        """Look ahead one token."""

        if self.position + 1 >= len(self.tokens):
            return None

        return self.tokens[self.position + 1]

    # ==========================================================

    def is_end(self):

        return self.current.type == EOF

    # ==========================================================

    def check(self, token_type):

        if self.is_end():
            return False

        return self.current.type == token_type

    # ==========================================================

    def match(self, *types):

        for token_type in types:

            if self.check(token_type):

                self.advance()

                return True

        return False

    # ==========================================================

    def expect(self, token_type, message="Unexpected token"):

        if self.check(token_type):

            token = self.current

            self.advance()

            return token

        raise ParserError(
            message,
            line=self.current.line,
            column=self.current.column,
            filename=self.filename,
        )

    # ==========================================================
    # Primary Expressions
    # ==========================================================

    def locate(self, node, token):
        node.location = (self.filename or "<input>", token.line)
        if "column" not in vars(node):
            node.column = token.column
        return node

    def primary(self):

        token = self.current

        if self.match(PIPE):
            return self.locate(self.lambda_expression(), token)

        if self.match(INTERPOLATION):
            return self.locate(self.interpolation(token), token)

        if token.type == STRING:

            self.advance()

            return String(token.value)

        if token.type == NUMBER:

            self.advance()

            return Number(token.value)

        if self.match(NULL):
            return self.locate(Null(), token)

        if self.match(TRUE, FALSE):
            return Boolean(token.type == TRUE)

        if token.type == IDENTIFIER:

            self.advance()

            if self.match(DOT):
                member = self.expect(IDENTIFIER, "Expected member name")
                if self.match(LPAREN):
                    return self.locate(self.call(member.value, token.value), token)
                return self.locate(Member(self.locate(Variable(token.value), token), member.value), token)
            if self.match(LPAREN):
                return self.locate(self.call(token.value), token)
            return self.locate(Variable(token.value), token)

        if self.match(LBRACE):
            return self.locate(self.dictionary_expression(), token)

        if self.match(LBRACKET):
            return self.locate(self.list_expression(), token)

        if self.match(LPAREN):
            if self.match(RPAREN):
                return self.locate(TupleLiteral([]), token)
            node = self.expression()
            if self.match(COMMA):
                elements = [node]
                while not self.check(RPAREN):
                    elements.append(self.expression())
                    if not self.match(COMMA):
                        break
                self.expect(RPAREN, "Expected ')' after tuple")
                return self.locate(TupleLiteral(elements), token)
            self.expect(RPAREN, "Expected ')'")
            return node

        raise ParserError(
            "Expected expression",
            line=token.line,
            column=token.column,
            filename=self.filename,
        )

    # ==========================================================
    # Expression
    # ==========================================================

    def expression(self):
        left = self.logical_or()
        while self.check(COALESCE):
            token = self.current
            self.advance()
            left = self.locate(Coalesce(left, self.logical_or()), token)
        return left

    def logical_or(self):
        node = self.logical_and()
        while self.match(OR):
            operator = self.previous()
            node = self.locate(Logical(node, operator.value, self.logical_and()), operator)
        return node

    def logical_and(self):
        node = self.logical_not()
        while self.match(AND):
            operator = self.previous()
            node = self.locate(Logical(node, operator.value, self.logical_not()), operator)
        return node

    def logical_not(self):
        if self.match(NOT):
            token = self.previous()
            return self.locate(Unary(token.value, self.logical_not()), token)
        return self.comparison()

    def comparison(self):
        left = self.addition()
        if self.match(EQUAL, NOT_EQUAL, LESS, LESS_EQUAL, GREATER, GREATER_EQUAL):
            operator = self.previous()
            return self.locate(Binary(left, operator.value, self.addition()), operator)
        return left

    # ==========================================================
    # Assignment
    # ==========================================================

    def assignment(self):

        name = self.expect(
            IDENTIFIER,
            "Expected variable name",
        )

        self.expect(
            ASSIGN,
            "Expected '='",
        )

        value = self.expression()

        return Assign(
            Variable(name.value),
            value,
        )

    # ==========================================================
    # Say Statement
    # ==========================================================

    def say_statement(self):

        self.expect(
            SAY,
            "Expected 'say'",
        )

        value = self.expression()

        return Say(value)

    # ==========================================================
    # Statement
    # ==========================================================

    def interpolation(self, token):
        from nexpro.lexer import Lexer

        text = token.value
        parts = []
        literal = []
        index = 0
        while index < len(text):
            char = text[index]
            if char in "{}" and text[index:index + 2] == char * 2:
                literal.append(char)
                index += 2
                continue
            if char == "}":
                raise ParserError("Unexpected '}' in interpolation", token.line, token.column, self.filename)
            if char != "{":
                literal.append(char)
                index += 1
                continue
            parts.append("".join(literal))
            literal.clear()
            start = index + 1
            lexer = Lexer(text, self.filename)
            lexer.position = start
            lexer.current = text[start] if start < len(text) else None
            lexer.line = token.line
            lexer.column = token.column + start + 2
            depth = 0
            expression_tokens = []
            while lexer.current is not None:
                if lexer.current == "}" and not depth:
                    break
                part = lexer.scan_token()
                if part is not None:
                    expression_tokens.append(part)
                    depth += (part.type == LBRACE) - (part.type == RBRACE)
            if lexer.current is None:
                raise ParserError("Unclosed interpolation", token.line, token.column, self.filename)
            expression_tokens.append(type(token)(EOF, None, lexer.line, lexer.column))
            parser = Parser(expression_tokens, self.filename)
            parts.append(parser.expression())
            if not parser.is_end():
                parser.expect(EOF, "Expected the end of the interpolation expression")
            index = lexer.position + 1
        parts.append("".join(literal))
        return Interpolation(parts)

    def dictionary_expression(self):
        if self.match(RBRACE):
            return Dictionary([])
        key = self.expression()
        self.expect(COLON, "Expected ':' after dictionary key")
        item = self.expression()
        if self.check(IDENTIFIER) and self.current.value == "for":
            self.advance()
            name, iterable = self.loop_source()
            condition = self.expression() if self.match(IF) else None
            self.expect(RBRACE, "Expected '}' after dictionary comprehension")
            return DictionaryComprehension(key, item, name, iterable, condition)
        entries = [(key, item)]
        while self.match(COMMA):
            key = self.expression()
            self.expect(COLON, "Expected ':' after dictionary key")
            entries.append((key, self.expression()))
        self.expect(RBRACE, "Expected '}' after dictionary entries")
        return Dictionary(entries)

    def list_expression(self):
        if self.match(RBRACKET):
            return ListLiteral([])
        item = self.expression()
        if self.check(IDENTIFIER) and self.current.value == "for":
            self.advance()
            name, iterable = self.loop_source()
            condition = self.expression() if self.match(IF) else None
            self.expect(RBRACKET, "Expected ']' after list comprehension")
            return ListComprehension(item, name, iterable, condition)
        elements = [item]
        while self.match(COMMA):
            elements.append(self.expression())
        self.expect(RBRACKET, "Expected ']' after list elements")
        return ListLiteral(elements)

    def is_destructuring_loop(self):
        if self.peek().type != LBRACKET:
            return False
        position = self.position + 2
        while self.tokens[position].type == IDENTIFIER:
            position += 1
            if self.tokens[position].type != COMMA:
                break
            position += 1
        if self.tokens[position].type != RBRACKET:
            return False
        after = self.tokens[position + 1]
        return after.type == IDENTIFIER and after.value == "in"

    def binding_names(self):
        names = [self.expect(IDENTIFIER, "Expected a binding name").value]
        while self.match(COMMA):
            names.append(self.expect(IDENTIFIER, "Expected a binding name").value)
        close = self.expect(RBRACKET, "Expected ']' after binding names")
        if len(names) != len(set(names)):
            raise ParserError("Duplicate binding name", close.line, close.column, self.filename)
        return tuple(names)

    def loop_source(self):
        name = self.binding_names() if self.match(LBRACKET) else self.expect(IDENTIFIER, "Expected loop variable").value
        if not self.check(IDENTIFIER) or self.current.value != "in":
            raise ParserError(
                "Expected 'in' after loop variable",
                self.current.line, self.current.column, self.filename,
            )
        self.advance()
        return name, self.expression()

    def call(self, name, namespace=None, receiver=None):
        arguments = []
        named = []
        keys = set()
        if not self.check(RPAREN):
            while True:
                token = self.current
                if self.match(POWER):
                    named.append((None, self.expression()))
                elif self.check(IDENTIFIER) and self.peek().type == ASSIGN:
                    self.advance()
                    self.advance()
                    if token.value in keys:
                        raise ParserError(
                            f"Duplicate named argument '{token.value}'", token.line, token.column, self.filename
                        )
                    keys.add(token.value)
                    named.append((token.value, self.expression()))
                else:
                    if named:
                        raise ParserError(
                            "Positional arguments must precede named arguments", token.line, token.column, self.filename
                        )
                    unpack = self.match(STAR)
                    value = self.expression()
                    arguments.append(Spread(value) if unpack else value)
                if not self.match(COMMA):
                    break
        self.expect(RPAREN, "Expected ')' after arguments")
        return Call(name, arguments, namespace, tuple(named), receiver)

    def lambda_expression(self):
        parameters = []
        if not self.check(PIPE):
            while True:
                parameter = self.expect(IDENTIFIER, "Expected an anonymous function parameter")
                if parameter.value in parameters:
                    raise ParserError(
                        f"Duplicate parameter '{parameter.value}'",
                        parameter.line, parameter.column, self.filename,
                    )
                parameters.append(parameter.value)
                if not self.match(COMMA):
                    break
        self.expect(PIPE, "Expected '|' after anonymous function parameters")
        return Lambda(tuple(parameters), self.expression())

    def type_annotation(self, message="Expected a type annotation"):
        first = self.type_atom(message)
        if not self.match(PIPE):
            return first
        options = [first, self.type_atom(message)]
        while self.match(PIPE):
            options.append(self.type_atom(message))
        return "union", tuple(options), False

    def type_atom(self, message):
        token = self.current
        if self.match(LPAREN):
            annotation = self.type_annotation(message)
            self.expect(RPAREN, "Expected ')' after type")
            if self.match(QUESTION):
                return self.nullable_type(annotation)
            return annotation
        if not self.match(IDENTIFIER, NULL):
            self.expect(IDENTIFIER, message)
        name = token.value
        if token.type == IDENTIFIER and self.match(DOT):
            name += "." + self.expect(IDENTIFIER, "Expected a record type after '.'").value
        if name in ("list", "dictionary") and self.match(LBRACKET):
            args = [self.type_annotation()]
            if name == "dictionary":
                self.expect(COMMA, "Expected ',' between dictionary key and value types")
                args.append(self.type_annotation())
            self.expect(RBRACKET, "Expected ']' after collection type")
            return name, tuple(args), self.match(QUESTION)
        nullable = self.match(QUESTION)
        if name in self.type_parameters:
            return "variable", (name,), nullable
        return name + "?" if nullable else name

    def function(self, *, record=False, nested=False, generator=False):
        name = self.expect(IDENTIFIER, "Expected record name" if record else "Expected function name")
        outer_types = self.type_parameters
        type_parameters = []
        if not record and self.match(LBRACKET):
            while True:
                item = self.expect(IDENTIFIER, "Expected a type parameter")
                if not item.value[0].isupper() or item.value in type_parameters:
                    raise ParserError("Type parameters must be unique and start with an uppercase letter",
                                      item.line, item.column, self.filename)
                type_parameters.append(item.value)
                if not self.match(COMMA):
                    break
            self.expect(RBRACKET, "Expected ']' after type parameters")
        self.type_parameters = tuple(type_parameters)
        self.expect(LPAREN, "Expected '(' after function name")
        variadic = keyword_rest = None
        parameters = []
        defaults = []
        annotations = {}
        if not self.check(RPAREN):
            while True:
                if not record and self.match(STAR, POWER):
                    marker = self.previous()
                    rest = self.expect(IDENTIFIER, "Expected a rest parameter name")
                    if rest.value in parameters or rest.value == variadic:
                        raise ParserError("Duplicate rest parameter", rest.line, rest.column, self.filename)
                    if marker.type == STAR:
                        variadic = rest.value
                        if self.match(COMMA):
                            self.expect(POWER, "Only **kwargs may follow *args")
                            tail = self.expect(IDENTIFIER, "Expected a keyword rest parameter name")
                            if tail.value in parameters or tail.value == variadic:
                                raise ParserError("Duplicate rest parameter", tail.line, tail.column, self.filename)
                            keyword_rest = tail.value
                    else:
                        keyword_rest = rest.value
                    break
                parameter = self.expect(IDENTIFIER, "Expected parameter name")
                if parameter.value in parameters:
                    raise ParserError(
                        f"Duplicate parameter '{parameter.value}'",
                        parameter.line,
                        parameter.column,
                        self.filename,
                    )
                parameters.append(parameter.value)
                if self.match(COLON):
                    annotation_error = "Expected a record field type" if record else "Expected a parameter type"
                    annotations[parameter.value] = self.type_annotation(annotation_error)
                if self.match(ASSIGN):
                    defaults.append(self.expression())
                elif defaults:
                    raise ParserError(
                        "Required parameters must precede default parameters",
                        parameter.line, parameter.column, self.filename,
                    )
                if not self.match(COMMA):
                    break
        self.expect(RPAREN, "Expected ')' after parameters")

        if record:
            rules = []
            labels = set()
            while self.check(IDENTIFIER) and self.current.value == "where" and self.peek().type == STRING:
                self.advance()
                label = self.expect(STRING, "Expected a rule name")
                if not label.value.strip() or label.value in labels:
                    raise ParserError("Rule names must be non-empty and unique", label.line, label.column, self.filename)
                labels.add(label.value)
                self.expect(COMMA, "Expected ',' after rule name")
                start = self.current
                condition = self.expression()
                if self.contains_call(condition):
                    raise ParserError("Record rules cannot call functions", start.line, start.column, self.filename)
                self.expect(COMMA, "Expected ',' after rule condition")
                message = self.expect(STRING, "Expected a rule error message")
                rules.append((label.value, condition, message.value))
            declaration = Record(name.value, parameters, defaults, annotations, rules)
            self.annotation_users.append(declaration)
            self.type_parameters = outer_types
            return declaration

        return_type = self.type_annotation() if self.match(ARROW) else None
        if generator and return_type not in (None, "iterator"):
            raise ParserError("A generator returns an iterator", name.line, name.column, self.filename)
        decorators = []
        if self.check(IDENTIFIER) and self.current.value == "decorated" and self.peek().value == "by":
            self.advance()
            self.advance()
            decorators.append(self.expression())
            while self.match(COMMA):
                decorators.append(self.expression())
        previous = self.in_generator, self.catch_depth
        self.in_generator = generator
        self.catch_depth = 0
        try:
            body = self.block(END, in_function=True)
        finally:
            self.in_generator, self.catch_depth = previous
        self.expect(END, "Expected 'end' after function body")
        declaration = Function(name.value, parameters, body, defaults, annotations, return_type)
        self.type_parameters = outer_types
        declaration.type_parameters = tuple(type_parameters)
        declaration.variadic = variadic
        declaration.keyword_rest = keyword_rest
        declaration.nested = nested
        declaration.generator = generator
        declaration.decorators = decorators
        self.annotation_users.append(declaration)
        return declaration

    @staticmethod
    def contains_call(node):
        pending = [node]
        while pending:
            value = pending.pop()
            if isinstance(value, Call):
                return True
            if isinstance(value, (list, tuple)):
                pending.extend(value)
            elif isinstance(value, Expression):
                pending.extend(vars(value).values())
        return False

    def contextual(self, name):
        return self.check(IDENTIFIER) and self.current.value == name and self.peek().type not in (
            ASSIGN, DOT, LBRACKET, LPAREN, QUESTION,
        )

    def block(self, *terminators, in_function, in_loop=False, allow_finally=False):
        body = []
        while not self.is_end() and self.current.type not in terminators:
            if allow_finally and self.contextual("finally"):
                break
            body.append(self.statement(in_function=in_function, in_loop=in_loop))
        return body

    def statement(self, in_function=False, top_level=False, in_loop=False):
        token = self.current
        node = self.parse_statement(in_function, top_level, in_loop)
        return self.locate(node, token)

    @staticmethod
    def nullable_type(annotation):
        if isinstance(annotation, str):
            return annotation.removesuffix("?") + "?"
        name, arguments, _ = annotation
        return name, arguments, True

    def resolve_type_aliases(self):
        cache = {}
        active = set()

        def expand(annotation):
            if isinstance(annotation, tuple):
                name, args, nullable = annotation
                return annotation if name == "variable" else (name, tuple(map(expand, args)), nullable)
            name = annotation.removesuffix("?")
            if name not in self.type_aliases:
                return annotation
            target, token = self.type_aliases[name]
            if name in active:
                raise ParserError(f"Circular type alias '{name}'", token.line, token.column, self.filename)
            if name not in cache:
                active.add(name)
                cache[name] = expand(target)
                active.remove(name)
            return self.nullable_type(cache[name]) if annotation.endswith("?") else cache[name]

        for name in self.type_aliases:
            expand(name)
        for node in self.annotation_users:
            if isinstance(node, Match):
                node.cases = [
                    (mode, expand(pattern) if mode == "is" else pattern, binding, body)
                    for mode, pattern, binding, body in node.cases
                ]
            elif isinstance(node, Let):
                node.annotation = expand(node.annotation)
            elif isinstance(node, Interface):
                node.signatures = {
                    method: (tuple((name, expand(annotation)) for name, annotation in params), expand(result))
                    for method, (params, result) in node.signatures.items()
                }
            elif isinstance(node, Record):
                node.field_types = {name: expand(t) for name, t in node.field_types.items()}
            else:
                node.parameter_types = {name: expand(t) for name, t in node.parameter_types.items()}
                if node.return_type is not None:
                    node.return_type = expand(node.return_type)

    def is_match_case(self):
        following = self.peek()
        return (self.check(IDENTIFIER) and self.current.value == "case"
                and following.type == IDENTIFIER and following.value in ("is", "value"))

    def match_statement(self, subject, in_function, in_loop):
        cases = []
        while self.is_match_case():
            self.advance()
            mode = self.current.value
            self.advance()
            pattern = self.type_annotation() if mode == "is" else self.expression()
            binding = None
            if mode == "is" and self.check(IDENTIFIER) and self.current.value == "as":
                self.advance()
                binding = self.expect(IDENTIFIER, "Expected a pattern binding").value
            body = []
            while not (self.is_end() or self.check(END) or self.check(ELSE) or self.is_match_case()):
                body.append(self.statement(in_function=in_function, in_loop=in_loop))
            cases.append((mode, pattern, binding, body))
        if not cases:
            token = self.current
            raise ParserError("Expected a match case", token.line, token.column, self.filename)
        otherwise = self.block(END, in_function=in_function, in_loop=in_loop) if self.match(ELSE) else []
        self.expect(END, "Expected 'end' after match")
        node = Match(subject, cases, otherwise)
        self.annotation_users.append(node)
        return node

    def qualified_type_name(self):
        name = self.expect(IDENTIFIER, "Expected a type name").value
        if self.match(DOT):
            name += "." + self.expect(IDENTIFIER, "Expected a type name after '.'").value
        return name

    def interface_declaration(self):
        name = self.expect(IDENTIFIER, "Expected an interface name")
        methods = []
        signatures = {}
        while not self.check(END) and not self.is_end():
            token = self.expect(IDENTIFIER, "Expected 'method' in interface")
            if token.value != "method":
                raise ParserError("Expected 'method' in interface", token.line, token.column, self.filename)
            method = self.expect(IDENTIFIER, "Expected an interface method name")
            if method.value.startswith("_") or method.value in methods:
                raise ParserError("Interface methods must be public and unique",
                                  method.line, method.column, self.filename)
            methods.append(method.value)
            if self.match(LPAREN):
                parameters = {}
                if not self.check(RPAREN):
                    while True:
                        parameter = self.expect(IDENTIFIER, "Expected an interface parameter")
                        if parameter.value == "self" or parameter.value in parameters:
                            raise ParserError("Interface parameters must be unique and omit self",
                                              parameter.line, parameter.column, self.filename)
                        self.expect(COLON, "Expected a type for the interface parameter")
                        parameters[parameter.value] = self.type_annotation()
                        if not self.match(COMMA):
                            break
                self.expect(RPAREN, "Expected ')' after interface parameters")
                self.expect(ARROW, "Expected a return annotation for a typed interface method")
                signatures[method.value] = (tuple(parameters.items()), self.type_annotation())
        self.expect(END, "Expected 'end' after interface")
        declaration = Interface(name.value, methods, signatures)
        self.annotation_users.append(declaration)
        return declaration

    def enum_declaration(self):
        name = self.expect(IDENTIFIER, "Expected an enum name")
        variants = []
        while not self.check(END) and not self.is_end():
            marker = self.expect(IDENTIFIER, "Expected 'variant' in enum")
            if marker.value != "variant":
                raise ParserError("Expected 'variant' in enum", marker.line, marker.column, self.filename)
            variant = self.expect(IDENTIFIER, "Expected a variant name")
            if variant.value in variants:
                raise ParserError(f"Duplicate variant '{variant.value}'", variant.line, variant.column, self.filename)
            variants.append(variant.value)
        if not variants:
            raise ParserError("An enum needs at least one variant", name.line, name.column, self.filename)
        self.expect(END, "Expected 'end' after enum")
        return Enum(name.value, variants)

    def class_declaration(self):
        name = self.expect(IDENTIFIER, "Expected a class name")
        parent = None
        if self.check(IDENTIFIER) and self.current.value == "extends":
            self.advance()
            parent = self.qualified_type_name()
        interfaces = []
        if self.check(IDENTIFIER) and self.current.value == "implements":
            self.advance()
            interfaces.append(self.qualified_type_name())
            while self.match(COMMA):
                interfaces.append(self.qualified_type_name())
        methods = []
        abstract = []
        names = set()
        while not self.check(END) and not self.is_end():
            token = self.current
            if self.check(IDENTIFIER) and self.current.value == "abstract":
                self.advance()
                member = self.expect(IDENTIFIER, "Expected an abstract method name").value
                abstract.append(member)
            else:
                static = self.check(IDENTIFIER) and self.current.value == "static"
                if static:
                    self.advance()
                self.expect(FUNCTION, "Expected a method or abstract declaration")
                method = self.locate(self.function(), token)
                method.static = static
                member = method.name
                if static and (member == "init" or "self" in method.parameters):
                    raise ParserError("A static method cannot be init or declare self",
                                      token.line, token.column, self.filename)
                if not static and (not method.parameters or method.parameters[0] != "self"
                                   or len(method.defaults) == len(method.parameters)):
                    raise ParserError("A method needs 'self' as its first required parameter",
                                      token.line, token.column, self.filename)
                if method.decorators:
                    raise ParserError("Decorate a function outside the class declaration",
                                      token.line, token.column, self.filename)
                methods.append(method)
            if member in names:
                raise ParserError(f"Duplicate method '{member}'", token.line, token.column, self.filename)
            names.add(member)
        self.expect(END, "Expected 'end' after class")
        return Class(name.value, parent, methods, abstract, interfaces)

    def parse_statement(self, in_function, top_level, in_loop):
        if top_level and self.check(IDENTIFIER) and self.current.value == "enum" and self.peek().type == IDENTIFIER:
            self.advance()
            return self.enum_declaration()

        if top_level and self.check(IDENTIFIER) and self.current.value == "interface" and self.peek().type == IDENTIFIER:
            self.advance()
            return self.interface_declaration()

        if top_level and self.check(IDENTIFIER) and self.current.value == "class" and self.peek().type == IDENTIFIER:
            self.advance()
            return self.class_declaration()

        if top_level and self.check(IDENTIFIER) and self.current.value == "record" and self.peek().type == IDENTIFIER:
            self.advance()
            return self.function(record=True)

        if top_level and self.check(IDENTIFIER) and self.current.value == "export" and self.peek().type == IDENTIFIER:
            self.advance()
            names = [self.expect(IDENTIFIER, "Expected an exported name").value]
            while self.match(COMMA):
                names.append(self.expect(IDENTIFIER, "Expected an exported name").value)
            return Export(names)

        if (top_level or in_function) and self.check(IDENTIFIER) and self.current.value == "generator" and self.peek().type == FUNCTION:
            self.advance()
            self.advance()
            return self.function(nested=in_function, generator=True)

        if (top_level or in_function) and self.match(FUNCTION):
            return self.function(nested=in_function)

        if top_level and self.match(IMPORT):
            path = self.expect(STRING, "Expected a quoted module path")
            alias = None
            if self.check(IDENTIFIER) and self.current.value == "as" and self.current.line == path.line and self.peek().type != ASSIGN:
                self.advance()
                alias = self.expect(IDENTIFIER, "Expected module alias").value
            return Import(path.value, path.line, path.column, alias)

        if in_function and self.match(RETURN):
            return Return(self.expression())

        if self.match(IF):
            condition = self.expression()
            then_body = self.block(ELIF, ELSE, END, in_function=in_function, in_loop=in_loop)
            branches = []
            while self.match(ELIF):
                keyword = self.previous()
                branch_condition = self.expression()
                branch_body = self.block(ELIF, ELSE, END, in_function=in_function, in_loop=in_loop)
                branches.append((keyword, branch_condition, branch_body))
            else_body = None
            if self.match(ELSE):
                else_body = self.block(END, in_function=in_function, in_loop=in_loop)
            self.expect(END, "Expected 'end' after if block")
            for keyword, branch_condition, branch_body in reversed(branches):
                else_body = [self.locate(If(branch_condition, branch_body, else_body), keyword)]
            return If(condition, then_body, else_body)

        if top_level and self.check(IDENTIFIER) and self.current.value == "exception" and self.peek().type == IDENTIFIER:
            self.advance()
            name = self.expect(IDENTIFIER, "Expected an exception name")
            return ExceptionDeclaration(name.value)

        if self.match(TRY):
            body = self.block(CATCH, END, in_function=in_function, in_loop=in_loop, allow_finally=True)
            handlers = []
            cleanup = None
            while self.match(CATCH):
                if handlers and handlers[-1][0] is None:
                    token = self.previous()
                    raise ParserError("A catch-all must be the last handler", token.line, token.column, self.filename)
                code = None
                structured = self.match(LPAREN)
                error_name = self.expect(IDENTIFIER, "Expected an error variable after 'catch'").value
                if structured:
                    if self.match(COLON):
                        token = self.current
                        if not self.match(STRING, IDENTIFIER):
                            self.expect(IDENTIFIER, "Expected an exception type or error code")
                        code = token.value
                    self.expect(RPAREN, "Expected ')' after the structured error variable")
                self.catch_depth += 1
                try:
                    handler = self.block(CATCH, END, in_function=in_function, in_loop=in_loop, allow_finally=True)
                finally:
                    self.catch_depth -= 1
                handlers.append((code, error_name, structured, handler))
            if self.contextual("finally"):
                self.advance()
                previous = self.in_generator
                self.in_generator = False
                try:
                    cleanup = self.block(END, in_function=in_function, in_loop=in_loop)
                finally:
                    self.in_generator = previous
            if not handlers and cleanup is None:
                self.expect(CATCH, "Expected 'catch' or 'finally' after try block")
            self.expect(END, "Expected 'end' after try block")
            return Try(body, handlers, cleanup)

        if self.match(THROW):
            first = self.expression()
            if self.match(COMMA):
                return Throw(self.expression(), code=first)
            return Throw(first)

        if self.match(WHILE):
            condition = self.expression()
            body = self.block(END, in_function=in_function, in_loop=True)
            self.expect(END, "Expected 'end' after while block")
            return While(condition, body)

        if self.match(LBRACKET):
            names = self.binding_names()
            self.expect(ASSIGN, "Expected '=' after binding names")
            return Destructure(names, self.expression())

        if self.check(SAY):
            return self.say_statement()

        if self.check(IDENTIFIER):
            token = self.current
            following = self.peek()
            if token.value == "rethrow" and self.catch_depth and (
                following.line > token.line or following.type in (END, ELSE, ELIF, EOF)
            ):
                self.advance()
                return Rethrow()
            if token.value == "yield" and self.in_generator and following.type != ASSIGN:
                self.advance()
                return Yield(self.expression())
            if token.value == "pass" and following.type not in (ASSIGN, DOT, LBRACKET, LPAREN, QUESTION):
                self.advance()
                return Pass()
            if token.value in ("let", "const") and following.type == IDENTIFIER:
                self.advance()
                name = self.expect(IDENTIFIER, "Expected a local variable name")
                self.expect(COLON, "Expected a variable type")
                annotation = self.type_annotation()
                self.expect(ASSIGN, "Expected '=' after the type")
                declaration = Let(name.value, annotation, self.expression(), constant=token.value == "const")
                self.annotation_users.append(declaration)
                return declaration
            if token.value == "global" and following.type == IDENTIFIER:
                self.advance()
                name = self.expect(IDENTIFIER, "Expected global variable name")
                self.expect(ASSIGN, "Expected '=' after global variable name")
                return GlobalAssign(name.value, self.expression())
            if token.value == "match" and following.type not in (EOF, ASSIGN, DOT, QUESTION):
                position = self.position
                self.advance()
                if following.type in (LPAREN, LBRACKET):
                    try:
                        subject = self.expression()
                    except ParserError:
                        subject = None
                    if subject is not None and self.is_match_case():
                        return self.match_statement(subject, in_function, in_loop)
                    self.position = position
                    self.current = token
                else:
                    return self.match_statement(self.expression(), in_function, in_loop)
            if token.value == "assert" and following is not None and following.type not in (
                ASSIGN, LPAREN, LBRACKET, DOT,
            ):
                self.advance()
                return Assert(self.expression())

            if token.value == "for" and following is not None and (
                following.type == IDENTIFIER or self.is_destructuring_loop()
            ):
                self.advance()
                name, iterable = self.loop_source()
                body = self.block(END, in_function=in_function, in_loop=True)
                self.expect(END, "Expected 'end' after for block")
                return For(name, iterable, body)

            if token.value in ("break", "continue") and (following is None or following.type not in (ASSIGN, LPAREN, LBRACKET, DOT)):
                if not in_loop:
                    raise ParserError(
                        f"'{token.value}' can only be used inside a loop",
                        token.line, token.column, self.filename,
                    )
                self.advance()
                return Break() if token.value == "break" else Continue()

            if following is not None and following.type in (LBRACKET, DOT, QUESTION):
                target = self.postfix()
                if isinstance(target, Call):
                    return target
                owner = target
                while isinstance(owner, (Index, Member)):
                    owner = owner.sequence
                if isinstance(owner, (OptionalMember, OptionalIndex)):
                    raise ParserError("Optional access cannot be an assignment target",
                                      token.line, token.column, self.filename)
                self.expect(ASSIGN, "Expected '=' after member or indexed target")
                return SetItem(target, self.expression())

            if following is not None and following.type == LPAREN:
                name = self.current.value
                self.advance()
                self.advance()
                return self.call(name)
            return self.assignment()

        raise ParserError(
            "Unknown statement",
            line=self.current.line,
            column=self.current.column,
            filename=self.filename,
        )

    # ==========================================================
    # Program
    # ==========================================================

    def parse(self):

        statements = []

        while not self.is_end():

            if self.check(IDENTIFIER) and self.current.value == "type" and self.peek().type == IDENTIFIER:
                self.advance()
                name = self.expect(IDENTIFIER, "Expected type alias name")
                self.expect(ASSIGN, "Expected '=' after type alias")
                if name.value in self.type_aliases or name.value in (
                    "integer", "float", "boolean", "string", "list", "dictionary", "record",
                    "decimal", "date", "queue", "linked_list", "tuple", "set", "iterator",
                    "heap", "deque", "exception", "object", "class", "interface",
                    "numeric_array", "dataframe", "model",
                ):
                    raise ParserError("Type alias name is reserved or already declared", name.line, name.column, self.filename)
                self.type_aliases[name.value] = self.type_annotation(), name
            else:
                statements.append(self.statement(top_level=True))

        for statement in statements:
            if isinstance(statement, (Record, Class, Interface, Enum)) and statement.name in self.type_aliases:
                _, name = self.type_aliases[statement.name]
                raise ParserError("Type alias conflicts with a type declaration", name.line, name.column, self.filename)
        self.resolve_type_aliases()
        return Program(statements)



    def unary(self):
        if self.match(PLUS, MINUS):
            operator = self.previous()
            return self.locate(Unary(operator.value, self.unary()), operator)
        return self.power()

    def power(self):
        base = self.postfix()
        if self.match(POWER):
            operator = self.previous()
            return self.locate(Binary(base, operator.value, self.unary()), operator)
        return base

    def postfix(self):
        node = self.primary()
        while self.match(LBRACKET, DOT, QUESTION):
            bracket = self.previous()
            optional = bracket.type == QUESTION
            if optional:
                if not self.match(LBRACKET, DOT):
                    self.expect(DOT, "Expected '.' or '[' after '?'")
                bracket = self.previous()
            if bracket.type == DOT:
                name = self.expect(IDENTIFIER, "Expected field name")
                if not optional and self.match(LPAREN):
                    node = self.locate(self.call(name.value, receiver=node), bracket)
                    continue
                member = OptionalMember if optional else Member
                node = self.locate(member(node, name.value), bracket)
                continue
            index = None if self.check(COLON) else self.expression()
            if self.match(COLON):
                stop = None if self.check(COLON) or self.check(RBRACKET) else self.expression()
                step = None
                if self.match(COLON) and not self.check(RBRACKET):
                    step = self.expression()
                index = self.locate(Slice(index, stop, step), bracket)
            self.expect(RBRACKET, "Expected ']' after index")
            access = OptionalIndex if optional else Index
            node = self.locate(access(node, index), bracket)
        return node

    def multiplication(self):
        node = self.unary()
        while self.match(STAR, SLASH, FLOOR_DIVIDE, MODULO):
            operator = self.previous()
            node = self.locate(Binary(node, operator.value, self.unary()), operator)
        return node


    def addition(self):
        node = self.multiplication()
        while self.match(PLUS, MINUS):
            operator = self.previous()
            node = self.locate(Binary(node, operator.value, self.multiplication()), operator)
        return node
