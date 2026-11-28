import json
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
run_playground = runpy.run_path(str(ROOT / "web/playground.py"))["run_playground"]


def check_runtimes(source, expected, modules=None):
    modules_json = json.dumps(modules or {})
    result = json.loads(run_playground(source, "run", modules_json=modules_json))
    assert result == {"ok": True, "output": expected}
    compiled = json.loads(run_playground(source, "compile", modules_json=modules_json))
    assert compiled["ok"]
    with TemporaryDirectory() as directory:
        script = Path(directory) / "compiled.py"
        script.write_text(compiled["output"], encoding="utf-8")
        process = subprocess.run([sys.executable, str(script)], capture_output=True, text=True)
    assert (process.returncode, process.stdout, process.stderr) == (0, expected, "")


def test_invoice_defaults_null_and_elif():
    source = (ROOT / "examples/invoice_total.pa").read_text(encoding="utf-8")
    check_runtimes(source, "2000\n1800\nNo discount supplied\n")
    check_runtimes(source.replace('json.parse("null")', "25"), "2000\n1800\n1500\n")
    check_runtimes(source.replace('json.parse("null")', '"bad"'), "2000\n1800\nInvalid discount\n")


def test_defaults_are_evaluated_in_order_and_per_call():
    check_runtimes("""
function resolve(x, y = x + 1, values = [])
    append(values, y)
    return values
end
say resolve(4)
say resolve(9)
say resolve(4, null)
say type_of(null)
if null
    say "wrong"
end
""", "[5]\n[10]\n[None]\nnull\n")
    invalid = json.loads(run_playground("function invalid(a = 1, b) end", "check"))
    assert not invalid["ok"]
    assert "Required parameters must precede" in invalid["error"]


def test_try_catches_nested_failures_and_preserves_control_flow():
    check_runtimes("""
function validate(value)
    if value < 0
        throw "Negative value"
    end
    return value
end

for number in [-1, 1, 2, 3]
    try
        value = validate(number)
        if value == 1
            continue
        elif value == 3
            break
        end
        say value
    catch message
        say message
    end
end
say message
try
    say int("invalid")
catch bad_conversion
    say "Invalid number"
end
""", "Negative value\n2\nNegative value\nInvalid number\n")


def test_unhandled_throw_includes_the_source_location():
    source = 'function fail()\n    throw "no stock"\nend\nfail()'
    result = json.loads(run_playground(source, "run"))
    assert not result["ok"]
    assert "NexPro Runtime Error: no stock" in result["error"]
    assert "playground.pa:2" in result["error"]
    assert "playground.pa:4" in result["error"]


def test_queue_and_statistics():
    source = (ROOT / "examples/dispatch_summary.pa").read_text(encoding="utf-8")
    check_runtimes(source, "{'North': 2, 'South': 1}\n6\n6\n")
    check_runtimes("""
import "std/queue" as queue
import "std/stats" as stats
pending = queue.new()
queue.enqueue(pending, "A")
queue.enqueue(pending, "B")
say queue.peek(pending)
say queue.dequeue(pending)
say queue.to_list(pending)
say type_of(pending)
say stats.count_by([])
say stats.median([3, 7])
try
    say stats.mean([])
catch error
    say "Empty sample"
end
""", "A\nA\n['B']\nqueue\n{}\n5.0\nEmpty sample\n")


def test_linked_list_operations_keep_head_and_tail_consistent():
    check_runtimes("""
import "std/linked_list" as links
items = links.new([2, 4])
links.insert(items, 0, 1)
links.insert(items, 2, 3)
links.insert(items, 4, 5)
say links.to_list(items)
say links.remove(items, 4)
say links.remove(items, 0)
say links.remove(items, 1)
say links.remove(items, 0)
say links.remove(items, 0)
links.append(items, 9)
say links.to_list(items)
say len(items)
say type_of(items)
try
    links.remove(items, -1)
catch error
    say "Invalid index"
end
""", "[1, 2, 3, 4, 5]\n5\n1\n3\n2\n4\n[9]\n1\nlinked_list\nInvalid index\n")


def test_structured_error_includes_origin_and_preserves_message_catches():
    check_runtimes('''function fail()
    throw "no_stock", "No stock"
end
try
    fail()
catch (error)
    say error["code"]
    say error["message"]
    say error["file"]
    say error["line"]
    say error["function"]
end
try
    fail()
catch message
    say message
end
''', "no_stock\nNo stock\nplayground.pa\n2\nfail\nNo stock\n")


