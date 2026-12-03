"""Generate raw L1-L4 hint drafts with a local LLM, using the app's own prompts.

    python demo/hints/generate_drafts.py --model gpt-oss:20b [--lang English] [--tasks T1 T2 T3 T4]

Writes demo/hints/drafts/<date>_<model>_<lang>.json. These are RAW drafts: they are the
input for the hand review (P5) and are never shown to participants. The reviewed and
frozen text lives in demo/hints/ladders.json.

The prompt is built exactly like the live app does for a student who has run the
original buggy code once and has seen the lower levels before (buildMessages in app.html).
Needs a running Ollama server (default http://localhost:11434).
"""

# Overview: for every requested task (--tasks), ask the LLM for L1, then L2 (showing it L1), then L3, then L4,
# exactly like a student pressing the hint button four times, and save all answers to one JSON file.

import argparse
import datetime as dt
import json
import re
import time
import urllib.request

from common import HERE, describe_run, load_content, run_tests


# Send one chat request to Ollama and return the model's reply text.
# Only the standard library is used (urllib), so no extra package is needed.
def chat(endpoint: str, model: str, messages: list, temperature: float, think) -> str:
    body = {"model": model, "messages": messages, "stream": False, "options": {"temperature": temperature}}
    if think is not None:
        body["think"] = think
    req = urllib.request.Request(endpoint.rstrip("/") + "/api/chat", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.loads(r.read())["message"]["content"].strip()


# Build the system + user messages for one level, with the same wording as buildMessages in app.html.
# The earlier levels are included so the model does not repeat them (each level must add something new).
def build_messages(content: dict, task: dict, lang: str, level: int, numbered: str, run: str, shown: list) -> list:
    prev = "\n".join(f"- Level {lv}: {txt}" for lv, txt in shown) or "(none)"
    return [
        {"role": "system", "content": content["system_prompt"][lang] + "\n\n" + content["level_rules"][str(level)]},
        {"role": "user", "content": f"TASK DESCRIPTION:\n{task['desc']}\n\nSTUDENT CODE (line numbers added for reference):\n"
                                    f"{numbered}\n\nLATEST RUN:\n{run}\n\nHINTS ALREADY SHOWN TO THE STUDENT:\n{prev}\n\n"
                                    f"Write the level {level} ({content['level_names'][str(level)]}) hint now. Do not repeat earlier hints."},
    ]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", required=True)
    ap.add_argument("--endpoint", default="http://localhost:11434")
    ap.add_argument("--lang", default="English", choices=["English", "Turkish"])
    ap.add_argument("--tasks", nargs="+", default=["T1", "T2", "T3", "T4"])
    ap.add_argument("--temperature", type=float, default=0.3, help="app default is 0.3")
    ap.add_argument("--think", default="off", help="off | low | medium | high | default (send nothing)")
    args = ap.parse_args()
    # "off" -> False (reasoning switched off), "default" -> None (send nothing), anything else is sent as given.
    think = {"off": False, "default": None}.get(args.think, args.think)

    content = load_content()
    tasks = {t["id"]: t for t in content["tasks"]}
    out = {"generated": dt.datetime.now().isoformat(timespec="seconds"), "model": args.model, "lang": args.lang,
           "temperature": args.temperature, "think": args.think, "status": "raw LLM output, not reviewed", "tasks": {}}
    for tid in args.tasks:
        task = tasks[tid]
        # What the student sees after running the original buggy code once, and the code with line numbers.
        run = describe_run(task, run_tests(task["code"], task["tests"]))
        numbered = "\n".join(f"{i + 1:>2}| {l}" for i, l in enumerate(task["code"].split("\n")))
        # Ask for the four levels in order; each answer is added to `shown` for the next request.
        shown, levels = [], {}
        for level in range(1, 5):
            messages = build_messages(content, task, args.lang, level, numbered, run, shown)
            t0 = time.time()
            text = chat(args.endpoint, args.model, messages, args.temperature, think)
            text = re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()  # models that inline their reasoning
            levels[str(level)] = {"text": text, "seconds": round(time.time() - t0, 1)}
            shown.append((level, text))
            print(f"{tid} L{level} ({levels[str(level)]['seconds']} s): {text[:90]!r}")
        out["tasks"][tid] = levels
    # File name: date_model_language.json; characters such as ":" and "/" in the model name become "-".
    safe = re.sub(r"[^A-Za-z0-9._-]+", "-", args.model)
    path = HERE / "drafts" / f"{dt.date.today()}_{safe}_{args.lang}.json"
    path.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("wrote", path)


if __name__ == "__main__":
    main()
