# scripts/eval_log.py
"""JSONL logging for the eval scripts: one JSON record per line."""
import hashlib
import json
import subprocess
from pathlib import Path


def prompt_hash(messages: list[tuple[str, str]]) -> str:
    """Short fingerprint of the exact messages sent to the model."""
    payload = json.dumps(messages, ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:12]


def append_record(path: Path, record: dict) -> None:
    """Add one line to the file, creating its folder if needed."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def git_state(repo: Path) -> tuple[str, bool]:
    """Return (short commit hash, True if there are uncommitted changes)."""

    def run(*args: str) -> str:
        result = subprocess.run(
            ["git", *args], cwd=repo, check=True, capture_output=True, text=True
        )
        return result.stdout.strip()

    return run("rev-parse", "--short", "HEAD"), bool(run("status", "--porcelain"))
