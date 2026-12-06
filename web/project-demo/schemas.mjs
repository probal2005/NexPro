// Input forms for the NexPro project demos.
const text = (label, required = true, initial = '') => ({ type: 'text', label, required, initial });
const multiline = label => ({ type: 'textarea', label, required: true });
const number = (label, step = 'any', initial = 0) => ({ type: 'number', label, step, initial });
const object = fields => ({ type: 'object', fields });
const list = (label, itemName, item) => ({ type: 'list', label, itemName, item });
const rows = (label, itemName, fields) => list(label, itemName, object(fields));

export const schemas = {
  'cohort-retention': object({
    observed_through: number('Last observed week', '1'), weeks: number('Weeks after signup', '1'),
    members: rows('Members', 'Member', {
      id: text('Member ID'), joined: number('Signup week', '1'),
      active: list('Activity weeks', 'Week', number('Week number', '1')),
    }),
  }),
  'classification-scorecard': object({
    predictions: rows('Prediction pairs', 'Pair', {
      actual: number('Actual label (0 or 1)', '1'), predicted: number('Predicted label (0 or 1)', '1'),
    }),
  }),
  'paired-trial': object({
    pairs: rows('Matched measurements', 'Pair', {
      id: text('Subject ID'), before: number('Baseline measurement', '1'), after: number('Follow-up measurement', '1'),
    }),
  }),
  'survey-crosstab': object({
    responses: rows('Survey responses', 'Response', {
      group: text('Group'), choice: text('Choice'), weight: number('Survey weight', '1', 1),
    }),
  }),
  'numeric-data-profile': object({
    minimum: number('Minimum accepted value', '1'), maximum: number('Maximum accepted value', '1'),
    csv: multiline('Measurements CSV (id, value)'),
  }),
  'latency-percentiles': object({
    target_ms: number('Latency target (ms)', '1'),
    requests: rows('Requests', 'Request', { endpoint: text('Endpoint'), ms: number('Latency (ms)', '1') }),
  }),
  'repair-ticket-api': object({
    ticket: text('Ticket ID'),
    actions: list('Actions in order', 'Action', text('Action (assign, repair, close, unassign, reopen)')),
  }),
  'library-renewal-api': object({
    loan: text('Loan ID'), due: text('Due date (YYYY-MM-DD)'), as_of: text('Review date (YYYY-MM-DD)'),
    renewals: number('Previous renewals', '1'), holds: number('Active holds', '1'),
  }),
  'parcel-tracking-api': object({
    parcel: text('Parcel ID'),
    scans: rows('Scans in arrival order', 'Scan', { id: text('Scan ID'), event: text('Event (received, in_transit, delivered)') }),
  }),
  'room-availability-api': object({
    seats: number('Seats needed', '1', 1), start: number('Start (minutes from midnight)', '1'),
    end: number('End (minutes from midnight)', '1'),
    rooms: rows('Rooms', 'Room', { room: text('Room name'), seats: number('Room capacity', '1', 1) }),
    bookings: rows('Existing bookings', 'Booking', {
      room: text('Room name'), start: number('Booking start minute', '1'), end: number('Booking end minute', '1'),
    }),
  }),
  'api-quota-planner': object({
    limit: number('Requests allowed per minute', '1', 1),
    requests: rows('Requests in arrival order', 'Request', { second: number('Seconds from midnight', '1') }),
  }),
  'delivery-event-ledger': object({
    events: rows('Delivery events', 'Event', { id: text('Event ID'), topic: text('Topic'), reference: text('Reference') }),
  }),
  'conference-schedule': object({
    sessions: rows('Sessions', 'Session', {
      title: text('Title'), speaker: text('Speaker'), track: text('Track'),
      start: text('Starts (HH:MM)'), finish: text('Ends (HH:MM)'),
    }),
  }),
  'bilingual-notices': object({
    date: text('Notice date (YYYY-MM-DD)'), places: number('Number of places', '1'),
    english: multiline('Notice in English'), bengali: multiline('Notice in Bengali'),
  }),
  'course-prerequisites': object({
    completed: list('Completed courses', 'Course', text('Completed course ID')),
    courses: rows('Courses', 'Course', {
      id: text('Course ID'), requires: list('Prerequisites', 'Prerequisite', text('Prerequisite ID')),
    }),
  }),
  'museum-catalog': object({
    exhibits: rows('Exhibits', 'Exhibit', {
      title: text('Exhibit title'), category: text('Category'), summary: multiline('Description'), source: text('Source URL'),
    }),
  }),
  'energy-audit-dashboard': object({
    months: rows('Months', 'Month', {
      month: text('Month (YYYY-MM)'), current_kwh: number('Current kWh', '1'), baseline_kwh: number('Baseline kWh', '1'),
    }),
  }),
  'community-signup': object({
    session: text('Selected session'), time: text('Selected time (HH:MM)'), party_size: number('Group size', '1', 1),
    sessions: rows('Sessions', 'Session', {
      name: text('Session name'), time: text('Scheduled time (HH:MM)'), seats: number('Seats available', '1'),
    }),
  }),
  'payment-settlement': object({sales: multiline('Sales, refunds and fees CSV'), payouts: multiline('Processor payouts CSV')}),
  'grant-spending': object({allocations: multiline('Grant allocations CSV'), expenses: multiline('Expenses CSV')}),
  'recall-traceback': object({lot: text('Recalled lot ID'), shipments: multiline('Shipment records CSV')}),
  'food-donation': object({
    as_of: text('Planning date (YYYY-MM-DD)'), donations: multiline('Donation lots CSV'), sites: multiline('Receiving sites CSV'),
  }),
  'meter-anomaly': object({threshold: number('Maximum daily usage', '1'), readings: multiline('Meter readings CSV')}),
  'production-yield': object({batches: multiline('Production batches CSV')}),
  'savings-goal': object({
    target: text('Savings target'), starting: text('Starting balance'), monthly: text('Monthly deposit'),
  }),
  'recipe-scaling': object({
    base_servings: number('Original servings', '1', 1), target_servings: number('Target servings', '1', 1),
    ingredients: rows('Ingredients', 'Ingredient', {
      name: text('Ingredient name'), unit: text('Unit'), quantity_milli: number('Quantity (thousandths of the unit)', '1'),
    }),
  }),
  'transit-fare-cap': object({
    daily_cap_cents: number('Daily cap (cents)', '1'), weekly_cap_cents: number('Weekly cap (cents)', '1'),
    journeys: rows('Journeys', 'Journey', { date: text('Travel date (YYYY-MM-DD)'), fare_cents: number('Fare (cents)', '1') }),
  }),
  'attendance-risk': object({
    held: number('Classes held', '1'), attended: number('Classes attended', '1'),
    target_percent: number('Target attendance (%)', '1', 75),
  }),
  'solar-bill-credit': object({
    use_kwh: number('Monthly consumption (kWh)', '1'), generated_kwh: number('Solar generation (kWh)', '1'),
    import_rate_cents: number('Import rate (cents per kWh)', '1'), export_rate_cents: number('Credit rate (cents per kWh)', '1'),
    fixed_cents: number('Fixed charge (cents)', '1'),
  }),
  'event-venue-budget': object({
    guests: number('Guest count', '1', 1), contingency_basis_points: number('Contingency (basis points)', '1'),
    venues: rows('Venues', 'Venue', {
      name: text('Venue name'), capacity: number('Capacity', '1'), fixed_cents: number('Fixed cost (cents)', '1'),
      catering_cents_per_guest: number('Catering per guest (cents)', '1'),
    }),
  }),
  'purchase-price-audit': object({
    orders: multiline('Purchase orders CSV'), bills: multiline('Billed prices CSV'),
  }),
  'receivables-aging': object({
    as_of: text('Review date (YYYY-MM-DD)'),
    invoices: rows('Invoices', 'Invoice', {
      id: text('Invoice ID'), due: text('Due date'), amount: text('Invoice amount'), paid: text('Amount paid'),
    }),
  }),
  'subscription-proration': object({
    start: text('Cycle start'), finish: text('Cycle end (exclusive)'), seat_day_rate: text('Rate per seat per day'),
    seats: number('Starting seats', '1'),
    changes: rows('Seat changes', 'Change', { date: text('Change date'), seats: number('New seat count', '1') }),
  }),
  'refund-ledger': rows('Ledger events', 'Event', {
    id: text('Event ID'), order: text('Order ID'), kind: text('Kind (charge or refund)'), amount: text('Amount'),
  }),
  'shipment-rate-shopping': object({
    zone: text('Destination zone'), grams: number('Parcel weight in grams', '1'),
    rates: rows('Carrier rates', 'Rate', {
      carrier: text('Carrier'), zone: text('Rate zone'), max_grams: number('Weight limit (grams)', '1'),
      base: text('Base charge'), per_kg: text('Charge per kilogram'),
    }),
  }),
  'credential-renewals': object({
    as_of: text('Review date (YYYY-MM-DD)'), window: number('Renewal window in days', '1'),
    credentials: rows('Credentials', 'Credential', {
      id: text('Credential ID'), owner: text('Owner'), expires: text('Expiration date'),
    }),
  }),
  'meter-billing': object({
    previous: multiline('Previous readings CSV'), current: multiline('Current readings CSV'), tariff: text('Price per unit'),
  }),
  'lot-picking': object({
    as_of: text('Picking date (YYYY-MM-DD)'),
    lots: rows('Inventory lots', 'Lot', {
      id: text('Lot ID'), sku: text('Lot SKU'), expires: text('Expiration date'), units: number('Available units', '1'),
    }),
    orders: rows('Orders', 'Order', { id: text('Order ID'), sku: text('Order SKU'), units: number('Requested units', '1') }),
  }),
  'milestone-payment': object({
    as_of: text('Review date (YYYY-MM-DD)'),
    milestones: rows('Contract milestones', 'Milestone', { id: text('Milestone ID'), due: text('Due date'), amount: text('Payment amount') }),
    acceptances: rows('Approvals', 'Approval', {
      id: text('Milestone ID'), date: text('Decision date'), decision: text('Decision (approved or pending)'),
    }),
  }),
  'sales-tax-settlement': object({
    rates: rows('Region rates', 'Rate', { region: text('Region'), rate: text('Rate as a decimal fraction') }),
    sales: rows('Transactions', 'Transaction', {
      id: text('Transaction ID'), region: text('Region'), amount: text('Taxable amount'), kind: text('Kind (sale or credit)'),
    }),
  }),
  'fulfillment-planner': object({
    inventory: rows('Inventory', 'Stock entry', {
      warehouse: text('Warehouse'), sku: text('SKU'), available: number('Available units', '1'),
    }),
    orders: rows('Orders', 'Order', {
      id: text('Order ID'), priority: text('Priority (rush or standard)', true, 'standard'),
      lines: rows('Order lines', 'Order line', { sku: text('Line SKU'), quantity: number('Quantity', '1', 1) }),
    }),
  }),
  'critical-path': rows('Tasks', 'Task', {
    id: text('Task ID'), duration: number('Duration', '1'),
    after: list('Prerequisites', 'Prerequisite', text('Prerequisite task ID')),
  }),
  reconciliation: object({
    ledger: rows('Ledger entries', 'Ledger entry', { reference: text('Ledger reference'), cents: number('Ledger amount (cents)', '1') }),
    bank: rows('Bank entries', 'Bank entry', { reference: text('Bank reference'), cents: number('Bank amount (cents)', '1') }),
  }),
  'booking-optimizer': rows('Booking requests', 'Booking', {
    id: text('Booking ID'), start: number('Start time', '1'), finish: number('Finish time', '1', 1),
    value_cents: number('Booking value (cents)', '1'),
  }),
  'invoice-audit': rows('Invoices', 'Invoice', {
    number: text('Invoice number'), cents: number('Amount (cents)', '1'),
    customer: object({ name: text('Customer name'), email: text('Customer email', false) }),
  }),
  'subscription-changes': object({
    plan: object({
      seats: number('Starting seats', '1'), unit_cents: number('Starting price per seat (cents)', '1'),
      credit_cents: number('Starting credit (cents)', '1'),
    }),
    changes: rows('Plan changes', 'Change', {
      seats: number('New seats', '1'), unit_cents: number('New price per seat (cents)', '1'),
      credit_cents: number('New credit (cents)', '1'),
    }),
  }),
  'event-booking': object({
    capacity: number('Event capacity', '1'),
    requests: rows('Seat requests', 'Request', { name: text('Attendee name'), seats: number('Seats requested', '1') }),
  }),
  'warranty-triage': object({
    coverage_days: number('Coverage limit (days)', '1'),
    claims: rows('Warranty claims', 'Claim', { id: text('Claim ID'), age_days: number('Claim age (days)', '1') }),
  }),
  'supplier-performance': rows('Deliveries', 'Delivery', {
    supplier: text('Supplier'), planned_days: number('Planned days', '1'), actual_days: number('Actual days', '1'),
  }),
  'expense-policy': object({
    meal_cap: number('Meal limit (cents)', '1'),
    expenses: rows('Expenses', 'Expense', {
      id: text('Expense ID'), category: text('Category'), cents: number('Expense (cents)', '1'),
    }),
  }),
  'warehouse-transfer': object({
    stock: object({
      source: number('Source stock', '1'), destination: number('Destination stock', '1'),
      destination_capacity: number('Destination capacity', '1'),
    }),
    quantities: list('Transfers', 'Transfer', number('Units to transfer', '1')),
  }),
  'service-timeline': object({
    notes: list('Starting notes', 'Note', text('Note')),
    edits: rows('Timeline edits', 'Edit', {
      action: text('Action (insert or remove)'), position: number('Position (zero-based)', '1'), note: text('New note', false),
    }),
  }),
  'batch-quality': object({
    max_percent: number('Maximum rejection rate (%)'), csv: multiline('Batch CSV'),
  }),
  'loan-repayment': object({
    principal_cents: number('Principal (cents)', '1'),
    payments: rows('Payments', 'Payment', { reference: text('Payment reference'), cents: number('Amount (cents)', '1') }),
  }),
  'expense-settlement': object({
    participants: rows('Participants', 'Participant', {
      name: text('Name'), paid_cents: number('Amount paid (cents)', '1'),
    }),
  }),
  'freelance-quote': object({
    discount_percent: number('Discount (%)'),
    items: rows('Quote items', 'Item', {
      name: text('Work item'), hours: number('Hours'), rate_cents: number('Hourly rate (cents)', '1'),
    }),
  }),
  'student-report-card': rows('Students', 'Student', {
    name: text('Student name'), scores: list('Scores', 'Score', number('Score')),
  }),
  'inventory-reorder': rows('Inventory', 'Product', {
    sku: text('SKU'), stock: number('Current stock', '1'), minimum: number('Minimum stock', '1'),
    target: number('Target stock', '1', 1),
  }),
  'monthly-budget': rows('Budget categories', 'Category', {
    category: text('Category name'), budget_cents: number('Budget (cents)', '1'),
    spent_cents: number('Spent (cents)', '1'),
  }),
  'contact-cleaner': rows('Contacts', 'Contact', {
    name: text('Name', false), email: text('Email', false), phone: text('Phone', false),
  }),
  'quiz-score': object({
    questions: rows('Questions', 'Question', { question: text('Question'), answer: text('Correct answer') }),
    answers: list('Submitted answers', 'Answer', text('Submitted answer', false)),
  }),
  'overtime-report': object({
    weekly_threshold: number('Weekly threshold (hours)', 'any', 40),
    overtime_multiplier: number('Overtime multiplier', 'any', 1.5),
    employees: rows('Employees', 'Employee', {
      name: text('Employee name'), rate_cents: number('Hourly rate (cents)', '1'),
      hours: list('Daily hours', 'Day', number('Hours')),
    }),
  }),
  'tournament-standings': object({
    teams: list('Teams', 'Team', text('Team name')),
    matches: rows('Matches', 'Match', {
      home: text('Home team'), away: text('Away team'),
      home_goals: number('Home goals', '1'), away_goals: number('Away goals', '1'),
    }),
  }),
};
