"""
NexPro Programming Language
Abstract Syntax Tree (AST)
Version 0.5.0
Author: Probal Dhali
"""


# ==========================================================
# Base Node
# ==========================================================

class Node:
    """Base class for every AST node."""
    location = None
    column = 1


# ==========================================================
# Program
# ==========================================================

class Program(Node):

    def __init__(self, statements):
        self.statements = statements


# ==========================================================
# Statement Base
# ==========================================================

class Statement(Node):
    pass


# ==========================================================
# Expression Base
# ==========================================================

class Expression(Node):
    pass


# ==========================================================
# Assignment
# ==========================================================

class Assign(Statement):

    def __init__(self, variable, value):
        self.variable = variable
        self.value = value


# ==========================================================
# Say Statement
# ==========================================================

class Pass(Statement):
    pass


class Let(Statement):
    def __init__(self, name, annotation, value, constant=False):
        self.constant = constant
        self.name = name
        self.annotation = annotation
        self.value = value


class Enum(Statement):
    def __init__(self, name, variants):
        self.name = name
        self.variants = variants


class GlobalAssign(Statement):
    def __init__(self, name, value):
        self.name = name
        self.value = value


class Spread(Expression):
    def __init__(self, value):
        self.value = value


class Destructure(Statement):
    def __init__(self, names, value):
        self.names = names
        self.value = value


class Say(Statement):

    def __init__(self, expression):
        self.expression = expression


# ==========================================================
# Variable
# ==========================================================

class Variable(Expression):

    def __init__(self, name):
        self.name = name


# ==========================================================
# Number
# ==========================================================

class Interpolation(Expression):
    def __init__(self, parts):
        self.parts = parts


class Number(Expression):

    def __init__(self, value):
        self.value = value


# ==========================================================
# String
# ==========================================================

class String(Expression):

    def __init__(self, value):
        self.value = value


# ==========================================================
# Binary Expression
# ==========================================================

class Binary(Expression):

    def __init__(self, left, operator, right):
        self.left = left
        self.operator = operator
        self.right = right


class Function(Statement):
    def __init__(self, name, parameters, body, defaults=(), parameter_types=None, return_type=None):
        self.name = name
        self.parameters = parameters
        self.defaults = defaults
        self.parameter_types = parameter_types or {}
        self.type_parameters = ()
        self.variadic = None
        self.keyword_rest = None
        self.static = False
        self.nested = False
        self.decorators = []
        self.generator = False
        self.return_type = return_type
        self.body = body


class Interface(Statement):
    def __init__(self, name, methods, signatures=None):
        self.name = name
        self.methods = methods
        self.signatures = signatures or {}


class Class(Statement):
    def __init__(self, name, parent, methods, abstract, interfaces=()):
        self.name = name
        self.parent = parent
        self.methods = methods
        self.abstract = abstract
        self.interfaces = interfaces


class Record(Function):
    def __init__(self, name, parameters, defaults, field_types, rules=()):
        super().__init__(name, parameters, [], defaults)
        self.field_types = field_types
        self.rules = rules


class Call(Expression, Statement):
    def __init__(self, name, arguments, namespace=None, named_arguments=(), receiver=None):
        self.name = name
        self.arguments = arguments
        self.named_arguments = named_arguments
        self.namespace = namespace
        self.receiver = receiver


class Return(Statement):
    def __init__(self, value):
        self.value = value


class Unary(Expression):
    def __init__(self, operator, operand):
        self.operator = operator
        self.operand = operand


class Boolean(Expression):
    def __init__(self, value):
        self.value = value


class Null(Expression):
    pass


class If(Statement):
    def __init__(self, condition, then_body, else_body):
        self.condition = condition
        self.then_body = then_body
        self.else_body = else_body


class Match(Statement):
    def __init__(self, subject, cases, otherwise):
        self.subject = subject
        self.cases = cases
        self.otherwise = otherwise


class While(Statement):
    def __init__(self, condition, body):
        self.condition = condition
        self.body = body


class TupleLiteral(Expression):
    def __init__(self, elements):
        self.elements = elements


class Yield(Statement):
    def __init__(self, value):
        self.value = value


class ListLiteral(Expression):
    def __init__(self, elements):
        self.elements = elements


class ListComprehension(Expression):
    def __init__(self, item, name, iterable, condition):
        self.item = item
        self.name = name
        self.iterable = iterable
        self.condition = condition


class DictionaryComprehension(ListComprehension):
    def __init__(self, key, item, name, iterable, condition):
        super().__init__(item, name, iterable, condition)
        self.key = key


class Index(Expression):
    def __init__(self, sequence, index):
        self.sequence = sequence
        self.index = index


class Import(Statement):
    def __init__(self, path, line, column, alias=None):
        self.alias = alias
        self.path = path
        self.line = line
        self.column = column


class For(Statement):
    def __init__(self, name, iterable, body):
        self.name = name
        self.iterable = iterable
        self.body = body


class Break(Statement):
    pass


class Logical(Expression):
    def __init__(self, left, operator, right):
        self.left = left
        self.operator = operator
        self.right = right


class Lambda(Expression):
    def __init__(self, parameters, body):
        self.parameters = parameters
        self.body = body


class Coalesce(Expression):
    def __init__(self, left, right):
        self.left = left
        self.right = right


class Continue(Statement):
    pass


class Dictionary(Expression):
    def __init__(self, entries):
        self.entries = entries


class SetItem(Statement):
    def __init__(self, target, value):
        self.target = target
        self.value = value


class Member(Expression):
    def __init__(self, sequence, name):
        self.sequence = sequence
        self.name = name


class OptionalMember(Expression):
    def __init__(self, sequence, name):
        self.sequence = sequence
        self.name = name


class OptionalIndex(Expression):
    def __init__(self, sequence, index):
        self.sequence = sequence
        self.index = index


class Export(Statement):
    def __init__(self, names):
        self.names = names


class Module(Statement):
    def __init__(self, alias, path):
        self.alias = alias
        self.path = path


class Slice(Expression):
    def __init__(self, start, stop, step):
        self.start = start
        self.stop = stop
        self.step = step


class Try(Statement):
    def __init__(self, body, handlers, cleanup=None):
        self.body = body
        self.handlers = handlers
        self.cleanup = cleanup


class ExceptionDeclaration(Statement):
    def __init__(self, name):
        self.name = name


class Rethrow(Statement):
    pass


class Throw(Statement):
    def __init__(self, message, code=None):
        self.message = message
        self.code = code


class Assert(Statement):
    def __init__(self, condition):
        self.condition = condition
