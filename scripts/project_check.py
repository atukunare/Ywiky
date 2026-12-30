#!/usr/bin/env python3
"""
Ywiky — project docs check

Agents finish a task and forget to update the project's docs. This check
answers one question: did the code change after the docs last did?

  repo  CHANGELOG.md            detail, the source of truth for handoff
  wiki  <wiki_root>/projects/<project>.md   short hub: status, what's left

By default a repo with neither a CHANGELOG.md nor a wiki hub is skipped.
With `project_docs: all` in config (onboarding sets it), every git repo is
tracked: a repo with no docs yet is flagged once it has fresh code changes,
so the agent creates them.

Usage:
  python3 scripts/project_check.py [--repo PATH] [--project NAME]
  python3 scripts/project_check.py --hook [claude|codex|cursor|antigravity]

Hook mode reads the agent's Stop event on stdin and, when docs are behind,
asks the agent to keep going once in that agent's own format:
  claude       exit 2, reason on stderr        (Claude Code Stop)
  codex        {"decision": "block", ...}      (Codex Stop)
  cursor       {"followup_message": ...}       (Cursor stop)
  antigravity  {"decision": "continue", ...}   (Antigravity Stop)
It never asks twice in a row. Exit codes outside hook mode: 0 docs are
current (or the repo is not tracked), 1 docs are behind. Pure stdlib.
"""
import argparse
import json
import os
import pathlib
import subprocess
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ingest  # noqa: E402

DOC_SUFFIXES = {".md", ".markdown", ".mdx", ".txt", ".rst"}
HOOK_FORMATS = ("claude", "codex", "cursor", "antigravity")
FRESH_SECONDS = 6 * 3600  # "all" mode: a repo with no docs is flagged only after recent code work


def git(repo: pathlib.Path, *args: str) -> str:
    out = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip())
    return out.stdout


def repo_root(path: pathlib.Path):
    try:
        return pathlib.Path(git(path, "rev-parse", "--show-toplevel").strip())
    except (RuntimeError, FileNotFoundError):
        return None


def is_doc(rel: str) -> bool:
    return pathlib.PurePosixPath(rel).suffix.lower() in DOC_SUFFIXES


def find_changelog(repo: pathlib.Path):
    for child in repo.iterdir():
        if child.is_file() and child.name.lower() == "changelog.md":
            return child
    return None


def hub_path(config: dict, project: str):
    hubs = ingest.wiki_root(config) / (config.get("project_hubs_dir") or "projects")
    if not hubs.is_dir():
        return None
    want = project.lower()
    for child in hubs.iterdir():
        if child.is_file() and child.suffix.lower() == ".md" and child.stem.lower() == want:
            return child
    return None


def last_commit_time(repo: pathlib.Path, docs: bool) -> int:
    """Unix time of the newest commit touching code (docs=False) or a doc."""
    log = git(repo, "log", "--format=@%ct", "--name-only", "-n", "200")
    when = 0
    for line in log.splitlines():
        if line.startswith("@"):
            when = int(line[1:])
        elif line and is_doc(line) == docs:
            return when
    return 0


def dirty_files(repo: pathlib.Path):
    out = git(repo, "status", "--porcelain", "-z", "--untracked-files=all")
    files = []
    for entry in out.split("\0"):
        if len(entry) > 3:
            files.append(entry[3:])
    return files


def check(repo: pathlib.Path, project: str = "", config=None) -> list:
    """Return a list of problems; empty means the docs are current."""
    config = ingest.load_config() if config is None else config
    project = project or repo.name
    changelog = find_changelog(repo)
    hub = hub_path(config, project)
    track_all = str(config.get("project_docs", "")).strip().lower() == "all"
    if changelog is None and hub is None and not track_all:
        return []

    dirty = dirty_files(repo)
    dirty_code = [f for f in dirty if not is_doc(f)]
    code_time = last_commit_time(repo, docs=False)
    for rel in dirty_code:
        p = repo / rel
        if p.exists():
            code_time = max(code_time, int(p.stat().st_mtime))
    if not code_time:
        return []

    problems = []
    if changelog is None and hub is None:
        # Untracked repo in "all" mode: only nag after fresh code work, not for a read-only visit.
        if not dirty_code and time.time() - code_time > FRESH_SECONDS:
            return []
        problems.append("CHANGELOG.md not found (create it: newest entry on top)")
    if changelog is not None:
        rel = changelog.relative_to(repo).as_posix()
        if dirty_code and rel not in dirty:
            problems.append(f"{rel}: code has uncommitted changes but the changelog does not")
        elif not dirty_code:
            log = git(repo, "log", "-n", "1", "--format=%ct", "--", rel).strip()
            if log and int(log) < code_time:
                problems.append(f"{rel}: last code commit is newer than the last changelog entry")
    if hub is None:
        problems.append(f"wiki hub projects/{project}.md not found (create it from templates/project-hub.md)")
    elif int(hub.stat().st_mtime) < code_time:
        problems.append(f"wiki hub {hub}: older than the latest code change")
    return problems


