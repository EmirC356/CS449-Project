# Frozen hint ladders

Study sessions show **pre-written, reviewed** hints instead of generating them live. Every participant in a condition then reads exactly the same L1–L4 text, and no hint can go beyond its level. Live generation stays available for the free demo (Settings → Hint source → Live LLM).

| File | What it is |
|---|---|
| `ladders.json` | The hints the app shows: task → language → level 1–4, plus the root cause, edge-case tests and the review status per task |
| `check_ladders.py` | Checks the ladders against the tasks in `app.html` (run after every edit) |
| `generate_drafts.py` | Writes raw L1–L4 drafts with a local LLM, using the app's own prompts |
| `make_review_sheet.py`, `review_sheet.html` | One-page review form for P5, generated from `ladders.json` |
| `drafts/` | Raw LLM drafts. Input for the review only; never shown to participants |
| `extract_content.js`, `common.py` | Helpers: read tasks/prompts from `app.html`, run code against the tests |

Needs Python 3.9+ and Node.js (the tools read the tasks straight from `app.html`, so they never use a stale copy).

## How the app uses them

- `python demo/server.py` serves the file at `http://localhost:8765/hints/ladders.json`; the app loads it at start-up. The header chip shows `Hints ✓ <version>` (amber `(draft)` while a study task is not reviewed yet).
- **Hint source = Frozen ladders** (default): Request shows the ladder text for the task, level and hint language. Turkish ladders exist for T1–T4 (a draft translation of the English text; a native speaker should check it in the review); a task or level without Turkish text falls back to English. Conditions use the same ladder: A shows L4, B shows L2, C walks L1 → L4.
- If a level is missing, the app shows *"Help is not available, tell the researcher"* and logs `hint_unavailable`. It **never** silently switches to live generation, because that would mix two kinds of help in one study.
- The practice task (T0) keeps its own pre-written hints in `app.html`.
- Logged: `session_start` has `hint_source`, `ladders` (version) and `ladders_unreviewed`; every `hint_request` / `hint_shown` has `source` (`frozen` / `live` / `canned`), `model` (`frozen:<version>` for ladders) and `lang`.
- `analysis/analyze.py` starts its report with **§0 Data check: hint source**. It warns if a measured task used live hints, if participants saw different ladder versions, if sessions ran with unreviewed ladders, or if help failed (`hint_unavailable`).

## Review and freeze (P5, with P3)

**Easiest way:** open `demo/hints/review_sheet.html` in a browser (double-click). It shows every level in both languages next to its rule, with the checker's warnings, a checklist and a notes box, and a *Download my review* button. Rebuild it after any edit: `python demo/hints/make_review_sheet.py`.

1. Read each task in `ladders.json` next to the level rules (`LEVEL_RULES` in `app.html`, repeated in the file's `"rules"` field). Edit the text directly.
2. Run `python demo/hints/check_ladders.py`. Fix every **ERROR**; look at every warning and either fix it or write in `review.notes` why it is fine.
3. When a task is final in **both** languages, fill in `review` (it covers English and Turkish together): `"reviewer": "<initials>"`, `"date": "YYYY-MM-DD"`, `"frozen": true`.
4. When all nine study tasks (T1–T9) are frozen, change `"version"` (for example `2026-12-10-v1`). Then run `python demo/hints/check_ladders.py --study`, which must report no errors before the first real session.
5. **After the first real session, do not edit the file again.** If something must change, make a new version and report which participants had which version (the analysis report lists them).

What the checker catches automatically: missing levels, line numbers in L1–L3 (they go stale once the student edits the code), an L4 fix that does not pass the task tests **and** the hidden `extra_tests` (edge cases), an L4 that is the unchanged buggy code, any code block below L4, a fixed line from L4 appearing in L1–L3, too many sentences, L2 naming things from the student's code, L1 using words from the root-cause note. It cannot judge whether an explanation is *correct* or *too revealing*; that is the human review.

## What the raw LLM drafts got wrong (design evidence)

`drafts/2026-11-21_huihui_ai-qwen3-abliterated-14b_English.json` was generated with the app's exact prompts (`gpt-oss:20b` was not installed on the machine; re-run `generate_drafts.py --model gpt-oss:20b` for the model the live demo uses). Problems found when the drafts were checked (the ladders in `ladders.json` were redrafted, not copied):

| Task · level | Problem |
|---|---|
| T4 L4 | The "fix" is the unchanged buggy code; it still fails 2 of 3 tests (the checker reports it) |
| T2 L2 | Names the wrong concept ("a variable is reset in a loop"); the real cause is that `strip()` returns a new string |
| T2 L3, T2 L4 | Wrong explanation ("does not handle multiple punctuation marks", "moves the line outside the loop") although the L4 code itself is right |
| T4 L3 | Claims the code uses `>=`; it does not. The real cause is that a value equal to `first` falls through to the `elif` |
| T4 L1 | Leaks the cause at L1 ("how it handles repeated values") |
| T1 L1 | Not a full sentence ("the loop in lines 6 to 11") |

Together with the earlier finding (live T1 L3 told learners to start `best` at 0), this is the evidence for freezing the ladders: in this one draft run, 6 of the 16 levels were wrong or revealed too much, and one more broke the format (one run of one 14B model, so treat it as an illustration, not a measured rate). It can go into the report as part of the design iteration.
