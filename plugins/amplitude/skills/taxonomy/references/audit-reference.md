# Audit reference

Scoring, detection signals, audit metrics, and metadata examples for the
`taxonomy` skill.

## Scoring and Prioritizing Issues

Three dimensions:

### 1. Issue Impact

| Level | Points | Definition | Examples |
|-------|--------|------------|---------|
| HIGH | 3 | Name is ambiguous — analyst cannot reliably interpret it | Jargon, acronyms, blob words, confusable names |
| MEDIUM | 2 | Name is interpretable but taxonomy is messier for it | Breaking the customer's declared standard, convention outliers, unexpected events not on plan |
| LOW | 1 | Name is clear; issue is missing polish | Missing description when name is self-explanatory |

### 2. Event Importance

- **Query frequency:** 30/60/90/180-day counts — high-query events affect more analyses
- **Volume:** High-volume = more cost and risk
- **First seen:** Very recent = validate early before issues compound
- **Last seen:** Distant = staleness signal

### 3. Effort

- **Low:** Metadata-only changes (descriptions, display names, categories, tags, hiding)
- **Medium:** Requires stakeholder validation or dependency checks
- **High:** Requires codebase changes or integration reconfiguration

**Prioritization:** Lead with high-impact issues on high-importance events. Stale/test events are quick wins — surface them below real data quality problems.

**Health grade:** (Total Points Earned / Total Points Possible) x 100%
- 0-49%: Needs Improvement
- 50-79%: Meets Expectations
- 80-100%: Exceeds Expectations

## Detection Signals and Thresholds

Default lookback: **180 days**.

| Signal | Priority | Action |
|--------|----------|--------|
| Semantically unclear name | HIGH | Add display name + description |
| Missing description (unclear name) | HIGH | Add description following AI readiness formula |
| Semantic duplicate (true — same meaning, different casing) | HIGH | Merge or disambiguate |
| Semantic duplicate (similar — different names, same action) | HIGH | Investigate; merge or disambiguate |
| Zero volume (180 days) | MEDIUM | Investigate before acting |
| Zero queries (180 days) | MEDIUM | Check asset dependencies first |
| Duplicate property across event + user scope | MEDIUM | Clarify correct source of truth |
| Missing description (clear name) | LOW | Add description; deprioritize |
| Missing category | LOW | Add category |
| Breaks a customer-declared rule (Data → Settings or AI Context) | MEDIUM | Fix on a branch; cite the rule and its source |
| Value outside a customer's allowed list | MEDIUM; HIGH when ingested data already uses the value | Fix the allowed values on a branch; ask what the stray value should map to |
| Naming convention outlier (no customer rule) | LOW | Flag for future realignment |
| Unexpected event/property | LOW | Add to plan or block after review |
| Stale (last seen beyond lookback) | LOW | Quick win — schedule for deprecation |
| Single-day (first seen = last seen) | LOW | Quick win — likely test; verify first |
| Test/QA artifact (`test_`, `debug_`, `tmp_`, `_qa`) | LOW | Quick win — standard deprecation process |

**Exception:** When customer is near quota, Stale/Single-day/Test signals become elevated priority.

## Key Audit Metrics

| Metric | Impact |
|--------|--------|
| % of types at quota limit | HIGH when >90% |
| New types added in last 7 days (spike = possible dynamic value leak) | HIGH if spike |
| Total event volume change in last 7 days | HIGH if unexpected |
| Number of duplicate types by name | HIGH |
| Group types not instrumented (B2B products) | HIGH |
| A/B experiments tracked as events instead of user properties | MEDIUM |
| Events with zero queries in 180 days | MEDIUM |
| Events with zero volume in 180 days | MEDIUM |
| Single-day events | MEDIUM |
| % of live events with descriptions | LOW |
| % of live events with categories | LOW |
| Number of Unexpected events/properties | LOW |
| Naming convention inconsistencies | LOW |

## Good vs. Bad Metadata Examples

**Display names:**

| Before | After |
|--------|-------|
| `catSelectClick` | `Category Selected` |
| `pgVw` | `Page Viewed` |
| `ord_compl_v2` | `Order Completed` |
| `usr_prop_acct_tier` | `Account Tier` |

**Descriptions:**

| Bad (implementation-focused) | Good (intent + context) |
|------------------------------|------------------------|
| "Fired on click handler for nav component" | "Triggered when a customer selects a product category from the navigation menu. Example categories: Electronics, Apparel, Home." |
| "Event fired on submit" | "Triggered when a user completes checkout and confirms their order. Includes all line items, discounts applied, and final order total." |
| "See tracking plan" | "Fired the first time a new user completes onboarding by verifying their email. Fires once per user lifetime only." |
