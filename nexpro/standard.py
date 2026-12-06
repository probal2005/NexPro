"""Standard modules available to the interpreter and generated Python."""

import csv
import heapq
import json
import math
import operator
import re
import statistics
import sys
from collections import deque
from contextvars import ContextVar
from io import StringIO
from weakref import WeakValueDictionary
from threading import RLock
from calendar import monthrange
from datetime import date, datetime, time, timedelta, timezone
from functools import cmp_to_key
from itertools import islice
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from decimal import Context, Decimal, Inexact, ROUND_HALF_EVEN, ROUND_HALF_UP, localcontext


class _CodedError(ValueError):
    def __init__(self, code, message, details=None):
        super().__init__(message)
        self.code = code
        self.details = details


def _error_code(error):
    if isinstance(error, _CodedError):
        return error.code
    for error_type, code in (
        (ZeroDivisionError, "division_by_zero"), (ArithmeticError, "arithmetic_error"),
        (TypeError, "invalid_type"), (KeyError, "missing_key"),
        (IndexError, "invalid_index"), (EOFError, "end_of_input"),
        (RecursionError, "recursion_limit"),
    ):
        if isinstance(error, error_type):
            return code
    return "runtime_error"


_ERROR_ALIASES = {
    "ZeroDivisionError": ("division_by_zero",),
    "ArithmeticError": ("division_by_zero", "arithmetic_error", "decimal_inexact"),
    "TypeError": ("invalid_type", "function_parameter_type", "function_return_type", "record_field_type"),
    "KeyError": ("missing_key",),
    "IndexError": ("invalid_index",),
    "EOFError": ("end_of_input",),
    "RecursionError": ("recursion_limit",),
}


def _exception_matches(code, selector):
    return selector is None or code == selector or code in _ERROR_ALIASES.get(selector, ())


def _error_record(code, message, location, details=None):
    function, filename, line = location or (None, None, None)
    record = {"code": code, "message": message, "file": filename, "line": line, "function": function}
    if details is not None:
        record["details"] = details
    return record


_TYPE_NAMES = {
    type(None): "null", bool: "boolean", int: "integer", float: "float",
    str: "string", list: "list", dict: "dictionary", tuple: "tuple", set: "set", Decimal: "decimal", date: "date",
    datetime: "datetime", time: "time", timedelta: "duration",
}
RECORD_FIELD_TYPES = frozenset((*_TYPE_NAMES.values(), "queue", "linked_list", "record", "iterator", "heap", "deque", "exception", "object", "class", "interface", "numeric_array", "dataframe", "model", "array", "text_builder",
                               "file", "binary_file", "worker_pool", "task", "channel", "lock", "socket",
                               "database", "database_pool", "database_lease", "database_cursor", "html_node", "css_rule", "session_store", "upload", "event_emitter", "byte_buffer", "byte_view"))


def _type_of(value):
    kind = type(value)
    return _TYPE_NAMES.get(kind, getattr(kind, "_nexpro_type", kind.__name__))


class _FunctionValue:
    _nexpro_type = "function"

    def __init__(self, name, invoke):
        self.name = name
        self.invoke = invoke
        self.lexical = False

    def __call__(self, *arguments):
        return self.invoke(arguments, {})

    def __repr__(self):
        return f"<function {self.name}>"


class _Iterator:
    _nexpro_type = "iterator"

    def __init__(self, source):
        self.source = iter(source)

    def __iter__(self):
        return self

    def __next__(self):
        return next(self.source)

    def close(self):
        close = getattr(self.source, "close", None)
        self.source = iter(())
        if close is not None:
            close()


def _iter_close(iterator):
    if not isinstance(iterator, _Iterator):
        raise TypeError("Expected a NexPro iterator.")
    iterator.close()


def _iter_next(iterator):
    if not isinstance(iterator, _Iterator):
        raise TypeError("Expected a NexPro iterator.")
    try:
        return {"done": False, "value": next(iterator)}
    except StopIteration:
        return {"done": True, "value": None}


class _Heap:
    _nexpro_type = "heap"

    def __init__(self, values):
        self.values = list(values)
        heapq.heapify(self.values)


def _heap_push(heap, value):
    if not isinstance(heap, _Heap):
        raise TypeError("Expected a heap.")
    candidate = heap.values.copy()
    heapq.heappush(candidate, value)
    heap.values = candidate


def _heap_pop(heap):
    if not isinstance(heap, _Heap):
        raise TypeError("Expected a heap.")
    candidate = heap.values.copy()
    value = heapq.heappop(candidate)
    heap.values = candidate
    return value


class _Deque(deque):
    _nexpro_type = "deque"


def _deque_operation(queue, operation, *arguments):
    if not isinstance(queue, _Deque):
        raise TypeError("Expected a deque.")
    return getattr(queue, operation)(*arguments)


def _default_lookup(mapping, key, default):
    return _as_dict(mapping).get(key, default)


_METHOD_CONTEXT = ContextVar("nexpro_method", default=None)


class _EnumCase:
    _nexpro_type = "enum_value"

    def __init__(self, enum, name):
        self.enum = enum
        self.name = name

    def __repr__(self):
        return f"{self.enum.name}.{self.name}"


class _Enum:
    _nexpro_type = "enum"

    def __init__(self, name, variants):
        self.name = name
        self.variants = {variant: _EnumCase(self, variant) for variant in variants}

    def read(self, name):
        if name not in self.variants:
            raise KeyError(f"Enum '{self.name}' has no variant '{name}'")
        return self.variants[name]

    def contains(self, instance):
        return isinstance(instance, _EnumCase) and instance.enum is self


def _identity_union(identities):
    members = frozenset(member for identity in identities for member in
                        (identity[1] if isinstance(identity, tuple) and identity[0] == "union" else (identity,)))
    return next(iter(members)) if len(members) == 1 else ("union", members)


def _type_identity(annotation, resolve):
    if isinstance(annotation, str):
        base = annotation.removesuffix("?")
        identity = base if base in RECORD_FIELD_TYPES else resolve(base)
        nullable = annotation.endswith("?")
    else:
        kind, args, nullable = annotation
        if kind == "variable":
            identity = kind, args
        else:
            identities = tuple(_type_identity(arg, resolve) for arg in args)
            identity = _identity_union(identities) if kind == "union" else (kind, identities)
    return _identity_union((identity, "null")) if nullable else identity


def _method_identity(signature, resolve):
    parameters, result = signature
    return tuple((name, _type_identity(annotation, resolve)) for name, annotation in parameters), _type_identity(result, resolve)


_COLLECTION_OWNERS = WeakValueDictionary()
_COLLECTION_LOCK = RLock()


def _structural_collection(annotation):
    if isinstance(annotation, str):
        return False
    kind, arguments, _ = annotation
    return kind in ("list", "dictionary") or (kind == "union" and any(map(_structural_collection, arguments)))


def _watch_collections(owner, annotation):
    if _structural_collection(annotation):
        with _COLLECTION_LOCK:
            _COLLECTION_OWNERS[id(owner)] = owner


def _contains_collection(value, target, annotation):
    if value is target:
        return _structural_collection(annotation)
    if not _structural_collection(annotation):
        return False
    kind, arguments, _ = annotation
    if kind == "union":
        return any(_contains_collection(value, target, part) for part in arguments)
    if kind == "list" and isinstance(value, list):
        return any(_contains_collection(item, target, arguments[0]) for item in value)
    if kind == "dictionary" and type(value) is dict:
        return any(_contains_collection(item, target, arguments[1]) for item in value.values())
    return False


def _change_collection(container, operation, *args):
    validators = []
    with _COLLECTION_LOCK:
        owners = list(_COLLECTION_OWNERS.values())
    for owner in owners:
        validators.extend(owner.collection_validators(container))
    if not validators:
        return operation(container, *args)
    candidate = container.copy()
    operation(candidate, *args)
    updates = [validate((container, candidate)) for validate in validators]
    result = operation(container, *args)
    for update in updates:
        if update is not None:
            update()
    return result


def _set_item(container, index, value):
    if type(container) in (list, dict):
        if isinstance(container, list) and isinstance(index, slice):
            value = list(value)
        _change_collection(container, operator.setitem, index, value)
    else:
        container[index] = value


def _list_append(items, value):
    return _change_collection(_as_list(items), list.append, value)


