#!/usr/bin/env python3
"""
Ywiky — project docs check

Agents finish a task and forget to update the project's docs. This check
answers one question: did the code change after the docs last did?

  repo  CHANGELOG.md            detail, the source of truth for handoff
  wiki  <wiki_root>/projects/<project>.md   short hub: status, what's left

Opt-in per repo: a repo with neither a CHANGELOG.md nor a wiki hub is skipped.

Usage:
  python3 scripts/project_check.py [--repo PATH] [--project NAME]
  python3 scripts/project_check.py --hook      # Claude Code Stop hook

Exit codes: 0 docs are current (or the repo is not tracked), 1 docs are
behind (CLI), 2 docs are behind (hook mode: blocks the stop once and tells
the agent what to update). Pure stdlib.
"""
import argparse
import json
import os
import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ingest  # noqa: E402

DOC_SUFFIXES = {".md", ".markdown", ".mdx", ".txt", ".rst"}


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
    if changelog is None and hub is None:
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
                 "See templates/project-hub.md.")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Ywiky project docs check")
    parser.add_argument("--repo", default="", help="repo path (default: current directory)")
    parser.add_argument("--project", default="", help="wiki hub name (default: repo folder name)")
    parser.add_argument("--hook", action="store_true", help="Claude Code Stop hook mode")
    args = parser.parse_args()

    start = args.repo or os.getcwd()
    if args.hook:
        try:
            payload = json.load(sys.stdin)
        except (ValueError, OSError):
            payload = {}
        if payload.get("stop_hook_active"):
            return 0  # already reminded once this turn; never loop
        start = args.repo or payload.get("cwd") or start

    repo = repo_root(pathlib.Path(start))
    if repo is None:
        return 0
    project = args.project or repo.name
    problems = check(repo, project)
    if not problems:
        if not args.hook:
            print(f"✅ docs for '{project}' are current")
        return 0
    if args.hook:
        print(message(project, problems), file=sys.stderr)
        return 2
    print(message(project, problems))
    return 1


if __name__ == "__main__":
    sys.exit(main())
