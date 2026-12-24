# Amplitude for Gemini agent

Connects Gemini agent to Amplitude's hosted MCP server, with skills for charts, dashboards, experiments, feedback, and account health. Every action uses your existing Amplitude permissions.

## Requirements

- An Amplitude account with access to at least one project.
- An organization hosted in the US (`app.amplitude.com`). This package doesn't include the EU server.
- Permission in Amplitude for what you ask Gemini to do. Creating a dashboard needs a role that can create content.
- OAuth sign-in. The Amplitude MCP server supports the `all:read`, `all:write`, and `offline_access` scopes.

## Setup

1. Enable the Amplitude plugin in Gemini and sign in to Amplitude when prompted.
2. Ask "What Amplitude projects can I access?" A list of your projects confirms the connection.

## Skills

| Skill | What it does |
| --- | --- |
| `amplitude-create-chart` | Builds charts from a plain-language question |
| `amplitude-analyze-chart` | Explains a chart or dashboard link |
| `amplitude-create-dashboard` | Builds dashboards |
| `amplitude-analyze-dashboard` | Reviews a dashboard |
| `amplitude-monitor-experiments` | Reports on running and recent experiments |
| `amplitude-analyze-feedback` | Groups customer feedback into themes |
| `amplitude-analyze-account-health` | Summarizes B2B account health |
| `amplitude-discover-opportunities` | Finds and ranks product opportunities |

## Maintaining the skills

Don't edit `skills/` directly. Edit the source skill in `plugins/amplitude/skills`, then run `python3 scripts/build_gemini_plugin.py` from the repository root.

## Documentation and support

- [Amplitude MCP documentation](https://amplitude.com/docs/amplitude-ai/amplitude-mcp)
- [Contact Amplitude support](https://help.amplitude.com/hc/en-us/requests/new)