class _TypedScope(dict):
    def __init__(self, values=()):
        super().__init__(values)
        self.annotations = {}
        self.constants = set()
        self.type_arguments = {}

    def check_writable(self, name):
        if name in self.constants:
            raise _CodedError("constant_assignment", f"Constant '{name}' cannot be reassigned.")

    def declare(self, name, annotation, value, resolve, constant=False):
        self.check_writable(name)
        if name in self.annotations:
            previous, _ = self.annotations[name]
            if previous != annotation:
                raise _CodedError("variable_type", f"Variable '{name}' already has an annotation.")
        self.validate(name, value, annotation, resolve)
        self.bind_annotation(name, annotation, resolve)
        if constant:
            self.constants.add(name)
        super().__setitem__(name, value)

    def bind_annotation(self, name, annotation, resolve):
        self.annotations[name] = annotation, resolve
        _watch_collections(self, annotation)

    def collection_validators(self, target):
        for name, (annotation, resolve) in self.annotations.items():
            if name in self and _contains_collection(self[name], target, annotation):
                yield lambda mutation, name=name, annotation=annotation, resolve=resolve: self.validate(
                    name, self[name], annotation, resolve, mutation=mutation,
                )

    def validate(self, name, value, annotation, resolve, mutation=None):
        trial = dict(self.type_arguments)
        failure = _annotation_failure(annotation, value, resolve, name, trial, mutation)
        if failure:
            expected, actual, path = failure
            raise _CodedError("variable_type", f"Variable '{path}' expects {expected}, got {actual}",
                              {"variable": name, "path": path, "expected": expected, "actual": actual})
        if mutation is not None:
            return lambda: self.type_arguments.update(trial)
        self.type_arguments.update(trial)

    def __setitem__(self, name, value):
        self.check_writable(name)
        if name in self.annotations:
            self.validate(name, value, *self.annotations[name])
        super().__setitem__(name, value)

    def update(self, values):
        for name in values:
            self.check_writable(name)
        for name, value in values.items():
            if name in self.annotations:
                self.validate(name, value, *self.annotations[name])
        super().update(values)

    def clear(self):
        super().clear()
        self.annotations.clear()
        self.constants.clear()
        self.type_arguments.clear()
        with _COLLECTION_LOCK:
            _COLLECTION_OWNERS.pop(id(self), None)


class _Interface:
    _nexpro_type = "interface"

    def __init__(self, name, methods, signatures=None, resolve=None):
        self.name = name
        self.methods = frozenset(methods)
        self.signatures = signatures or {}
        self.resolve = resolve

    def contains(self, instance):
        return isinstance(instance, _Instance) and self in instance.kind.interfaces


class _Class(_FunctionValue):
    _nexpro_type = "class"

    def __init__(self, name, parent, methods, abstract, interfaces=()):
        if parent is not None and not isinstance(parent, _Class):
            raise TypeError("A base type must be a class.")
        super().__init__(name, self.construct)
        self.parent = parent
        self.static_methods = {key: value for key, value in methods.items() if getattr(value, "static", False)}
        self.methods = {key: value for key, value in methods.items() if key not in self.static_methods}
        inherited = set() if parent is None else parent.abstract
        if any(not isinstance(interface, _Interface) for interface in interfaces):
            raise TypeError("Implemented types must be interfaces.")
        inherited_interfaces = () if parent is None else parent.interfaces
        self.interfaces = set(interfaces).union(inherited_interfaces)
        missing = {name for interface in self.interfaces for name in interface.methods if self.method(name) is None}
        self.abstract = (inherited - self.methods.keys()) | set(abstract) | missing
        for interface in self.interfaces:
            for name, expected in interface.signatures.items():
                method = self.method(name)
                if method is None or name in self.abstract:
                    continue
                actual = getattr(method[1], "signature", None)
                if actual is None or actual() != _method_identity(expected, interface.resolve):
                    raise _CodedError("interface_signature", f"Method '{self.name}.{name}' does not match interface '{interface.name}'.")


    def method(self, name):
        if name in self.methods:
            return self, self.methods[name]
        if self.parent is not None:
            return self.parent.method(name)
        return None

    def read(self, name):
        if name.startswith("_"):
            raise _CodedError("private_member", f"Member '{name}' is private.")
        if name in self.static_methods:
            return self.static_methods[name]
        if self.parent is not None:
            return self.parent.read(name)
        raise KeyError(f"Class '{self.name}' has no static method '{name}'.")

    def construct(self, arguments, named):
        if self.abstract:
            missing = ", ".join(sorted(self.abstract))
            raise _CodedError("abstract_class", f"Class '{self.name}' requires methods: {missing}")
        instance = _Instance(self)
        constructor = self.method("init")
        if constructor is not None:
            instance.bind("init", constructor).invoke(arguments, named)
        elif arguments or named:
            raise TypeError(f"Class '{self.name}' has no constructor arguments.")
        return instance

    def contains(self, instance):
        if not isinstance(instance, _Instance):
            return False
        current = instance.kind
        while current is not None:
            if current is self:
                return True
            current = current.parent
        return False


class _Instance:
    _nexpro_type = "object"

    def __init__(self, kind):
        self.kind = kind
        self.fields = {}
        self.private_owners = {}

    def check_private(self, name, owner=None):
        if name.startswith("_"):
            context = _METHOD_CONTEXT.get()
            if context is None or context[0] is not self or (owner is not None and context[1] is not owner):
                raise _CodedError("private_member", f"Member '{name}' is private.")

    def bind(self, name, definition):
        owner, method = definition

        def invoke(arguments, named):
            self.check_private(name, owner)
            token = _METHOD_CONTEXT.set((self, owner))
            try:
                return method.invoke([self, *arguments], named)
            finally:
                _METHOD_CONTEXT.reset(token)

        return _FunctionValue(name, invoke)

    def read(self, name):
        method = self.kind.method(name)
        if method is not None:
            self.check_private(name, method[0])
            return self.bind(name, method)
        self.check_private(name, self.private_owners.get(name))
        if name not in self.fields:
            raise KeyError(f"Object of class '{self.kind.name}' has no field '{name}'")
        return self.fields[name]

    def write(self, name, value):
        self.check_private(name, self.private_owners.get(name))
        if self.kind.method(name) is not None:
            raise TypeError(f"Cannot replace method '{name}' with a field.")
        if name.startswith("_"):
            self.private_owners[name] = _METHOD_CONTEXT.get()[1]
        self.fields[name] = value

    def __repr__(self):
        return f"<{self.kind.name} object>"


def _invoke_method(owner, name, arguments, named):
    if not isinstance(owner, (_Instance, _Class)):
        raise TypeError("Method calls require an object or class.")
    method = owner.read(name)
    if not isinstance(method, _FunctionValue):
        raise TypeError(f"'{name}' is not a method.")
    return method.invoke(arguments, named)


def _decorate(decorator, function):
    if not isinstance(decorator, _FunctionValue):
        raise TypeError("Expected a NexPro decorator function.")
    result = decorator(function)
    if not isinstance(result, _FunctionValue):
        raise TypeError("A decorator must return a NexPro function.")
    return result


def _display_text(value):
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


class _Set:
    _nexpro_type = "set"

    def __init__(self, values=()):
        self.values = dict.fromkeys(values)

    def __iter__(self):
        return iter(self.values)

    def __contains__(self, value):
        return value in self.values

    def __len__(self):
        return len(self.values)

    def __eq__(self, other):
        return isinstance(other, _Set) and self.values.keys() == other.values.keys()

    def add(self, value):
        self.values[value] = None

    def discard(self, value):
        self.values.pop(value, None)

    def union(self, other):
        if not isinstance(other, _Set):
            raise TypeError("Expected a set.")
        return _Set((*self, *other))

    def intersection(self, other):
        if not isinstance(other, _Set):
            raise TypeError("Expected a set.")
        return _Set(value for value in self if value in other)

    def __repr__(self):
        return f"set({list(self)!r})"


def _set_operation(items, name, *arguments):
    if not isinstance(items, _Set):
        raise TypeError("Expected a set.")
    return getattr(items, name)(*arguments)


def _set_has(items, value):
    if not isinstance(items, _Set):
        raise TypeError("Expected a set.")
    return value in items


def _lexical_binding(function):
    value = _FunctionValue(function.name, function.invoke)
    value.lexical = True
    return value


