#!/usr/bin/env python3
"""
Ywiky — connect coding agents to the project docs check

Adds a short project-docs rule to the global instructions of every coding
agent found on this machine, so a task which changed code ends with its docs
updated (CHANGELOG.md + wiki hub) and "update the docs" / "문서까지 해줘"
works in any of them. The Stop hook is opt-in (--hooks):

  agent        global rule (always loaded)    Stop hook (asks once at the end)
  Claude Code  ~/.claude/CLAUDE.md            ~/.claude/settings.json
  Codex        ~/.codex/AGENTS.md             ~/.codex/hooks.json  (trust it once in /hooks)
  Cursor       (paste into Settings > Rules)  ~/.cursor/hooks.json
  Antigravity  ~/.gemini/GEMINI.md            ~/.gemini/config/hooks.json

An agent counts as installed when its home folder exists. Every file is
backed up once (<file>.ywiky-backup) before the first change, the rule sits
between ywiky markers, and running this again changes nothing.

Usage:
  python3 scripts/install_agents.py                    # rule for all detected agents
  python3 scripts/install_agents.py --hooks            # rule + Stop hook
  python3 scripts/install_agents.py --agents claude,codex
  python3 scripts/install_agents.py --dry-run          # show what would change
  python3 scripts/install_agents.py --uninstall        # remove rules and hooks
Pure stdlib.
"""
import argparse
import json
import pathlib
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
CHECK = HERE / "project_check.py"
START = "<!-- ywiky:project-docs:start -->"
END = "<!-- ywiky:project-docs:end -->"
MARK = "project_check.py"  # identifies our hook entries
AGENTS = ("claude", "codex", "cursor", "antigravity")
NAMES = {"claude": "Claude Code", "codex": "Codex", "cursor": "Cursor", "antigravity": "Antigravity"}


def home() -> pathlib.Path:
    return pathlib.Path.home()


def agent_dir(agent: str) -> pathlib.Path:
    return home() / {"claude": ".claude", "codex": ".codex", "cursor": ".cursor", "antigravity": ".gemini"}[agent]


def detected() -> list:
    return [a for a in AGENTS if agent_dir(a).is_dir()]


def hook_command(agent: str) -> str:
    py = pathlib.Path(sys.executable).as_posix() if sys.executable else "python3"
    return f'"{py}" "{CHECK.as_posix()}" --hook {agent}'


def rule_text(wiki_root: str) -> str:
    return "\n".join([
        START,
        "## Project docs (Ywiky)",
        "When a task changes code in a git project, finish it by updating docs, in this order:",
        "1. CHANGELOG.md in the repo (create it if missing, newest entry on top): what changed, how it was verified, version/commit.",
        f"2. The wiki hub {wiki_root}/projects/<project>.md, <project> = repo folder name (create it from {(ROOT / 'templates' / 'project-hub.md').as_posix()} if missing): status line, Remaining, last 3 Recent entries. Summary and links only, never copied CHANGELOG detail.",
        "3. README.md only if setup, usage or structure changed.",
        f"4. If {wiki_root}/reports/ exists: one bullet under today's heading in reports/worklog-YYYY-MM.md, linking the CHANGELOG and the hub.",
        f"Then run: {hook_command('x').rsplit(' --hook', 1)[0]}",
        "Do not call the task done while it reports docs behind.",
        "When the user asks to write or update project docs (\"update the docs\", \"문서 업데이트\", \"문서까지 해줘\"), do the same steps even if nothing is flagged.",
        f"Full procedure: {(ROOT / 'SKILL.md').as_posix()}, section \"Project docs\". Never read or copy secrets or keystores; refer to them by path only.",
        END,
    ])


def backup(path: pathlib.Path, dry: bool) -> None:
    bak = path.with_name(path.name + ".ywiky-backup")
    if path.exists() and not bak.exists() and not dry:
        shutil.copy2(path, bak)


def write(path: pathlib.Path, text: str, dry: bool) -> bool:
    old = path.read_text(encoding="utf-8") if path.exists() else None
    if old == text:
        return False
    if not dry:
        backup(path, dry)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return True


def strip_block(text: str) -> str:
    while START in text and END in text.split(START, 1)[1]:
        before, rest = text.split(START, 1)
        after = rest.split(END, 1)[1]
        text = before.rstrip("\n") + ("\n\n" if before.strip() and after.strip() else "\n" if before.strip() else "") + after.lstrip("\n")
    return text


def set_rule(path: pathlib.Path, block, dry: bool) -> bool:
    old = path.read_text(encoding="utf-8") if path.exists() else ""
    base = strip_block(old)
    if block is None:
        new = base
    else:
        new = (base.rstrip("\n") + "\n\n" if base.strip() else "") + block + "\n"
    if block is None and not path.exists():
        return False
    return write(path, new, dry)


def load_json(path: pathlib.Path) -> dict:
    if not path.exists() or not path.read_text(encoding="utf-8").strip():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path} is not a JSON object")
    return data


def ours(entry) -> bool:
    return MARK in json.dumps(entry)


