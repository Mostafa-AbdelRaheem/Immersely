# tests/test_eval_log.py
import json
import subprocess

from scripts.eval_log import append_record, git_state, prompt_hash


def _git(cwd, *args):
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.com",
         "-c", "commit.gpgsign=false", *args],
        cwd=cwd, check=True, capture_output=True,
    )


def test_prompt_hash_is_stable_for_the_same_messages():
    messages = [("system", "Sei nett."), ("human", "Hallo")]
    assert prompt_hash(messages) == prompt_hash(list(messages))


def test_prompt_hash_changes_when_the_prompt_changes():
    before = [("system", "Sei nett."), ("human", "Hallo")]
    after = [("system", "Sei sehr nett."), ("human", "Hallo")]
    assert prompt_hash(before) != prompt_hash(after)


def test_append_record_creates_the_folder_and_keeps_earlier_lines(tmp_path):
    path = tmp_path / "results" / "run.jsonl"
    append_record(path, {"reply": "Tschüss!"})
    append_record(path, {"reply": "Bis bald!"})

    text = path.read_text(encoding="utf-8")
    assert "Tschüss!" in text  # umlauts stay readable, not \u escapes
    assert [json.loads(line)["reply"] for line in text.splitlines()] == [
        "Tschüss!",
        "Bis bald!",
    ]


def test_git_state_reports_the_commit_and_uncommitted_changes(tmp_path):
    _git(tmp_path, "init")
    (tmp_path / "prompt.txt").write_text("v1")
    _git(tmp_path, "add", "prompt.txt")
    _git(tmp_path, "commit", "-m", "first")

    commit, dirty = git_state(tmp_path)
    assert len(commit) >= 7
    assert dirty is False

    (tmp_path / "prompt.txt").write_text("v2")
    assert git_state(tmp_path) == (commit, True)
