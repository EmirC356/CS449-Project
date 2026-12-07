// Loads the <script> of demo/app.html into a Node vm context, with a do-nothing stub for every browser API,
// so the app's own functions (planFor, trackEdit, metricsSummary, ...) can be tested without a browser.
//   import { loadApp } from "./app_harness.mjs";
//   const app = loadApp(); app.json("planFor('P01')");
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
export const APP_HTML = path.join(here, "..", "demo", "app.html");

export function appScript() {
  const html = fs.readFileSync(APP_HTML, "utf8");
  const blocks = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)];
  if (!blocks.length) throw new Error("no inline <script> in app.html");
  return blocks[blocks.length - 1][1];
}

// A stub that can be called, constructed, read and written. Calls with the same first argument return the
// same child (so $("x") is stable); reads of unknown properties return a cached child stub.
function stub() {
  const props = new Map();
  const calls = new Map();
  const target = function () {};
  return new Proxy(target, {
    get(_, k) {
      if (k === Symbol.toPrimitive) return () => "";
      if (k === "then") return undefined;                // not a promise: `await stub` resolves at once
      if (k === Symbol.iterator) return function* () {};
      if (k === "length") return 0;
      if (!props.has(k)) props.set(k, stub());
      return props.get(k);
    },
    set(_, k, v) { props.set(k, v); return true; },
    has() { return true; },
    apply(_, __, args) {
      const key = typeof args[0] === "string" ? args[0] : "";
      if (!calls.has(key)) calls.set(key, stub());
      return calls.get(key);
    },
    construct() { return stub(); },
  });
}

export function loadApp() {
  const mem = new Map();
  const ctx = vm.createContext({
    console, performance, TextEncoder, TextDecoder, AbortController,
    setTimeout: () => 0, clearTimeout: () => {}, setInterval: () => 0, clearInterval: () => {},
    localStorage: { getItem: (k) => (mem.has(k) ? mem.get(k) : null), setItem: (k, v) => mem.set(k, String(v)), removeItem: (k) => mem.delete(k) },
    fetch: () => Promise.reject(new Error("offline (test harness)")),
    document: stub(), window: stub(), location: stub(), navigator: stub(),
    WebSocket: stub(), Worker: stub(), Blob: stub(), URL: stub(), CodeMirror: stub(),
    confirm: () => true, alert: () => {},
  });
  vm.runInContext(appScript(), ctx, { filename: "app.html<script>" });
  const run = (expr) => vm.runInContext(expr, ctx);
  // Values from the vm live in another realm: compare them as JSON
  const json = (expr) => JSON.parse(run(`JSON.stringify(${expr})`));
  return { ctx, run, json };
}
