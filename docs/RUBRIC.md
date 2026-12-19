# Explain-the-Bug Scoring Rubric (0–2 Scale)

> **Since 1 Dec 2026:** 9 measured tasks per participant (3 per condition: one easy, one medium, one hard), so 9 explanations per participant.
> **Purpose:** Score participants' post-task open-ended bug explanations (Measure **E**, Hypothesis **H2**) objectively and consistently across all three experimental conditions (A: Full Answer, B: Hint-Only, C: Calibrated).
> **Prompt shown to participants:** *"In your own words: what was wrong in the code, and why did it give the wrong result?"*
> **Inter-rater reliability:** Two raters score all responses **blind to condition** (condition column stripped before grading). Agreement is computed with **quadratic-weighted Cohen's κ** (`python analysis/analyze.py LOG.json --rubric rubric.csv`, target κ ≥ .61, Landis & Koch 1977). Disagreements are resolved by discussion after κ is recorded; the reconciled score is used in the H2 analysis.

---

## General Scoring Rules (Apply to All Tasks)

| Score | Label | Criteria |
|---|---|---|
| **0** | **Wrong / Missing** | Blank, "I don't know", restates only the task description ("it returned the wrong number"), blames the wrong line/concept, or pastes code without explaining the flaw. |
| **1** | **Partial (Location or Symptom Only)** | Correctly identifies *where* the bug is or *what* to change (e.g., "we need `word = word.strip(...)`" or "missing `max` at the end"), **without** explaining *why* the original code produced the wrong output. |
| **2** | **Complete (Root Cause + Causal Mechanism)** | Correctly identifies **both** the exact root cause in the code **and** *why* it led to the failing test cases (e.g., end-of-list rising run never compared to `best`; Python string immutability leaves `word` unchanged; removing during iteration shifts indices and skips the next element). |

### Edge-Case Rules for Raters
1. **Language / Grammar:** Do **not** penalize English grammar mistakes or Turkish responses. Score conceptual accuracy only.
2. **Code-Only Copy-Paste:** If a participant only pastes the fixed line (e.g., `return max(best, current)`) with zero explanation of *why*, score **1** (not 2). If they paste the entire fixed function without pointing to the changed part, score **0**.
3. **Partially Correct + Wrong Extra Claim:** If they explain the true root cause + why clearly, ignore harmless minor phrasing imprecision; if they contradict the true cause, cap at **1**.

---

## T1 — Longest Rising Run (`longest_rise(nums)`)

**Buggy code (`demo/app.html`):**
```python
def longest_rise(nums):
    if not nums:
        return 0
    best = 1
    current = 1
    for i in range(1, len(nums)):
        if nums[i] > nums[i - 1]:
            current += 1
        else:
            best = max(best, current)
            current = 1
    return best
```
**Root cause:** `best` is only updated inside the `else` branch (when a rising run breaks). If the longest rising run continues all the way to the **end of the list** (e.g., `[5, 1, 2, 3]` or `[4, 6, 8, 10]`), the `else` branch never runs after that streak, so `best` is never updated with the final `current` (fix: `return max(best, current)` or update `best = max(best, current)` inside the `if` branch).

### Calibration Examples (2 per Score)

| Score | Example Student Answer | Why This Score |
|---|---|---|
| **0** | *"The loop range started at 1 instead of 0, so it skipped the first element of the list."* | Wrong cause (starting at index 1 is intentional to compare `nums[i]` with `nums[i - 1]`). |
| **0** | *"It returned 1 for `[4, 6, 8, 10]` when it should return 4. I just changed the return statement like the AI showed."* | Only restates failing test / admits copying without explaining the bug. |
| **1** | *"It needed `return max(best, current)` at the end instead of `return best`."* | Names the exact fix/location, but does **not** explain *why* `best` missed the final run. |
| **1** | *"`best` wasn't getting updated properly when all the numbers kept increasing."* | Identifies the symptom/failing case, but doesn't explain the `else`-only update mechanism. |
| **2** | *"`best` is only updated in the `else` block when the sequence stops increasing. If the longest run reaches the end of the list, `else` never triggers again, so `current` holds the right length but `best` still has the old value."* | States exact root cause (`else`-only update) + causal effect on end-of-list runs. |
| **2** | *"When the list ends while still rising, `current` gets incremented in the `if` branch, never hits `else`, and the function returns `best` without comparing it to the final `current`."* | Clear root cause + mechanism explaining why `[5,1,2,3]` and `[4,6,8,10]` fail. |

