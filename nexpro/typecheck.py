"""Gradual checking of annotated NexPro code, using the resolved module graph."""

from dataclasses import dataclass, field
from inspect import signature

from nexpro import ast
from nexpro.errors import SourceError
from nexpro.libraries import MODULES
from nexpro.standard import RECORD_FIELD_TYPES


class TypeDiagnostic(SourceError):
    stage = "Type"


@dataclass(eq=False)
class Declaration:
    node: object
    module: object

    @property
    def name(self):
        return self.node.name


@dataclass
class ModuleTypes:
    statements: list
    exports: object = None
    declarations: dict = field(default_factory=dict)
    aliases: dict = field(default_factory=dict)
    globals: dict = field(default_factory=dict)
    constants: set = field(default_factory=set)

    def visible(self, name):
        return self.declarations.get(name) if self.exports is None or name in self.exports else None


@dataclass
class Flow:
    values: dict = field(default_factory=dict)
    declared: dict = field(default_factory=dict)
    constants: set = field(default_factory=set)

    def fork(self):
        return Flow(self.values.copy(), self.declared.copy(), self.constants.copy())


@dataclass(frozen=True)
class TypeObject:
    declaration: Declaration


def alternatives(kind):
    return kind[1] if isinstance(kind, tuple) and kind[0] == "union" else (kind,)


def union(types):
    kinds = list(dict.fromkeys(kind for original in types for kind in alternatives(original)))
    if not kinds or None in kinds:
        return None
    return kinds[0] if len(kinds) == 1 else ("union", tuple(kinds))


def without_null(kind):
    return union(item for item in alternatives(kind) if item != "null")


def display(kind):
    if kind is None:
        return "unknown"
    if isinstance(kind, Declaration):
        return kind.name
    if isinstance(kind, TypeObject):
        return f"enum {kind.declaration.name}"
    if not isinstance(kind, tuple):
        return kind
    form, arguments = kind
    if form == "union":
        return " | ".join(map(display, arguments))
    if form == "variable":
        return arguments[0]
    return f"{form}[{', '.join(map(display, arguments))}]"


def nominal_base(declaration):
    name = declaration.node.parent
    if not name:
        return None
    alias, _, member = name.rpartition(".")
    if not alias:
        return declaration.module.declarations.get(member)
    module = declaration.module.aliases.get(alias)
    return module.visible(member) if isinstance(module, ModuleTypes) else None


def implements(declaration, interface):
    seen = set()
    while isinstance(declaration, Declaration) and isinstance(declaration.node, ast.Class) and declaration not in seen:
        seen.add(declaration)
        if declaration is interface:
            return True
        for name in declaration.node.interfaces:
            alias, _, member = name.rpartition(".")
            module = declaration.module.aliases.get(alias) if alias else declaration.module
            if isinstance(module, ModuleTypes):
                resolved = module.visible(member) if alias else module.declarations.get(member)
                if resolved is interface:
                    return True
        declaration = nominal_base(declaration)
    return False


def compatible(actual, expected):
    if actual is None or expected is None or actual == expected:
        return True
    if isinstance(actual, tuple) and actual[0] == "union":
        return all(compatible(item, expected) for item in actual[1])
    if isinstance(expected, tuple) and expected[0] == "union":
        return any(compatible(actual, item) for item in expected[1])
    if isinstance(actual, Declaration) and isinstance(expected, Declaration):
        return implements(actual, expected)
    if isinstance(actual, Declaration):
        category = {ast.Record: "record", ast.Class: "object", ast.Enum: "enum_value"}.get(type(actual.node))
        return category == expected
    if isinstance(expected, tuple) and expected[0] in ("list", "dictionary"):
        if actual == expected[0]:
            return True
        return (isinstance(actual, tuple) and actual[0] == expected[0]
                and all(compatible(a, b) for a, b in zip(actual[1], expected[1])))
    if isinstance(actual, tuple) and actual[0] in ("list", "dictionary", "array"):
        return actual[0] == expected
    return False


def substitute(kind, bindings):
    if not isinstance(kind, tuple):
        return kind
    tag, arguments = kind
    if tag == "variable":
        return bindings.get(arguments[0])
    values = tuple(substitute(item, bindings) for item in arguments)
    return union(values) if tag == "union" else (tag, values)


