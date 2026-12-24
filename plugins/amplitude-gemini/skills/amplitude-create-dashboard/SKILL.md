---
name: amplitude-create-dashboard
description: "Builds Amplitude dashboards from goals or existing charts, organized into clear sections. Use when the user asks to \"create a dashboard\", \"build a KPI dashboard\", or \"put these charts together\". Don't use for a single chart (use amplitude-create-chart) or reviewing an existing dashboard (use amplitude-analyze-dashboard)."
---

## Available MCP tools

| Tool | Mode | Purpose |
| --- | --- | --- |
| `get_amplitude_context` | Read | Lists the user's projects and returns project settings. |
| `search_amp_entities` | Read | Finds saved charts, dashboards, events, and other entities by name. |
| `get_amplitude_charts` | Read | Returns links, definitions, or data for saved charts. Needs chart IDs. |
| `query_amplitude_data` | Read | Runs a chart query. Needs `projectId` and a chart definition. |
| `use_amp_dashboards` | Read and write | Reads, creates, or edits dashboards, depending on `action`. |

## Standard workflow

1. **Find the project and IDs.** Call `get_amplitude_context` to find the project, unless the user gave an Amplitude URL. Look up names and IDs with the tools above. Never guess them.
2. **Read only what you need.** Limit queries to the project, dates, and segments that answer the question.
3. **Check before changing anything.** Before creating or editing a dashboard, check that you have the project, the dashboard name, and working charts. Ask for anything missing, then show the user the plan and get their approval.
4. **Verify the result.** After saving, confirm the dashboard ID that came back and give the user a link to the dashboard.

Follow the detailed instructions below within these four steps.

# Create Dashboard

Create new team or initiative dashboards, organize scattered charts, build executive reporting, or set up review cadence dashboards.

## Instructions

### Step 0: Discovery (if unfamiliar with the feature)

Before building, understand what you're tracking:
- Search for existing dashboards/charts related to the topic
- Inspect the connected catalog and use its taxonomy search/read capabilities
  to find relevant events and segmentation properties; never guess names or
  scopes
- Ask user for clarification on primary goals, key segments, or time horizons

### Step 1: Define Dashboard Purpose

Clarify:

- Who is the audience?
- What decisions will it inform?
- How frequently will it be reviewed?
- What's the narrative structure?

### Step 2: Gather or Create Charts

**If existing charts found (>5 relevant):**
- Use `Amplitude:search_amp_entities` to find relevant existing charts
- Use `Amplitude:get_amplitude_charts` with `include: "definition"` to retrieve their definitions
- Identify gaps that need new charts

**If few/no charts exist (<5 relevant):**
- Switch to "greenfield build" mode
- Use `Amplitude:query_amplitude_data` to create needed charts
- Keep the returned chart edit IDs; `use_amp_dashboards` promotes them when creating the dashboard
- Consider searching for relevant events first with entityTypes: ["EVENT", "CUSTOM_EVENT"]

**Creating new charts:**
- Prototype with `query_amplitude_data` to verify data
- Collect the returned chart edit IDs before creating the dashboard

### Step 3: Plan the Layout

Organize into logical sections:

1. **Summary Row**: Key metrics at a glance (headline view)
2. **Trend Section**: How things are changing
3. **Breakdown Section**: Segments and dimensions
4. **Detail Section**: Supporting analyses

### Step 4: Create the Dashboard

Use `Amplitude:use_amp_dashboards` with `action: "create"` and:

- Clear, descriptive name
- Rows with appropriate heights (375, 500, 625, or 750px)
- Charts sized appropriately (3-12 columns)
- Rich text headers for sections
- Chart display configurations in chartMetas:
  - `metric_only`: Headline KPIs (single number)
  - `series`: Trend lines (default view)
  - `converted`: Funnels (conversion view)
  - `table`: Data tables

### Step 5: Add Context

Include rich text blocks for:

- Dashboard purpose and audience
- How to interpret key metrics
- Links to related resources
- Last updated or review schedule

## Layout Guidelines

| Content Type     | Suggested Width | Suggested Height |
|------------------|-----------------|------------------|
| Headline metric  | 3-4 columns     | 375px            |
| Trend chart      | 6-12 columns    | 500px            |
| Comparison chart | 6 columns       | 500px            |
| Detailed table   | 12 columns      | 625px            |
| Section header   | 12 columns      | 375px            |

## Best Practices

- Put most important metrics above the fold
- Use consistent chart sizing within rows
- Group related metrics together
- Add explanatory text for complex metrics
- Ask user about focus areas if multiple valid approaches exist
- Create charts in batches to minimize tool calls

## Common Issues

**Query errors (500/400):**
- Simplify: remove complex groupBy, reduce date ranges, avoid nested properties
- Verify events/properties exist using search first
- Use eventsSegmentation with groupBy instead of dataTableV2 for top N lists

**No data returned:**
- Check event names are exact matches (case-sensitive)
- Verify date range covers when events were tracked
- Confirm user segments aren't too restrictive
