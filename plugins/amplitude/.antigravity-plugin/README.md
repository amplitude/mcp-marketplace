# Amplitude

Connect Antigravity to Amplitude's hosted MCP servers (US and EU) to query product data, create and update charts and dashboards, analyze experiments, manage cohorts, and maintain event and property definitions. Every action uses your existing Amplitude permissions.

## Requirements

- An Amplitude account with access to at least one project.

## Setup

1. Install the plugin from the Marketplace, or from the CLI:

   ```bash
   agy plugin install amplitude@antigravity-plugins-partners
   ```

2. In **Plugins → Installed → Amplitude**, choose **Sign in** on the server for your region, then sign in and approve access:
   - `amplitude` for US-hosted organizations (`app.amplitude.com`)
   - `amplitude-eu` for EU-hosted organizations (`app.eu.amplitude.com`)
3. Ask: "What Amplitude projects can I access?" A list of your projects confirms the connection.

Sign in to only one Amplitude organization during the sign-in flow. Being signed in to several organizations at once can cause it to fail.

The server for the other region stays unconnected and is not used. To hide it, disable it from its menu in the MCP manager, or run `agy mcp disable amplitude-eu` (or `agy mcp disable amplitude` for EU organizations).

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
