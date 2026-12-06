<p align="center">
  <img src="../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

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

## Advanced projects using NexPro 6.0

Follow the [advanced project lab](../learn%20nexpro/advanced-project-lab.md) for an input change to try in each demo.

| Project | What it does | Live demo |
| --- | --- | --- |
| [Purchase Price Audit](purchase-price-audit/) | Compare ordered prices against billed prices and flag unmatched or duplicate SKUs. | [Open](https://nexpro-playground.vercel.app/projects/purchase-price-audit/) |
| [Receivables Aging](receivables-aging/) | Bucket unpaid invoice balances by days past due and flag unreadable amounts or dates. | [Open](https://nexpro-playground.vercel.app/projects/receivables-aging/) |
| [Subscription Proration](subscription-proration/) | Calculate daily seat charges across mid-cycle seat changes. | [Open](https://nexpro-playground.vercel.app/projects/subscription-proration/) |
| [Refund Ledger](refund-ledger/) | Apply charges and refunds in order while rejecting excessive refunds and duplicate events. | [Open](https://nexpro-playground.vercel.app/projects/refund-ledger/) |
| [Shipment Rate Shopping](shipment-rate-shopping/) | Compare eligible parcel quotes and rank carriers by rounded cost. | [Open](https://nexpro-playground.vercel.app/projects/shipment-rate-shopping/) |
| [Credential Renewals](credential-renewals/) | Sort expired and upcoming credentials and flag duplicate IDs. | [Open](https://nexpro-playground.vercel.app/projects/credential-renewals/) |
| [Meter Billing](meter-billing/) | Join consecutive meter readings, compute exact charges, and flag gaps or resets. | [Open](https://nexpro-playground.vercel.app/projects/meter-billing/) |
| [Expiry-First Lot Picking](lot-picking/) | Allocate orders from the earliest valid lot and report shortages and expired stock. | [Open](https://nexpro-playground.vercel.app/projects/lot-picking/) |
| [Milestone Payment Review](milestone-payment/) | Match contract milestones with approvals and total the amounts ready to pay. | [Open](https://nexpro-playground.vercel.app/projects/milestone-payment/) |
| [Sales Tax Settlement](sales-tax-settlement/) | Calculate per-region tax for sales and credits with explicit rounding. | [Open](https://nexpro-playground.vercel.app/projects/sales-tax-settlement/) |

## Advanced projects

[Inventory Reconciliation](inventory-reconciliation/) compares two stock CSVs and gives row-level feedback. [Open the live CSV tool](https://nexpro-playground.vercel.app/tool.html?example=inventory-reconciliation).

| Project | What it does | Live demo |
| --- | --- | --- |
| [Multi-Warehouse Fulfillment Planner](fulfillment-planner/) | Prioritizes and splits orders with all-or-nothing inventory allocation. | [Open](https://nexpro-playground.vercel.app/projects/fulfillment-planner/) |
| [Critical Path Scheduler](critical-path/) | Calculates earliest task starts, total duration, and a critical path from task dependencies. | [Open](https://nexpro-playground.vercel.app/projects/critical-path/) |
| [Ledger Reconciliation](reconciliation/) | Compares a ledger and bank statement by reference, then reports unmatched entries and balance differences. | [Open](https://nexpro-playground.vercel.app/projects/reconciliation/) |
| [Booking Revenue Optimizer](booking-optimizer/) | Finds the highest-value set of non-overlapping bookings for one resource. | [Open](https://nexpro-playground.vercel.app/projects/booking-optimizer/) |


## Everyday calculators and planners

| Project | What it does | Live form |
| --- | --- | --- |
| [Savings Goal Planner](savings-goal/) | Forecasts monthly balances and the time to reach a savings goal. | [Open](https://nexpro-playground.vercel.app/projects/savings-goal/) |
| [Recipe Scaling & Grocery List](recipe-scaling/) | Scales servings and combines ingredients sold in the same unit. | [Open](https://nexpro-playground.vercel.app/projects/recipe-scaling/) |
| [Transit Fare Cap Calculator](transit-fare-cap/) | Applies daily and weekly caps to a trip history. | [Open](https://nexpro-playground.vercel.app/projects/transit-fare-cap/) |
| [Class Attendance Risk Checker](attendance-risk/) | Finds how many future classes are needed to meet a target. | [Open](https://nexpro-playground.vercel.app/projects/attendance-risk/) |
| [Solar Bill Credit Estimator](solar-bill-credit/) | Estimates monthly solar credits and the amount owed. | [Open](https://nexpro-playground.vercel.app/projects/solar-bill-credit/) |
| [Event Venue Budget Planner](event-venue-budget/) | Ranks venues by total cost and excludes undersized venues. | [Open](https://nexpro-playground.vercel.app/projects/event-venue-budget/) |

## CSV validation and business reports

| Project | What it does | Live form |
| --- | --- | --- |
| [Payment Settlement Reconciler](payment-settlement/) | Match sales, refunds and fees to processor payouts. | [Open](https://nexpro-playground.vercel.app/projects/payment-settlement/) |
| [Grant Spending Monitor](grant-spending/) | Compare grant allocations with actual spending and flag overspending. | [Open](https://nexpro-playground.vercel.app/projects/grant-spending/) |
| [Product Recall Traceback](recall-traceback/) | Find shipments and stores affected by a recalled lot. | [Open](https://nexpro-playground.vercel.app/projects/recall-traceback/) |
| [Food Donation Allocation](food-donation/) | Allocate usable food lots based on expiry, receiving capacity and priority. | [Open](https://nexpro-playground.vercel.app/projects/food-donation/) |
| [Utility Meter Anomaly Report](meter-anomaly/) | Flag missing dates, meter resets and above-threshold usage. | [Open](https://nexpro-playground.vercel.app/projects/meter-anomaly/) |
| [Production Yield Report](production-yield/) | Calculate good, rejected and rework rates for each production batch. | [Open](https://nexpro-playground.vercel.app/projects/production-yield/) |

## Web and browser projects

| Project | What it does | Try it |
| --- | --- | --- |
| [Conference Schedule Builder](conference-schedule/) | Build a track agenda and flag overlapping talks by the same speaker. | [Form](https://nexpro-playground.vercel.app/projects/conference-schedule/) · [Report](https://nexpro-playground.vercel.app/projects/conference-schedule/preview.html) |
| [Bilingual Public Notice Board](bilingual-notices/) | Show a public notice with English and Bengali dates and exact numbers. | [Form](https://nexpro-playground.vercel.app/projects/bilingual-notices/) · [Report](https://nexpro-playground.vercel.app/projects/bilingual-notices/preview.html) |
| [Course Prerequisite Explorer](course-prerequisites/) | Find available courses, missing prerequisites and dependency cycles. | [Form](https://nexpro-playground.vercel.app/projects/course-prerequisites/) · [Report](https://nexpro-playground.vercel.app/projects/course-prerequisites/preview.html) |
| [Museum Exhibit Catalog](museum-catalog/) | Organize exhibit details and source links into browsable categories. | [Form](https://nexpro-playground.vercel.app/projects/museum-catalog/) · [Report](https://nexpro-playground.vercel.app/projects/museum-catalog/preview.html) |
| [Energy Audit Dashboard](energy-audit-dashboard/) | Compare whole kWh against a monthly baseline and show a chart and table. | [Form](https://nexpro-playground.vercel.app/projects/energy-audit-dashboard/) · [Report](https://nexpro-playground.vercel.app/projects/energy-audit-dashboard/preview.html) |
| [Community Event Signup Preview](community-signup/) | Validate a session time and group size against available seats. | [Form](https://nexpro-playground.vercel.app/projects/community-signup/) · [Report](https://nexpro-playground.vercel.app/projects/community-signup/preview.html) |

## Local HTTP APIs and browser demos

| Project | What it does | Live demo |
| --- | --- | --- |
| [Repair Ticket Workflow API](repair-ticket-api/) | Replay a repair ticket's state changes and flag actions that are out of order. | [Open](https://nexpro-playground.vercel.app/projects/repair-ticket-api/) |
| [Library Loan Renewal API](library-renewal-api/) | Check a library renewal against overdue days, holds, and the renewal limit. | [Open](https://nexpro-playground.vercel.app/projects/library-renewal-api/) |
| [Parcel Tracking Timeline API](parcel-tracking-api/) | Build a parcel timeline while filtering duplicate scans and rejecting invalid transitions. | [Open](https://nexpro-playground.vercel.app/projects/parcel-tracking-api/) |
| [Room Availability API](room-availability-api/) | Find a room with enough seats and report conflicts for a proposed time slot. | [Open](https://nexpro-playground.vercel.app/projects/room-availability-api/) |
| [API Quota Planner](api-quota-planner/) | Simulate a fixed-minute request quota and show when rejected requests can retry. | [Open](https://nexpro-playground.vercel.app/projects/api-quota-planner/) |
| [Delivery Event Ledger API](delivery-event-ledger/) | Replay delivery events by ID and distinguish new events, retries, and conflicting reuse. | [Open](https://nexpro-playground.vercel.app/projects/delivery-event-ledger/) |

## Data analysis capstones

| Project | What it does | Live demo |
| --- | --- | --- |
| [Cohort Retention Report](cohort-retention/) | Measure exact-week retention for signup cohorts and distinguish future weeks from inactivity. | [Open](https://nexpro-playground.vercel.app/projects/cohort-retention/) |
| [Binary Classification Scorecard](classification-scorecard/) | Evaluate binary predictions with a confusion matrix, accuracy, precision, recall, and F1. | [Open](https://nexpro-playground.vercel.app/projects/classification-scorecard/) |
| [Paired Trial Outcome Report](paired-trial/) | Compare matched baseline and follow-up measurements and count the direction of each change. | [Open](https://nexpro-playground.vercel.app/projects/paired-trial/) |
| [Weighted Survey Cross-Tab](survey-crosstab/) | Summarize weighted choices within each group while retaining raw response counts. | [Open](https://nexpro-playground.vercel.app/projects/survey-crosstab/) |
| [Numeric Data Quality Profile](numeric-data-profile/) | Profile a numeric CSV column and flag rows with missing, invalid, or out-of-range values. | [Open](https://nexpro-playground.vercel.app/projects/numeric-data-profile/) |
| [Service Latency Percentiles](latency-percentiles/) | Compare latency percentiles and count service requests above a target. | [Open](https://nexpro-playground.vercel.app/projects/latency-percentiles/) |
