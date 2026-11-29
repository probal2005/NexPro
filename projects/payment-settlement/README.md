<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Payment Settlement Reconciler

Match sales, refunds and fees to processor payouts. [Read the NexPro code](main.pa)

[Live form](https://nexpro-playground.vercel.app/projects/payment-settlement/) · [Rules](rules.pa) · [Validation tests](test_rules.pa)

## Run locally

```sh
nexpro run projects/payment-settlement/main.pa < projects/payment-settlement/sample.json
nexpro run projects/payment-settlement/test_rules.pa
```

Amounts are nonnegative integer cents. Refunds and fees reduce the expected payout. Missing and unexpected payouts are reported separately.

## Sample input

```json
{"sales":"payout,kind,cents\nA,sale,1000\nA,refund,200\nA,fee,50\nB,sale,700\n","payouts":"payout,cents\nA,750\nB,650\nC,100\n"}
```

## Expected output

```json
{
  "payouts": [
    {
      "payout": "A",
      "sales_cents": 1000,
      "refunds_cents": 200,
      "fees_cents": 50,
      "expected_cents": 750,
      "paid_cents": 750,
      "difference_cents": 0,
      "status": "matched"
    },
    {
      "payout": "B",
      "sales_cents": 700,
      "refunds_cents": 0,
      "fees_cents": 0,
      "expected_cents": 700,
      "paid_cents": 650,
      "difference_cents": -50,
      "status": "amount_mismatch"
    },
    {
      "payout": "C",
      "sales_cents": 0,
      "refunds_cents": 0,
      "fees_cents": 0,
      "expected_cents": 0,
      "paid_cents": 100,
      "difference_cents": 100,
      "status": "unexpected_payout"
    }
  ],
  "differences": 2
}
```