def bind(actual, expected, bindings):
    if actual is None or expected is None:
        return True
    if isinstance(expected, tuple) and expected[0] == "variable":
        name = expected[1][0]
        if name in bindings:
            return compatible(actual, bindings[name]) and compatible(bindings[name], actual)
        bindings[name] = actual
        return True
    if isinstance(actual, tuple) and actual[0] == "union":
        return all(bind(item, expected, bindings) for item in actual[1])
    if isinstance(expected, tuple) and expected[0] == "union":
        for option in sorted(expected[1], key=lambda item: item != "null"):
            trial = bindings.copy()
            if bind(actual, option, trial):
                bindings.update(trial)
                return True
        return False
    if isinstance(expected, tuple) and expected[0] in ("list", "dictionary"):
        if actual == expected[0]:
            return True
        return (isinstance(actual, tuple) and actual[0] == expected[0]
                and all(bind(a, b, bindings) for a, b in zip(actual[1], expected[1])))
    return compatible(actual, expected)


_STANDARD_RETURNS = {
    "std/events": {"new": "event_emitter", "on": "integer", "off": "boolean", "emit": "list"},
    "std/binary": {"buffer": "byte_buffer", "view": "byte_view", "bytes": ("list", ("integer",))},
    "std/locale": {"number": "string", "date": "string", "list": "string"},
    "std/reflect": {"describe": "dictionary"},
    "std/session": {"store": "session_store", "create": "dictionary",
                    "verify_csrf": "boolean", "hash_password": "string", "verify_password": "boolean"},
    "std/upload": {"info": "dictionary", "save": "integer"},
    "std/test": {"stub": "function", "calls": "list"},
    "std/css": {"rule": "css_rule", "stylesheet": "string", "media": "css_rule",
                "supports": "css_rule", "frame": "css_rule", "keyframes": "css_rule"},
    "std/html": {"element": "html_node", "fragment": "html_node", "table": "html_node",
                 "document": "string", "render": "string", "escape": "string", "unescape": "string",
                 "asset": "string", "encode_component": "string", "image_sources": ("list", ("string",))},
    "std/forms": {"validate": "dictionary"},
    "std/dom": {"on": "dictionary", "action": "dictionary", "request_json": "dictionary", "runtime": "string"},
    "std/media": {"element": "html_node"},
    "std/net": {"parse_url": "dictionary", "encode_url": "string", "request": "dictionary",
                "connect": "socket", "listen": "socket", "accept": "socket", "port": "integer"},
    "std/task": {"pool": "worker_pool", "start": "task", "cancel": "boolean",
                 "cancelled": "boolean", "channel": "channel", "after": "task", "all": "list",
                 "race": "dictionary", "receive_socket": "task", "http": "task"},
    "std/sync": {"lock": "lock"},
    "std/ndbc": {"connect": "database", "pool": "database_pool", "acquire": "database_lease",
                 "query": "database_cursor", "columns": ("list", ("string",))},
    "std/vision": {"detect_faces": ("list", (("dictionary", ("string", "integer")),))},
    "std/system": {"args": ("list", ("string",))},
    "std/time": {"local_time": "time", "local_datetime": "datetime", "zone": "datetime",
                 "duration": "duration", "add_duration": "datetime", "format": "string"},
    "std/decimal": {"parse": "decimal", "round": "decimal", "format": "string"},
    "std/date": {"parse": "date", "add_days": "date", "days_between": "integer"},
    "std/text": {"builder": "text_builder", "append": "text_builder", "build": "string", "parse_int": ("union", ("integer", "null")), "parse_float": ("union", ("float", "null"))},
    "std/json": {"stringify": "string", "pretty": "string"}, "std/csv": {"stringify": "string"},
}
_BUILTIN_RETURNS = {"int": "integer", "float": "float", "len": "integer", "type_of": "string",
                    "input": "string", "trim": "string", "lower": "string", "upper": "string"}


