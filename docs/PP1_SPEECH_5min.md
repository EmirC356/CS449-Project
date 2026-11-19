# PP1 Speech — 5-minute version (deck v2, unchanged)

Deck: `docs/PP1_Calibrated_AI_Feedback_v2.pptx` (the uploaded one). Format: about 5 minutes of talk, then 5 minutes of TA questions and feedback.
The announcement asks us to show the **user-study design and protocol: tasks, participants, procedure**. So slides 1–9 go fast, and the time goes to the study (slides 7, 10, 11). No live demo; it does not fit in 5 minutes. Show it in the Q&A if asked.

Speaking rate: about 130 words per minute. Rehearse with a stopwatch: at 5:00 someone will probably stop us.

| # | Speaker | Slides | Time | Clock |
|---|---|---|---|---|
| 1 | Bekir Can Aracı | 1–3 · Title, problem, question | 0:55 | 0:00 → 0:55 |
| 2 | Ongun Arda Münüsoğlu | 4–5 · Requirements, hint ladder | 0:45 | 0:55 → 1:40 |
| 3 | Cem Özbaş | 6–7 · Baselines, three conditions | 0:45 | 1:40 → 2:25 |
| 4 | Ozan Muhcu | 8–9 · Prototype and hardware | 0:35 | 2:25 → 3:00 |
| 5 | Emir | 10–12 · **Study protocol**, plan, closing | 2:00 | 3:00 → 5:00 |

Slide changes: the next speaker presses the clicker, so there is no pause between speakers.

---

## 1 · Bekir — slides 1–3 (0:55)

**[Slide 1]**
Good morning, we are Group 18, topic two: Calibrated AI Feedback for Novice Programmers.

**[Slide 2]**
AI can now hand novices a complete fix. Prather and colleagues found that struggling novices finished their tasks this way but left with an illusion of competence. Hint-only tools protect learning, but a stuck novice gets the same small hint again and again. We aim for the middle: hint depth that adapts to the learner, who stays in control.

**[Slide 3]**
Our users are first-year IF100 and CS201 students debugging short Python programs. Our question: does calibrated feedback improve debugging success and perceived autonomy compared with full-answer and hint-only feedback? Our three hypotheses are on the slide.

## 2 · Ongun — slides 4–5 (0:45)

**[Slide 4]**
Five requirements guide the design, each one based on published work or marked as our own assumption. Interviews in weeks seven and eight will confirm or change them.

**[Slide 5]**
The core is a four-level hint ladder: where to look, which concept, a targeted hint, and finally the full fix. A simple policy moves the learner up the ladder using their confidence and their failed runs, and the learner can always request, defer or silence help. These thresholds are starting values that we will tune.

## 3 · Cem — slides 6–7 (0:45)

**[Slide 6]**
Existing tools such as ChatGPT, the CS50 Duck and CodeHelp all fix the hint depth in advance. So our baselines are the two common patterns.

**[Slide 7]**
These are the three conditions of the study, all in the same interface. A gives the full answer, B gives one fixed hint, and C is our calibrated ladder. Only the feedback policy changes. Every participant uses all three conditions.

## 4 · Ozan — slides 8–9 (0:35)

**[Slides 8–9, one sweep]**
The prototype already works. Python runs in the browser with tests, and the three conditions and the policy are built. An ESP32 sends button presses to the app, and hints come from a local model, so no data leaves the laptop. For the study, hints are reviewed and frozen, so every participant sees the same ones. If the hardware fails, the keyboard sends the same events.

## 5 · Emir — slides 10–12 (2:00) — the main part

**[Slide 10 — Participants]**
Now our study protocol. Participants: 24 first-year IF100 and CS201 students, recruited through the course TAs. Twenty-four lets us counterbalance all six condition orders with a Latin square.

**[Slide 10 — Tasks]**
Tasks: three short Python functions, each with one bug: longest rising run, most common word, and average of valid scores. Each participant gets one bug per condition, with ten minutes per task. A task counts as a success when all tests pass.

**[Slide 10 — Procedure]**
The procedure for a session takes about fifty minutes. First consent, then an unmeasured practice task where the participant tries Request, Defer and Silence. Then three tasks. After each task, they explain the bug in their own words and fill in a short autonomy scale and NASA-TLX. At the end there is a short debrief.

**[Slide 10 — Measures]**
Each measure is linked to a hypothesis: success for H1, explanation and autonomy for H2, time and workload for H3. For analysis we use Cochran's Q and Friedman tests. Before the study, three to five TAs will run an expert evaluation, and their feedback drives one design iteration.

**[Slide 11]**
Our plan and risks are on this slide.

**[Slide 12]**
In short: a tested policy for matching AI help to what a novice needs, with the learner in control. Thank you; we are looking forward to your feedback.

---

## Before the talk — team decision

The announcement says that **by PP2 the user-study experiments must be done and results shown as an MVP**. Slide 11 puts the study in Weeks 11–12, *after* PP2. A TA will likely ask about this. Agree on one answer before the talk, for example:

> "Following the announcement, we will move the study before PP2: TA evaluation and pilot in Week 8, the study in Week 9, and results at PP2. The timeline on the slide will be updated."

If the team agrees, Emir can say this sentence on slide 11 instead of "Our plan and risks are on this slide." That takes about 10 seconds more.

## Q&A

Use the "Likely questions" table in `PP1_SPEECH_v2.md`. Add:

| Question | Answer in short | Who |
|---|---|---|
| Is the study done before PP2? | See the team decision above. | Emir |
| Can we see it working? | Run the demo now (setup is in `PP1_SPEECH_v2.md`), about 45 s. | Ozan |
| Who are the participants, and how are they recruited? | First-year IF100/CS201 students, voluntary, through TAs; no grade effect. | Emir |