def test_structured_inventory_distinguishes_bad_rows_from_missing_columns():
    source = (ROOT / "examples/structured_inventory.pa").read_text(encoding="utf-8")
    check_runtimes(source, "Skipped row 3: invalid_integer\n10\nStopped: csv_missing_columns\n")


def test_named_arguments_fill_optional_and_required_slots():
    source = (ROOT / "examples/named_invoice.pa").read_text(encoding="utf-8")
    check_runtimes(source, "1800\n1250\n")
    check_runtimes("""
function total(first, discount = first // 10, fee = 0)
    return first - discount + fee
end
say total(fee = 25, first = 100)
try
    total(10, first = 20)
catch message
    say message
end
try
    total(other = 10)
catch message
    say message
end
try
    total(fee = 10)
catch message
    say message
end
""", "115\nFunction 'total' got multiple values for 'first'\n"
         "Function 'total' has no parameter 'other'\nFunction 'total' is missing required argument 'first'\n")


def test_named_argument_order_and_duplicates_are_checked_at_parse_time():
    for source in ("f(a = 1, a = 2)", "f(a = 1, 2)"):
        assert not json.loads(run_playground(source, "check"))["ok"]


def test_record_defaults_fixed_fields_and_json():
    source = (ROOT / "examples/invoice_record.pa").read_text(encoding="utf-8")
    check_runtimes(source, 'record\nUSD\n{"number": "INV-001", "amount_cents": 1800, '
                           '"currency": "USD", "paid": true}\nmissing_key\n')
    check_runtimes("""
import "std/dict" as records
record Item(sku, history = [])
first = Item("A")
second = Item(sku = "B")
append(first["history"], 1)
say len(second["history"])
try
    records.remove(first, "sku")
catch message
    say message
end
say first["sku"]
ordinary = {}
ordinary["new"] = true
say ordinary["new"]
""", "0\nCannot remove field 'sku' from record 'Item'\nA\ntrue\n")


def test_aliased_module_exports_named_function_and_record():
    modules = {"models.pa": """record Item(sku, count = 0)
function make(sku, count = 1)
    return Item(count = count, sku = sku)
end
"""}
    source = '''import "models.pa" as models
say models.make(count = 7, sku = "A")["count"]
say models.Item(sku = "B")["count"]
'''
    check_runtimes(source, "7\n0\n", modules)


def test_typed_record_rejects_invalid_assignment_without_changing_the_value():
    source = (ROOT / "examples/typed_invoice.pa").read_text(encoding="utf-8")
    check_runtimes(source, "record_field_type\namount_cents\n1800\ntrue\n")


def test_typed_record_checks_required_values_defaults_and_error_details():
    check_runtimes("""record Invoice(amount: integer, paid: boolean = "no")
try
    Invoice(true, false)
catch (error)
    say error["details"]["record"]
    say error["details"]["field"]
    say error["details"]["expected"]
    say error["details"]["actual"]
    say error["line"]
end
try
    Invoice(1800)
catch (error)
    say error["details"]["field"]
end
invoice = Invoice(amount = 1800, paid = false)
say invoice["paid"]
record Flexible(metadata, missing: null = null)
instance = Flexible("text")
instance["metadata"] = 42
say instance["metadata"]
say instance["missing"]
""", "Invoice\namount\ninteger\nboolean\n3\npaid\nfalse\n42\nnull\n")
    invalid = json.loads(run_playground("record Invoice(amount: 42)", "check"))
    assert not invalid["ok"]
    assert "Expected a record field type" in invalid["error"]


def test_record_dot_access_shares_storage_and_validation_with_indexing():
    source = (ROOT / "examples/record_fields.pa").read_text(encoding="utf-8")
    check_runtimes(source, "true\nrecord_field_type\n1800\n")
    check_runtimes("""
import "models.pa" as models
values = [models.sample]
values[0].amount = 5
say models.sample.amount
record Order(invoice: record)
order = Order(values[0])
order.invoice.amount = 9
say order.invoice["amount"]
say models.create()["amount"]
try
    models.sample = 3
catch error
    say error
end
""", "5\n9\n7\nCannot assign directly to a module export.\n", {
        "models.pa": """record Invoice(amount: integer)
sample = Invoice(2)
function create()
    return Invoice(7)
end
""",
    })


