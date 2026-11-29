# 61. SQLite and transactions

[Course index](README.md)

## Definition and syntax

The `std/sqlite` module executes SQL and returns result rows as dictionaries. Bind input using `?` placeholders and a list, or named placeholders and a dictionary.

## Use and limits

Use an I/O grant even for the in-memory database in this lesson. Statements outside explicit transactions are committed automatically. Use begin, commit, and rollback to control a group of writes.

## Runnable example

[Open the example .pa file](examples/61-sqlite-transactions.pa).

```nexpro
import "std/sqlite" as sql
db = sql.connect()
try
    sql.execute(db, "CREATE TABLE stock (sku TEXT, quantity INTEGER)")
    sql.begin(db)
    sql.execute(db, "INSERT INTO stock VALUES (?, ?)", ["A", 3])
    sql.rollback(db)
    sql.begin(db)
    sql.execute(db, "INSERT INTO stock VALUES (?, ?)", ["B", 5])
    sql.commit(db)
    say sql.execute(db, "SELECT * FROM stock")
finally
    sql.close(db)
end
```

**Expected output**

```text
[{'sku': 'B', 'quantity': 5}]
```

## Exercise

Change the first rollback to commit.

<details>
<summary>Show the answer</summary>

Both A and B become visible in the query result.

</details>