def _bindings(pattern, value):
    if isinstance(pattern, str):
        return {pattern: value}
    if not isinstance(value, (list, tuple)) or len(value) != len(pattern):
        raise _CodedError("invalid_binding", f"Expected a list or tuple of {len(pattern)} values to unpack")
    return dict(zip(pattern, value))


def _list_zip(left, right):
    return [[first, second] for first, second in zip(_as_list(left), _as_list(right))]


def _list_enumerate(items):
    return [[index, item] for index, item in enumerate(_as_list(items))]


def _list_flat_map(items, function):
    _check_list_callback(items, function)
    return [child for item in list(items) for child in _as_list(function(item))]


def _check_list_callback(items, function):
    _as_list(items)
    if not isinstance(function, _FunctionValue):
        raise TypeError("Expected a NexPro function.")


def _list_map(items, function):
    _check_list_callback(items, function)
    return [function(item) for item in list(items)]


def _list_filter(items, function):
    _check_list_callback(items, function)
    return [item for item in list(items) if function(item)]


def _list_find(items, function):
    _check_list_callback(items, function)
    for item in list(items):
        if function(item):
            return item
    return None


def _list_group_by(items, function):
    _check_list_callback(items, function)
    groups = {}
    for item in list(items):
        key = function(item)
        groups.setdefault(key, []).append(item)
    return groups


def _list_sort_by(items, function, descending=False):
    _check_list_callback(items, function)
    if type(descending) is not bool:
        raise TypeError("Descending order must be true or false.")
    return sorted(items, key=function, reverse=descending)


def _list_reduce(items, function, initial):
    _check_list_callback(items, function)
    result = initial
    for item in list(items):
        result = function(result, item)
    return result


def _read_index(sequence, index, allow_missing=False):
    if allow_missing and type(sequence) is dict:
        return sequence.get(index)
    return sequence[index]


def _optional_index(sequence, index):
    try:
        return _read_index(sequence, index, allow_missing=True)
    except IndexError:
        return None


def _dict_values(mapping):
    if not isinstance(mapping, dict):
        raise TypeError("Expected a dictionary.")
    return list(mapping.values())


def _dict_items(mapping):
    if not isinstance(mapping, dict):
        raise TypeError("Expected a dictionary.")
    return [[key, value] for key, value in mapping.items()]


class _Record(dict):
    _nexpro_type = "record"

    def __init__(self, name, fields, scope, field_types, rules, definition, nested_types):
        self.name = name
        self.field_types = field_types
        self.rules = rules
        self.definition = definition
        self.nested_types = nested_types
        for field in fields:
            self.validate(field, scope[field])
        values = {field: scope[field] for field in fields}
        if self.rules is not None:
            self.rules(values)
        super().__init__(values)
        for annotation in field_types.values():
            _watch_collections(self, annotation)

    def collection_validators(self, target):
        for field, annotation in self.field_types.items():
            if _contains_collection(self[field], target, annotation):
                yield lambda mutation, field=field: self.validate(field, self[field], mutation)

    def validate(self, field, value, mutation=None):
        expected = self.field_types.get(field)
        if expected is None:
            return
        failure = _annotation_failure(expected, value, self.nested_types[field].__getitem__, field, mutation=mutation)
        if failure:
            self._type_error(field, *failure)

    def _type_error(self, field, expected, actual, path):
        details = {"record": self.name, "field": field, "expected": expected, "actual": actual}
        if path != field:
            details["path"] = path
        raise _CodedError(
            "record_field_type", f"Field '{path}' of record '{self.name}' expects {expected}, got {actual}",
            details,
        )

    def __setitem__(self, key, value):
        self.apply({key: value})

    def apply(self, changes):
        for key, value in changes.items():
            if key not in self:
                raise KeyError(f"Record '{self.name}' has no field '{key}'")
            self.validate(key, value)
        if self.rules is not None:
            self.rules({**self, **changes})
        super().update(changes)

    def pop(self, key, default=None):
        if key in self:
            raise ValueError(f"Cannot remove field '{key}' from record '{self.name}'")
        return default


def _annotation_name(annotation):
    if isinstance(annotation, str):
        return annotation
    name, args, nullable = annotation
    if name == "variable":
        return args[0] + ("?" if nullable else "")
    if name == "union":
        combined = " | ".join(map(_annotation_name, args))
        return f"({combined})?" if nullable else combined
    return f"{name}[{', '.join(map(_annotation_name, args))}]" + ("?" if nullable else "")


def _annotation_names(annotation):
    if isinstance(annotation, str):
        name = annotation.removesuffix("?")
        if name not in RECORD_FIELD_TYPES:
            yield name
    elif annotation[0] != "variable":
        for argument in annotation[1]:
            yield from _annotation_names(argument)


def _annotation_failure(annotation, value, resolve, path, bindings=None, mutation=None):
    if mutation is not None and value is mutation[0]:
        value = mutation[1]
    actual = _type_of(value)
    if isinstance(annotation, str):
        base = annotation.removesuffix("?")
        if value is None and annotation.endswith("?"):
            return None
        if base in RECORD_FIELD_TYPES:
            if actual == base:
                return None
        else:
            definition = resolve(base)
            if isinstance(definition, (_Class, _Interface, _Enum)):
                if definition.contains(value):
                    return None
                if isinstance(value, _Instance):
                    actual = value.kind.name
                if isinstance(value, _EnumCase):
                    actual = value.enum.name
            if isinstance(value, _Record):
                if value.definition is definition:
                    return None
                actual = value.name
    else:
        name, arguments, nullable = annotation
        if value is None and nullable:
            return None
        if name == "variable":
            if bindings is None:
                return None
            variable = arguments[0]
            identity = (value.definition if isinstance(value, _Record) else
                        value.kind if isinstance(value, _Instance) else
                        value.enum if isinstance(value, _EnumCase) else type(value))
            display = getattr(identity, "name", actual)
            previous = bindings.setdefault(variable, (identity, display))
            if previous[0] is identity:
                return None
            return previous[1], display, path
        if name == "union":
            for option in arguments:
                trial = None if bindings is None else dict(bindings)
                if _annotation_failure(option, value, resolve, path, trial, mutation) is None:
                    if bindings is not None:
                        bindings.update(trial)
                    return None
        elif actual == name:
            if name == "list":
                for index, item in enumerate(value):
                    failure = _annotation_failure(arguments[0], item, resolve, f"{path}[{index}]", bindings, mutation)
                    if failure:
                        return failure
            else:
                for key, item in value.items():
                    entry = f"{path}[{key!r}]"
                    failure = (_annotation_failure(arguments[0], key, resolve, f"{entry}.key", bindings, mutation)
                               or _annotation_failure(arguments[1], item, resolve, entry, bindings, mutation))
                    if failure:
                        return failure
            return None
    return _annotation_name(annotation), actual, path


def _check_function_type(function, parameter, expected, value, resolve, bindings=None):
    if not isinstance(expected, str):
        definitions = {name: resolve(name) for name in dict.fromkeys(_annotation_names(expected))}
        resolve = definitions.__getitem__
    root = parameter if parameter is not None else "return"
    failure = _annotation_failure(expected, value, resolve, root, bindings)
    if failure:
        expected, actual, path = failure
        slot = "Return value" if parameter is None else f"Parameter '{parameter}'"
        details = {"function": function, "parameter": parameter, "expected": expected, "actual": actual}
        if path != root:
            details["path"] = path
            slot += f" at {path}"
        code = "function_return_type" if parameter is None else "function_parameter_type"
        raise _CodedError(code, f"{slot} of function '{function}' expects {expected}, got {actual}", details)
    return value


def _record_nested_types(field_types, resolve):
    return {
        field: {name: resolve(name) for name in dict.fromkeys(_annotation_names(annotation))}
        for field, annotation in field_types.items()
    }


def _nested_record_error(field, code, message, details):
    details = dict(details or {})
    suffix = details.get("path") or details.get("field")
    details["path"] = f"{field}.{suffix}" if suffix else field
    return _CodedError(code, message, details)


def _convert_typed_value(annotation, value, names, convert, path):
    if isinstance(annotation, str):
        name = annotation.removesuffix("?")
        if name in names and type(value) is dict:
            return convert(path, name, value)
    else:
        kind, args, _ = annotation
        if kind == "list" and type(value) is list:
            return [_convert_typed_value(args[0], item, names, convert, f"{path}[{index}]")
                    for index, item in enumerate(value)]
        if kind == "dictionary" and type(value) is dict:
            return {key: _convert_typed_value(args[1], item, names, convert, f"{path}[{key!r}]")
                    for key, item in value.items()}
    return value


