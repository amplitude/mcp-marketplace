---
name: amplitude-analyze-feedback
description: "Groups customer feedback in Amplitude into themes such as feature requests, bugs, pain points, and praise. Use when the user asks \"what are customers saying\", \"summarize feedback\", or \"top complaints\". Don't use for behavioral metrics (use amplitude-create-chart) or a full opportunity review (use amplitude-discover-opportunities)."
---

## Available MCP tools

| Tool | Mode | Purpose |
| --- | --- | --- |
| `get_amplitude_context` | Read | Lists the user's projects and returns project settings. |
| `use_amplitude_ai_feedback` | Read | Returns customer feedback themes and quotes. Needs `projectId`. |
| `use_amplitude_cohorts` | Read and write | Reads or creates cohorts, depending on `action`. |

## Standard workflow

1. **Find the project and IDs.** Call `get_amplitude_context` to find the project, unless the user gave an Amplitude URL. Look up names and IDs with the tools above. Never guess them.
2. **Read only what you need.** Limit queries to the project, dates, and segments that answer the question.
3. **Check before changing anything.** This workflow only reads data. If the user asks to create or change something in Amplitude, describe the change and get their approval first.
4. **Verify the result.** Check that the results cover the period and project the user asked about, then link the charts or other sources you used.

Follow the detailed instructions below within these four steps.

# Analyze Feedback

Perform comprehensive feedback reviews, investigate specific feature requests, understand customer sentiment, then prepare concise but actionable voice-of-customer presentations

## Instructions

### Step 1: Understand Available Sources

Use `Amplitude:use_amplitude_ai_feedback` with `facet: "sources"` to see which feedback channels are connected (surveys, support, app reviews, etc.).

### Step 2: Get Themed Insights

Use `Amplitude:use_amplitude_ai_feedback` with `facet: "insights"` and appropriate filters:

- Filter by types: `request`, `complaint`, `lovedFeature`, `bug`, `painPoint`
- Filter by date range for recent feedback
- Filter by source for channel-specific analysis

### Step 3: Drill Into Specific Themes

For top insights, use `Amplitude:use_amplitude_ai_feedback` with `facet: "mentions"` to see the actual user feedback driving each theme.

### Step 4: Connect to User Segments

Use `Amplitude:use_amplitude_cohorts` with `action: "list"` to understand if feedback themes correlate with:

- User tenure (new vs. established)
- Plan type (free vs. paid)
- Usage level (power users vs. casual)

### Step 5: Present Findings

Structure as:

1. **Summary**: Concise one-liner explaining the number of feedback sources and mentions analyzed along with the key takeaways from the analysis.
2. **Urgent Issues 🚩**: Top bugs, issues, or pain-points noted by customers. Share 3-4 themes here unless prompted otherwise.
3. **Top Feature Requests 💡**: Top feature requests noted by customers. Share 3-4 themes here unless prompted otherwise.
4. **Praises ❤**: Top praises or loved features noted by customers. Share 1-2 themes here unless prompted otherwise.
5. **Sentiment Analysis**: Share a very concise overview of the themes, sentiment on a scale from 1-5 (5 being highest), and snippets of evidence.
6. **Prioritized Recommendations**: Very concise section recapping the top 3-7 specific actionable recommendations (unless prompted otherwise) to follow-up on. Inlcude [p0],[p1],[p2],[p3] in front of each title to help size priority with p0 being most urgent and p3 being least.

## Best Practices
- Be comprehensive in your investigation and analysis but concise and actionable in your response. 
- Do not repeat duplicate sections or the same takeaway multiple times.
- Include 1-2 representative quotes for each theme. Prioritize the best quotes that explains the theme. Include when it was received and what source it came from. If the quote is long, only quote the relevant section tied to the theme.
- When describing a theme, include the mention volumes, key sources, and recency in a concise manner.
- Each theme should have consistent formatting like:
    Concise But Descriptive Theme Name (X mentions)
    Actionable one-line description or multiple concise bullet-points explaining what the specific issue or request or praise is, what time period the feedback was relevant for, and key sources the theme came from
    - "Customer quote backing the theme" - Source name (Received date)
    - "Customer quote backing the theme" - Source name (Received date)
- For the Prioritized Recommendations section, each recommendation should just be 1 concise but actionable bullet-point instead of a long theme overview.
- Do not recap what you did at the very end and just end after the concise prioritized recommendations.
- Connect feedback to behavioral data when possible.
