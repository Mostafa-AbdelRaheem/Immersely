# tests/test_eval_log.py
import json

from scripts.eval_log import append_record, prompt_hash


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
