#!/usr/bin/env python3
"""
Ywiky — onboarding wizard

Creates ~/.config/Ywiky/config.yaml interactively.
Questions:
  1. Wiki root path
  2. Input channels (any / specific list; default = current chat)
  3. Target language
  4. Alert channel (webhook/email optional; default = current chat)

Usage:
    python3 scripts/onboarding.py           # fresh install: asks 4 questions
    python3 scripts/onboarding.py --force   # reconfigure: overwrite an existing config

If a config already exists (at $WIKI_AGENT_CONFIG, ~/.config/Ywiky/config.yaml,
or the legacy ~/.config/wiki-knowledge-agent/config.yaml), onboarding keeps it
and exits without asking anything, so reinstalling never wipes your settings.
"""
import os
import sys
import pathlib

CONFIG_ENV = "WIKI_AGENT_CONFIG"
DEFAULT_CONFIG_DIR = pathlib.Path.home() / ".config" / "Ywiky"
LEGACY_CONFIG_DIR = pathlib.Path.home() / ".config" / "wiki-knowledge-agent"
DEFAULT_CONFIG = pathlib.Path(os.environ.get(CONFIG_ENV, DEFAULT_CONFIG_DIR / "config.yaml"))
LEGACY_CONFIG = LEGACY_CONFIG_DIR / "config.yaml"

KNOWN_PLATFORMS = ["discord", "slack", "weixin", "telegram", "whatsapp", "cli", "web"]


def ask(question: str, default: str = "") -> str:
    suffix = f" [{default}]" if default else ""
    print(f"{question}{suffix}: ", end="", flush=True)
    try:
        val = input().strip()
    except (EOFError, KeyboardInterrupt):
        print("\n[onboarding aborted]")
        sys.exit(1)
    print()  # newline after the answer, keeps prompts on separate lines
    return val if val else default


def parse_sources(raw: str) -> list:
    raw = raw.strip().lower()
    if not raw or raw in ("any", "*", "all"):
        return ["any"]
    return [p.strip() for p in raw.replace(",", " ").split() if p.strip()]


def write_config_yaml(path: pathlib.Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        import yaml  # noqa
        with open(path, "w", encoding="utf-8") as f:
            yaml.safe_dump(data, f, allow_unicode=True, sort_keys=False)
    except ImportError:
        # Minimal YAML writer fallback (flat + nested dicts)
        lines = []
        for k, v in data.items():
            if isinstance(v, dict):
                lines.append(f"{k}:")
                for k2, v2 in v.items():
                    lines.append(f"  {k2}: {yaml_scalar(v2)}")
            else:
                lines.append(f"{k}: {yaml_scalar(v)}")
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")


def yaml_scalar(v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (list, tuple)):
        return "[" + ", ".join(str(x) for x in v) + "]"
    if isinstance(v, str):
        if v == "":
            return '""'
        return v
    return str(v)


def existing_config():
    """Return the config path Ywiky already uses, or None on a fresh install."""
    if DEFAULT_CONFIG.exists():
        return DEFAULT_CONFIG
    if not os.environ.get(CONFIG_ENV) and LEGACY_CONFIG.exists():
        return LEGACY_CONFIG
    return None


def main() -> None:
    force = "--force" in sys.argv[1:]
    found = existing_config()
    if found and not force:
        print(f"✅ Existing Ywiky config kept: {found}")
        print("   Nothing was changed. To reconfigure, run: python3 scripts/onboarding.py --force")
        return

    print("=" * 60)
    print(" Ywiky — onboarding")
    print(" Creates a config file. Defaults are shown in [brackets].")
    print(" Press Enter to accept a default.")
    print("=" * 60)

    # 1. wiki root
    wiki_root = ask("Wiki root path", "~/wiki")
    wiki_root = os.path.expanduser(wiki_root)

    # 2. input channels
    print("\nInput channels — where pasted content may come from.")
    print(f"  Known platforms: {', '.join(KNOWN_PLATFORMS)}")
    print("  'any' = every channel/CLI. If you pick nothing, default = the current chat.")
    src_raw = ask("Input sources (comma/space separated, or 'any')", "any")
    sources = parse_sources(src_raw)

    # 3. target language
    lang = ask("Target language for translation (e.g. ko, en, ja, zh)", "ko")

    # 4. alert channel
    print("\nAlert notifications — time-sensitive info (security, expiry, risk).")
    print("  No external app required: alerts always save locally + print in the chat.")
    webhook = ask("Optional webhook URL (Slack/Discord/Telegram; empty = skip)", "")
    email = ask("Optional email/SMTP DSN (empty = skip)", "")
    ntfy = ask("Optional ntfy topic (empty = skip)", "")

    config = {
        "wiki_root": wiki_root,
        "target_language": lang,
        "translate": True,
        "input": {
            "sources": sources,
            "default_channel": "current",  # onboarding default = this chat
        },
        "notify": {
            "tier0": True,
            "webhook": webhook,
            "email": email,
            "ntfy_topic": ntfy,
        },
        "alert_on": {
            "security": True,
            "account_expiry": True,
            "project_risk": True,
            "interest": False,
        },
    }

    if found:
        print(f"\n(--force: replacing settings from {found}. The old file at {LEGACY_CONFIG} is left as is.)"
              if found == LEGACY_CONFIG else f"\n(--force: overwriting {found})")

    write_config_yaml(DEFAULT_CONFIG, config)

    print("\n" + "=" * 60)
    print(f"✅ Config written to: {DEFAULT_CONFIG}")
    print("=" * 60)
    print("Summary:")
    print(f"  wiki_root       : {wiki_root}")
    print(f"  input sources   : {sources}")
    print(f"  default channel : current (this chat)")
    print(f"  target language : {lang}")
    print(f"  notify          : tier0=always | webhook={webhook or 'none'} | email={email or 'none'} | ntfy={ntfy or 'none'}")
    print("\nTo change anything later, edit the config or ask your model:")
    print('  e.g. "알림 채널 추가해줘" → the model updates config.yaml.')
    print("To reconfigure: python3 scripts/onboarding.py --force")


if __name__ == "__main__":
    # Redirected Windows output may use a code page without Korean or emoji.
    if os.name == "nt" and not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8")
    main()
