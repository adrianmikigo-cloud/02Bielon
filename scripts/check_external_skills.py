#!/usr/bin/env python3
"""Sprawdza status aktywacji narzedzi CLI i zmiennych srodowiskowych dla skilli zewnetrznych.
Nigdy nie wyswietla wartosci sekretow — jedynie stan SET / MISSING."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXTRA_PATHS = [
    str(ROOT / ".venv" / "bin"),
    "/tmp/skills-cli/node_modules/.bin",
]
ENV_PATH = os.pathsep.join(EXTRA_PATHS + [os.environ.get("PATH", "")])


def load_dotenv(path: Path) -> None:
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k, v = k.strip(), v.strip().strip('"').strip("'")
        if k and v and k not in os.environ:
            os.environ[k] = v


def check_cmd(cmd: str, args: list[str]) -> str:
    exe = shutil.which(cmd, path=ENV_PATH)
    if not exe:
        return "BRAK"
    try:
        res = subprocess.run(
            [exe, *args],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=6,
            env={**os.environ, "PATH": ENV_PATH},
        )
        out = (res.stdout or res.stderr).strip().splitlines()
        return f"OK ({out[0][:42]})" if out else "OK"
    except Exception:
        return "ZAINSTALOWANO"


def check_env(var: str) -> str:
    return "USTAWIONY" if os.environ.get(var, "").strip() else "BRAK KLUCZA"


def main() -> None:
    load_dotenv(ROOT / ".env")
    tools = [
        ("firecrawl* (13 skilli)", "firecrawl", ["--version"], "FIRECRAWL_API_KEY"),
        ("hf-cli", "hf", ["version"], "HF_TOKEN"),
        ("youtube-downloader", "yt-dlp", ["--version"], None),
        ("defuddle", "defuddle", ["--version"], None),
        ("agent-browser", "agent-browser", ["--version"], None),
        ("comfyui", "comfy", ["--version"], "COMFY_CLOUD_API_KEY"),
        ("figma", "node", ["--version"], "FIGMA_TOKEN"),
    ]
    print(f"{'SKILL':24s} | {'CLI':38s} | {'KLUCZ / API'}")
    print("-" * 82)
    for skill, cmd, args, env_var in tools:
        cli_st = check_cmd(cmd, args)
        key_st = check_env(env_var) if env_var else "NIE WYMAGA KLUCZA"
        print(f"{skill:24s} | {cli_st:38s} | {key_st}")

    # Python module check for scrapling
    try:
        import scrapling  # type: ignore
        sc_st = f"OK (scrapling {scrapling.__version__})"
    except Exception:
        sc_st = "BRAK"
    print(f"{'scrapling-official':24s} | {sc_st:38s} | NIE WYMAGA KLUCZA")


if __name__ == "__main__":
    main()
