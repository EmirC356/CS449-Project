// Prints the app's task content as JSON for tests/test_tasks.py.
import { loadApp } from "./app_harness.mjs";

const app = loadApp();
process.stdout.write(JSON.stringify({
  tasks: app.json("TASKS"),
  sets: app.json("typeof SETS === 'undefined' ? null : SETS"),
  caps: app.json("typeof DIFF_CAP_S === 'undefined' ? null : DIFF_CAP_S"),
  capFor: app.json("typeof capFor === 'undefined' ? null : Object.fromEntries(TASKS.map((t) => [t.id, capFor(t) === Infinity ? 'inf' : capFor(t)]))"),
  runner: app.json("PY_RUNNER"),
}));
