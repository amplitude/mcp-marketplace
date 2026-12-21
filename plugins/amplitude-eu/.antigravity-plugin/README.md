# Amplitude (EU)

Connect Antigravity to Amplitude's hosted MCP server in the EU to query product data, create and update charts and dashboards, analyze experiments, manage cohorts, and maintain event and property definitions. Every action uses your existing Amplitude permissions.

Use this plugin if your Amplitude organization is hosted in the EU (you sign in at `app.eu.amplitude.com`). Otherwise, install the `amplitude` plugin, which connects to the US server.

## Requirements

- An Amplitude account in an EU-hosted organization, with access to at least one project.

## Setup

1. Install the plugin from the Marketplace, or from the CLI:

   ```bash
   agy plugin install amplitude-eu@antigravity-plugins-partners
   ```

2. The first time the agent uses an Amplitude tool, your browser opens the Amplitude EU sign-in page. Sign in and approve access.
3. Ask: "What Amplitude projects can I access?" A list of your projects confirms the connection.

Sign in to only one Amplitude organization during the sign-in flow. Being signed in to several organizations at once can cause it to fail.

This plugin connects to `https://mcp.eu.amplitude.com/mcp`. Install either this plugin or `amplitude`, not both.

## What you can do

- Query events, users, funnels, retention, and other product metrics.
- Find, read, create, and edit charts and dashboards.
- Analyze and monitor experiments and feature flags.
- Create and manage cohorts.
- Review and update event and property definitions in your tracking plan.
- Use bundled skills for chart analysis, dashboard reviews, daily and weekly briefs, opportunity discovery, and analytics instrumentation.

## Example prompts

- "Show daily active users for my Amplitude project over the last 30 days"
- "Find our saved retention chart in Amplitude and summarize what changed"
- "Create a dashboard for our onboarding funnel"
- "Should we ship the checkout experiment?"

## Documentation and support

- [Amplitude MCP documentation](https://amplitude.com/docs/amplitude-ai/amplitude-mcp)
- [Contact Amplitude support](https://help.amplitude.com/hc/en-us/requests/new)
