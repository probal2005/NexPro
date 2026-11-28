# 51. Capstone — reconcile supplier CSVs

[← Previous lesson](50-table-joins.md) · [Course index](README.md) · [Advanced project lab](advanced-project-lab.md) · [Next lesson →](52-scope-recursion.md)

A reconciliation report separates rows that match a catalog from rows that need review. In this example, the supplier file contains invoices and credit notes, and the stock catalog identifies known SKUs. The current source uses NexPro 6.8 generators, sets, and a nested variadic helper.

## Follow the data

1. Validate required CSV columns and quantities.
2. Find duplicate supplier IDs and exclude them.
3. Parse prices as decimals and due dates as calendar dates.
4. Convert the values into typed records. Use a union and pattern matching to apply the invoice or credit sign.
5. Join valid documents to the catalog and report unmatched SKUs.
6. Return rejected rows, overdue matches, and the exact total as decimal text.

The report shows which rows contribute to the total. The example treats duplicate catalog SKUs as a file-level error. It accepts a single currency and an explicit review date.

## Run the same input in both execution modes

Open the [source file](../examples/supplier-reconciliation/main.pa) and [sample input](../examples/supplier-reconciliation/sample.json). From the repository root, run the following commands in a shell with input redirection.

~~~sh
nexpro check examples/supplier-reconciliation/main.pa
nexpro run examples/supplier-reconciliation/main.pa < examples/supplier-reconciliation/sample.json
nexpro compile examples/supplier-reconciliation/main.pa -o supplier.py
python supplier.py < examples/supplier-reconciliation/sample.json
~~~

In the [Playground](https://nexpro-playground.vercel.app/), paste the source into the editor and the JSON line into **Inputs & files → Program input**, then select **Run code**.

The sample accepts three rows, rejects four with reasons, lists **Z** as unmatched, and reports an exact total of **2.75**.

## Exercise

Add the CSV row **Z,5** to the catalog embedded in the JSON sample. Run the same program again and compare the reports.

<details>
<summary>Show the answer</summary>

The previously unmatched invoice now matches the catalog. The unmatched list is empty and the total becomes **4.55**. The rejected rows stay the same.

</details>

[← Previous lesson](50-table-joins.md) · [Course index](README.md) · [Advanced project lab](advanced-project-lab.md)
