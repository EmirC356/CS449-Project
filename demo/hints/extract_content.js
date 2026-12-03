// Prints the app's study content (tasks, prompts, level rules) as JSON, so the Python
// tools in this folder use exactly what the app uses instead of a copy that can drift.
//   node demo/hints/extract_content.js > content.json
// (common.py runs this for you; you only run it by hand to look at the content.)
const fs = require("fs");
const path = require("path");

// Cut the "content" section out of app.html: everything between the content and storage markers.
const html = fs.readFileSync(path.join(__dirname, "..", "app.html"), "utf8");
const start = html.indexOf("/* ============================== content");
const end = html.indexOf("/* ============================== storage");
if (start < 0 || end < 0) { console.error("content markers not found in app.html"); process.exit(1); }

// Run that section as JavaScript and return the five constants we need as one object.
const src = html.slice(start, end) + "\n;({ TASKS, STUDY_TASKS, LEVEL_NAMES, LEVEL_RULES, SYSTEM_PROMPT });";
const S = {}; // the content block references S only inside arrow functions that we never call
const c = eval(src);

// Keep only the fields the Python tools use; SYSTEM_PROMPT is a function of the language, so call it per language.
const langs = ["English", "Turkish"];
console.log(JSON.stringify({
  tasks: c.TASKS.map(({ id, title, desc, code, tests, practice }) => ({ id, title, desc, code, tests, practice: !!practice })),
  study_tasks: c.STUDY_TASKS,
  level_names: c.LEVEL_NAMES,
  level_rules: c.LEVEL_RULES,
  system_prompt: Object.fromEntries(langs.map((l) => [l, c.SYSTEM_PROMPT(l)])),
}, null, 2));