def test_csv_rows_convert_to_records_and_export_to_json():
    source = (ROOT / "examples/csv_invoice_records.pa").read_text(encoding="utf-8")
    check_runtimes(source, 'Skipped row 3: invalid_integer\n'
                           '[{"number": "INV-001", "amount_cents": 1800, "paid": false}, '
                           '{"number": "INV-003", "amount_cents": 1200, "paid": false}]\n')


def test_record_conversion_uses_the_original_constructor_rules():
    check_runtimes("""
import "std/record" as records
import "models.pa" as models
invoice = records.from_dict("models.Invoice", {"amount": 5})
copy = records.to_dict(invoice)
copy["amount"] = 10
say invoice.amount
say invoice.fee
say type_of(copy)
try
    records.from_dict("models.Invoice", {"amount": "5"})
catch (error)
    say error["code"]
end
try
    records.from_dict("models.Invoice", {"amount": 5, "extra": 0})
catch message
    say message
end
try
    records.from_dict("models.Invoice", {})
catch message
    say message
end
try
    records.from_dict("models.calculate", {})
catch message
    say message
end
""", "5\n10\ndictionary\nrecord_field_type\nFunction 'Invoice' has no parameter 'extra'\n"
     "Function 'Invoice' expects 1 to 2 argument(s), got 0\n'calculate' is not a record constructor.\n", {
        "models.pa": """record Invoice(amount: integer, fee: integer = amount * 2)
function calculate()
    return 1
end
""",
    })


def test_record_rules_reject_negative_rows_and_preserve_existing_values():
    source = (ROOT / "examples/validated_invoice.pa").read_text(encoding="utf-8")
    check_runtimes(source, 'Skipped row 3: nonnegative_amount\n'
                          '[{"number": "INV-001", "amount_cents": 1800, "paid": false}, '
                          '{"number": "INV-003", "amount_cents": 1200, "paid": false}]\n')
    check_runtimes("""
record Invoice(amount: integer)
where "amount", amount >= 0, "Amount must be nonnegative"
invoice = Invoice(1800)
try
    invoice.amount = -500
catch (error)
    say error["code"]
    say error["message"]
end
say invoice.amount
""", "record_rule\nAmount must be nonnegative\n1800\n")


def test_record_update_validates_the_whole_candidate_before_writing():
    source = (ROOT / "examples/atomic_invoice.pa").read_text(encoding="utf-8")
    check_runtimes(source, "300\ndiscount_bounds\n400\n100\n")
    check_runtimes("""
import "std/record" as records
record Pair(first: integer, second: integer)
item = Pair(1, 2)
try
    records.update(item, {"first": 9, "second": "bad"})
catch (error)
    say error["code"]
end
say item.first
say item.second
""", "record_field_type\n1\n2\n")


def test_nested_records_apply_defaults_and_report_the_full_error_path():
    source = (ROOT / "examples/nested_invoice.pa").read_text(encoding="utf-8")
    check_runtimes(source, 'true\n{"number": "INV-001", "customer": {"email": "ada@example.com", '
                          '"active": true}}\ncustomer.email\n'
                          "Field 'email' of record 'Customer' expects string, got integer\n")
    check_runtimes("""
import "std/record" as records
import "models.pa" as models
record Envelope(invoice: models.Invoice)
valid = records.from_dict("Envelope", {"invoice": {"customer": {"email": "test"}}})
say valid.invoice.customer.email
try
    records.from_dict("Envelope", {"invoice": {"customer": {"email": 123}}})
catch (error)
    say error["details"]["path"]
end
try
    records.from_dict("Envelope", {"invoice": {"customer": {"email": ""}}})
catch (error)
    say error["details"]["path"]
    say error["details"]["rule"]
end
record Customer(email: string)
try
    valid.invoice.customer = Customer("wrong schema")
catch (error)
    say error["code"]
end
say valid.invoice.customer.email
""", "test\ninvoice.customer.email\ninvoice.customer\nemail_required\nrecord_field_type\ntest\n", {
        "models.pa": """record Customer(email: string)
where "email_required", email != "", "Email is required"
record Invoice(customer: Customer)
""",
    })


