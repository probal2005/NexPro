"""
NexPro Interpreter
Version 0.3.0
"""


from nexpro.ast import (
    Program,
    Module,
    Member,
    OptionalMember,
    OptionalIndex,
    Slice,
    Assert,
    Try,
    Throw, Rethrow, ExceptionDeclaration,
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
    For,
    Break,
    Continue,
    Logical,
    Coalesce,
    Lambda,
    Dictionary,
    SetItem,
)

from nexpro.data_builtins import DATA_BUILTINS, _argument_scope, _add_named, _spread_keywords, _spread_positionals, _call_builtin, _extended_arithmetic, _say_value
from nexpro.libraries import MODULES
from nexpro.errors import EXECUTION_ERRORS
from nexpro.errors import RuntimeError as NexProRuntimeError
from nexpro.runtime import Runtime
from nexpro.standard import _FunctionValue, _Enum, _method_identity, _lexical_binding, _Iterator, _Class, _Instance, _Interface, _exception_constructor, _exception_matches, _invoke_method, _decorate, _bindings, _display_text, _matches_type, _matches_value, _binary_value, _unary_number, _Record, _read_index, _optional_index, _check_record_rule, _check_function_type, _error_code, _error_record, _record_field, _record_from_dict, _record_nested_types, _nested_record_error, _convert_record_fields, _record_set_field, _throw, _to_int, _type_of, _list_append, _set_item


class _ReturnFromFunction(Exception):
    def __init__(self, value):
        self.value = value


class _BreakLoop(Exception):
    pass


class _ContinueLoop(Exception):
    pass


class _CallState:
    def __init__(self, default):
        self.default = default

    def __set_name__(self, owner, name):
        self.name = name

    def __get__(self, instance, owner):
        if instance is None:
            return self
        return instance.call_state[self.name].get()

    def __set__(self, instance, value):
        instance.call_state[self.name].set(value)


