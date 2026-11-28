# 38. Reuse, test, and share an invoice project

[← Previous lesson](37-invoice-workflow.md) · [Course index](README.md)

In NexPro 5.0, the same invoice rules can serve a CSV tool and a second CLI
program. The package owns validation and discount calculations. Each consumer
owns its workflow and tests.

## Explore the files

| Project | Responsibility |
|---|---|
| [invoice-rules](../examples/project-workflow/invoice-rules/invoice.pa) | Exports an invoice record and a calculation function. The charge helper is private. |
| [invoice-tool](../examples/project-workflow/invoice-tool/main.pa) | Imports invoice rows, applies the discount, and reports counts and totals. |
| [invoice-check](../examples/project-workflow/invoice-check/main.pa) | Uses the same rules to calculate one invoice independently. |

Both consumer manifests map `rules` to `../invoice-rules` in a
`[dependencies]` table and import it with `import "pkg/rules" as rules`.
The tool manifest declares two named cases with sample input and exact output.

## Run and test

From the repository root, run:

```sh
cd examples/project-workflow/invoice-tool
nexpro deps
nexpro test
nexpro bundle > invoice-project.json
```

Both named cases should pass. Run `nexpro test` in the sibling
`invoice-check` directory. It calculates 1350 cents using the shared rules.

## Share the project

1. Open the [Playground](https://nexpro-playground.vercel.app/).
2. Under **Inputs & files**, open `invoice-project.json` using **Open project bundle**.
3. Select **Run code**. The first fixture yields two accepted invoices,
   one rejected invoice, and 2700 net cents.
4. Select **More → Run project tests**. Both named cases should pass.
5. Select **More → Share code** and open the link in a new tab. Repeat the
   run and test commands. For a standalone form, use **Preview tool** and
   **More → Share tool**.

## Exercise

Change the discount in the CSV tool to 25 percent. Which expected value
changes for the mixed-row case?

<details>
<summary>Show the answer</summary>

The net drops to 2250 cents. Accepted and rejected counts stay at two and one.
Update the fixture’s expected net and run the tests again.

</details>