def test_record_rule_names_are_unique_and_calls_are_rejected():
    for suffix in (
        'where "check", value > 0, "positive" where "check", value < 9, "small"',
        'where "check", [size(value)][0] > 0, "positive"',
    ):
        result = json.loads(run_playground("record Item(value) " + suffix, "check"))
        assert not result["ok"]


def test_module_exports_expose_only_declared_functions_and_records():
    check_runtimes('''import "lib.pa" as lib
say lib.run()
say lib.Item(7).value
try
    lib.helper()
catch message
    say message
end
try
    say lib.secret
catch message
    say message
end
''', "8\n7\nUndefined function 'helper'\nModule has no exported value 'secret'\n", {
        "lib.pa": '''export run, Item
secret = 8
record Item(value)
function helper()
    return secret
end
function run()
    return helper()
end
''',
    })
    for module in ('export missing', 'export f, f\nfunction f() end'):
        result = json.loads(run_playground('import "lib.pa" as lib', "check", modules_json=json.dumps({"lib.pa":module})))
        assert not result["ok"]


def test_reconciliation_collection_syntax():
    check_runtimes("""
import "std/list" as lists
import "std/dict" as dict
import "std/json" as json
stock = {sku: qty for [sku, qty] in [["A", 2], ["A", 3], ["B", 0]] if qty > 0}
for [sku, qty] in dict.items(stock)
    say f"{{stock}} {sku}: {qty}, {true}, {null}"
end
[first, second] = [7, 8]
try
    [first, second] = [0]
catch (error)
    say error["code"]
end
say f"{first + second}, { {'k': 4}['k'] }"
say json.stringify(lists.zip([1, 2], ["A"]))
say json.stringify(lists.enumerate(["A", "B"]))
say json.stringify(lists.flat_map([1, 2], |x| [x, -x]))
""", '{stock} A: 3, true, null\ninvalid_binding\n15, 4\n[[1, "A"]]\n[[0, "A"], [1, "B"]]\n[1, -1, 2, -2]\n')


def test_decimal_and_date_types_in_both_runtimes():
    check_runtimes("""
import "std/decimal" as money
import "std/date" as dates
record Payment(amount: decimal, due: date)
payment = Payment(money.parse("0.10") + money.parse("0.20"), dates.parse("2024-02-28"))
say payment.amount
say dates.add_days(payment.due, 1)
say dates.days_between(payment.due, dates.parse("2024-03-01"))
say money.round(money.parse("1.225"), 2)
say money.round(money.parse("1.225"), 2, "half_up")
try
    say money.parse("1") / 3
catch (error)
    say error["code"]
end
try
    say money.parse("1") + 0.5
catch (error)
    say error["code"]
end
""", "0.30\n2024-02-29\n2\n1.22\n1.23\ndecimal_inexact\ninvalid_type\n")


def test_nested_conversion_aliases_and_match_in_both_runtimes():
    check_runtimes("""
import "std/record" as records
type Amounts = list[Amount]
type Accepted = Amount | string
record Amount(quantity: integer)
record Ledger(items: dictionary[string, Amounts])
function process(entry: Accepted) -> string
    match entry
        case is Amount as amount
            return f"quantity: {amount.quantity}"
        case value "cancel"
            return "cancelled"
        else
            return "unknown"
    end
end
ledger = records.from_dict("Ledger", {"items": {"A": [{"quantity": 4}]}})
say process(ledger.items["A"][0])
say process("cancel")
say process("other")
try
    records.from_dict("Ledger", {"items": {"A": [{"quantity": false}]}})
catch (error)
    say error["details"]["path"]
end
try
    process(7)
catch (error)
    say error["code"]
end
""", "quantity: 4\ncancelled\nunknown\nitems['A'][0].quantity\nfunction_parameter_type\n")
    invalid = json.loads(run_playground("type A = list[B]\ntype B = A?\n", "check"))
    assert not invalid["ok"] and "Circular type alias" in invalid["error"]


def test_table_join_and_duplicate_keys_in_both_runtimes():
    check_runtimes("""
import "std/table" as table
import "std/json" as json
left = [{"sku": "A"}, {"sku": "Z"}]
right = [{"code": "A", "n": 1}, {"code": "A", "n": 2}, {"code": "B", "n": 3}]
joined = table.join(left, right, "sku", "code")
say json.stringify(table.duplicates(right, "code"))
say json.stringify([pair[1]["n"] for pair in joined["matches"]])
say json.stringify([row["sku"] for row in joined["left_only"]])
say json.stringify([row["code"] for row in joined["right_only"]])
""", '["A"]\n[1, 2]\n["Z"]\n["B"]\n')