class Interpreter:
    runtime = _CallState(None)
    function_depth = _CallState(0)
    function_name = _CallState("<program>")
    active_error = _CallState(None)


    def __init__(self, read_input=input, trace=None, observer=None):
        from contextvars import ContextVar

        self.globals = Runtime()
        self.call_state = {
            key: ContextVar(key, default=self.globals if key == "runtime" else descriptor.default)
            for key, descriptor in Interpreter.__dict__.items() if isinstance(descriptor, _CallState)
        }
        self.trace = trace
        self.observer = observer
        self.function_depth = 0
        self.aliases = {}
        self.modules = {}
        self.module_bodies = {}
        self.module_exports = {}
        self.exports = None
        self.functions = {}
        self.function_name = "<program>"
        self.active_error = None
        self.builtins = {
            **DATA_BUILTINS,
            "len": len,
            "int": _to_int,
            "type_of": _type_of,
            "float": float,
            "input": read_input,
            "append": _list_append,
        }

    # ---------------------------------

    def visit(self, node):
        try:
            return self._visit(node)
        except NexProRuntimeError as error:
            if not error.frames:
                error.add_frame(self.function_name, node.location)
            raise
        except EXECUTION_ERRORS as error:
            runtime_error = NexProRuntimeError(str(error), _error_code(error), getattr(error, "details", None))
            runtime_error.add_frame(self.function_name, node.location)
            raise runtime_error from error

    def _visit(self, node):

        if isinstance(node, Null):
            return None

        if isinstance(node, Program):
            return self.visit_program(node)

        elif isinstance(node, Module):
            if node.path not in self.modules:
                module = Interpreter(read_input=self.builtins["input"], trace=self.trace, observer=self.observer)
                module.builtins = self.builtins
                module.modules = self.modules
                module.module_bodies = self.module_bodies
                module.module_exports = self.module_exports
                module.exports = self.module_exports.get(node.path)
                module.function_depth = self.function_depth
                if node.path in MODULES:
                    module.functions.update(MODULES[node.path])
                else:
                    try:
                        module.visit_block(self.module_bodies[node.path])
                    except NexProRuntimeError as error:
                        if error.frames:
                            error.add_frame(self.function_name, node.location)
                        raise
                self.modules[node.path] = module
            self.aliases[node.alias] = self.modules[node.path]
            return None

        elif isinstance(node, (OptionalMember, OptionalIndex)):
            sequence = self.visit(node.sequence)
            if sequence is None:
                return None
            if isinstance(node, OptionalMember):
                return _record_field(sequence, node.name)
            return _optional_index(sequence, self.visit(node.index))

        elif isinstance(node, Member):
            sequence = node.sequence
            if isinstance(sequence, Variable) and sequence.name in self.aliases:
                module = self.aliases[sequence.name]
                if module.exports is None and module.globals.exists(node.name):
                    return module.globals.get(node.name)
                exported = module.visible_function(node.name)
                if isinstance(exported, (_FunctionValue, _Interface, _Enum)):
                    return exported
                if isinstance(exported, Function):
                    return _FunctionValue(node.name, lambda args, named:
                                          self.call_module_function(module, node.name, args, named, node))
                if module.exports is not None:
                    raise NexProRuntimeError(f"Module has no exported value '{node.name}'")
                return module.globals.get(node.name)
            return _record_field(self.visit(sequence), node.name)

        elif isinstance(node, Lambda):
            return self.lambda_value(node)

        elif isinstance(node, Destructure):
            self.runtime.variables.update(_bindings(node.names, self.visit(node.value)))
            return None

        elif isinstance(node, Pass):
            return None

        elif isinstance(node, GlobalAssign):
            self.globals.set(node.name, self.visit(node.value))
            return None

        elif isinstance(node, Let):
            self.runtime.variables.declare(
                node.name, node.annotation, self.visit(node.value), self.resolve_annotation, node.constant,
            )
            return None

        elif isinstance(node, Assign):
            return self.visit_assign(node)

        elif isinstance(node, Variable):
            return self.visit_variable(node)

        elif isinstance(node, Interpolation):
            return "".join(part if isinstance(part, str) else _display_text(self.visit(part)) for part in node.parts)

        elif isinstance(node, String):
            return self.visit_string(node)

        elif isinstance(node, Number):
            return self.visit_number(node)

        elif isinstance(node, Boolean):
            return node.value

        elif isinstance(node, ListComprehension):
            return self.list_comprehension(node)

        elif isinstance(node, TupleLiteral):
            return tuple(self.visit(item) for item in node.elements)

        elif isinstance(node, ListLiteral):
            return [self.visit(element) for element in node.elements]

        elif isinstance(node, Dictionary):
            return {self.visit(key): self.visit(value) for key, value in node.entries}

        elif isinstance(node, SetItem):
            target = node.target
            if isinstance(target, Member):
                owner = target.sequence
                if isinstance(owner, Variable) and owner.name in self.aliases:
                    raise NexProRuntimeError("Cannot assign directly to a module export.")
                sequence = self.visit(owner)
                _record_set_field(sequence, target.name, self.visit(node.value))
            else:
                sequence = self.visit(target.sequence)
                index = self.visit(target.index)
                _set_item(sequence, index, self.visit(node.value))
            return None

        elif isinstance(node, Slice):
            return slice(*(self.visit(item) if item is not None else None
                           for item in (node.start, node.stop, node.step)))

        elif isinstance(node, Index):
            return self.visit_index(node)

        elif isinstance(node, Coalesce):
            left = self.visit_index(node.left, allow_missing=True) if isinstance(node.left, Index) else self.visit(node.left)
            return self.visit(node.right) if left is None else left

        elif isinstance(node, Assert):
            if not self.visit(node.condition):
                raise NexProRuntimeError("Assertion failed")
            return None

        elif isinstance(node, Match):
            return self.visit_block(self.match_branch(node))

        elif isinstance(node, If):
            body = node.then_body if self.visit(node.condition) else node.else_body
            return self.visit_block(body or [])

        elif isinstance(node, ExceptionDeclaration):
            self.functions[node.name] = _exception_constructor(node.name)
            return None

        elif isinstance(node, Rethrow):
            raise self.active_error

        elif isinstance(node, Try):
            previous = self.active_error
            try:
                self.visit_block(node.body)
            except NexProRuntimeError as error:
                self.visit_block(self.bind_caught_error(node, error))
            finally:
                self.active_error = previous
                if node.cleanup is not None:
                    self.visit_block(node.cleanup)
            return None

        elif isinstance(node, Throw):
            if node.code is None:
                _throw(self.visit(node.message))
            else:
                code = self.visit(node.code)
                _throw(self.visit(node.message), code)

        elif isinstance(node, While):
            try:
                while self.visit(node.condition):
                    if self.observer is not None and not node.body:
                        self.observer(self, node)
                    try:
                        self.visit_block(node.body)
                    except _ContinueLoop:
                        continue
            except _BreakLoop:
                pass
            return None

        elif isinstance(node, For):
            try:
                for value in self.visit(node.iterable):
                    self.runtime.variables.update(_bindings(node.name, value))
                    try:
                        self.visit_block(node.body)
                    except _ContinueLoop:
                        continue
            except _BreakLoop:
                pass
            return None

        elif isinstance(node, Break):
            raise _BreakLoop

        elif isinstance(node, Continue):
            raise _ContinueLoop

        elif isinstance(node, Return):
            raise _ReturnFromFunction(self.visit(node.value))

        elif isinstance(node, Say):
            return self.visit_say(node)

        elif isinstance(node, Binary):
            return self.visit_binary(node)

        elif isinstance(node, Enum):
            self.functions[node.name] = _Enum(node.name, node.variants)
            return None

        elif isinstance(node, Interface):
            self.functions[node.name] = _Interface(node.name, node.methods, node.signatures, self.resolve_annotation)
            return None

        elif isinstance(node, Class):
            parent = self.resolve_annotation(node.parent) if node.parent else None
            methods = {}
            for method in node.methods:
                value = self.function_value(method, None)
                value.static = method.static
                params = tuple((name, method.parameter_types.get(name)) for name in method.parameters[1:])
                if (method.return_type is not None and all(kind is not None for _, kind in params)
                        and not (method.variadic or method.keyword_rest or method.type_parameters)):
                    signature = params, method.return_type
                    value.signature = lambda signature=signature: _method_identity(signature, self.resolve_annotation)
                methods[method.name] = value
            interfaces = [self.resolve_annotation(item) for item in node.interfaces]
            self.functions[node.name] = _Class(node.name, parent, methods, node.abstract, interfaces)
            return None

        elif isinstance(node, Function):
            if node.nested or node.decorators:
                captured = self.runtime if node.nested else None
                value = self.function_value(node, captured)
                for decorator in reversed([self.visit(part) for part in node.decorators]):
                    value = _decorate(decorator, value)
                if node.nested:
                    self.runtime.set(node.name, _lexical_binding(value))
                else:
                    self.functions[node.name] = value
            else:
                self.functions[node.name] = node
            return None

        elif isinstance(node, Call):
            return self.visit_call(node)

        elif isinstance(node, Logical):
            left = bool(self.visit(node.left))
            if node.operator == "and":
                return left and bool(self.visit(node.right))
            return left or bool(self.visit(node.right))

        elif isinstance(node, Unary):
            value = self.visit(node.operand)
            if node.operator == "not":
                return not value
            return _unary_number(node.operator, value)

        raise Exception(f"Unknown node: {type(node)}")

    # ---------------------------------

    def visit_program(self, node):

        self.module_bodies = getattr(node, 'modules', {})
        self.module_exports = getattr(node, 'module_exports', {})
        self.visit_block(node.statements)

    def observe_statement(self, statement):
        if self.observer is not None:
            self.observer(self, statement)
        if self.trace is not None and statement.location is not None:
            filename, line = statement.location
            self.trace(f"[trace] {filename}:{line} in {self.function_name}")

    def visit_block(self, statements):
        for statement in statements:
            self.observe_statement(statement)
            self.visit(statement)

    # ---------------------------------

    def visit_assign(self, node):

        value = self.visit(node.value)

        self.runtime.set(
            node.variable.name,
            value
        )

    # ---------------------------------

    def list_comprehension(self, node):
        iterable = self.visit(node.iterable)
        outer = self.runtime
        dictionary = isinstance(node, DictionaryComprehension)
        result = {} if dictionary else []
        try:
            for item in iterable:
                self.runtime = Runtime()
                self.runtime.variables.update(outer.variables)
                self.runtime.variables.update(_bindings(node.name, item))
                if node.condition is None or self.visit(node.condition):
                    if dictionary:
                        key = self.visit(node.key)
                        result[key] = self.visit(node.item)
                    else:
                        result.append(self.visit(node.item))
        finally:
            self.runtime = outer
        return result

    def lambda_value(self, node):
        captured = self.runtime

        def invoke(arguments, named):
            bound = _argument_scope("<lambda>", node.parameters, 0, arguments, named)
            caller, caller_name = self.runtime, self.function_name
            self.runtime = Runtime()
            self.runtime.variables.update(captured.variables)
            self.runtime.variables.update(bound)
            self.function_name = "<lambda>"
            self.function_depth += 1
            try:
                return self.visit(node.body)
            finally:
                self.function_depth -= 1
                self.runtime, self.function_name = caller, caller_name

        return _FunctionValue("<lambda>", invoke)

    def visit_index(self, node, allow_missing=False):
        sequence = self.visit(node.sequence)
        index = self.visit(node.index)
        return _read_index(sequence, index, allow_missing)

    def visit_variable(self, node):

        if self.runtime.exists(node.name):
            return self.runtime.get(node.name)
        if self.globals.exists(node.name):
            return self.globals.get(node.name)
        if node.name in self.functions:
            value = self.functions[node.name]
            if isinstance(value, (_FunctionValue, _Interface, _Enum)):
                return value
            return _FunctionValue(node.name, lambda args, named: self.call_function(node.name, args, named, node))
        return self.globals.get(node.name)

    # ---------------------------------

    def visit_string(self, node):

        return node.value

    # ---------------------------------

    def visit_number(self, node):

        return node.value

    # ---------------------------------

    def visit_say(self, node):

        value = self.visit(node.expression)

        _say_value(value)

    # ---------------------------------

    def visit_binary(self, node):

        left = self.visit(node.left)
        right = self.visit(node.right)

        if node.operator in ("//", "%", "**"):
            return _extended_arithmetic(node.operator, left, right)
        return _binary_value(node.operator, left, right)

    def get_module(self, namespace):
        if namespace not in self.aliases:
            raise NexProRuntimeError(f"Undefined module alias '{namespace}'")
        return self.aliases[namespace]

    def function_value(self, definition, captured):
        return _FunctionValue(definition.name, lambda args, named:
                              self.call_function(definition.name, args, named, definition,
                                                 definition=definition, captured=captured))

    def visit_call(self, node):
        receiver = self.visit(node.receiver) if node.receiver is not None else None
        arguments = []
        for argument in node.arguments:
            if isinstance(argument, Spread):
                arguments.extend(_spread_positionals(self.visit(argument.value)))
            else:
                arguments.append(self.visit(argument))
        named = {}
        for name, expression in node.named_arguments:
            value = self.visit(expression)
            items = _spread_keywords(value).items() if name is None else [(name, value)]
            _add_named(named, items)
        if node.receiver is not None:
            return _invoke_method(receiver, node.name, arguments, named)
        if node.namespace is not None:
            if node.namespace not in self.aliases:
                owner = self.runtime.variables.get(node.namespace, self.globals.variables.get(node.namespace))
                if isinstance(owner, (_Instance, _Class)):
                    return _invoke_method(owner, node.name, arguments, named)
                if isinstance(self.functions.get(node.namespace), _Class):
                    return _invoke_method(self.functions[node.namespace], node.name, arguments, named)
            module = self.get_module(node.namespace)
            if module.functions.get(node.name) is _record_from_dict:
                def invoke(namespace, name, values):
                    target, _ = self.resolve_record(namespace, name)
                    return self.call_module_function(target, name, [], values, node, convert=True)

                return _call_builtin(
                    node.name, lambda *args: _record_from_dict(invoke, *args), arguments, named,
                )
            return self.call_module_function(module, node.name, arguments, named, node)
        local = self.runtime.variables.get(node.name)
        if isinstance(local, _FunctionValue) and local.lexical:
            return local.invoke(arguments, named)
        if node.name not in self.functions and node.name not in self.builtins:
            value = self.runtime.variables.get(node.name, self.globals.variables.get(node.name))
            if isinstance(value, _FunctionValue):
                return value.invoke(arguments, named)
        return self.call_function(node.name, arguments, named, node)

    def resolve_record(self, alias, name):
        module = self.get_module(alias) if alias is not None else self
        definition = module.visible_function(name) if alias is not None else module.functions.get(name)
        if not isinstance(definition, Record):
            raise ValueError(f"'{name}' is not a record constructor.")
        return module, definition

    def resolve_record_type(self, annotation):
        alias, _, name = annotation.rpartition(".")
        return self.resolve_record(alias or None, name)

    def resolve_annotation(self, annotation):
        alias, _, name = annotation.rpartition(".")
        module = self.get_module(alias) if alias else self
        definition = module.visible_function(name) if alias else module.functions.get(name)
        if isinstance(definition, (_Class, _Interface, _Enum)):
            return definition
        return self.resolve_record_type(annotation)[1]

    def convert_nested_record(self, field, annotation, values, node):
        try:
            module, definition = self.resolve_record_type(annotation)
            return self.call_module_function(module, definition.name, [], values, node, convert=True)
        except NexProRuntimeError as error:
            raise _nested_record_error(field, error.code, error.message, error.details) from error
        except EXECUTION_ERRORS as error:
            raise _nested_record_error(field, _error_code(error), str(error), getattr(error, "details", None)) from error

    def call_module_function(self, module, name, arguments, named, node, convert=False):
        if module is self:
            return self.call_function(name, arguments, named, node, convert=convert)
        previous_depth = module.function_depth
        module.function_depth = self.function_depth
        try:
            return module.call_function(name, arguments, named, node, allow_builtin=False, convert=convert)
        except NexProRuntimeError as error:
            if error.frames:
                error.add_frame(self.function_name, node.location)
            raise
        finally:
            module.function_depth = previous_depth

    def validate_record_rules(self, definition, values):
        caller = self.runtime
        self.runtime = Runtime()
        self.runtime.variables.update(values)
        try:
            for rule, condition, message in definition.rules:
                _check_record_rule(definition.name, rule, self.visit(condition), message)
        finally:
            self.runtime = caller

    def visible_function(self, name):
        if self.exports is not None and name not in self.exports:
            return None
        return self.functions.get(name)

    def call_function(self, name, arguments, named, node, allow_builtin=True, convert=False, definition=None, captured=None):
        function = definition if definition is not None else (
            self.functions.get(name) if allow_builtin else self.visible_function(name)
        )
        if function is None:
            if allow_builtin and name in self.builtins:
                return _call_builtin(name, self.builtins[name], arguments, named)
            raise NexProRuntimeError(f"Undefined function '{node.name}'")
        if isinstance(function, (_Interface, _Enum)):
            raise TypeError("This type cannot be called as a function.")
        if isinstance(function, _FunctionValue):
            return function.invoke(arguments, named)
        if callable(function):
            return _call_builtin(name, function, arguments, named)
        supplied = _argument_scope(name, function.parameters, len(function.defaults), arguments, named,
                                   function.variadic, function.keyword_rest)

        if function.generator:
            return self.generator_value(function, supplied, captured)

        caller = self.runtime
        caller_name = self.function_name
        self.runtime = Runtime()
        self.function_name = function.name
        self.function_depth += 1
        try:
            if isinstance(function, Record):
                nested_types = _record_nested_types(function.field_types, self.resolve_annotation)
                if convert:
                    _convert_record_fields(
                        supplied, function.field_types, nested_types,
                        lambda field, annotation, values: self.convert_nested_record(field, annotation, values, node),
                    )
            if captured is not None:
                self.runtime.variables.update(captured.variables)
                for parameter in function.parameters:
                    self.runtime.variables.pop(parameter, None)
            self.runtime.variables.update(supplied)
            first_default = len(function.parameters) - len(function.defaults)
            for parameter, default in zip(function.parameters[first_default:], function.defaults):
                if parameter not in supplied:
                    self.runtime.set(parameter, self.visit(default))
            if isinstance(function, Record):
                return _Record(
                    function.name, function.parameters, self.runtime.variables, function.field_types,
                    (lambda values: self.validate_record_rules(function, values)) if function.rules else None,
                    function, nested_types,
                )
            for parameter, expected in function.parameter_types.items():
                self.check_function_type(function, parameter, expected, self.runtime.get(parameter))
                self.runtime.variables.bind_annotation(parameter, expected, self.resolve_annotation)
            try:
                self.visit_block(function.body)
            except _ReturnFromFunction as returned:
                result = returned.value
            else:
                result = None
            if function.return_type is not None:
                self.check_function_type(function, None, function.return_type, result)
            return result
        except NexProRuntimeError as error:
            if allow_builtin:
                error.add_frame(caller_name, node.location)
            raise
        finally:
            self.runtime = caller
            self.function_name = caller_name
            self.function_depth -= 1

    def match_branch(self, node):
        subject = self.visit(node.subject)
        for mode, pattern, binding, body in node.cases:
            matches = (_matches_type(pattern, subject, self.resolve_annotation)
                       if mode == "is" else _matches_value(subject, self.visit(pattern)))
            if matches:
                if binding is not None:
                    self.runtime.set(binding, subject)
                return body
        return node.otherwise

    def bind_caught_error(self, node, error):
        for code, name, structured, statements in node.handlers:
            if _exception_matches(error.code, code):
                self.active_error = error
                location = error.frames[0] if error.frames else None
                value = _error_record(error.code, error.message, location, error.details) if structured else error.message
                self.runtime.set(name, value)
                return statements
        raise error

    def generator_try(self, node):
        previous = self.active_error
        try:
            yield from self.generator_block(node.body)
        except NexProRuntimeError as error:
            yield from self.generator_block(self.bind_caught_error(node, error))
        finally:
            self.active_error = previous
            if node.cleanup is not None:
                yield from self.generator_block(node.cleanup)

    def generator_value(self, function, supplied, captured):
        scope = Runtime()

        def body():
            if captured is not None:
                scope.variables.update(captured.variables)
                for name in function.parameters:
                    scope.variables.pop(name, None)
            scope.variables.update(supplied)
            optional = function.parameters[len(function.parameters) - len(function.defaults):]
            for name, default in zip(optional, function.defaults):
                if name not in supplied:
                    scope.set(name, self.visit(default))
            for name, expected in function.parameter_types.items():
                self.check_function_type(function, name, expected, scope.get(name))
                scope.variables.bind_annotation(name, expected, self.resolve_annotation)
            try:
                yield from self.generator_block(function.body)
            except _ReturnFromFunction:
                return

        def resume():
            iterator = body()
            saved_error = None

            def step(action):
                nonlocal saved_error
                caller = self.runtime, self.function_name, self.active_error
                self.runtime, self.function_name, self.active_error = scope, function.name, saved_error
                self.function_depth += 1
                try:
                    return action()
                finally:
                    saved_error = self.active_error
                    self.runtime, self.function_name, self.active_error = caller
                    self.function_depth -= 1

            try:
                while True:
                    try:
                        value = step(iterator.__next__)
                    except StopIteration:
                        return
                    yield value
            finally:
                step(iterator.close)

        return _Iterator(resume())

    def generator_block(self, statements):
        for node in statements:
            self.observe_statement(node)
            try:
                yield from self.generator_statement(node)
            except NexProRuntimeError as error:
                if not error.frames:
                    error.add_frame(self.function_name, node.location)
                raise
            except EXECUTION_ERRORS as error:
                runtime_error = NexProRuntimeError(str(error), _error_code(error), getattr(error, "details", None))
                runtime_error.add_frame(self.function_name, node.location)
                raise runtime_error from error

    def generator_statement(self, node):
        if isinstance(node, Yield):
            yield self.visit(node.value)
        elif isinstance(node, If):
            branch = node.then_body if self.visit(node.condition) else node.else_body
            yield from self.generator_block(branch or [])
        elif isinstance(node, For):
            for item in self.visit(node.iterable):
                self.runtime.variables.update(_bindings(node.name, item))
                try:
                    yield from self.generator_block(node.body)
                except _ContinueLoop:
                    continue
                except _BreakLoop:
                    break
        elif isinstance(node, While):
            while self.visit(node.condition):
                try:
                    yield from self.generator_block(node.body)
                except _ContinueLoop:
                    continue
                except _BreakLoop:
                    break
        elif isinstance(node, Match):
            yield from self.generator_block(self.match_branch(node))
        elif isinstance(node, Try):
            yield from self.generator_try(node)
        else:
            self.visit(node)

    def check_function_type(self, function, parameter, expected, value):
        return _check_function_type(
            function.name, parameter, expected, value, self.resolve_annotation, self.runtime.variables.type_arguments,
        )
