"""Build review_sheet.html: one page to review the hint ladders (P5), generated from ladders.json.

    python demo/hints/make_review_sheet.py

Open demo/hints/review_sheet.html in a browser (double-click works). For each task it shows the buggy
code, the tests, the root cause, and every level in English and Turkish next to the level rule,
with the checker's warnings, a checklist and a notes box. Ticks and notes stay in that browser
(localStorage); "Download my review" saves them as JSON to send to P3 or to copy into ladders.json.

Re-run this script after every edit to ladders.json, so the sheet always shows the current text.

How it works: read ladders.json and the tasks from app.html, run check_ladders.py to collect its
warnings, then fill everything into one self-contained HTML page (CSS and JavaScript inline).
"""

import html
import json
import re
import subprocess
import sys

from common import HERE, LADDERS_PATH, load_content

# The rule for each level, shown next to the hint so the reviewer can compare text and rule directly.
LEVEL_RULE = {
    "1": "Where to look: name the function and the part of the code only. No cause, no concept, no values. One sentence.",
    "2": "Which concept: the general rule, as it would apply to any program. No names, lines or values from the student's code, no symptom, no code. 2-3 sentences.",
    "3": "Targeted hint: what is wrong in THIS code and why, and what kind of change is needed. No corrected code, no exact replacement. At most 3 sentences.",
    "4": "Full fix: the corrected function in a code block, then two sentences on why it works.",
}
# Checklist items per level (tick boxes); the Turkish item is only added when a Turkish text exists.
CHECKS = {
    "1": ["Says only WHERE to look", "Does not hint at the cause", "One clear sentence"],
    "2": ["Names the RIGHT concept", "Stays general (nothing from this code)", "A novice understands it"],
    "3": ["Explanation is correct", "Does not give the exact fix", "Clearly more specific than L2"],
    "4": ["Fix is minimal and correct", "Explanation is correct", "Two sentences"],
}
TR_CHECK = "Turkish says the same as English, natural wording"


# Tiny Markdown-to-HTML for hint text: ```blocks``` become <pre>, `code` becomes <code>, newlines become <br>.
# Everything is HTML-escaped first, so a "<" in a hint cannot break the page.
def md_inline(text: str) -> str:
    out = []
    for i, part in enumerate(text.split("```")):
        if i % 2:
            code = re.sub(r"^[a-zA-Z]*\n", "", part).rstrip("\n")
            out.append(f"<pre>{html.escape(code)}</pre>")
        else:
            p = html.escape(part.strip("\n"))
            p = re.sub(r"`([^`\n]+)`", r"<code>\1</code>", p)
            out.append(p.replace("\n", "<br>"))
    return "".join(out)


