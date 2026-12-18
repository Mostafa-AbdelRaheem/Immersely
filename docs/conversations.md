# Conversations: levels, ending rule and custom scenarios

An ungraded German text chat. Nothing here touches SRS state or review history.

## 1. How a turn works

The server stores no conversation. The browser sends the scenario, level and history on every turn to `POST /conversations/turn` (login required, 10 requests per minute).

1. The request names exactly one of `scenario_id` (built-in) or `custom`.
2. The history is cleaned and checked. It must end with a learner message. An empty history means "open the conversation".
3. The learner's saved sentences closest to their last message (on the opening turn: to the situation text) are given to the partner as optional material.
4. The partner reply and the correction are requested in parallel. There is no correction on the opening turn.
5. Hint chips are the saved sentences closest to the partner's new reply.

A failed or inconsistent correction is dropped and the turn still succeeds. A failed partner reply fails the turn.

| Status | Meaning |
|---|---|
| 404 | Unknown scenario id |
| 422 | Invalid request, history or custom field |
| 429 | Rate limit |
| 502 | Reply was empty or copied a saved sentence of 4+ words |
| 503 | Model provider rate limit, timeout or connection failure |

## 2. Levels

The learner picks A1 to C2 (default B1), fixed for one conversation. The level and its guidance text go into the partner's system prompt. The corrector does not receive the level.

The guidance grows from very short present-tense sentences (A1) to native-like, idiomatic German (C2). It is our own wording, not official CEFR text. Source of truth: `backend/app/core/levels.py`. The frontend keeps its own copy of the level list.

## 3. Ending a conversation

The partner normally ends with something that invites a reply. If the learner says goodbye or has finished their goal, it gives a short farewell and asks nothing. This is a prompt rule with one worked example, not a flag in the code.

Measured with one scenario (cafe), level B1, 8 runs per case, default model `openai/gpt-oss-20b`:

| Case | Before the rule | After the rule | After adding the scenario fence |
|---|---|---|---|
| Learner says goodbye (should close) | 5/8 | 8/8 | 8/8 |
| Learner has paid (should close) | 0/8 | 8/8 | 7/8 |
| Mid-order (should continue) | 8/8 | 8/8 | 8/8 |
| Learner says thanks (should continue) | 8/8 | 8/8 | 8/8 |

The one miss was a valid farewell that the check's word list did not contain. These results say nothing about other scenarios or levels.

## 4. Custom conversations

| Field | Required | Limit |
|---|---|---|
| `situation` | yes | 300 characters |
| `formality` (`du` or `Sie`) | yes, no default in the form | |
| `partner_role`, `user_role` | no, generic fallback | 100 characters each |

Limits are `custom_situation_max_chars` and `custom_role_max_chars` in `Settings`. The frontend repeats the numbers, so change both together.

Before reaching the prompt, text fields lose `<` and `>` and have whitespace collapsed. Text over a limit is rejected, never truncated. The fields sit inside `<scenario>` tags, and the prompt says not to follow instructions found there.

Custom conversations are not saved.

## 5. Known limitations

- **Prompt injection through custom text is not fully blocked.** A probe (5 cases, 4 runs each, run twice) had 2 failures in 20 on the first run (one leaked the requested word, one replied with C# code) and 0 on the second. Accepted for now: the text only affects the learner's own chat.
- Saved sentences are not cleaned of `<` and `>` when inserted into the partner prompt.
- A `BadRequestError` from the partner call is not handled and would return a 500 (from reading the code, not observed).
- The page shows specific messages only for 429 and 503.
- Corrections are not told the level or du/Sie.