def _convert_record_fields(values, field_types, nested_types, convert):
    for field, annotation in field_types.items():
        if field in values and nested_types[field]:
            values[field] = _convert_typed_value(annotation, values[field], nested_types[field], convert, field)


def _matches_type(annotation, value, resolve):
    definitions = {name: resolve(name) for name in dict.fromkeys(_annotation_names(annotation))}
    return _annotation_failure(annotation, value, definitions.__getitem__, "") is None


def _matches_value(subject, value):
    return type(subject) is type(value) and subject == value


def _check_record_rule(name, rule, condition, message):
    if not condition:
        raise _CodedError("record_rule", message, {"record": name, "rule": rule})


def _record_field(record, name):
    if isinstance(record, (_Enum, _Class)):
        return record.read(name)
    if isinstance(record, _Instance):
        return record.read(name)
    if not isinstance(record, _Record):
        raise TypeError("Dot access requires a record.")
    return record[name]


def _record_set_field(record, name, value):
    if isinstance(record, _Instance):
        record.write(name, value)
        return
    if not isinstance(record, _Record):
        raise TypeError("Dot assignment requires a record.")
    record[name] = value


def _record_from_dict(invoke, name, values):
    if not isinstance(name, str):
        raise TypeError("Record name must be text.")
    parts = name.split(".")
    if len(parts) not in (1, 2) or not all(part.isidentifier() for part in parts):
        raise ValueError("Expected a record name or module.record name.")
    if type(values) is not dict or any(not isinstance(key, str) for key in values):
        raise TypeError("Record input must be a dictionary with text keys.")
    return invoke(parts[0] if len(parts) == 2 else None, parts[-1], values)


def _record_to_dict(value):
    if not isinstance(value, _Record):
        raise TypeError("Expected a record.")
    return dict(value)


def _record_update(record, changes):
    if not isinstance(record, _Record):
        raise TypeError("Expected a record.")
    if type(changes) is not dict:
        raise TypeError("Record changes must be a dictionary.")
    record.apply(changes)
    return record


class _ExceptionValue:
    _nexpro_type = "exception"

    def __init__(self, code, message):
        if not isinstance(message, str):
            raise TypeError("An exception message must be text.")
        self.code = code
        self.message = message


def _exception_constructor(name):
    def invoke(arguments, named):
        if named or len(arguments) != 1:
            raise TypeError("An exception constructor needs one message.")
        return _ExceptionValue(name, arguments[0])

    return _FunctionValue(name, invoke)


def _throw(message, code="thrown"):
    if isinstance(message, _ExceptionValue) and code == "thrown":
        raise _CodedError(message.code, message.message)
    if not isinstance(code, str) or not code.strip() or not isinstance(message, str):
        raise TypeError("throw requires a text message and a non-empty text code.")
    raise _CodedError(code, message)


def _to_int(*args):
    try:
        return int(*args)
    except ValueError as error:
        raise _CodedError("invalid_integer", str(error)) from error


_BINARY_OPERATORS = {
    "+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv,
    "==": operator.eq, "!=": operator.ne, "<": operator.lt, "<=": operator.le,
    ">": operator.gt, ">=": operator.ge,
}


def _binary_value(symbol, left, right):
    if type(left) is Decimal or type(right) is Decimal:
        if symbol in ("==", "!=") and (left is None or right is None):
            return _BINARY_OPERATORS[symbol](left, right)
        if type(left) not in (Decimal, int) or type(right) not in (Decimal, int):
            raise TypeError("Decimal operations require decimal or integer operands.")
        if symbol not in _BINARY_OPERATORS:
            raise TypeError(f"{symbol} is unavailable for decimal operands.")
        with localcontext(Context(prec=34, Emin=-999, Emax=999)) as context:
            context.traps[Inexact] = True
            try:
                return _BINARY_OPERATORS[symbol](left, right)
            except Inexact as error:
                raise _CodedError("decimal_inexact", "Decimal operation exceeded exact precision.") from error
    return _BINARY_OPERATORS[symbol](left, right)


def _unary_number(symbol, value):
    if type(value) is Decimal:
        return value.copy_negate() if symbol == "-" else value
    return -value if symbol == "-" else +value


def _decimal_parse(text):
    if not isinstance(text, str):
        raise TypeError("Decimal parsing requires text.")
    text = text.strip()
    if not re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)", text):
        raise ValueError("Expected finite decimal text.")
    if sum(char.isdigit() for char in text) > 34:
        raise ValueError("Decimal input supports up to 34 digits.")
    return Decimal(text)


def _decimal_round(value, places, mode="half_even"):
    if type(value) is not Decimal or type(places) is not int or not 0 <= places <= 34:
        raise TypeError("Rounding needs a decimal and 0–34 decimal places.")
    if mode not in ("half_even", "half_up"):
        raise ValueError("Rounding mode must be half_even or half_up.")
    rounding = ROUND_HALF_EVEN if mode == "half_even" else ROUND_HALF_UP
    with localcontext(Context(prec=34, Emin=-999, Emax=999)):
        return value.quantize(Decimal(1).scaleb(-places), rounding=rounding)


def _decimal_format(value):
    if type(value) is not Decimal:
        raise TypeError("Expected a decimal value.")
    return format(value, "f")


def _date_parse(text):
    if not isinstance(text, str):
        raise TypeError("Date parsing requires text.")
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text):
        raise ValueError("Expected an ISO date in YYYY-MM-DD form.")
    return date.fromisoformat(text)


def _date_add_days(value, days):
    if type(value) is not date or type(days) is not int:
        raise TypeError("Expected a date and an integer number of days.")
    return value + timedelta(days=days)


def _date_days_between(start, end):
    if type(start) is not date or type(end) is not date:
        raise TypeError("Expected two dates.")
    return (end - start).days


def _configure_stdio():
    """Keep Unicode input and output available when redirected on Windows."""
    if sys.platform == "win32":
        for stream in (sys.stdin, sys.stdout, sys.stderr):
            if hasattr(stream, "reconfigure"):
                stream.reconfigure(encoding="utf-8")


def _parse_decimal(text, pattern, convert):
    if not isinstance(text, str):
        raise TypeError("Expected text to parse.")
    text = text.strip()
    if not re.fullmatch(pattern, text):
        return None
    try:
        return convert(text)
    except (ValueError, OverflowError):
        return None


def _parse_int(text):
    return _parse_decimal(text, r"[+-]?[0-9]+", int)


