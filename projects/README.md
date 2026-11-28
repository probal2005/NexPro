# Projects built with NexPro

The program source is in `.pa` files. Most examples read one line of JSON and print one JSON result. The inventory reconciliation example also accepts two CSV uploads and requires NexPro 6.0 or later. In the [live playground](https://nexpro-playground.vercel.app/), open **Examples → NexPro projects** to load a program, its sample input, and any modules automatically.

| Project | What it does | Live demo |
| --- | --- | --- |
| [Group Expense Settlement](expense-settlement/) | Equalizes contributions and reports who should pay whom. | [Open](https://nexpro-playground.vercel.app/projects/expense-settlement/) |
| [Freelance Quote Generator](freelance-quote/) | Converts hours, rates, and a discount into an itemized quote. | [Open](https://nexpro-playground.vercel.app/projects/freelance-quote/) |
| [Student Report Card](student-report-card/) | Ranks valid students and reports empty or out-of-range score lists. | [Open](https://nexpro-playground.vercel.app/projects/student-report-card/) |
| [Inventory Reorder Report](inventory-reorder/) | Flags items at or below minimum stock and calculates reorder quantities. | [Open](https://nexpro-playground.vercel.app/projects/inventory-reorder/) |
| [Monthly Budget Checker](monthly-budget/) | Shows remaining or overspent amounts by category and overall. | [Open](https://nexpro-playground.vercel.app/projects/monthly-budget/) |
| [Order Dispatch Checker](order-dispatch/) | Separates ready orders from orders that need attention. | [Open](https://nexpro-playground.vercel.app/projects/order-dispatch/) |
| [Contact List Cleaner](contact-cleaner/) | Trims contact fields and identifies duplicate or incomplete rows. | [Open](https://nexpro-playground.vercel.app/projects/contact-cleaner/) |
| [Quiz & Score Tracker](quiz-score/) | Scores answers and reports mistakes and unanswered questions. | [Open](https://nexpro-playground.vercel.app/projects/quiz-score/) |
| [Work Hours & Overtime Report](overtime-report/) | Totals weekly hours and estimates base and overtime pay. | [Open](https://nexpro-playground.vercel.app/projects/overtime-report/) |
| [Tournament Standings](tournament-standings/) | Builds a league table from teams and recorded scores. | [Open](https://nexpro-playground.vercel.app/projects/tournament-standings/) |

[Open the Bill Splitter](https://nexpro-playground.vercel.app/projects/bill-splitter/) for an additional live demo.

## Projects using NexPro 4.9

These projects use recent language features. Select a live form to try any of them with editable inputs.

| Project | What it does | Live demo |
| --- | --- | --- |
| [Invoice Audit](invoice-audit/) | Reports invalid invoices by error code and totals the valid amounts. | [Open](https://nexpro-playground.vercel.app/projects/invoice-audit/) |
| [Subscription Change Simulator](subscription-changes/) | Applies changes to seats, price, and credit as a single validated update. | [Open](https://nexpro-playground.vercel.app/projects/subscription-changes/) |
| [Event Seat Booking](event-booking/) | Accepts seat requests in order while enforcing the event capacity. | [Open](https://nexpro-playground.vercel.app/projects/event-booking/) |
| [Warranty Claim Triage](warranty-triage/) | Processes warranty claims in arrival order and separates covered, expired, and invalid requests. | [Open](https://nexpro-playground.vercel.app/projects/warranty-triage/) |
| [Supplier Delivery Performance](supplier-performance/) | Summarizes deliveries, on-time counts, and median delay by supplier. | [Open](https://nexpro-playground.vercel.app/projects/supplier-performance/) |
| [Expense Policy Review](expense-policy/) | Applies spending limits to expenses and reports approved totals and flagged entries. | [Open](https://nexpro-playground.vercel.app/projects/expense-policy/) |
| [Warehouse Transfer Simulator](warehouse-transfer/) | Moves stock between locations while protecting source balance and destination capacity. | [Open](https://nexpro-playground.vercel.app/projects/warehouse-transfer/) |
| [Service Ticket Timeline](service-timeline/) | Applies insert and remove operations to a service ticket's note history. | [Open](https://nexpro-playground.vercel.app/projects/service-timeline/) |
| [Production Batch Quality Review](batch-quality/) | Classifies CSV production batches against a maximum rejection rate. | [Open](https://nexpro-playground.vercel.app/projects/batch-quality/) |
| [Principal Repayment Ledger](loan-repayment/) | Applies principal payments in order and keeps the balance consistent when a payment fails. | [Open](https://nexpro-playground.vercel.app/projects/loan-repayment/) |

## Advanced projects

[Inventory Reconciliation](inventory-reconciliation/) compares two stock CSVs and gives row-level feedback. [Open the live CSV tool](https://nexpro-playground.vercel.app/tool.html?example=inventory-reconciliation).

| Project | What it does | Live demo |
| --- | --- | --- |
| [Multi-Warehouse Fulfillment Planner](fulfillment-planner/) | Prioritizes and splits orders with all-or-nothing inventory allocation. | [Open](https://nexpro-playground.vercel.app/projects/fulfillment-planner/) |
| [Critical Path Scheduler](critical-path/) | Calculates earliest task starts, total duration, and a critical path from task dependencies. | [Open](https://nexpro-playground.vercel.app/projects/critical-path/) |
| [Ledger Reconciliation](reconciliation/) | Compares a ledger and bank statement by reference, then reports unmatched entries and balance differences. | [Open](https://nexpro-playground.vercel.app/projects/reconciliation/) |
| [Booking Revenue Optimizer](booking-optimizer/) | Finds the highest-value set of non-overlapping bookings for one resource. | [Open](https://nexpro-playground.vercel.app/projects/booking-optimizer/) |