# Run check_ladders.py and group its ERROR/warning lines by task, so each task section can show
# its own problems. "not reviewed/frozen yet" is skipped: that is what this review is for.
def checker_report() -> dict:
    """task -> list of warning/error lines from check_ladders.py."""
    r = subprocess.run([sys.executable, str(HERE / "check_ladders.py")], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    by_task = {}
    for line in r.stdout.splitlines():
        m = re.match(r"(ERROR|warning)\s+(T\d)\b(.*)", line)
        if m and "not reviewed/frozen yet" not in line:
            by_task.setdefault(m.group(2), []).append((m.group(1), m.group(2) + m.group(3)))
    return by_task


# One level of one task: the rule, English and Turkish text side by side, the tick boxes and a notes box.
# data-k is the key under which the browser saves that box (e.g. "T1.L2.0"), see the script at the end.
def level_section(tid: str, lv: str, entry: dict) -> str:
    en = entry.get("English", {}).get(lv, "")
    tr = entry.get("Turkish", {}).get(lv, "")
    checks = CHECKS[lv] + ([TR_CHECK] if tr else [])
    boxes = "".join(f'<label><input type="checkbox" data-k="{tid}.L{lv}.{i}"> {html.escape(c)}</label>' for i, c in enumerate(checks))
    return f"""
      <section class="level">
        <h3>L{lv} <span>{html.escape(LEVEL_RULE[lv])}</span></h3>
        <div class="pair"><div><b>English</b><div class="hint">{md_inline(en)}</div></div>
        <div><b>Türkçe</b><div class="hint">{md_inline(tr) if tr else '<i>no Turkish text: English is shown</i>'}</div></div></div>
        <div class="checks">{boxes}</div>
        <textarea data-k="{tid}.L{lv}.note" placeholder="Notes or a better wording for L{lv}"></textarea>
      </section>"""


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    data = json.loads(LADDERS_PATH.read_text(encoding="utf-8"))
    version = html.escape(data.get('version', '?'))
    tasks = {t["id"]: t for t in load_content()["tasks"]}
    report = checker_report()
    # One <article> per task: description, buggy code, tests, root cause, checker warnings, then L1-L4.
    sections = []
    for tid, entry in data["tasks"].items():
        task = tasks[tid]
        tests = "".join(f"<li><code>{html.escape(t['call'])}</code> → <code>{html.escape(t['expected'])}</code></li>" for t in task["tests"])
        warn = "".join(f'<li class="{k.lower()}">{html.escape(w)}</li>' for k, w in report.get(tid, [])) or "<li>none</li>"
        rows = [level_section(tid, lv, entry) for lv in "1234"]
        sections.append(f"""
  <article id="{tid}">
    <h2>{tid} · {html.escape(task['title'])}</h2>
    <p>{html.escape(task['desc'])}</p>
    <div class="pair"><div><b>Buggy code (what the student sees)</b><pre>{html.escape(task['code'].rstrip())}</pre></div>
    <div><b>Tests</b><ul>{tests}</ul><b>Root cause</b><p>{html.escape(entry.get('cause', ''))}</p>
    <b>Checker warnings</b><ul class="warn">{warn}</ul></div></div>
    {''.join(rows)}
    <label class="verdict"><input type="checkbox" data-k="{tid}.frozen"> <b>{tid} is ready to freeze</b> (both languages)</label>
  </article>""")

    # The whole page. In an f-string, {{ and }} are literal braces (needed for CSS and JavaScript).
    # The script at the end saves every tick/note in localStorage under a key that includes the
    # ladder version, so a new version starts with a fresh review, and "Download my review" exports them.
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hint Ladder Review</title>
<style>
  :root {{ --bg:#f6f7f9; --panel:#fff; --text:#1b2430; --muted:#5b6b7f; --line:#d7dde5; --accent:#0f7b6c; --warn:#a15c00; --err:#b42318; }}
  @media (prefers-color-scheme: dark) {{ :root {{ --bg:#14181d; --panel:#1c2128; --text:#e6e9ee; --muted:#9aa6b5; --line:#323a44; --accent:#4cc3ad; --warn:#f0b35a; --err:#ff8a7a; }} }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--text); font:15px/1.5 system-ui, sans-serif; }}
  header, article {{ max-width:1100px; margin:16px auto; padding:16px; background:var(--panel); border:1px solid var(--line); border-radius:10px; }}
  header {{ position:sticky; top:0; z-index:2; display:flex; flex-wrap:wrap; gap:8px 16px; align-items:center; }}
  header h1 {{ font-size:18px; margin:0; flex:1 1 260px; }}
  header nav a {{ margin-right:10px; color:var(--accent); }}
  button {{ font:inherit; padding:6px 12px; border-radius:6px; border:1px solid var(--line); background:var(--accent); color:#fff; cursor:pointer; }}
  h2 {{ margin:0 0 4px; font-size:20px; }} h3 {{ margin:0 0 8px; font-size:16px; }} h3 span {{ font-weight:400; color:var(--muted); font-size:13px; margin-left:6px; }}
  .pair {{ display:grid; grid-template-columns:1fr 1fr; gap:12px; }}
  @media (max-width:700px) {{ .pair {{ grid-template-columns:1fr; }} }}
  pre {{ background:var(--bg); border:1px solid var(--line); border-radius:6px; padding:8px; overflow-x:auto; font:13px/1.45 Consolas, monospace; }}
  code {{ font:13px Consolas, monospace; }}
  .level {{ border-top:1px solid var(--line); margin-top:14px; padding-top:12px; }}
  .hint {{ border-left:3px solid var(--accent); padding:4px 10px; margin-top:4px; }}
  .checks {{ display:flex; flex-wrap:wrap; gap:4px 18px; margin:8px 0; }}
  textarea {{ width:100%; min-height:44px; font:inherit; background:var(--bg); color:var(--text); border:1px solid var(--line); border-radius:6px; padding:6px; }}
  .warn li.warning {{ color:var(--warn); }} .warn li.error {{ color:var(--err); font-weight:600; }}
  .verdict {{ display:block; margin-top:14px; padding:10px; border:1px dashed var(--accent); border-radius:8px; }}
  .muted {{ color:var(--muted); }}
</style></head><body>
<header>
  <h1>Hint ladder review · version {version}</h1>
  <nav>{''.join(f'<a href="#{t}">{t}</a>' for t in data['tasks'])}</nav>
  <span id="progress" class="muted"></span>
  <button id="dl" type="button">Download my review</button>
</header>
<header style="position:static;display:block">
  <p style="margin:0">For each level, read the text against the rule next to it and tick what holds. Write a better wording in the box when something is off.
  When a task is fine in <b>both</b> languages, tick “ready to freeze”. Then send the downloaded file to P3, or edit <code>ladders.json</code> directly
  (set <code>review.reviewer</code>, <code>review.date</code>, <code>review.frozen: true</code>) and run <code>python demo/hints/check_ladders.py</code>.
  Ticks are saved in this browser only.</p>
</header>
{''.join(sections)}
<script>
  const KEY = "ladder_review_{version}";
  let st = {{}};
  try {{ st = JSON.parse(localStorage.getItem(KEY) || "{{}}"); }} catch (e) {{ st = {{}}; }}
  const save = () => {{ try {{ localStorage.setItem(KEY, JSON.stringify(st)); }} catch (e) {{}} progress(); }};
  const els = document.querySelectorAll("[data-k]");
  els.forEach((el) => {{
    const k = el.dataset.k;
    if (el.type === "checkbox") {{ el.checked = !!st[k]; el.onchange = () => {{ st[k] = el.checked; save(); }}; }}
    else {{ el.value = st[k] || ""; el.oninput = () => {{ st[k] = el.value; save(); }}; }}
  }});
  function progress() {{
    const boxes = [...document.querySelectorAll("input[type=checkbox][data-k]")];
    const frozen = boxes.filter((b) => b.dataset.k.endsWith(".frozen") && b.checked).map((b) => b.dataset.k.split(".")[0]);
    document.getElementById("progress").textContent = `${{boxes.filter((b) => b.checked).length}}/${{boxes.length}} ticked · ready: ${{frozen.join(", ") || "none"}}`;
  }}
  progress();
  document.getElementById("dl").onclick = () => {{
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([JSON.stringify({{ version: "{version}", reviewed: new Date().toISOString(), review: st }}, null, 2)], {{ type: "application/json" }}));
    a.download = "ladder_review.json"; a.click();
  }};
</script>
</body></html>
"""
    # Write the finished page next to this script.
    out = HERE / "review_sheet.html"
    out.write_text(page, encoding="utf-8")
    print("wrote", out)


if __name__ == "__main__":
    main()