class Checker:
    def __init__(self, program):
        self.errors = []
        self.locations = set()
        self.module = None
        self.return_type = None
        self.location = ("<input>", 1)
        self.modules = {
            path: ModuleTypes(body, program.module_exports.get(path))
            for path, body in program.modules.items()
        }
        self.entry = ModuleTypes(program.statements)
        for module in (self.entry, *self.modules.values()):
            for node in module.statements:
                if isinstance(node, ast.Module):
                    module.aliases[node.alias] = self.modules.get(node.path, node.path)
                elif isinstance(node, ast.Let):
                    module.globals[node.name] = node.annotation
                    if node.constant:
                        module.constants.add(node.name)
                elif isinstance(node, (ast.Function, ast.Class, ast.Interface, ast.Enum)):
                    module.declarations[node.name] = Declaration(node, module)

    def report(self, message, node=None):
        filename, line = (getattr(node, "location", None) or self.location)
        column = getattr(node, "column", 1)
        key = filename, line, column, message
        if key not in self.locations:
            self.locations.add(key)
            self.errors.append(TypeDiagnostic(message, line, column, filename))

    def annotation(self, value, module=None):
        if module is None:
            module = self.module
        if value is None:
            return None
        if isinstance(value, tuple):
            kind, arguments, nullable = value
            if kind == "variable":
                result = kind, arguments
            else:
                args = tuple(self.annotation(item, module) for item in arguments)
                result = union(args) if kind == "union" else (kind, args)
            return union((result, "null")) if nullable else result
        base = value.removesuffix("?")
        if base in RECORD_FIELD_TYPES:
            result = base
        else:
            alias, _, name = base.rpartition(".")
            if alias:
                source = module.aliases.get(alias)
                result = source.visible(name) if isinstance(source, ModuleTypes) else None
            else:
                result = module.declarations.get(name)
            if not isinstance(result, Declaration) or not isinstance(result.node, (ast.Record, ast.Class, ast.Interface, ast.Enum)):
                self.report(f"Unknown type '{base}'")
                result = None
        return union((result, "null")) if value.endswith("?") else result

    def require(self, actual, expected, label, node=None):
        if not compatible(actual, expected):
            self.report(f"{label} expects {display(expected)}, got {display(actual)}", node)

    def run(self):
        for module in (*self.modules.values(), self.entry):
            self.module = module
            self.block(module.statements, Flow())
        return sorted(self.errors, key=lambda error: (error.filename, error.line, error.message))

    def block(self, statements, flow):
        for statement in statements:
            self.location = statement.location or self.location
            if not self.statement(statement, flow):
                return False
        return True

    def callable_body(self, node, outer, owner=None):
        previous = self.return_type
        self.location = node.location or self.location
        self.return_type = None if node.generator else self.annotation(node.return_type)
        flow = outer.fork()
        flow.declared = {}
        flow.constants = set()
        for name in node.parameters:
            declared = self.annotation(node.parameter_types.get(name))
            flow.values[name] = declared
            if declared is not None:
                flow.declared[name] = declared
        if owner is not None and node.parameters:
            flow.values[node.parameters[0]] = owner
        for name, value in zip(node.parameters[len(node.parameters) - len(node.defaults):], node.defaults):
            self.require(self.expression(value, flow), flow.declared.get(name), f"Default for '{name}'", node)
        if node.variadic:
            flow.values[node.variadic] = "list"
        if node.keyword_rest:
            flow.values[node.keyword_rest] = "dictionary"
        try:
            if self.block(node.body, flow):
                self.require("null", self.return_type, f"Implicit return from '{node.name}'", node)
        finally:
            self.return_type = previous

    def method(self, owner, name):
        seen = set()
        while isinstance(owner, Declaration) and owner not in seen:
            seen.add(owner)
            if isinstance(owner.node, ast.Interface):
                signature = owner.node.signatures.get(name)
                if signature is not None:
                    params, result = signature
                    return owner.module, tuple(key for key, _ in params), dict(params), result, 0, None, None, ()
                return None
            if not isinstance(owner.node, ast.Class):
                return None
            for method in owner.node.methods:
                if method.name == name and not method.static:
                    return self.signature(method, owner.module, method=True)
            owner = nominal_base(owner)
        return None

    @staticmethod
    def signature(node, module, method=False):
        params = node.parameters[1:] if method else node.parameters
        if isinstance(node, ast.Record):
            return module, params, node.field_types, node.name, len(node.defaults), None, None, ()
        return (module, params, node.parameter_types, node.return_type, len(node.defaults),
                node.variadic, node.keyword_rest, node.type_parameters)

    def check_class(self, node, flow):
        owner = self.module.declarations[node.name]
        interfaces = {}
        current = owner
        seen = set()
        while isinstance(current, Declaration) and isinstance(current.node, ast.Class) and current not in seen:
            seen.add(current)
            for name in current.node.interfaces:
                interface = self.annotation(name, current.module)
                if isinstance(interface, Declaration) and isinstance(interface.node, ast.Interface):
                    interfaces[interface] = None
            current = nominal_base(current)
        for interface in interfaces:
            for name, (params, result) in interface.node.signatures.items():
                value = self.method(owner, name)
                if value is None:
                    continue
                module, names, types, returns, _, variadic, keyword_rest, type_parameters = value
                expected = tuple((key, self.annotation(kind, interface.module)) for key, kind in params)
                actual = tuple((key, self.annotation(types.get(key), module)) for key in names)
                expected_return = self.annotation(result, interface.module)
                actual_return = self.annotation(returns, module)
                if (variadic or keyword_rest or type_parameters or not self.same_signature(expected, actual)
                        or not self.same_type(expected_return, actual_return)):
                    self.report(f"Method '{node.name}.{name}' does not match interface '{interface.name}'", node)
        for method in node.methods:
            self.callable_body(method, flow, None if method.static else owner)

    @staticmethod
    def same_type(a, b):
        if a is None or b is None:
            return False
        if isinstance(a, tuple) and isinstance(b, tuple) and a[0] == b[0]:
            if a[0] == "union":
                return len(a[1]) == len(b[1]) and all(any(Checker.same_type(x, y) for y in b[1]) for x in a[1])
            if a[0] != "variable":
                return len(a[1]) == len(b[1]) and all(Checker.same_type(x, y) for x, y in zip(a[1], b[1]))
        return a == b

    @classmethod
    def same_signature(cls, expected, actual):
        return len(expected) == len(actual) and all(
            key == supplied and cls.same_type(kind, received)
            for (key, kind), (supplied, received) in zip(expected, actual)
        )

    def check_writes(self, names, flow, node):
        for name in names:
            if name in flow.constants:
                self.report(f"Constant '{name}' cannot be reassigned", node)

    def standard_call(self, source, node):
        function = MODULES.get(source, {}).get(node.name)
        if function is None:
            self.report(f"Module '{node.namespace}' does not export '{node.name}'", node)
            return
        if node.named_arguments:
            self.report(f"Built-in function '{node.name}' accepts only positional arguments", node)
            return
        if any(isinstance(item, ast.Spread) for item in node.arguments):
            return
        if source == "std/record" and node.name == "from_dict":
            if len(node.arguments) != 2:
                self.report("Call to 'from_dict' expects two arguments", node)
            return
        try:
            parameters = signature(function)
        except (TypeError, ValueError):
            return
        try:
            parameters.bind(*([None] * len(node.arguments)))
        except TypeError as error:
            self.report(f"Invalid call to '{node.name}': {error}", node)

    def statement(self, node, flow):
        if isinstance(node, ast.Let):
            expected = self.annotation(node.annotation)
            actual = self.expression(node.value, flow)
            if node.name in flow.declared and not self.same_type(flow.declared[node.name], expected):
                self.report(f"Variable '{node.name}' already has an annotation", node)
            self.require(actual, expected, f"Variable '{node.name}'", node)
            if node.name in flow.constants:
                self.report(f"Constant '{node.name}' cannot be redeclared", node)
            if node.constant:
                flow.constants.add(node.name)
            flow.declared[node.name] = expected
            flow.values[node.name] = actual if expected == "array" and self.index_type(actual) is not None else expected
        elif isinstance(node, ast.Assign):
            name = node.variable.name
            if name in flow.constants:
                self.report(f"Constant '{name}' cannot be reassigned", node)
            actual = self.expression(node.value, flow)
            self.require(actual, flow.declared.get(name), f"Variable '{name}'", node)
            declared = flow.declared.get(name)
            flow.values[name] = actual if declared in (None, "array") else declared
        elif isinstance(node, ast.GlobalAssign):
            if node.name in self.module.constants:
                self.report(f"Constant '{node.name}' cannot be reassigned", node)
            actual = self.expression(node.value, flow)
            self.require(actual, self.annotation(self.module.globals.get(node.name)), f"Global '{node.name}'", node)
        elif isinstance(node, ast.SetItem):
            expected = self.expression(node.target, flow)
            self.require(self.expression(node.value, flow), expected, "Assignment", node)
        elif isinstance(node, ast.Class):
            self.check_class(node, flow)
        elif isinstance(node, ast.Record):
            for annotation in node.field_types.values():
                self.annotation(annotation)
        elif isinstance(node, ast.Function):
            self.callable_body(node, flow)
        elif isinstance(node, ast.Interface):
            for params, result in node.signatures.values():
                for _, kind in params:
                    self.annotation(kind)
                self.annotation(result)
        elif isinstance(node, ast.Return):
            self.require(self.expression(node.value, flow), self.return_type, "Return value", node)
            return False
        elif isinstance(node, (ast.Throw, ast.Rethrow)):
            if isinstance(node, ast.Throw):
                self.expression(node.message, flow)
                if node.code is not None:
                    self.expression(node.code, flow)
            return False
        elif isinstance(node, ast.If):
            self.expression(node.condition, flow)
            paths = []
            for sense, statements in ((True, node.then_body), (False, node.else_body or [])):
                branch = self.narrow(node.condition, flow, sense)
                if self.block(statements, branch):
                    paths.append(branch)
            return self.merge(flow, paths)
        elif isinstance(node, ast.Match):
            return self.match(node, flow)
        elif isinstance(node, ast.For):
            source = self.expression(node.iterable, flow)
            branch = flow.fork()
            self.check_writes((node.name,) if isinstance(node.name, str) else node.name, flow, node)
            if isinstance(node.name, str):
                kind = self.index_type(source, key=True) if isinstance(source, tuple) and source[0] == "dictionary" else self.index_type(source)
                self.require(kind, flow.declared.get(node.name), f"Loop variable '{node.name}'", node)
                branch.values[node.name] = kind
            else:
                branch.values.update(dict.fromkeys(node.name))
            if self.block(node.body, branch):
                self.merge(flow, [flow.fork(), branch])
        elif isinstance(node, ast.While):
            self.expression(node.condition, flow)
            branch = self.narrow(node.condition, flow, True)
            if self.block(node.body, branch):
                self.merge(flow, [flow.fork(), branch])
        elif isinstance(node, ast.Try):
            paths = []
            body = flow.fork()
            if self.block(node.body, body):
                paths.append(body)
            for _, name, structured, statements in node.handlers:
                self.check_writes((name,), flow, node)
                branch = flow.fork()
                branch.values[name] = "dictionary" if structured else "string"
                if self.block(statements, branch):
                    paths.append(branch)
            alive = self.merge(flow, paths)
            if node.cleanup is not None:
                alive = self.block(node.cleanup, flow) and alive
            return alive
        elif isinstance(node, ast.Destructure):
            self.check_writes(node.names, flow, node)
            self.expression(node.value, flow)
            for name in node.names:
                flow.values[name] = flow.declared.get(name)
        elif isinstance(node, (ast.Say, ast.Yield)):
            self.expression(node.expression if isinstance(node, ast.Say) else node.value, flow)
        elif isinstance(node, ast.Assert):
            self.expression(node.condition, flow)
            flow.values.update(self.narrow(node.condition, flow, True).values)
        elif isinstance(node, ast.Call):
            self.expression(node, flow)
        return True

    @staticmethod
    def merge(flow, paths):
        if not paths:
            return False
        names = set.intersection(*(set(path.values) for path in paths))
        flow.constants.update(set.intersection(*(path.constants for path in paths)))
        for name in names:
            flow.values[name] = union(path.values[name] for path in paths)
            declarations = [path.declared.get(name) for path in paths]
            if declarations[0] is not None and all(item == declarations[0] for item in declarations[1:]):
                flow.declared[name] = declarations[0]
        return True

    def narrow(self, condition, flow, sense):
        if isinstance(condition, ast.Unary) and condition.operator == "not":
            return self.narrow(condition.operand, flow, not sense)
        if isinstance(condition, ast.Logical) and ((condition.operator == "and" and sense) or (condition.operator == "or" and not sense)):
            return self.narrow(condition.right, self.narrow(condition.left, flow, sense), sense)
        branch = flow.fork()
        if isinstance(condition, ast.Binary) and condition.operator in ("==", "!="):
            first, second = condition.left, condition.right
            if isinstance(first, ast.Null):
                first, second = second, first
            if isinstance(first, ast.Variable) and isinstance(second, ast.Null):
                nonnull = sense == (condition.operator == "!=")
                branch.values[first.name] = without_null(branch.values.get(first.name)) if nonnull else "null"
        return branch

    def enum_variant(self, expression, flow):
        if isinstance(expression, ast.Member):
            owner = self.expression(expression.sequence, flow)
            if isinstance(owner, TypeObject) and expression.name in owner.declaration.node.variants:
                return owner.declaration, expression.name
        return None

    def match(self, node, flow):
        subject = self.expression(node.subject, flow)
        pending = list(alternatives(subject))
        variants = {
            kind: set(kind.node.variants)
            for kind in pending if isinstance(kind, Declaration) and isinstance(kind.node, ast.Enum)
        }
        paths = []
        for mode, pattern, binding, body in node.cases:
            branch = flow.fork()
            if mode == "is":
                narrowed = self.annotation(pattern)
                pending = [kind for kind in pending if kind is None or not compatible(kind, narrowed)]
                for kind in variants:
                    if kind not in pending:
                        variants[kind].clear()
                if binding is not None:
                    self.check_writes((binding,), flow, node)
                    self.require(narrowed, flow.declared.get(binding), f"Match variable '{binding}'", node)
                    branch.values[binding] = narrowed
                if isinstance(node.subject, ast.Variable):
                    branch.values[node.subject.name] = narrowed
            else:
                value_type = self.expression(pattern, flow)
                variant = self.enum_variant(pattern, flow)
                if variant and variant[0] in variants:
                    left = variants[variant[0]]
                    left.discard(variant[1])
                    if not left:
                        pending = [kind for kind in pending if kind is not variant[0]]
                if isinstance(pattern, ast.Null):
                    pending = [kind for kind in pending if kind != "null"]
                if value_type is not None and isinstance(node.subject, ast.Variable):
                    branch.values[node.subject.name] = value_type
            if self.block(body, branch):
                paths.append(branch)
        if node.otherwise:
            branch = flow.fork()
            if isinstance(node.subject, ast.Variable):
                branch.values[node.subject.name] = union(pending)
            if self.block(node.otherwise, branch):
                paths.append(branch)
        elif pending:
            missing = [f"{kind.name}.{name}" for kind, names in variants.items() for name in sorted(names)]
            if variants:
                missing.extend(display(kind) for kind in pending if kind not in variants and kind is not None)
            if missing:
                self.report("Non-exhaustive enum match; missing " + ", ".join(missing), node)
            paths.append(flow.fork())
        return self.merge(flow, paths)

    @staticmethod
    def index_type(value, key=False):
        if isinstance(value, tuple) and value[0] in ("list", "dictionary", "array"):
            return value[1][1 if value[0] == "dictionary" and not key else 0]
        if value == "string" and not key:
            return "string"
        return None

    def member(self, owner, name, node):
        if isinstance(owner, TypeObject):
            if name not in owner.declaration.node.variants:
                self.report(f"Enum '{owner.declaration.name}' has no variant '{name}'", node)
                return None
            return owner.declaration
        if isinstance(owner, Declaration) and isinstance(owner.node, ast.Record):
            if name not in owner.node.parameters:
                self.report(f"Record '{owner.name}' has no field '{name}'", node)
                return None
            return self.annotation(owner.node.field_types.get(name), owner.module)
        return None

    def access(self, node, flow):
        optional = isinstance(node, (ast.OptionalMember, ast.OptionalIndex))
        member = isinstance(node, (ast.Member, ast.OptionalMember))
        if member and isinstance(node.sequence, ast.Variable) and node.sequence.name in self.module.aliases:
            source = self.module.aliases[node.sequence.name]
            if isinstance(source, ModuleTypes):
                declaration = source.visible(node.name)
                if declaration and isinstance(declaration.node, ast.Enum):
                    return TypeObject(declaration)
                if declaration is None and source.exports is not None:
                    self.report(f"Module '{node.sequence.name}' does not export '{node.name}'", node)
            return None
        owner = self.expression(node.sequence, flow)
        nullable = owner is not None and "null" in alternatives(owner)
        if nullable and not optional:
            self.report("Nullable value needs a guard or optional access", node)
        variants = [kind for kind in alternatives(owner) if kind != "null"]
        if member:
            result = union(self.member(kind, node.name, node) for kind in variants)
        else:
            index = self.expression(node.index, flow)
            for kind in variants:
                if isinstance(kind, tuple) and kind[0] == "dictionary":
                    self.require(index, self.index_type(kind, key=True), "Dictionary key", node)
            result = union(self.index_type(kind) for kind in variants)
        if optional:
            return union((result, "null")) if result is not None else ("null" if not variants else None)
        return result

    def call(self, node, flow):
        sig = None
        result = None
        owner = self.expression(node.receiver, flow) if node.receiver is not None else None
        if node.namespace is not None:
            source = self.module.aliases.get(node.namespace)
            if isinstance(source, ModuleTypes):
                declaration = source.visible(node.name)
                if declaration and isinstance(declaration.node, (ast.Function, ast.Class)):
                    sig, result = self.declaration_call(declaration)
                elif declaration is None and source.exports is not None:
                    self.report(f"Module '{node.namespace}' does not export '{node.name}'", node)
            elif isinstance(source, str):
                self.standard_call(source, node)
                result = _STANDARD_RETURNS.get(source, {}).get(node.name)
                if source == "std/array":
                    size = {"new": 1, "matrix": 3}.get(node.name)
                    if size is not None:
                        supplied = (node.arguments[size] if len(node.arguments) > size else
                                    next((value for key, value in node.named_arguments if key == "item_type"), None))
                        item = supplied.value if isinstance(supplied, ast.String) and supplied.value in RECORD_FIELD_TYPES else None
                        row = ("array", (item,)) if item is not None else "array"
                        result = ("array", (row,)) if node.name == "matrix" else row
                    elif node.name == "read_only":
                        result = "array"
                    elif node.name == "to_list":
                        result = "list"
                if source == "std/record" and node.name == "from_dict" and node.arguments and isinstance(node.arguments[0], ast.String):
                    name = node.arguments[0].value
                    alias, _, key = name.rpartition(".")
                    original = self.module.aliases.get(alias)
                    declaration = original.visible(key) if isinstance(original, ModuleTypes) else self.module.declarations.get(key)
                    if declaration is not None and isinstance(declaration.node, ast.Record):
                        result = declaration
            else:
                owner = flow.values.get(node.namespace)
                if owner is None:
                    klass = self.module.declarations.get(node.namespace)
                    seen = set()
                    while isinstance(klass, Declaration) and isinstance(klass.node, ast.Class) and klass not in seen:
                        seen.add(klass)
                        method = next((m for m in klass.node.methods if m.static and m.name == node.name), None)
                        if method is not None:
                            sig = self.signature(method, klass.module)
                            break
                        klass = nominal_base(klass)
        elif node.receiver is None:
            declaration = self.module.declarations.get(node.name)
            if declaration is not None and isinstance(declaration.node, (ast.Class, ast.Function)):
                sig, result = self.declaration_call(declaration)
            else:
                result = _BUILTIN_RETURNS.get(node.name)
        if owner is not None:
            if "null" in alternatives(owner):
                self.report("Nullable value needs a guard before a method call", node)
                owner = without_null(owner)
            sig = self.method(owner, node.name)
        arguments = [
            self.expression(item.value if isinstance(item, ast.Spread) else item, flow) for item in node.arguments
        ]
        named = [(key, self.expression(value, flow)) for key, value in node.named_arguments]
        if sig is None:
            collection_api = (node.namespace is None and node.name == "append" and
                              node.name not in self.module.declarations and node.name not in flow.values)
            collection_api = collection_api or (node.namespace is not None and
                self.module.aliases.get(node.namespace) == "std/list" and node.name == "insert")
            if collection_api and len(node.arguments) == (2 if node.name == "append" else 3):
                item = node.arguments[0]
                if isinstance(item, ast.Variable):
                    declared = flow.declared.get(item.name)
                    self.require(arguments[-1], self.index_type(declared), "Collection item", node)
            return result
        module, names, annotations, returns, defaults, variadic, keyword_rest, _ = sig
        if any(isinstance(item, ast.Spread) for item in node.arguments) or any(key is None for key, _ in named):
            return result if result is not None else substitute(self.annotation(returns, module), {})
        supplied = dict(zip(names, arguments))
        if len(arguments) > len(names) and not variadic:
            self.report(f"Call to '{node.name}' has too many positional arguments", node)
        for name, value in named:
            if name not in names:
                if not keyword_rest:
                    self.report(f"'{node.name}' has no parameter '{name}'", node)
            elif name in supplied:
                self.report(f"Call to '{node.name}' supplies '{name}' more than once", node)
            else:
                supplied[name] = value
        for name in names[:len(names) - defaults]:
            if name not in supplied:
                self.report(f"Call to '{node.name}' is missing '{name}'", node)
        bindings = {}
        for name in names:
            if name not in supplied:
                continue
            actual = supplied[name]
            expected = self.annotation(annotations.get(name), module)
            trial = bindings.copy()
            if not bind(actual, expected, trial):
                shown = substitute(expected, bindings)
                self.report(f"Argument '{name}' of '{node.name}' expects {display(shown if shown is not None else expected)}, got {display(actual)}", node)
            else:
                bindings = trial
        return result if result is not None else substitute(self.annotation(returns, module), bindings)

    def declaration_call(self, declaration):
        node = declaration.node
        if isinstance(node, ast.Class):
            return self.method(declaration, "init"), declaration
        return self.signature(node, declaration.module), declaration if isinstance(node, ast.Record) else None

    def expression(self, node, flow):
        if isinstance(node, ast.Null):
            return "null"
        if isinstance(node, ast.Boolean):
            return "boolean"
        if isinstance(node, ast.Number):
            return "integer" if type(node.value) is int else "float"
        if isinstance(node, ast.String):
            return "string"
        if isinstance(node, ast.Interpolation):
            for part in node.parts:
                if not isinstance(part, str):
                    self.expression(part, flow)
            return "string"
        if isinstance(node, ast.Variable):
            if node.name in flow.values:
                return flow.values[node.name]
            declaration = self.module.declarations.get(node.name)
            if declaration and isinstance(declaration.node, ast.Enum):
                return TypeObject(declaration)
            return None
        if isinstance(node, ast.Call):
            return self.call(node, flow)
        if isinstance(node, (ast.Member, ast.OptionalMember, ast.Index, ast.OptionalIndex)):
            return self.access(node, flow)
        if isinstance(node, ast.Coalesce):
            left = self.expression(node.left, flow)
            if isinstance(node.left, ast.Index):
                owner = self.expression(node.left.sequence, flow)
                if owner == "dictionary" or isinstance(owner, tuple) and owner[0] == "dictionary":
                    left = union((left, "null"))
            right = self.expression(node.right, self.narrow(
                ast.Binary(node.left, "==", ast.Null()), flow, True))
            if left is None:
                return None
            return union((*[kind for kind in alternatives(left) if kind != "null"], right)) if "null" in alternatives(left) else left
        if isinstance(node, ast.Logical):
            self.expression(node.left, flow)
            self.expression(node.right, self.narrow(node.left, flow, node.operator == "and"))
            return "boolean"
        if isinstance(node, ast.Unary):
            value = self.expression(node.operand, flow)
            return "boolean" if node.operator == "not" else value
        if isinstance(node, ast.Binary):
            left, right = self.expression(node.left, flow), self.expression(node.right, flow)
            if node.operator in ("==", "!=", "<", "<=", ">", ">="):
                return "boolean"
            if left is None or right is None:
                return None
            if "decimal" in (left, right):
                if left in ("decimal", "integer") and right in ("decimal", "integer") and node.operator in ("+", "-", "*", "/"):
                    return "decimal"
                self.report(f"Decimal arithmetic requires decimal or integer operands, got {display(left)} and {display(right)}", node)
                return None
            if left in ("integer", "float") and right in ("integer", "float"):
                return "float" if "float" in (left, right) or node.operator in ("/", "**") else "integer"
            if left == right == "string" and node.operator == "+":
                return "string"
            return None
        if isinstance(node, ast.ListComprehension):
            source = self.expression(node.iterable, flow)
            branch = flow.fork()
            if isinstance(node.name, str):
                branch.values[node.name] = self.index_type(source)
            else:
                branch.values.update(dict.fromkeys(node.name))
            if node.condition is not None:
                self.expression(node.condition, branch)
                branch = self.narrow(node.condition, branch, True)
            result = self.expression(node.item, branch)
            if isinstance(node, ast.DictionaryComprehension):
                return "dictionary", (self.expression(node.key, branch), result)
            return "list", (result,)
        if isinstance(node, ast.ListLiteral):
            return "list", (union(self.expression(item, flow) for item in node.elements),)
        if isinstance(node, ast.Dictionary):
            pairs = [(self.expression(key, flow), self.expression(value, flow)) for key, value in node.entries]
            return "dictionary", (union(key for key, _ in pairs), union(value for _, value in pairs))
        if isinstance(node, ast.TupleLiteral):
            for item in node.elements:
                self.expression(item, flow)
            return "tuple"
        if isinstance(node, ast.Lambda):
            branch = flow.fork()
            branch.values.update(dict.fromkeys(node.parameters))
            self.expression(node.body, branch)
            return "function"
        if isinstance(node, ast.Slice):
            for part in (node.start, node.stop, node.step):
                if part is not None:
                    self.expression(part, flow)
        return None


def check_program(program):
    return Checker(program).run()