def test_phase_one_global_recursion_rest_bindings_and_decorators():
    check_runtimes("""
visits = 0
function walk(n)
    global visits = visits + 1
    if n == 0
        return 0
    end
    return n + walk(n - 1)
end

function lift(original)
    function wrapper(*args, **kwargs)
        return original(*args, **kwargs) + 1
    end
    return wrapper
end
function count(x, *extras, **options) decorated by lift
    return x + sum(extras) + options["bonus"]
end
function outer(start)
    function count(n = 1)
        if n <= 0
            return start
        end
        return count(n - 1) + 1
    end
    return count
end
if false
    say "unexpected"
else
    pass
end
say walk(3)
say visits
say count(*[2, 3, 4], **{"bonus": 5})
inner = outer(10)
say inner()
try
    count(2, bonus = 3, **{"bonus": 4})
catch (error)
    say error["message"]
end
""", "6\n4\n15\n11\nDuplicate named argument 'bonus'\n")


def test_phase_one_collections_and_lazy_iteration():
    check_runtimes("""
import "std/collections" as groups
import "std/set" as sets
import "std/iter" as iterators
import "std/json" as json

[first, second] = ("A", "B")
say type_of((first,))
say json.stringify([value for value in sets.union(sets.new(["B", "A", "B"]), sets.new(["C"]))])
say json.stringify(groups.count([first, second, first]))
heap = groups.heap([7, 4])
groups.push(heap, 1)
say groups.pop(heap)
queue = groups.deque([2])
groups.append_left(queue, 1)
groups.append(queue, 3)
say groups.pop_left(queue)
say groups.pop_right(queue)
say groups.get_default({}, "x", 8)
generator function rows(maximum) -> iterator
    say "started"
    for index in range(maximum)
        if index == 1
            continue
        end
        yield (index, index + 1)
    end
end
stream = rows(3)
say "created"
for [left, right] in stream
    say left + right
end
say json.stringify(iterators.next(stream))
""", 'tuple\n["B", "A", "C"]\n{"A": 2, "B": 1}\n1\n1\n3\n8\ncreated\nstarted\n1\n5\n{"done": true, "value": null}\n')


def test_phase_one_class_dispatch_inheritance_and_privacy():
    check_runtimes("""
import "shapes.pa" as shapes
class Box extends shapes.Shape
    function area(self)
        return self.side * self.side
    end
    function report(self)
        self._label = "box"
        return self._label
    end
end
function calculate(shape: shapes.Measured)
    return shape.area()
end
box = Box(4)
say calculate(box)
say Box(5).area()
say box.report()
method = box.area
say method()
try
    say box._label
catch (error)
    say error["code"]
end
try
    shapes.Shape(2)
catch (error)
    say error["code"]
end
""", "16\n25\nbox\n16\nprivate_member\nabstract_class\n", modules={"shapes.pa": """
export Shape, Measured
interface Measured
    method area
end
class Shape implements Measured
    abstract area
    function init(self, size)
        self.side = size
    end
end
"""})


def test_phase_one_typed_exception_order_rethrow_and_cleanup():
    check_runtimes("""
import "std/iter" as iterators
import "std/json" as json
exception BadRow
function check()
    try
        try
            throw BadRow("bad row")
        catch (error: ZeroDivisionError)
            say "wrong handler"
        catch (error: BadRow)
            say error["message"]
            rethrow
        finally
            say "inner cleanup"
        end
    catch (error)
        return error["code"]
    finally
        say "outer cleanup"
    end
end
say check()
generator function rows()
    try
        yield null
        yield 2
    finally
        say "iterator cleanup"
    end
end
stream = rows()
say json.stringify(iterators.next(stream))
iterators.close(stream)
say json.stringify(iterators.next(stream))
try
    say 1 / 0
catch (error: "division_by_zero")
    say error["code"]
end
""", 'bad row\ninner cleanup\nouter cleanup\nBadRow\n{"done": false, "value": null}\niterator cleanup\n{"done": true, "value": null}\ndivision_by_zero\n')
