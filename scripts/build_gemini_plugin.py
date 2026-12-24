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
        # Point references to other skills at their Gemini names.
        body = re.sub(r"`([a-z-]+)`", lambda m: f"`{names.get(m.group(1), m.group(1))}`", body)
        # The experiment deep-dive skill is over Google's length limit, so it isn't included.
        body = re.sub(
            r"For deep-dive analysis of a specific experiment, use the `analyze-experiment(-consolidated)?` skill instead\.",
            "If the user wants a deep dive on one experiment, link them to it in Amplitude.",
            body,
        )
        header = f"---\nname: {name}\ndescription: {json.dumps(description)}\n---\n"
        files[Path(name) / "SKILL.md"] = header + body.rstrip() + "\n"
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
