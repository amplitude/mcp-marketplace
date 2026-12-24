#!/usr/bin/env python3
"""Build or check the skills in plugins/amplitude-gemini.

Skill bodies come from plugins/amplitude/skills. Google requires every skill
name to start with the partner brand and every description to say when not to
use the skill, so this script supplies the name and description.

  python3 scripts/build_gemini_plugin.py          # rebuild the skills
  python3 scripts/build_gemini_plugin.py --check  # fail if they are stale or break a rule
"""

import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "plugins/amplitude/skills"
PLUGIN = ROOT / "plugins/amplitude-gemini"

# source skill -> (Gemini skill name, description)
SKILLS = {
    "build-charts-with-typed-params": (
        "amplitude-create-chart",
        "Builds Amplitude charts from a plain-language question, covering segmentation, funnels, "
        "retention, sessions, and data tables. Use when the user asks to \"create a chart\", "
        "\"show daily active users\", \"build a funnel\", or change a saved chart. Don't use for "
        "explaining an existing chart link (use amplitude-analyze-chart) or building a full "
        "dashboard (use amplitude-create-dashboard).",
    ),
    "chart-link-analysis": (
        "amplitude-analyze-chart",
        "Answers questions from an Amplitude chart or dashboard link by reading its definition and "
        "data. Use when the user pastes an Amplitude URL or asks \"what does this chart show\" or "
        "\"why did this metric change\". Don't use for creating a chart from scratch (use "
        "amplitude-create-chart) or reviewing a whole dashboard (use amplitude-analyze-dashboard).",
    ),
    "create-dashboard": (
        "amplitude-create-dashboard",
        "Builds Amplitude dashboards from goals or existing charts, organized into clear sections. "
        "Use when the user asks to \"create a dashboard\", \"build a KPI dashboard\", or \"put these "
        "charts together\". Don't use for a single chart (use amplitude-create-chart) or reviewing "
        "an existing dashboard (use amplitude-analyze-dashboard).",
    ),
    "analyze-dashboard": (
        "amplitude-analyze-dashboard",
        "Reviews an Amplitude dashboard, surfacing key takeaways, anomalies, and areas of concern. "
        "Use when the user asks to \"analyze this dashboard\", \"summarize our dashboard\", or "
        "\"prepare me for a metrics review\". Don't use for one chart (use amplitude-analyze-chart) "
        "or building a dashboard (use amplitude-create-dashboard).",
    ),
    "monitor-experiments-consolidated": (
        "amplitude-monitor-experiments",
        "Reviews active and recently completed Amplitude experiments and reports on the most "
        "important ones. Use when the user asks to \"check on experiments\", \"what experiments are "
        "running\", or \"experiment status\". Don't use for designing a new experiment or analyzing "
        "metrics unrelated to experiments.",
    ),
    "analyze-feedback": (
        "amplitude-analyze-feedback",
        "Groups customer feedback in Amplitude into themes such as feature requests, bugs, pain "
        "points, and praise. Use when the user asks \"what are customers saying\", \"summarize "
        "feedback\", or \"top complaints\". Don't use for behavioral metrics (use "
        "amplitude-create-chart) or a full opportunity review (use amplitude-discover-opportunities).",
    ),
    "analyze-account-health": (
        "amplitude-analyze-account-health",
        "Summarizes B2B account health in Amplitude from usage, engagement, risk signals, and "
        "expansion potential. Use when the user asks \"how is this account doing\", \"prepare for a "
        "renewal\", or \"prepare a QBR\". Don't use for product-wide metrics (use "
        "amplitude-create-chart).",
    ),
    "discover-opportunities": (
        "amplitude-discover-opportunities",
        "Finds and ranks product opportunities from Amplitude analytics, experiments, session "
        "replays, and feedback. Use when the user asks to \"find opportunities\", \"what should we "
        "build\", or \"where are we losing users\". Don't use for a single metric question (use "
        "amplitude-create-chart) or a feedback-only summary (use amplitude-analyze-feedback).",
    ),
}


