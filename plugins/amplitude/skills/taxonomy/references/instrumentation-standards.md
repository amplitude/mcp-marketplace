# Instrumentation standards

Amplitude's default standards for new events and properties, referenced from
"When Recommending New Instrumentation" in the `taxonomy` skill. Where the
customer has a rule (see "Whose Standard Applies" in that skill), theirs wins.

## Event Naming Standards

**Format: `[Object] [Past-Tense Verb]` in Title Case**

| Good | Bad | Why |
|------|-----|-----|
| `Song Played` | `Play Song` | Past tense = completed action |
| `Form Submitted` | `Submit Form` | Noun-first = scannable, sortable |
| `Product Added` | `product added`, `product_added`, `productAdded` | Amplitude treats different casings as separate events — always use Title Case, not snake_case or camelCase |

**Consistency is the top priority.** If the customer has no naming rule but the taxonomy consistently uses a convention that differs from the ideal, match it rather than introducing a new pattern.

**User perspective, not system perspective:**
- `Message Sent` (user sent) not `Message Delivered` (system delivered)
- `Purchase Completed` (user completed) not `Payment Processed` (system processed)

**Specificity balance — one event + properties, not many events:**
- **Good**: `Order Completed` with property `payment_method`
- **Bad**: `Credit Card Order Completed`, `Apple Pay Order Completed`

**Cross-platform consistency:** Same user action = same event name across Web, iOS, Android. Platform differences go in a `platform` property.

**One action = one event name.** No duplicates across the codebase.

**Autocapture-first:** Do not recommend custom events for anything already captured by Autocapture: `Page Viewed`, `Element Clicked`, `Element Changed`, `Form Started`, etc.

## Property Naming Standards

- **`snake_case`** for all property names
- **Descriptive and specific:** `payment_type` not `type`, `error_message` not `message`
- **Include units when ambiguous:** `video_duration_seconds`, `file_size_mb`, `price_usd`
- **Timestamp convention:** `[event_name]_at` (e.g., `product_added_at`)
- **Consistent across events:** Same property name for the same concept everywhere. `product_name` must be `product_name` on every event — not `name`, `prod_name`, etc.
- **Distinct names for distinct concepts:** `login_method` and `payment_method`, not generic `method` for both
- **Dot notation:** Means a nested object was passed (Amplitude creates it automatically). Don't use dot notation in property names directly unless intending nested objects. During audits, a cluster of dot notation properties is a cleanup signal — check which are actually being queried. If a significant portion are unused, recommend trimming the object at the source to reduce taxonomy noise.

## Property Type Standards

| Type | Format | Example |
|------|--------|---------|
| IDs | Always string | `"user_id": "12345"` not `12345` |
| Counts/amounts | Number | `"order_total": 59.99` |
| Flags | Boolean | `"is_premium": true` |
| Timestamps | ISO 8601 string | `"2024-03-10T14:30:00Z"` |
| Enums/status | String | `"status": "In Progress"` |
| Null handling | Pick one approach per property | Omit, `null`, or sentinel string like `"Unknown"` — never mix. Using an explicit sentinel string lets you distinguish intentionally unavailable values from instrumentation bugs. Inconsistent null handling is one of the most common causes of incorrect property filters and broken funnels. |

## User Identification Standards

- **Anonymous users:** Set `device_id` only. Do NOT set `user_id`.
- **Authenticated users:** Set a unique, stable `user_id` per verified user. Never set before login/verification.
- **Server-side events:** Include a unique `insert_id` per event for deduplication (7-day window).
- **Sessions:** Use a consistent `session_id` within a session; for server-side, use the UNIX timestamp of the first session event.

## Structural Patterns

- **A/B experiments:** Track as list user properties, not events
- **Errors:** One `Error Encountered` event with `error_type`/`error_category` property
- **E-commerce:** Use `product_engagement` (items in this action) + `cart_contents` (full cart snapshot) arrays
- **B2B:** Instrument at least one group type (`org_id`, `account_id`)
- **Property consistency for funnels:** Capture the same property (e.g., `product_id`) across all events in a funnel

## Category Assignment

Use the Amplitude category metadata field — don't embed prefixes in event names. Common categories:

| Category | Purpose | Examples |
|----------|---------|---------|
| Lifecycle | User journey milestones | Signup Completed, Trial Started, Subscription Cancelled |
| Feature | Core product functionality | Task Created, Document Edited, Report Generated |
| Engagement | Navigation and UI interaction | Page Viewed, Button Clicked, Search Performed |
| Transaction | Revenue events | Purchase Completed, Checkout Started, Refund Requested |
| System | Technical health | Error Occurred, API Request Completed, Timeout Occurred |
| Growth | Acquisition and referral | Invite Sent, Share Completed, Referral Reward Earned |

**Assignment heuristics:**
- If an event represents a first-time or milestone user action (signup, first purchase, first invite), prefer **Lifecycle** over Feature or Transaction.
- If an event records a click or view that is not a core product action, prefer **Engagement** over Feature.
- Integration-sourced events (`[Appboy]`, `[Adjust]`, etc.) may not fit neatly — assign System or Growth based on the integration's purpose, or leave unassigned.
- When the correct category is ambiguous, ask the customer rather than guessing.
