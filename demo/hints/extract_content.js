// Prints the app's study content (tasks, prompts, level rules) as JSON, so the Python
// tools in this folder use exactly what the app uses instead of a copy that can drift.
//   node demo/hints/extract_content.js > content.json
const fs = require("fs");
const path = require("path");
const html = fs.readFileSync(path.join(__dirname, "..", "app.html"), "utf8");
const a = html.indexOf("/* ============================== content");
const b = html.indexOf("/* ============================== storage");
if (a < 0 || b < 0) { console.error("content markers not found in app.html"); process.exit(1); }
const src = html.slice(a, b) + "\n;({ TASKS, STUDY_TASKS, LEVEL_NAMES, LEVEL_RULES, SYSTEM_PROMPT });";
const S = {}; // the content block references S only inside arrow functions that we never call
const c = eval(src);
const langs = ["English", "Turkish"];
console.log(JSON.stringify({
  tasks: c.TASKS.map(({ id, title, desc, code, tests, practice }) => ({ id, title, desc, code, tests, practice: !!practice })),
  study_tasks: c.STUDY_TASKS,
  level_names: c.LEVEL_NAMES,
  level_rules: c.LEVEL_RULES,
  system_prompt: Object.fromEntries(langs.map((l) => [l, c.SYSTEM_PROMPT(l)])),
}, null, 2));