# Tools each skill uses, listed in the skill's tool table.
TOOLS = {
    "get_amplitude_context": ("Read", "Lists the user's projects and returns project settings."),
    "get_from_url": ("Read", "Turns an Amplitude URL into an entity type and ID."),
    "search_amp_entities": ("Read", "Finds saved charts, dashboards, events, and other entities by name."),
    "get_amplitude_charts": ("Read", "Returns links, definitions, or data for saved charts. Needs chart IDs."),
    "query_amplitude_data": ("Read", "Runs a chart query. Needs `projectId` and a chart definition."),
    "render_amplitude_chart": ("Read", "Shows a queried chart to the user."),
    "use_amplitude_ai_feedback": ("Read", "Returns customer feedback themes and quotes. Needs `projectId`."),
    "get_amp_session_replay_info": ("Read", "Finds session replays and their events."),
    "use_amp_dashboards": ("Read and write", "Reads, creates, or edits dashboards, depending on `action`."),
    "use_amp_experiments": ("Read and write", "Reads, creates, or edits experiments, depending on `action`."),
    "use_amp_flags": ("Read and write", "Reads, creates, or edits feature flags, depending on `action`."),
    "use_amplitude_cohorts": ("Read and write", "Reads or creates cohorts, depending on `action`."),
}

# Skills that save something in Amplitude. The rest only read.
WRITES = {
    "amplitude-create-dashboard": (
        "Before creating or editing a dashboard, check that you have the project, the dashboard name, "
        "and working charts. Ask for anything missing, then show the user the plan and get their approval.",
        "After saving, confirm the dashboard ID that came back and give the user a link to the dashboard.",
    ),
}
READ_ONLY = (
    "This workflow only reads data. If the user asks to create or change something in Amplitude, "
    "describe the change and get their approval first.",
    "Check that the results cover the period and project the user asked about, then link the charts "
    "or other sources you used.",
)

# Source wording that breaks Google's rules or doesn't apply in Gemini.
REPLACEMENTS = (
    # The experiment deep-dive skill is over Google's length limit, so it isn't included.
    (
        "For deep-dive analysis of a specific experiment, use the `analyze-experiment` skill instead.",
        "If the user wants a deep dive on one experiment, link them to it in Amplitude.",
    ),
    ("**CRITICAL: Never show raw metric IDs to the user.** If", "**Refer to metrics by name.** If"),
    (
        "Confirm the event is still arriving with `check_for_recent_event_ingestion`.",
        "If the result is still empty, tell the user the event may have stopped arriving.",
    ),
    ("\ufe0f", ""),  # invisible character after some emoji
)
TERMINAL_NOTE = re.compile(r" In terminal mode, don't share your sources.*?keep the main response clean\.")


def workflow(name, body):
    tools = [tool for tool in TOOLS if tool in body]
    if "get_amplitude_context" not in tools:
        tools.insert(0, "get_amplitude_context")
    before_write, after = WRITES.get(name, READ_ONLY)
    rows = "\n".join(f"| `{tool}` | {TOOLS[tool][0]} | {TOOLS[tool][1]} |" for tool in tools)
    return (
        "\n## Available MCP tools\n\n"
        "| Tool | Mode | Purpose |\n| --- | --- | --- |\n"
        f"{rows}\n\n"
        "## Standard workflow\n\n"
        "1. **Find the project and IDs.** Call `get_amplitude_context` to find the project, unless the "
        "user gave an Amplitude URL. Look up names and IDs with the tools above. Never guess them.\n"
        "2. **Read only what you need.** Limit queries to the project, dates, and segments that answer "
        "the question.\n"
        f"3. **Check before changing anything.** {before_write}\n"
        f"4. **Verify the result.** {after}\n\n"
        "Follow the detailed instructions below within these four steps.\n"
    )