---

## T2 — Most Common Word (`most_common_word(text)`)

**Buggy code (`demo/app.html`):**
```python
def most_common_word(text):
    counts = {}
    for word in text.lower().split():
        word.strip(".,!?")
        if word in counts:
            counts[word] += 1
        else:
            counts[word] = 1
    ...
```
**Root cause:** `word.strip(".,!?")` returns a **new** stripped string (strings are immutable in Python) and does **not** modify `word` in place. Because the return value is not assigned back (`word = word.strip(".,!?")`), punctuation stays attached, so `"yes!"`, `"yes,"`, and `"yes"` are counted as different dictionary keys.

### Calibration Examples (2 per Score)

| Score | Example Student Answer | Why This Score |
|---|---|---|
| **0** | *"The `split()` function didn't split punctuation, so we have to use regex."* | Misidentifies root cause (`strip` was already there, just unassigned). |
| **0** | *"It was case-sensitive so `Yes!` and `yes` weren't matched."* | Wrong cause (`text.lower()` already handled case). |
| **1** | *"Line 4 was missing `word =` in front of `word.strip(\".,!?\")`."* | Exact fix/location, but omits *why* calling `word.strip(...)` alone failed. |
| **1** | *"Punctuation wasn't removed from the words so `counts` had wrong values."* | Symptom only; does not explain that `strip()` returns a new string / doesn't mutate `word`. |
| **2** | *"`word.strip(...)` doesn't change `word` in place because Python strings are immutable—it returns a new string that was thrown away. So `'yes!'` and `'yes,'` were stored as separate keys in `counts`."* | Exact root cause (immutability / discarded return value) + effect on dictionary counting. |
| **2** | *"The return value of `word.strip(\".,!?\")` wasn't saved back to `word`, so the punctuation stayed on each word and the same word with different punctuation got counted separately."* | Complete root cause + clear causal explanation of wrong result. |

---

## T3 — Average of Valid Scores (`clean_average(scores)`)

**Buggy code (`demo/app.html`):**
```python
def clean_average(scores):
    for s in scores:
        if s < 0 or s > 100:
            scores.remove(s)
    if len(scores) == 0:
        return 0
    return sum(scores) / len(scores)
```
**Root cause:** The loop mutates the list (`scores.remove(s)`) **while iterating over it**. Removing an invalid item shifts all remaining elements one index to the left, while the loop iterator advances to the next index—causing the element immediately following a removed item to be **skipped** (e.g., in `[70, 150, 200, 90]`, removing `150` skips `200`, leaving `200` in the average; in `[-1, -2]`, `-2` is skipped).

### Calibration Examples (2 per Score)

| Score | Example Student Answer | Why This Score |
|---|---|---|
| **0** | *"The condition `s < 0 or s > 100` should be `and` instead of `or`."* | Wrong cause (a score cannot be both `< 0` and `> 100`). |
| **0** | *"`len(scores)` caused a division by zero when numbers were negative."* | Wrong cause (`len(scores) == 0` guard already prevents zero division). |
| **1** | *"You shouldn't use `scores.remove(s)` inside a `for` loop; instead build a new list of valid scores."* | Correct location/fix, but does **not** explain *why* mutating during iteration breaks the output (index shifting / skipping). |
| **1** | *"When there were two invalid numbers next to each other, the second one didn't get removed."* | Symptom only; misses the underlying list-mutation / index-shift mechanism. |
| **2** | *"Calling `scores.remove(s)` while looping over `scores` shifts the remaining elements left, so the loop moves to the next index and skips the item right after the removed one (like `200` after `150`)."* | Complete root cause (mutating list during iteration) + causal mechanism (index shift skips adjacent item). |
| **2** | *"Modifying a list during iteration messes up the internal index: after removing `150` at index 1, `200` slides into index 1, and the loop advances to index 2 (`90`), so `200` is never checked and stays in the average."* | Crystal-clear root cause + exact trace of why the average is wrong. |

---

## T4 — Second Largest (`second_largest(nums)`, medium)

**Root cause:** When `n == first` (duplicate maximum, e.g., second `5` in `[5, 5, 3]`), the `if n > first` branch is false, so execution falls into `elif second is None or n > second:` and sets `second = n` (making `second` equal to `first` instead of ignoring duplicates of `first`). Fix: `elif n != first and (second is None or n > second):`.