def message(project: str, problems: list) -> str:
    lines = [f"Ywiky: docs for '{project}' are behind the code."]
    lines += [f"- {p}" for p in problems]
    lines.append("Before finishing: add this task to CHANGELOG.md (detail), then update the wiki hub's "
                 "status line, roadmap and recent work (summary only, no copied detail). "
                 f"Hub template: {TEMPLATE}. Full procedure: {SKILL} (section 'Project docs').")
    return "\n".join(lines)


TEMPLATE = (pathlib.Path(__file__).resolve().parent.parent / "templates" / "project-hub.md").as_posix()
SKILL = (pathlib.Path(__file__).resolve().parent.parent / "SKILL.md").as_posix()


def hook_start(fmt: str, payload: dict):
    """Return the folder to check, or None when this event must not ask again."""
    if fmt in ("claude", "codex"):
        if payload.get("stop_hook_active"):
            return None
        return payload.get("cwd")
    if fmt == "cursor":
        if payload.get("loop_count") or payload.get("status", "completed") != "completed":
            return None
        roots = payload.get("workspace_roots") or []
        return roots[0] if roots else payload.get("cwd")
    if fmt == "antigravity":
        if payload.get("continuationActive") or payload.get("fullyIdle") is False:
            return None
        if payload.get("terminationReason") in ("USER_CANCELED", "ERROR"):
            return None
        roots = payload.get("workspacePaths") or []
        return payload.get("cwd") or (roots[0] if roots else None)
    return None


def hook_reply(fmt: str, text) -> int:
    """Answer the agent's Stop event. text=None lets it stop."""
    if fmt == "claude":
        if text:
            print(text, file=sys.stderr)
            return 2
        return 0
    if fmt == "codex":
        if text:
            print(json.dumps({"decision": "block", "reason": text}))
        return 0
    if fmt == "cursor":
        print(json.dumps({"followup_message": text} if text else {}))
        return 0
    print(json.dumps({"decision": "continue", "reason": text} if text else {"decision": "stop"}))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Ywiky project docs check")
    parser.add_argument("--repo", default="", help="repo path (default: current directory)")
    parser.add_argument("--project", default="", help="wiki hub name (default: repo folder name)")
    parser.add_argument("--hook", nargs="?", const="claude", choices=HOOK_FORMATS,
                        help="Stop hook mode for an agent (default: claude)")
    args = parser.parse_args()

    start = args.repo or os.getcwd()
    if args.hook:
        try:
            payload = json.load(sys.stdin)
        except (ValueError, OSError):
            payload = {}
        if not isinstance(payload, dict):
            payload = {}
        hooked = hook_start(args.hook, payload)
        if hooked is None and not args.repo and payload:
            return hook_reply(args.hook, None)  # already asked once, or not a finished turn
        start = args.repo or hooked or start
        try:
            repo = repo_root(pathlib.Path(start))
            if repo is None:
                return hook_reply(args.hook, None)
            project = args.project or repo.name
            problems = check(repo, project)
        except Exception:  # a broken check must never trap the agent
            return hook_reply(args.hook, None)
        return hook_reply(args.hook, message(project, problems) if problems else None)

    repo = repo_root(pathlib.Path(start))
    if repo is None:
        return 0
    project = args.project or repo.name
    problems = check(repo, project)
    if not problems:
        print(f"✅ docs for '{project}' are current")
        return 0
    print(message(project, problems))
    return 1


if __name__ == "__main__":
    sys.exit(main())