def _parse_float(text):
    value = _parse_decimal(text, r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", float)
    return value if value is not None and math.isfinite(value) else None


def _json_parse(text):
    def reject_constant(value):
        raise ValueError(f"Invalid JSON constant: {value}")

    return json.loads(text, parse_constant=reject_constant)


def _json_stringify(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False)


def _csv_headers(reader, required):
    headers = next((row for row in reader if row), None)
    if headers is None:
        if required:
            raise _CodedError("csv_missing_columns", "CSV header is missing.")
        return None
    if not all(headers) or len(set(headers)) != len(headers):
        raise ValueError("CSV column names must be unique and non-empty.")
    missing = [name for name in required if name not in headers]
    if missing:
        raise _CodedError("csv_missing_columns", "Missing CSV columns: " + ", ".join(missing))
    return headers


def _csv_parse(text, required=None):
    if required is None:
        required = []
    if not isinstance(required, list) or any(not isinstance(name, str) or not name for name in required):
        raise TypeError("Required CSV columns must be a list of non-empty names.")
    if not isinstance(text, str):
        raise TypeError("CSV input must be text.")
    reader = csv.reader(StringIO(text.removeprefix("\ufeff"), newline=""), strict=True)
    try:
        headers = _csv_headers(reader, required)
        if headers is None:
            return []
        rows = []
        for row in reader:
            if not row:
                continue
            if len(row) != len(headers):
                raise ValueError(f"CSV row ending at line {reader.line_num} has the wrong number of columns.")
            rows.append(dict(zip(headers, row)))
        return rows
    except csv.Error as error:
        raise ValueError(f"Invalid CSV near line {reader.line_num}: {error}") from error


def _csv_schema(schema):
    types = ("text", "integer", "nonnegative_integer", "number", "boolean")
    if not isinstance(schema, dict) or any(
        not isinstance(name, str) or not name or kind not in types for name, kind in schema.items()
    ):
        raise TypeError("CSV validation requires a dictionary of column names and supported types.")
    return dict(schema)


def _csv_validation_events(source, schema):
    reader = csv.reader(source, strict=True)

    def rejected(line, issues, terminal=None):
        return {"kind": terminal or "rejected", "line": line, "row": None, "issues": issues}

    def issue(line, message, column=None):
        return {"line": line, "column": column, "message": message}

    try:
        headers = _csv_headers(reader, schema)
    except (ValueError, csv.Error) as error:
        line = max(1, reader.line_num)
        yield rejected(line, [issue(line, str(error))], terminal="header_error")
        return
    if headers is None:
        return

    while True:
        line = reader.line_num + 1
        try:
            values = next(reader)
        except StopIteration:
            return
        except csv.Error as error:
            yield rejected(line, [issue(line, f"Invalid CSV: {error}")], terminal="record_error")
            return
        if not values:
            continue
        if len(values) != len(headers):
            yield rejected(line, [issue(line, "Wrong number of columns.")])
            continue

        row = dict(zip(headers, values))
        issues = []
        for name, kind in schema.items():
            try:
                row[name] = _csv_validate_cell(row[name], kind)
            except (ValueError, OverflowError) as error:
                issues.append(issue(line, str(error), name))
        if issues:
            yield rejected(line, issues)
        else:
            yield {"kind": "accepted", "line": line, "row": row, "issues": []}


def _csv_validate_rows(text, schema):
    if not isinstance(text, str):
        raise TypeError("CSV input must be text.")
    schema = _csv_schema(schema)
    return _Iterator(_csv_validation_events(StringIO(text.removeprefix("\ufeff"), newline=""), schema))


def _csv_validate(text, schema):
    """Return typed valid records and line-numbered issues from a CSV."""
    rows = _csv_validate_rows(text, schema)
    report = {"rows": [], "issues": [], "accepted": 0, "rejected": 0, "complete": True}
    for event in rows:
        if event["kind"] == "accepted":
            report["rows"].append(event["row"])
            report["accepted"] += 1
        else:
            report["issues"].extend(event["issues"])
            if event["kind"] in ("header_error", "record_error"):
                report["complete"] = False
            if event["kind"] != "header_error":
                report["rejected"] += 1
    return report


def _csv_validate_cell(value, kind):
    trimmed = value.strip()
    if not trimmed:
        raise ValueError("A value is required.")
    if kind == "text":
        return value
    if kind == "boolean":
        if trimmed.lower() not in ("true", "false"):
            raise ValueError("Expected true or false.")
        return trimmed.lower() == "true"
    if kind == "number":
        try:
            number = float(trimmed)
        except ValueError:
            raise ValueError("Expected a finite number.") from None
        if not math.isfinite(number):
            raise ValueError("Expected a finite number.")
        return number
    digits = trimmed[1:] if trimmed[:1] in ("+", "-") else trimmed
    if not digits.isascii() or not digits.isdecimal():
        raise ValueError("Expected an integer.")
    try:
        number = int(trimmed)
    except ValueError:
        raise ValueError("Integer is too long.") from None
    if kind == "nonnegative_integer" and number < 0:
        raise ValueError("Expected a nonnegative integer.")
    return number


def _csv_stringify(rows):
    if not isinstance(rows, list):
        raise TypeError("CSV output requires a list of dictionaries.")
    if not rows:
        return ""
    if not isinstance(rows[0], dict) or not rows[0]:
        raise ValueError("CSV rows require named columns.")
    headers = list(rows[0])
    if any(not isinstance(name, str) or not name for name in headers):
        raise ValueError("CSV column names must be non-empty text.")
    output = StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(headers)
    for row in rows:
        if not isinstance(row, dict) or row.keys() != rows[0].keys():
            raise ValueError("All CSV rows must have the same columns.")
        values = [row[name] for name in headers]
        if any(value is not None and type(value) not in (str, bool, int, float) for value in values):
            raise ValueError("CSV cells must contain text, numbers, booleans, or null.")
        writer.writerow(values)
    return output.getvalue()


def _text_values(*values):
    if any(not isinstance(value, str) for value in values):
        raise TypeError("std/text requires strings.")
    return values


def _text_replace(text, old, new):
    text, old, new = _text_values(text, old, new)
    return text.replace(old, new)


def _text_find(text, fragment):
    text, fragment = _text_values(text, fragment)
    return text.find(fragment)


def _text_contains(text, fragment):
    text, fragment = _text_values(text, fragment)
    return fragment in text


def _text_starts_with(text, prefix):
    text, prefix = _text_values(text, prefix)
    return text.startswith(prefix)


def _text_ends_with(text, suffix):
    text, suffix = _text_values(text, suffix)
    return text.endswith(suffix)


def _as_list(items):
    if not isinstance(items, list):
        raise TypeError("std/list requires a list.")
    return items


def _list_insert(items, index, value):
    if type(index) is not int:
        raise TypeError("A list index must be an integer.")
    _change_collection(_as_list(items), list.insert, index, value)


def _list_pop(items, index=-1):
    if type(index) is not int:
        raise TypeError("A list index must be an integer.")
    return _as_list(items).pop(index)


def _list_remove(items, value):
    items = _as_list(items)
    try:
        items.remove(value)
    except ValueError:
        return False
    return True


def _list_unique(items):
    unique = []
    for value in _as_list(items):
        if value not in unique:
            unique.append(value)
    return unique


def _as_dict(record):
    if not isinstance(record, dict):
        raise TypeError("std/dict requires a dictionary.")
    return record


def _dict_has(record, key):
    return key in _as_dict(record)


def _dict_remove(record, key, default=None):
    return _as_dict(record).pop(key, default)


def _dict_merge(left, right):
    return {**_as_dict(left), **_as_dict(right)}


class _Queue:
    _nexpro_type = "queue"

    def __init__(self, items):
        self.items = deque(items)

    def __len__(self):
        return len(self.items)

    def __repr__(self):
        return "<queue>"


def _queue_new(items=None):
    return _Queue([] if items is None else _as_list(items))


def _queue_items(queue):
    if not isinstance(queue, _Queue):
        raise TypeError("std/queue requires a queue.")
    return queue.items


def _queue_enqueue(queue, value):
    _queue_items(queue).append(value)


def _queue_dequeue(queue):
    return _queue_items(queue).popleft()


def _queue_peek(queue):
    return _queue_items(queue)[0]


def _queue_to_list(queue):
    return list(_queue_items(queue))


class _Link:
    def __init__(self, value, next_node=None):
        self.value = value
        self.next_node = next_node


class _LinkedList:
    _nexpro_type = "linked_list"

    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def __len__(self):
        return self.size

    def __repr__(self):
        return "<linked_list>"

    def __iter__(self):
        node = self.head
        while node is not None:
            yield node.value
            node = node.next_node

    def append(self, value):
        node = _Link(value)
        if self.tail is None:
            self.head = node
        else:
            self.tail.next_node = node
        self.tail = node
        self.size += 1

    def node_at(self, index):
        node = self.head
        for _ in range(index):
            node = node.next_node
        return node


def _linked_new(items=None):
    linked = _LinkedList()
    if items is not None:
        for item in _as_list(items):
            linked.append(item)
    return linked


def _as_linked(linked):
    if not isinstance(linked, _LinkedList):
        raise TypeError("std/linked_list requires a linked list.")
    return linked


def _linked_index(index, stop):
    if type(index) is not int:
        raise TypeError("A linked-list index must be an integer.")
    if not 0 <= index < stop:
        raise IndexError("Linked-list index out of range.")


def _linked_append(linked, value):
    _as_linked(linked).append(value)


def _linked_insert(linked, index, value):
    linked = _as_linked(linked)
    _linked_index(index, linked.size + 1)
    if index == linked.size:
        linked.append(value)
        return
    if index == 0:
        linked.head = _Link(value, linked.head)
    else:
        previous = linked.node_at(index - 1)
        previous.next_node = _Link(value, previous.next_node)
    linked.size += 1


def _linked_remove(linked, index):
    linked = _as_linked(linked)
    _linked_index(index, linked.size)
    previous = None if index == 0 else linked.node_at(index - 1)
    if previous is None:
        removed = linked.head
        linked.head = removed.next_node
    else:
        removed = previous.next_node
        previous.next_node = removed.next_node
    if removed is linked.tail:
        linked.tail = previous
    linked.size -= 1
    return removed.value


def _linked_to_list(linked):
    return list(_as_linked(linked))


def _stats_numbers(items):
    items = _as_list(items)
    if not items or any(type(item) not in (int, float) or not -math.inf < item < math.inf for item in items):
        raise ValueError("Expected a non-empty list of finite numbers.")
    return items


def _stats_mean(items):
    return statistics.mean(_stats_numbers(items))


def _stats_median(items):
    return statistics.median(_stats_numbers(items))


def _stats_count_by(items, key=None):
    counts = {}
    for value in _as_list(items):
        group = value if key is None else _as_dict(value)[key]
        counts[group] = counts.get(group, 0) + 1
    return counts


def _table_groups(rows, column):
    if not isinstance(column, str) or not column:
        raise TypeError("A table key column must be non-empty text.")
    groups = {}
    for index, row in enumerate(_as_list(rows)):
        row = _as_dict(row)
        if column not in row:
            raise _CodedError("missing_table_key", f"Row {index} is missing key column '{column}'",
                              {"row": index, "column": column})
        groups.setdefault(row[column], []).append(index)
    return groups


def _table_duplicates(rows, column):
    return [key for key, positions in _table_groups(rows, column).items() if len(positions) > 1]


def _table_join(left, right, key, right_key=None):
    right_groups = _table_groups(right, key if right_key is None else right_key)
    _table_groups(left, key)
    pairs = []
    left_only = []
    used = set()
    for row in left:
        positions = right_groups.get(row[key], [])
        if not positions:
            left_only.append(row)
        for index in positions:
            pairs.append([row, right[index]])
            used.add(index)
    return {"matches": pairs, "left_only": left_only,
            "right_only": [row for index, row in enumerate(right) if index not in used]}


STANDARD_MODULES = {
    "std/iter": {"from": _Iterator, "next": _iter_next, "close": _iter_close},
    "std/set": {"new": _Set, "has": _set_has, "add": lambda items, value: _set_operation(items, "add", value),
                "discard": lambda items, value: _set_operation(items, "discard", value),
                "union": lambda items, other: _set_operation(items, "union", other),
                "intersection": lambda items, other: _set_operation(items, "intersection", other)},
    "std/collections": {
        "count": _stats_count_by, "heap": _Heap, "push": _heap_push, "pop": _heap_pop,
        "deque": _Deque, "append": lambda queue, value: _deque_operation(queue, "append", value),
        "append_left": lambda queue, value: _deque_operation(queue, "appendleft", value),
        "pop_left": lambda queue: _deque_operation(queue, "popleft"),
        "pop_right": lambda queue: _deque_operation(queue, "pop"),
        "get_default": _default_lookup,
    },
    "std/table": {"join": _table_join, "duplicates": _table_duplicates},
    "std/decimal": {"parse": _decimal_parse, "round": _decimal_round, "format": _decimal_format},
    "std/date": {"parse": _date_parse, "add_days": _date_add_days, "days_between": _date_days_between},
    "std/record": {"from_dict": _record_from_dict, "to_dict": _record_to_dict, "update": _record_update},
    "std/queue": {
        "new": _queue_new, "enqueue": _queue_enqueue, "dequeue": _queue_dequeue,
        "peek": _queue_peek, "to_list": _queue_to_list,
    },
    "std/linked_list": {
        "new": _linked_new, "append": _linked_append, "insert": _linked_insert,
        "remove": _linked_remove, "to_list": _linked_to_list,
    },
    "std/stats": {"mean": _stats_mean, "median": _stats_median, "count_by": _stats_count_by},
    "std/text": {
        "replace": _text_replace, "find": _text_find, "contains": _text_contains,
        "starts_with": _text_starts_with, "ends_with": _text_ends_with,
        "parse_int": _parse_int, "parse_float": _parse_float,
    },
    "std/list": {"insert": _list_insert, "pop": _list_pop, "remove": _list_remove, "unique": _list_unique,
                 "map": _list_map, "filter": _list_filter, "find": _list_find,
                 "group_by": _list_group_by, "sort_by": _list_sort_by, "reduce": _list_reduce,
                 "zip": _list_zip, "enumerate": _list_enumerate, "flat_map": _list_flat_map},
    "std/dict": {"has": _dict_has, "remove": _dict_remove, "merge": _dict_merge,
                 "values": _dict_values, "items": _dict_items},
    "std/math": {"abs": abs, "round": round, "sqrt": math.sqrt},
    "std/csv": {"parse": _csv_parse, "stringify": _csv_stringify, "validate": _csv_validate, "validate_rows": _csv_validate_rows},
    "std/json": {"parse": _json_parse, "stringify": _json_stringify},
}


# Shared by the interpreter, standalone compiler, and Playground.
_PROGRAM_ARGUMENTS = ContextVar("nexpro_program_arguments", default=())


def _program_arguments():
    return list(_PROGRAM_ARGUMENTS.get())


def _set_compiled_arguments():
    arguments = sys.argv[1:]
    if "--" in arguments:
        _PROGRAM_ARGUMENTS.set(tuple(arguments[arguments.index("--") + 1:]))


class _FixedArray:
    _nexpro_type = "array"

    def __init__(self, values, item_type=None, read_only=False):
        if not isinstance(values, (list, tuple, _FixedArray)):
            raise TypeError("Expected a list, tuple, or array.")
        if item_type is not None and (not isinstance(item_type, str) or item_type not in RECORD_FIELD_TYPES):
            raise TypeError("Expected a built-in element type.")
        self._values = list(values)
        self._item_type = item_type
        self._read_only = read_only
        for value in self._values:
            self._validate(value)

    def _validate(self, value):
        if self._item_type is not None and _type_of(value) != self._item_type:
            raise _CodedError("array_element_type", f"Array expects {self._item_type}, got {_type_of(value)}.")

    def __len__(self):
        return len(self._values)

    def __iter__(self):
        return iter(self._values)

    def __getitem__(self, index):
        if isinstance(index, slice):
            return _FixedArray(self._values[index], self._item_type, self._read_only)
        if type(index) is not int:
            raise TypeError("An array index must be an integer.")
        return self._values[index]

    def __setitem__(self, index, value):
        if self._read_only:
            raise _CodedError("read_only_array", "A read-only array cannot be changed.")
        if type(index) is not int:
            raise TypeError("An array index must be an integer.")
        self._validate(value)
        self._values[index] = value


def _array_matrix(rows, columns, fill=None, item_type=None):
    if type(rows) is not int or type(columns) is not int or min(rows, columns) < 0:
        raise ValueError("Matrix dimensions must be nonnegative integers.")
    return _FixedArray([_FixedArray([fill] * columns, item_type) for _ in range(rows)], "array")


def _array_read_only(values):
    if not isinstance(values, _FixedArray):
        raise TypeError("Expected an array.")
    return _FixedArray(values, values._item_type, read_only=True)


def _array_list(values):
    if not isinstance(values, _FixedArray):
        raise TypeError("Expected an array.")
    return list(values)


class _TextBuilder:
    _nexpro_type = "text_builder"

    def __init__(self, initial=""):
        self.parts = []
        _builder_append(self, initial)


def _builder_append(builder, text):
    if not isinstance(builder, _TextBuilder) or not isinstance(text, str):
        raise TypeError("Expected a text builder and text.")
    builder.parts.append(text)
    return builder


def _builder_text(builder):
    if not isinstance(builder, _TextBuilder):
        raise TypeError("Expected a text builder.")
    return "".join(builder.parts)


def _regex_pattern(pattern):
    if not isinstance(pattern, str):
        raise TypeError("Expected a regular expression as text.")
    try:
        return re.compile(pattern)
    except re.error as error:
        raise _CodedError("invalid_regex", str(error)) from error


def _regex_result(match):
    return {"text": match.group(), "start": match.start(), "end": match.end(),
            "groups": list(match.groups()), "named": match.groupdict()}


def _regex_search(pattern, text):
    match = _regex_pattern(pattern).search(text)
    return None if match is None else _regex_result(match)


def _regex_find_all(pattern, text):
    return [_regex_result(match) for match in _regex_pattern(pattern).finditer(text)]


def _regex_replace(pattern, replacement, text):
    try:
        return _regex_pattern(pattern).sub(replacement, text)
    except (re.error, IndexError) as error:
        raise _CodedError("invalid_regex", str(error)) from error


def _stream_callback(function):
    if not isinstance(function, _FunctionValue):
        raise TypeError("Expected a NexPro function.")
    return function


def _stream_transform(items, function, filtering=False):
    function = _stream_callback(function)

    def generate():
        try:
            for value in items:
                result = function(value)
                if filtering:
                    if result:
                        yield value
                else:
                    yield result
        finally:
            if isinstance(items, _Iterator):
                items.close()

    return _Iterator(generate())


def _stream_take(items, count):
    if type(count) is not int or count < 0:
        raise ValueError("Stream length must be a nonnegative integer.")
    def generate():
        try:
            yield from islice(items, count)
        finally:
            if isinstance(items, _Iterator):
                items.close()

    return _Iterator(generate())


def _sort_compare(items, compare):
    return sorted(items, key=cmp_to_key(_stream_callback(compare)))


def _super_method(instance, name):
    context = _METHOD_CONTEXT.get()
    if context is None or context[0] is not instance:
        raise _CodedError("invalid_super", "A superclass method must be bound inside an instance method.")
    parent = context[1].parent
    method = parent.method(name) if parent is not None else None
    if method is None:
        raise _CodedError("invalid_super", f"No superclass method named '{name}'.")
    return instance.bind(name, method)


def _method_reference(instance, name):
    if not isinstance(instance, _Instance):
        raise TypeError("Expected an object.")
    method = instance.read(name)
    if not isinstance(method, _FunctionValue):
        raise TypeError("Expected a method.")
    return method


def _raise_from(code, message, cause):
    if not isinstance(cause, dict) or not isinstance(cause.get("code"), str):
        raise TypeError("Expected a structured error from a catch block.")
    if not isinstance(code, str) or not code.strip() or not isinstance(message, str):
        raise TypeError("Expected a nonempty error code and a text message.")
    raise _CodedError(code, message, {"cause": dict(cause)})


def _local_time(text):
    result = time.fromisoformat(text)
    if result.tzinfo is not None:
        raise ValueError("A local time cannot include a UTC offset.")
    return result


def _local_datetime(text):
    if not isinstance(text, str) or ("T" not in text and " " not in text):
        raise ValueError("Enter a date and time separated by T.")
    result = datetime.fromisoformat(text)
    if result.tzinfo is not None:
        raise ValueError("A local datetime cannot include a UTC offset.")
    return result


def _zoned_datetime(local, name, fold=None):
    if type(local) is not datetime or local.tzinfo is not None:
        raise TypeError("Expected a local datetime.")
    if fold is not None and (type(fold) is not int or fold not in (0, 1)):
        raise ValueError("The time-zone fold must be 0 or 1.")
    try:
        zone = timezone.utc if name == "UTC" else ZoneInfo(name)
    except ZoneInfoNotFoundError as error:
        raise _CodedError("unknown_timezone", f"Time zone '{name}' is unavailable.") from error
    candidates = [local.replace(tzinfo=zone, fold=index) for index in (0, 1)]
    valid = [candidate.astimezone(timezone.utc).astimezone(zone).replace(tzinfo=None) == local
             for candidate in candidates]
    if not any(valid):
        raise _CodedError("nonexistent_local_time", "The clock skipped this local time.")
    if all(valid) and candidates[0].utcoffset() != candidates[1].utcoffset() and fold is None:
        raise _CodedError("ambiguous_local_time", "Select fold 0 or 1 for the repeated local time.")
    return candidates[fold or 0]


def _duration(seconds):
    if type(seconds) not in (int, float) or not math.isfinite(seconds):
        raise TypeError("A duration requires finite seconds.")
    return timedelta(seconds=seconds)


def _add_duration(value, duration):
    if type(value) is not datetime or type(duration) is not timedelta:
        raise TypeError("Expected a datetime and a duration.")
    if value.tzinfo is None:
        return value + duration
    return (value.astimezone(timezone.utc) + duration).astimezone(value.tzinfo)


def _calendar_add(value, months, days=0):
    if type(value) not in (date, datetime) or type(months) is not int or type(days) is not int:
        raise TypeError("Expected a calendar date and integer month and day counts.")
    if type(value) is datetime and value.tzinfo is not None:
        local = _calendar_add(value.replace(tzinfo=None), months, days)
        return _zoned_datetime(local, getattr(value.tzinfo, "key", "UTC"), value.fold)
    year, month = divmod(value.year * 12 + value.month - 1 + months, 12)
    day = min(value.day, monthrange(year, month + 1)[1])
    return value.replace(year=year, month=month + 1, day=day) + timedelta(days=days)


def _time_format(value, pattern=None):
    if type(value) not in (date, datetime, time):
        raise TypeError("Expected a date, time, or datetime.")
    return value.isoformat() if pattern is None else value.strftime(pattern)


STANDARD_MODULES.update({
    "std/system": {"args": _program_arguments},
    "std/array": {"new": _FixedArray, "matrix": _array_matrix, "read_only": _array_read_only, "to_list": _array_list},
    "std/regex": {"search": _regex_search, "find_all": _regex_find_all, "replace": _regex_replace},
    "std/stream": {"from": _Iterator, "map": _stream_transform,
                   "filter": lambda items, function: _stream_transform(items, function, True),
                   "take": _stream_take, "collect": list},
    "std/object": {"method": _method_reference, "super_method": _super_method, "same": operator.is_},
    "std/error": {"raise_from": _raise_from},
    "std/time": {"local_time": _local_time, "local_datetime": _local_datetime, "zone": _zoned_datetime,
                 "duration": _duration, "add_duration": _add_duration, "add_period": _calendar_add,
                 "format": _time_format},
})
STANDARD_MODULES["std/text"].update({"builder": _TextBuilder, "append": _builder_append, "build": _builder_text})
STANDARD_MODULES["std/collections"]["sort_with"] = _sort_compare


def _optional_map(value, function):
    function = _stream_callback(function)
    return None if value is None else function(value)


STANDARD_MODULES["std/optional"] = {
    "present": lambda value: value is not None,
    "map": _optional_map,
    "or_else": lambda value, fallback: fallback if value is None else value,
}


def _math_bitwise(operation, left, right):
    operations = {"and": operator.and_, "or": operator.or_, "xor": operator.xor,
                  "left_shift": operator.lshift, "right_shift": operator.rshift}
    if operation not in operations or type(left) is not int or type(right) is not int:
        raise TypeError("Choose a bitwise operation and two integers.")
    if operation.endswith("shift") and not 0 <= right <= 4096:
        raise ValueError("Shift count must be between zero and 4096.")
    return operations[operation](left, right)


def _json_pretty(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, indent=2)


def _text_count(text, fragment):
    text, fragment = _text_values(text, fragment)
    if not fragment:
        raise ValueError("The search fragment must be nonempty.")
    return text.count(fragment)


class _TestDouble(_FunctionValue):
    def __init__(self, value):
        self.calls = []

        def invoke(args, named):
            self.calls.append({"arguments": list(args), "named": dict(named)})
            return value

        super().__init__("test_double", invoke)


def _test_calls(double):
    if not isinstance(double, _TestDouble):
        raise TypeError("Expected a test double.")
    return [{"arguments": list(call["arguments"]), "named": dict(call["named"])} for call in double.calls]


def _test_fixture(setup, test, teardown):
    if any(not isinstance(function, _FunctionValue) for function in (setup, test, teardown)):
        raise TypeError("Fixture hooks must be callable.")
    resource = setup()
    try:
        return test(resource)
    finally:
        teardown(resource)


def _log(level, message, fields=None):
    if level not in ("debug", "info", "warning", "error") or not isinstance(message, str):
        raise TypeError("Expected a log level and text message.")
    fields = {} if fields is None else fields
    if not isinstance(fields, dict):
        raise TypeError("Log fields must be a dictionary.")
    print(_json_stringify({"level": level, "message": message, "fields": fields}), file=sys.stderr)


STANDARD_MODULES["std/math"].update({
    "pi": lambda: math.pi, "e": lambda: math.e, "floor": math.floor,
    "ceil": math.ceil, "sin": math.sin, "cos": math.cos, "atan2": math.atan2, "bits": _math_bitwise,
})
STANDARD_MODULES["std/text"]["count"] = _text_count
STANDARD_MODULES["std/json"]["pretty"] = _json_pretty
STANDARD_MODULES["std/test"] = {"stub": _TestDouble, "calls": _test_calls, "fixture": _test_fixture}
STANDARD_MODULES["std/log"] = {"write": _log}


class _EventEmitter:
    _nexpro_type = "event_emitter"

    def __init__(self):
        self.listeners = {}
        self.lock = RLock()
        self.next_id = 1


def _event_on(emitter, name, callback):
    if not isinstance(emitter, _EventEmitter) or not isinstance(name, str) or not 1 <= len(name) <= 80:
        raise TypeError("Expected an emitter and a nonempty event name.")
    if not isinstance(callback, _FunctionValue):
        raise TypeError("Expected a callable event listener.")
    with emitter.lock:
        if len(emitter.listeners) >= 256:
            raise _CodedError("event_capacity", "An emitter supports at most 256 listeners.")
        token = emitter.next_id
        emitter.next_id += 1
        emitter.listeners[token] = (name, callback)
    return token


def _event_off(emitter, token):
    if not isinstance(emitter, _EventEmitter) or type(token) is not int:
        raise TypeError("Expected an emitter and subscription token.")
    with emitter.lock:
        return emitter.listeners.pop(token, None) is not None


def _event_emit(emitter, name, value=None):
    if not isinstance(emitter, _EventEmitter) or not isinstance(name, str):
        raise TypeError("Expected an emitter and an event name.")
    with emitter.lock:
        callbacks = [callback for event, callback in emitter.listeners.values() if event == name]
    return [callback(value) for callback in callbacks]


class _ByteBuffer:
    _nexpro_type = "byte_buffer"

    def __init__(self, data):
        if type(data) is int and 0 <= data <= 1_048_576:
            self.data = bytearray(data)
        elif isinstance(data, list) and len(data) <= 1_048_576 and all(type(x) is int and 0 <= x <= 255 for x in data):
            self.data = bytearray(data)
        else:
            raise ValueError("Use a length or byte list of up to one MiB.")


_BINARY_KINDS = {"u8": (1, False), "i8": (1, True), "u16": (2, False), "i16": (2, True),
                 "u32": (4, False), "i32": (4, True), "u64": (8, False), "i64": (8, True)}


class _ByteView:
    _nexpro_type = "byte_view"

    def __init__(self, buffer, kind, offset=0, length=None, endian="big"):
        if not isinstance(buffer, _ByteBuffer) or not isinstance(kind, str) or kind not in _BINARY_KINDS:
            raise TypeError("Expected a byte buffer and integer view kind.")
        if endian not in ("big", "little"):
            raise ValueError("Byte order must be big or little.")
        if type(offset) is not int or not 0 <= offset <= len(buffer.data):
            raise ValueError("Offset is outside the buffer.")
        self.buffer = buffer
        self.width, self.signed = _BINARY_KINDS[kind]
        remaining = len(buffer.data) - offset
        if length is None:
            if remaining % self.width:
                raise ValueError("The remaining bytes must fit whole view items.")
            length = remaining // self.width
        if type(length) is not int or not 0 <= length <= remaining // self.width:
            raise ValueError("View length exceeds the buffer.")
        self.length = length
        self.offset = offset
        self.endian = endian

    def __len__(self):
        return self.length

    def position(self, index):
        if type(index) is not int or not 0 <= index < self.length:
            raise IndexError("Byte view index out of range.")
        start = self.offset + index * self.width
        return slice(start, start + self.width)

    def __getitem__(self, index):
        return int.from_bytes(self.buffer.data[self.position(index)], self.endian, signed=self.signed)

    def __setitem__(self, index, value):
        position = self.position(index)
        if type(value) is not int:
            raise TypeError("Byte views accept integer values.")
        data = value.to_bytes(self.width, self.endian, signed=self.signed)
        self.buffer.data[position] = data


def _binary_bytes(buffer):
    if not isinstance(buffer, _ByteBuffer):
        raise TypeError("Expected a byte buffer.")
    return list(buffer.data)


_BANGLA_DIGITS = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")


def _locale_name(locale):
    if locale not in ("en-US", "bn-BD"):
        raise ValueError("Supported locales are en-US and bn-BD.")
    return locale


def _locale_number(value, locale):
    _locale_name(locale)
    if type(value) not in (int, Decimal) or isinstance(value, Decimal) and not value.is_finite():
        raise TypeError("Use an integer or finite decimal.")
    if isinstance(value, Decimal) and (abs(value.adjusted()) > 4096 or value.as_tuple().exponent < -4096):
        raise ValueError("The decimal is too large to format.")
    raw = str(value) if type(value) is int else format(value, "f")
    if len(raw) > 4096:
        raise ValueError("The value is too large to format.")
    negative = raw.startswith("-")
    digits, marker, fraction = raw.lstrip("-").partition(".")
    groups = [digits[-3:]]
    digits = digits[:-3]
    size = 2 if locale == "bn-BD" else 3
    while digits:
        groups.append(digits[-size:])
        digits = digits[:-size]
    text = ("-" if negative else "") + ",".join(reversed(groups)) + marker + fraction
    return text.translate(_BANGLA_DIGITS) if locale == "bn-BD" else text


def _locale_date(value, locale):
    _locale_name(locale)
    if type(value) is not date:
        raise TypeError("Expected a date.")
    if locale == "bn-BD":
        months = "জানুয়ারি ফেব্রুয়ারি মার্চ এপ্রিল মে জুন জুলাই আগস্ট সেপ্টেম্বর অক্টোবর নভেম্বর ডিসেম্বর".split()
        return f"{value.day} {months[value.month - 1]} {value.year}".translate(_BANGLA_DIGITS)
    months = "January February March April May June July August September October November December".split()
    return f"{months[value.month - 1]} {value.day}, {value.year}"


def _locale_list(values, locale):
    _locale_name(locale)
    if not isinstance(values, list) or any(not isinstance(value, str) for value in values):
        raise TypeError("Expected a list of strings.")
    if len(values) < 2:
        return "".join(values)
    conjunction = " and " if locale == "en-US" else " ও "
    if len(values) > 2 and locale == "en-US":
        conjunction = ", and "
    return ", ".join(values[:-1]) + conjunction + values[-1]


def _inspect_value(value):
    summary = {"type": _type_of(value), "name": None, "fields": [], "methods": [], "static_methods": []}
    if isinstance(value, _Record):
        summary["name"] = value.name
        summary["fields"] = [name for name in value if not name.startswith("_")]
    if isinstance(value, (_Class, _Instance)):
        kind = value.kind if isinstance(value, _Instance) else value
        summary["name"] = kind.name
        if isinstance(value, _Instance):
            summary["fields"] = [name for name in value.fields if not name.startswith("_")]
        methods, static_methods = set(), set()
        while kind is not None:
            methods.update(name for name in kind.methods if not name.startswith("_"))
            static_methods.update(name for name in kind.static_methods if not name.startswith("_"))
            kind = kind.parent
        summary["methods"] = sorted(methods)
        summary["static_methods"] = sorted(static_methods)
    return summary


def _plugin_run(plugin, interface, method, arguments=None):
    if not isinstance(interface, _Interface) or not interface.contains(plugin):
        raise TypeError("The plugin must implement the declared interface.")
    if not isinstance(method, str) or method.startswith("_") or method not in interface.methods:
        raise ValueError("The method must be public and declared by the interface.")
    arguments = [] if arguments is None else arguments
    if not isinstance(arguments, list):
        raise TypeError("Plugin arguments must be a list.")
    return _invoke_method(plugin, method, arguments, {})


STANDARD_MODULES["std/events"] = {"new": _EventEmitter, "on": _event_on, "off": _event_off, "emit": _event_emit}
STANDARD_MODULES["std/binary"] = {"buffer": _ByteBuffer, "view": _ByteView, "bytes": _binary_bytes}
STANDARD_MODULES["std/locale"] = {"number": _locale_number, "date": _locale_date, "list": _locale_list}
STANDARD_MODULES["std/reflect"] = {"describe": _inspect_value, "invoke": _plugin_run}