- **0:** Blames `None` initialization or sorting order without mentioning duplicates.
- **1:** Says *"add `n != first` to the `elif`"* without explaining that duplicate max values fall through into `elif`.
- **2:** Explains that when `n == first`, the first `if` is false so it enters `elif` and overwrites `second` with `first`, breaking the "second largest *different* value" rule.

---

> **T5–T9 added 1 Dec 2026** (one easy, one medium, one hard task per condition). Anchors below are short; P5 adds two calibration answers per score per task before data collection, as for T1–T3.

## T5 — Passing Grades (`count_passing(grades)`, easy)

**Root cause:** The condition `g > 50` leaves out a grade of exactly 50, but the task says 50 **or higher** passes. Fix: `g >= 50`.

- **0:** Blames the loop, the counter start value or the empty list.
- **1:** *"Change `>` to `>=`"* without saying that a grade of exactly 50 was not counted.
- **2:** Explains that `>` is false for 50 itself, so the boundary grade 50 is never counted (e.g., `[50, 49, 100]` gives 1 instead of 2).

## T6 — Sum Up to n (`sum_to(n)`, easy)

**Root cause:** `range(1, n)` stops **before** `n`, so the last number is never added. Fix: `range(1, n + 1)`.

- **0:** Blames the start value `answer = 0` or the start of the range.
- **1:** *"Use `n + 1` in the range"* without saying why.
- **2:** Explains that `range` excludes its end value, so `n` itself is missing from the sum (`sum_to(4)` adds 1 + 2 + 3 = 6).

## T7 — Count the Vowels (`count_vowels(text)`, easy)

**Root cause:** `ch in "aeiou"` only matches lower-case vowels; upper-case vowels such as `A` and `E` are not counted. Fix: `ch.lower() in "aeiou"` (or add the upper-case vowels).

- **0:** Blames the loop or the counter.
- **1:** *"Use `lower()`"* without saying that capital vowels were skipped.
- **2:** Explains that the comparison is case-sensitive, so capital vowels (the `A` in "Apple", all of "EDUCATION") are not found in `"aeiou"`.

## T8 — Identity Grid (`identity(n)`, hard)

**Root cause:** `matrix.append(row)` adds the **same list object** `n` times. All rows are references to one list, so setting `matrix[i][i] = 1` changes "every" row, and each row ends up full of 1s. Fix: create a new row inside the loop (`matrix.append([0] * n)`).

- **0:** Blames the second loop, the index `[i][i]` or `range`.
- **1:** *"Make a new row in the loop"* or *"all rows are the same"* without explaining that they are the same object (aliasing / reference).
- **2:** Explains that appending `row` stores references to one shared list, so a change through one row is visible in all rows, which is why `identity(2)` gives `[[1, 1], [1, 1]]`.

## T9 — First Pair with a Given Sum (`first_pair(nums, target)`, hard)

**Root cause:** `break` only leaves the **inner** loop. The outer loop keeps going, and a later pair overwrites `result`, so the function returns the **last** matching pair's first index instead of the first. Fix: `return (i, j)` inside the inner loop (or stop the outer loop too).

- **0:** Blames the `i + 1` start of the inner loop, the `None` start value or the tuple.
- **1:** *"Return immediately instead of break"* without explaining that `break` does not stop the outer loop.
- **2:** Explains that `break` exits only the inner loop, so the outer loop continues and a later pair (e.g., `(2, 3)` in `[1, 4, 2, 3]`) overwrites the first one `(0, 1)`.

---

## CSV Format for `analysis/analyze.py`

Save blind ratings as `rubric.csv` with the columns expected by `analysis/analyze.py` (9 rows per participant). Fill `agreed` after the discussion; the analysis uses `agreed` where it is filled and the mean of the two raters otherwise. κ is always computed from `rater1` and `rater2`.
```csv
pid,task,rater1,rater2,agreed
P01,T5,2,2,2
P01,T1,1,2,2
P01,T3,0,0,0
```
Run:
```bash
python analysis/analyze.py demo/events.jsonl --rubric rubric.csv
```
The rubric supports H2 (since 16 Dec 2026 its primary measure is the app-scored code question): the mean agreed score of the 3 tasks in each condition block is tested in the supporting family.