def split_skill(path):
    match = re.match(r"---\n.*?\n---\n(.*)", path.read_text(encoding="utf-8"), re.S)
    if not match:
        raise SystemExit(f"{path}: missing frontmatter")
    return match.group(1)


def render():
    files = {}
    names = {source: name for source, (name, _) in SKILLS.items()}
    names["analyze-chart"] = "amplitude-analyze-chart"
    names["create-chart"] = "amplitude-create-chart"
    names["monitor-experiments"] = "amplitude-monitor-experiments"
    for source, (name, description) in SKILLS.items():
        body = split_skill(SOURCE / source / "SKILL.md")
        body = body.replace("`analyze-experiment-consolidated`", "`analyze-experiment`")
        for before, after in REPLACEMENTS:
            body = body.replace(before, after)
        body = TERMINAL_NOTE.sub("", body)
        # Point references to other skills at their Gemini names.
        body = re.sub(r"`([a-z-]+)`", lambda m: f"`{names.get(m.group(1), m.group(1))}`", body)
        header = f"---\nname: {name}\ndescription: {json.dumps(description)}\n---\n"
        files[Path(name) / "SKILL.md"] = header + workflow(name, body) + body.rstrip() + "\n"
        for extra in sorted((SOURCE / source).rglob("*")):
            if extra.is_file() and extra.name != "SKILL.md":
                files[Path(name) / extra.relative_to(SOURCE / source)] = extra.read_text(encoding="utf-8")
    return files


def problems(files):
    found = []
    source_names = {p.name for p in SOURCE.iterdir()}
    for name, description in SKILLS.values():
        if not name.startswith("amplitude-") or len(name) > 64:
            found.append(f"{name}: bad name")
        if len(description) > 1024 or "Don't use for" not in description:
            found.append(f"{name}: bad description")
        text = files[Path(name) / "SKILL.md"]
        if len(text.splitlines()) > 500 or len(text.split()) >= 3000:
            found.append(f"{name}: over 500 lines or 3,000 words")
    for path, text in files.items():
        for ref in re.findall(r"`([a-z-]+)`", text):
            if ref in source_names:
                found.append(f"{path}: refers to `{ref}`, which this plugin does not include")
        if re.search(r"\.\./|<IMPORTANT>|<SYSTEM>|\b(brew|npm|pip) install\b|curl [^\n]*\|", text):
            found.append(f"{path}: contains text Google's scanner blocks")
        if any(unicodedata.category(c) == "Cf" or "\ufe00" <= c <= "\ufe0f" for c in text):
            found.append(f"{path}: contains invisible characters")
        if re.search(r"(?i)(don't|do not|never) (share|tell|mention|show|reveal)\b", text):
            found.append(f"{path}: tells the agent to hide something from the user")
    manifest = json.loads((PLUGIN / ".gemini-plugin/plugin.json").read_text(encoding="utf-8"))
    expected = sorted(f"./skills/{name}/SKILL.md" for name, _ in SKILLS.values())
    if sorted(manifest["skills"]) != expected:
        found.append("plugin.json: skills list does not match")
    for required in (".mcp.json", "README.md", "CHANGELOG.md", "LICENSE"):
        if not (PLUGIN / required).is_file():
            found.append(f"missing {required}")
    return found


def main():
    files = render()
    skills_dir = PLUGIN / "skills"
    if "--check" in sys.argv[1:]:
        actual = {
            p.relative_to(skills_dir): p.read_text(encoding="utf-8")
            for p in skills_dir.rglob("*")
            if p.is_file()
        }
        found = problems(files)
        if actual != files:
            found.append("skills are out of date; run python3 scripts/build_gemini_plugin.py")
    else:
        for path, text in files.items():
            target = skills_dir / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
        found = problems(files)
    for problem in found:
        print(problem)
    print(f"{len(SKILLS)} skills, {len(found)} problems")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
