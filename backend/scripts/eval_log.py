# scripts/eval_log.py
"""JSONL logging for the eval scripts: one JSON record per line."""
import hashlib
import json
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
