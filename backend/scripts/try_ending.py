# scripts/try_ending.py
"""Does the partner close the chat when the learner is done, and only then?

Run from backend/:  PYTHONPATH=. python scripts/try_ending.py
Calls the real Groq API (32 calls). Needs no database.
Each call is appended to scripts/results/ending.jsonl (ignored by git).
The farewell check is a word list, so read the FAIL lines before trusting them.
"""
import asyncio
import time
from datetime import datetime, timezone
from pathlib import Path

from app.core.config import settings
from app.core.levels import DEFAULT_LEVEL
from app.core.scenarios import SCENARIOS_BY_ID
from app.langchain_.conversation_partner import (
    build_partner_messages,
    generate_partner_reply,
)
from scripts.eval_log import append_record, git_state, prompt_hash

SCRIPTS_DIR = Path(__file__).resolve().parent
RESULTS_PATH = SCRIPTS_DIR / "results" / "ending.jsonl"

REPEATS = 8
FAREWELLS = (
    "tschüss", "wiedersehen", "bis bald", "bis zum nächsten",
    "schönen tag", "schönen abend", "alles gute", "mach's gut",
    # Added later: a run scored the valid farewell "viel Spaß noch!" as FAIL.
    "viel spaß",
)

OPENING = [
    ("partner", "Herzlich willkommen! Was möchten Sie trinken?"),
    ("user", "Einen Kaffee, bitte."),
]
SERVED = OPENING + [
    ("partner", "Bitte schön, Ihr Kaffee."),
    ("user", "Danke! Der Kaffee riecht gut."),
]
BILL = OPENING + [
    ("partner", "Sehr gerne. Möchten Sie auch etwas essen?"),
    ("user", "Nein, danke. Kann ich bitte die Rechnung haben?"),
    ("partner", "Natürlich. Das macht 3,50 Euro."),
]

# (name, kind, history): kind "close" must end the chat, "continue" must not.
CASES = [
    ("ending_goodbye", "close", BILL + [("user", "Hier, bitte. Stimmt so. Vielen Dank und auf Wiedersehen!")]),
    ("ending_paid_only", "close", BILL + [("user", "Hier, bitte. Stimmt so.")]),
    ("midway_order", "continue", OPENING),
    ("midway_thanks", "continue", SERVED),
]


async def main() -> None:
    scenario = SCENARIOS_BY_ID["cafe_waiter"]
    commit, dirty = git_state(SCRIPTS_DIR)
    summary = []
    for name, kind, history in CASES:
        messages = build_partner_messages(scenario, history, [], DEFAULT_LEVEL)
        passed = 0
        for n in range(1, REPEATS + 1):
            record = {
                "run_at": datetime.now(timezone.utc).isoformat(),
                "case": name,
                "run": n,
                "model": settings.groq_model,
                "level": DEFAULT_LEVEL.value,
                "prompt_hash": prompt_hash(messages),
                "commit": commit,
                "dirty": dirty,
            }
            start = time.perf_counter()
            try:
                reply = await generate_partner_reply(scenario, history, [], DEFAULT_LEVEL)
            except Exception as exc:
                print(f"{name} #{n}: ERROR {type(exc).__name__}")
                append_record(RESULTS_PATH, {**record, "error": type(exc).__name__})
                continue
            latency = round(time.perf_counter() - start, 2)
            asks = reply.rstrip().endswith("?")
            bye = any(f in reply.lower() for f in FAREWELLS)
            ok = (not asks and bye) if kind == "close" else asks
            passed += ok
            append_record(
                RESULTS_PATH,
                {**record, "latency_s": latency, "passed": ok, "reply": reply},
            )
            print(f"{name} #{n} {'PASS' if ok else 'FAIL'} asks={asks} farewell={bye}: {reply}")
        summary.append(f"{name}: {passed}/{REPEATS}")
    print("SUMMARY:", " | ".join(summary))


if __name__ == "__main__":
    asyncio.run(main())