def set_hook(agent: str, install: bool, dry: bool) -> bool:
    cmd = hook_command(agent)
    if agent == "claude":
        path = agent_dir(agent) / "settings.json"
        data = load_json(path)
        hooks = data.setdefault("hooks", {})
        stop = [e for e in hooks.get("Stop", []) if not ours(e)]
        if install:
            stop.append({"hooks": [{"type": "command", "command": cmd}]})
        hooks["Stop"] = stop
        if not stop:
            hooks.pop("Stop")
        if not hooks:
            data.pop("hooks")
    elif agent == "codex":
        path = agent_dir(agent) / "hooks.json"
        data = load_json(path)
        hooks = data.setdefault("hooks", {})
        stop = [e for e in hooks.get("Stop", []) if not ours(e)]
        if install:
            stop.append({"hooks": [{"type": "command", "command": cmd, "timeout": 30,
                                    "statusMessage": "Ywiky: checking project docs"}]})
        hooks["Stop"] = stop
        if not stop:
            hooks.pop("Stop")
    elif agent == "cursor":
        path = agent_dir(agent) / "hooks.json"
        data = load_json(path)
        data.setdefault("version", 1)
        hooks = data.setdefault("hooks", {})
        stop = [e for e in hooks.get("stop", []) if not ours(e)]
        if install:
            stop.append({"command": cmd})
        hooks["stop"] = stop
        if not stop:
            hooks.pop("stop")
    else:  # antigravity
        path = agent_dir(agent) / "config" / "hooks.json"
        data = load_json(path)
        data.pop("ywiky-project-docs", None)
        if install:
            data["ywiky-project-docs"] = {"Stop": [{"type": "command", "command": cmd, "timeout": 30}]}
    if not install and not path.exists():
        return False
    return write(path, json.dumps(data, indent=2, ensure_ascii=False) + "\n", dry)


def hook_file(agent: str) -> pathlib.Path:
    return {"claude": agent_dir("claude") / "settings.json", "codex": agent_dir("codex") / "hooks.json",
            "cursor": agent_dir("cursor") / "hooks.json",
            "antigravity": agent_dir("antigravity") / "config" / "hooks.json"}[agent]


def rule_file(agent: str):
    return {"claude": agent_dir("claude") / "CLAUDE.md",
            "codex": agent_dir("codex") / "AGENTS.md",
            "antigravity": agent_dir("antigravity") / "GEMINI.md"}.get(agent)


def wiki_root_setting() -> str:
    sys.path.insert(0, str(HERE))
    import ingest  # noqa: E402
    root = ingest.wiki_root(ingest.load_config())
    return root.as_posix()


def track_all() -> bool:
    """Make sure config says project_docs: all. Returns True when it was added."""
    sys.path.insert(0, str(HERE))
    import ingest  # noqa: E402
    if "project_docs" in ingest.load_config():
        return False
    path = ingest.config_path()
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text + ("" if not text or text.endswith("\n") else "\n") + "project_docs: all\n", encoding="utf-8")
    return True


def run(agents: list, install: bool = True, dry: bool = False, out=print, hooks: bool = False) -> list:
    """Install the rule (and, with hooks=True, the Stop hook) for each agent; uninstall removes both."""
    changed = []
    wiki = wiki_root_setting()
    block = rule_text(wiki) if install else None
    if install and dry:
        out(f"  · config: project_docs: all would be added if missing; wiki folder {wiki}/projects")
    if install and not dry:
        (pathlib.Path(wiki) / "projects").mkdir(parents=True, exist_ok=True)
        if track_all():
            out(f"  ✅ config: project_docs: all (every git repo gets docs after code changes)")
    for agent in agents:
        notes = []
        rf = rule_file(agent)
        try:
            if rf is not None and set_rule(rf, block, dry):
                changed.append(rf)
                notes.append(f"rule {rf}")
            if (hooks or not install) and set_hook(agent, install, dry):
                notes.append(f"stop hook {hook_file(agent)}")
                changed.append(agent)
        except (ValueError, OSError) as exc:
            out(f"  ⚠️  {NAMES[agent]}: skipped ({exc})")
            continue
        verb = "would update" if dry else ("set up" if install else "removed")
        out(f"  {'✅' if notes else '·'} {NAMES[agent]}: {verb + ' ' + ', '.join(notes) if notes else 'already up to date'}")
        if install and agent == "codex" and notes and not dry:
            out("     Codex asks you to trust new hooks once: open Codex and run /hooks.")
        if install and agent == "cursor" and not dry:
            out("     Cursor has no global rules file: paste the rule into Cursor Settings > Rules"
                + (" (the stop hook already carries it)." if hooks else ", or use --hooks."))
    return changed


def main() -> int:
    parser = argparse.ArgumentParser(description="Connect coding agents to Ywiky project docs")
    parser.add_argument("--agents", default="", help="comma list: claude,codex,cursor,antigravity (default: detected)")
    parser.add_argument("--hooks", action="store_true",
                        help="also add a Stop hook that sends the agent back once when docs lag the code")
    parser.add_argument("--uninstall", action="store_true", help="remove Ywiky rules and hooks")
    parser.add_argument("--dry-run", action="store_true", help="show changes without writing")
    args = parser.parse_args()
    if args.agents:
        agents = [a.strip().lower() for a in args.agents.split(",") if a.strip()]
        bad = [a for a in agents if a not in AGENTS]
        if bad:
            parser.error(f"unknown agent(s): {', '.join(bad)}")
    else:
        agents = detected()
    if not agents:
        print("No coding agents found (~/.claude, ~/.codex, ~/.cursor, ~/.gemini). Nothing to do.")
        return 0
    print(("Removing" if args.uninstall else "Connecting") + " Ywiky project docs: " + ", ".join(NAMES[a] for a in agents))
    run(agents, install=not args.uninstall, dry=args.dry_run, hooks=args.hooks)
    if not args.uninstall and not args.hooks:
        print("Rule only. To also enforce it at the end of each task: add --hooks")
    return 0


if __name__ == "__main__":
    sys.exit(main())
