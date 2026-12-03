// Builds docs/PP2_Calibrated_AI_Feedback.pptx (CS 449 Group 18, Progress Presentation II).
// Usage: npm install pptxgenjs@3.12.0 && node build_pp2.js <out.pptx>
// E3 results: fill the E3 object below and rebuild.
const pptxgen = require("pptxgenjs");
// Optional: writes the palette into the deck theme. Set APPLY_THEME to the path of apply_theme.js to use it.
let applyTheme = async () => {};
if (process.env.APPLY_THEME) ({ applyTheme } = require(process.env.APPLY_THEME));

const OUT = process.argv[2] || "PP2_Calibrated_AI_Feedback.pptx";

// ---------- E3 (fill after the session, then rebuild) ----------
// sev: counts of findings per severity [Sev4, Sev3, Sev2, Sev1]
const E3 = { role: "Senior CS student, IF100 grade A", date: "30 Nov", sev: [0, 0, 2, 0] };  // HE-9, HE-10 (from the log; severity by team)
// example:
// const E3 = { role: "Python domain evaluator (IF100/CS201)", date: "30 Nov", sev: [0, 0, 1, 1],
//              note: "…one-line top finding…", v3: "LED noticed; 4×450 ms burst felt through case" };

// ---------- palette ----------
const P = {
  bgD: "0E1B21", cardD: "16272F", lineD: "28434D", txtD: "E8F1F2", mutedD: "A3B6BB", tealBr: "2EC4A6",
  bgL: "F4F7F7", cardL: "FFFFFF", lineL: "D3DCDF", txtL: "12202A", mutedL: "55656D", teal: "0F7B6C", tealT: "E2F3EF",
  amber: "B45309", amberT: "FDF1E3", blue: "2449C9", blueT: "E6ECFB",
  sev4: "B91C1C", sev4T: "FBE7E7", sev3: "C2410C", sev3T: "FCEBDD", sev2: "A16207", sev2T: "FBF3DB", sev1: "64748B", sev1T: "EEF1F4",
  pGreen: "1E9E4A", pRed: "D33A2C", pBlack: "1F1F1F", led: "F5B301", ledBlue: "2563EB", hdr: "13232B",
};
const THEME = {
  name: "Calibrated Teal", headFontFace: "Segoe UI", bodyFontFace: "Segoe UI",
  colors: { dk1: "12202A", lt1: "FFFFFF", dk2: "0E1B21", lt2: "F4F7F7", accent1: "0F7B6C", accent2: "2EC4A6",
    accent3: "B45309", accent4: "2449C9", accent5: "B91C1C", accent6: "1E9E4A", hlink: "0F7B6C", folHlink: "55656D" },
};
const F = "Segoe UI", MONO = "Consolas";

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10 x 5.625 in
pres.theme = { headFontFace: F, bodyFontFace: F };
pres.title = "Calibrated AI Feedback for Novice Programmers: Progress Presentation II";
pres.author = "CS 449 Group 18";

// ---------- layouts ----------
function frame(name, dark) {
  pres.defineSlideMaster({
    title: name,
    background: { color: dark ? P.bgD : P.bgL },
    margin: [0.4, 0.5, 0.45, 0.5],
    objects: [
      { placeholder: { options: { name: "kicker", type: "body", x: 0.5, y: 0.26, w: 7.4, h: 0.26, fontFace: MONO, fontSize: 9.5, bold: true,
          color: dark ? P.tealBr : P.teal, margin: 0, valign: "middle" }, text: "" } },
      { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.52, w: 9.0, h: 0.52, fontFace: F, fontSize: 22, bold: true,
          color: dark ? "FFFFFF" : P.txtL, margin: 0, valign: "middle", align: "left" }, text: "" } },
      { text: { text: "CS 449 / 549 HCI · Progress Presentation II · Group 18 · Calibrated AI Feedback",
          options: { x: 0.5, y: 5.28, w: 6.5, h: 0.2, fontFace: F, fontSize: 8, color: dark ? P.mutedD : P.mutedL, margin: 0 } } },
    ],
    slideNumber: { x: 9.0, y: 5.28, w: 0.5, h: 0.2, fontFace: MONO, fontSize: 8.5, bold: true, color: dark ? P.tealBr : P.teal, align: "right", margin: 0 },
  });
}
frame("DARK", true);
frame("LIGHT", false);
pres.defineSlideMaster({ title: "TITLE", background: { color: P.bgD }, objects: [] });

// ---------- helpers ----------
const shadow = () => ({ type: "outer", color: "000000", opacity: 0.12, blur: 4, offset: 1.5, angle: 90 });
function box(s, x, y, w, h, o = {}) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: o.r ?? 0.08,
    fill: { color: o.fill ?? P.cardL }, line: { color: o.line ?? o.fill ?? P.lineL, width: o.lw ?? 0.75, dashType: o.dash },
    shadow: o.shadow ? shadow() : undefined, objectName: o.name });
}
function txt(s, text, x, y, w, h, o = {}) {
  s.addText(text, Object.assign({ x, y, w, h, fontFace: F, fontSize: 11, color: P.txtL, margin: 0, valign: "top", isTextBox: true }, o));
}
function pill(s, text, x, y, w, h, fill, color, o = {}) {
  s.addText(text, Object.assign({ x, y, w, h, shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.06, fill: { color: fill },
    fontFace: MONO, fontSize: 8.5, bold: true, color, align: "center", valign: "middle", margin: 0, isTextBox: true }, o));
}
function head(s, kicker, title, speaker, dark) {
  s.addText(kicker, { placeholder: "kicker" });
  s.addText(title, { placeholder: "title" });
  if (false) pill(s, "Speaker: " + speaker, 8.2, 0.26, 1.3, 0.26, dark ? P.cardD : "E4EAEC", dark ? P.tealBr : P.mutedL);
}
function num(s, n, x, y, d, fill, color = "FFFFFF", fs = 10) {
  s.addText(String(n), { x, y, w: d, h: d, shape: pres.shapes.OVAL, fill: { color: fill }, fontFace: F, fontSize: fs, bold: true,
    color, align: "center", valign: "middle", margin: 0, isTextBox: true });
}
// runs: [["bold label", "rest"], ...] -> paragraph list
function paras(items, o = {}) {
  const out = [];
  items.forEach((it, i) => {
    const last = i === items.length - 1;
    const base = { bullet: o.bullet ? { indent: 10 } : false, paraSpaceAfter: o.gap ?? 4 };
    if (Array.isArray(it)) {
      out.push({ text: it[0], options: Object.assign({}, base, { bold: true, color: o.labelColor }) });
      out.push({ text: it[1], options: { breakLine: !last } });
    } else out.push({ text: it, options: Object.assign({}, base, { breakLine: !last }) });
  });
  return out;
}
function table(s, rows, x, y, w, colW, o = {}) {
  const hdrFill = o.hdrFill ?? P.hdr;
  const data = rows.map((r, ri) => r.map((c) => {
    const cell = typeof c === "object" && c !== null && c.text !== undefined ? c : { text: String(c) };
    const opt = Object.assign({ fontFace: F, fontSize: o.fs ?? 9.5, color: P.txtL, valign: "middle",
      fill: { color: ri === 0 ? hdrFill : (ri % 2 ? "FFFFFF" : "F0F4F5") } }, cell.options || {});
    if (ri === 0) Object.assign(opt, { bold: true, color: "FFFFFF", fontSize: o.hfs ?? 9 });
    return { text: cell.text, options: opt };
  }));
  s.addTable(data, { x, y, w, colW, rowH: o.rowH, border: { type: "solid", pt: 0.5, color: o.border ?? "D7DFE2" }, margin: o.margin ?? [3, 5, 3, 5], autoPage: false });
}
const B = (t, extra = {}) => ({ text: t, options: Object.assign({ bold: true }, extra) });

// =====================================================================
// 1. Title
// =====================================================================
pres.addSection({ title: "Opening" });
{
  const s = pres.addSlide({ masterName: "TITLE", sectionTitle: "Opening" });
  txt(s, "CS 449 / 549 · PROGRESS PRESENTATION II · TOPIC #2 · GROUP 18", 0.5, 0.32, 7.4, 0.24, { fontFace: MONO, fontSize: 9.5, bold: true, color: P.tealBr });
  txt(s, "Calibrated AI Feedback for Novice Programmers", 0.5, 0.7, 9.0, 0.56, { fontSize: 28, bold: true, color: "FFFFFF", valign: "middle" });
  txt(s, "AI hints that grow step by step, controlled with a physical device", 0.5, 1.3, 9.0, 0.36, { fontSize: 15, color: P.mutedD });

  box(s, 0.5, 1.92, 9.0, 0.82, { fill: P.cardD, line: P.lineD });
  txt(s, "RESEARCH QUESTION", 0.7, 2.0, 4, 0.2, { fontFace: MONO, fontSize: 8.5, bold: true, color: P.tealBr });
  txt(s, "Do calibrated hints help first-year Python students debug and understand bugs better than a full answer or a single hint?",
    0.7, 2.22, 8.6, 0.46, { fontSize: 12.5, color: P.txtD });

  const conds = [
    ["A · BASELINE", "Full Answer", "The complete fix at once", P.amber, P.amberT],
    ["B · BASELINE", "Hint-Only", "One hint, never more", P.blue, P.blueT],
    ["C · OURS", "Calibrated + Device", "Hints get more specific step by step; the device offers and blocks help", P.teal, P.tealT],
  ];
  conds.forEach((c, i) => {
    const x = 0.5 + i * 3.06, w = 2.88, y = 2.98;
    box(s, x, y, w, 1.6, { fill: "FFFFFF", line: "FFFFFF" });
    pill(s, c[0], x + 0.18, y + 0.18, 1.3, 0.26, c[4], c[3], { fontSize: 8 });
    txt(s, c[1], x + 0.18, y + 0.56, w - 0.36, 0.34, { fontSize: 15, bold: true });
    txt(s, c[2], x + 0.18, y + 0.94, w - 0.36, 0.6, { fontSize: 11, color: P.mutedL });
  });

  box(s, 0.5, 4.86, 9.0, 0.5, { fill: P.cardD, line: P.cardD });
  txt(s, "GROUP 18 · ALL MEMBERS PRESENT", 0.7, 4.91, 4, 0.16, { fontFace: MONO, fontSize: 7.5, bold: true, color: P.tealBr });
  txt(s, "Bekir Can Aracı  ·  Ongun Arda Münüsoğlu  ·  Cem Özbaş  ·  Ozan Muhcu  ·  Emir Ceylan", 0.7, 5.08, 6.9, 0.24, { fontSize: 11, bold: true, color: "FFFFFF" });
  txt(s, "3 December 2026", 7.6, 5.08, 1.7, 0.24, { fontSize: 10, color: P.mutedD, align: "right" });

  s.addNotes(`(~35 s). Good afternoon, we are Group 18. When beginners ask AI for help, they usually get the full answer: they solve the exercise but learn less (Bastani et al., 2025), and novices struggle to regulate tools like Copilot (Prather et al., 2023). Tutors like CodeHelp hold back the code, but they cannot tell how stuck you are, and they interrupt on screen. We compare three conditions: A, the full answer; B, one fixed hint; and C, our calibrated hint ladder with a physical device.`);
}

// =====================================================================
// 2. Hardware integration
// =====================================================================
pres.addSection({ title: "Prototype & Hardware" });
{
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Prototype & Hardware" });
  head(s, "HARDWARE · SOFTWARE · INTERFACE", "The Device Owns Help State and Filters the AI", "P1", false);

  // left: device illustration
  box(s, 0.5, 1.2, 3.55, 3.92, { shadow: true, name: "device panel" });
  txt(s, "The physical device", 0.68, 1.3, 3.2, 0.26, { fontSize: 12, bold: true });
  box(s, 0.68, 1.62, 3.2, 1.62, { fill: "DCE3E5", line: "B9C5C9", r: 0.12, name: "enclosure" });
  txt(s, "3D-printed PLA enclosure · ESP32 inside", 0.8, 1.68, 3.0, 0.18, { fontFace: MONO, fontSize: 7, color: P.mutedL });
  const btns = [["REQUEST", P.pGreen], ["DEFER", P.pRed], ["SILENCE", P.pBlack]];
  btns.forEach((b, i) => {
    const cx = 0.88 + i * 0.6;
    s.addShape(pres.shapes.OVAL, { x: cx, y: 2.1, w: 0.42, h: 0.42, fill: { color: b[1] }, line: { color: "FFFFFF", width: 1.5 }, objectName: b[0] + " button" });
    txt(s, b[0], cx - 0.12, 2.6, 0.66, 0.16, { fontFace: MONO, fontSize: 6.5, bold: true, align: "center", color: P.txtL });
  });
  s.addShape(pres.shapes.OVAL, { x: 2.78, y: 1.97, w: 0.3, h: 0.3, fill: { color: P.led, transparency: 65 }, line: { color: P.led, width: 0 }, objectName: "led glow" });
  s.addShape(pres.shapes.OVAL, { x: 2.85, y: 2.04, w: 0.16, h: 0.16, fill: { color: P.led }, line: { color: "FFFFFF", width: 0.75 }, objectName: "led" });
  txt(s, "RGB LED", 2.6, 2.3, 0.66, 0.16, { fontFace: MONO, fontSize: 6.5, bold: true, align: "center" });
  s.addShape(pres.shapes.OVAL, { x: 3.2, y: 2.2, w: 0.5, h: 0.5, fill: { color: "3A4A52" }, line: { color: "FFFFFF", width: 1.5 }, objectName: "dial" });
  s.addShape(pres.shapes.LINE, { x: 3.45, y: 2.24, w: 0, h: 0.2, line: { color: "FFFFFF", width: 2 }, objectName: "dial pointer" });
  txt(s, "CONFIDENCE 1–5", 3.0, 2.76, 0.9, 0.16, { fontFace: MONO, fontSize: 6.5, bold: true, align: "center" });
  txt(s, "Vibration motor inside · USB + Wi-Fi WebSocket · fw 2.0", 0.8, 2.98, 3.0, 0.2, { fontSize: 7.5, color: P.mutedL });

  txt(s, "WHAT THE LED TELLS THE LEARNER", 0.68, 3.36, 3.2, 0.18, { fontFace: MONO, fontSize: 7.5, bold: true, color: P.teal });
  const leds = [[P.led, "Yellow, breathing", "an AI offer is waiting"], ["2FA84F", "Dim green", "help deferred (120 s)"], [P.ledBlue, "Blue", "help silenced"], [P.pRed, "Red blink", "connection lost"]];
  leds.forEach((l, i) => {
    const y = 3.6 + i * 0.36;
    s.addShape(pres.shapes.OVAL, { x: 0.72, y: y + 0.04, w: 0.16, h: 0.16, fill: { color: l[0] }, line: { color: l[0], width: 0 } });
    txt(s, [{ text: l[1] + "  ", options: { bold: true } }, { text: "— " + l[2], options: { color: P.mutedL } }], 0.98, y, 2.95, 0.26, { fontSize: 9.5, valign: "middle" });
  });

  // right top: signal chain
  box(s, 4.25, 1.2, 5.25, 1.95, { shadow: true, name: "chain panel" });
  txt(s, "From physical action to interface response", 4.42, 1.3, 4.9, 0.26, { fontSize: 12, bold: true });
  const chain = [
    ["1 · PHYSICAL ACTION", "Press Request or turn the dial", P.tealT, P.teal],
    ["2 · HARDWARE SIGNAL", "ESP32 sends a numbered event in ~15 ms", P.blueT, P.blue],
    ["3 · SOFTWARE", "Policy picks the hint level", "EEF1F4", P.txtL],
    ["4 · INTERFACE", "Hint appears; offers return as light + vibration", P.amberT, P.amber],
  ];
  chain.forEach((c, i) => {
    const x = 4.42 + i * 1.25, w = 1.08;
    box(s, x, 1.66, w, 1.36, { fill: c[2], line: c[2] });
    txt(s, c[0], x + 0.08, 1.74, w - 0.16, 0.3, { fontFace: MONO, fontSize: 7, bold: true, color: c[3] });
    txt(s, c[1], x + 0.08, 2.06, w - 0.16, 0.92, { fontSize: 9.5, color: P.txtL });
    if (i < 3) s.addShape(pres.shapes.LINE, { x: x + w + 0.02, y: 2.34, w: 0.13, h: 0, line: { color: P.mutedL, width: 1.25, endArrowType: "triangle" } });
  });

  // right bottom: why active
  box(s, 4.25, 3.3, 5.25, 1.82, { fill: P.tealT, line: P.tealT, name: "why panel" });
  txt(s, "Why the hardware changes the interaction", 4.42, 3.38, 4.9, 0.26, { fontSize: 12, bold: true, color: P.teal });
  const why = [
    ["Filters the AI. ", "While Deferred or Silenced, the ESP32 itself rejects AI offers (McFarlane, 2002)."],
    ["Eyes-free cues. ", "Light + vibration while the eyes stay on the code (Brewster & Brown, 2004)."],
    ["Changeable live. ", "Vibration, Defer length and USB ↔ Wi-Fi, mid-task."],
  ];
  why.forEach((w, i) => {
    const y = 3.7 + i * 0.47;
    num(s, i + 1, 4.42, y + 0.02, 0.24, P.teal, "FFFFFF", 9);
    txt(s, [{ text: w[0], options: { bold: true } }, { text: w[1] }], 4.76, y, 4.6, 0.46, { fontSize: 10, valign: "middle" });
  });

  s.addNotes(`(~45 s). This is our device: an ESP32 with a green Request, a red Defer and a black Silence button, a confidence dial, an RGB LED and a vibration motor. The chain: I press Request, the ESP32 sends a numbered event in about 15 milliseconds, the policy picks the hint level from my confidence and my runs, and the hint appears. When the tutor wants to offer help, the offer comes back to the box as a yellow light and a vibration. The key point: Silence and Defer live on the ESP32, so the device itself refuses AI interruptions.`);
}

// =====================================================================
// 3. Live demo
// =====================================================================
{
  const s = pres.addSlide({ masterName: "DARK", sectionTitle: "Prototype & Hardware" });
  head(s, "WORKING PROTOTYPE · LIVE DEMO", "Live Demo: One Debugging Task, End to End", "P1 + P2", true);
  const steps = [
    ["Rate & run", "Dial to 2, run the buggy code: tests fail"],
    ["Help is offered", "The box glows yellow and vibrates"],
    ["Ask for help", "Green button: where → concept → targeted hint"],
    ["Block offers", "Red or black button: the box refuses new offers"],
    ["Change it live", "Vibration, Defer length or USB ↔ Wi-Fi, no restart"],
  ];
  steps.forEach((st, i) => {
    const w = 1.68, x = 0.5 + i * (w + 0.15), y = 1.2;
    box(s, x, y, w, 2.1, { fill: P.cardD, line: i === 4 ? P.tealBr : P.lineD });
    num(s, i + 1, x + 0.14, y + 0.14, 0.3, P.teal, "FFFFFF", 11);
    txt(s, st[0], x + 0.52, y + 0.14, w - 0.6, 0.3, { fontSize: 11, bold: true, color: "FFFFFF", valign: "middle" });
    txt(s, st[1], x + 0.14, y + 0.62, w - 0.26, 1.4, { fontSize: 11.5, color: P.mutedD });
    if (i < 4) s.addShape(pres.shapes.LINE, { x: x + w + 0.015, y: y + 0.75, w: 0.12, h: 0, line: { color: P.tealBr, width: 1.25, endArrowType: "triangle" } });
  });

  const panels = [
    ["IMPLEMENTED", "6EE7B7", "123A33", [
      "3 conditions × 3 tasks (easy / medium / hard)",
      "Live L1–L4 hints (local LLM)",
      "Device: USB + Wi-Fi, live settings",
      "Questionnaires + behaviour metrics in the log",
    ]],
    ["STILL IN DEVELOPMENT", "FCD34D", "3A2E12", [
      "Reviewed, frozen hints for the study",
      "Enclosure v2 for stronger vibration",
      "Pilot check of the task difficulty labels",
    ]],
  ];
  const pw = [4.45, 4.4];
  let px = 0.5;
  panels.forEach((p, i) => {
    const y = 3.5, h = 1.62, w = pw[i];
    box(s, px, y, w, h, { fill: p[2], line: p[2] });
    txt(s, p[0], px + 0.16, y + 0.12, w - 0.3, 0.2, { fontFace: MONO, fontSize: 8.5, bold: true, color: p[1] });
    txt(s, paras(p[3], { bullet: true, gap: 6, labelColor: "FFFFFF" }), px + 0.16, y + 0.46, w - 0.3, h - 0.56, { fontSize: 10.5, color: P.txtD });
    px += w + 0.15;
  });

  s.addNotes(`(~2 min, show, do not read; one person on the box, one on the screen). Before: Ollama, server.py and serial_bridge.py running (set PYTHONIOENCODING=utf-8), app open in Condition C with T1, box on USB, backup video open in a tab.
1) Box: turn the dial to 2. Screen: press Run: tests fail, the box glows yellow and vibrates.
2) Box: press green Request three times: L1 where to look, L2 which concept, L3 a targeted hint.
3) Box: press red Defer (dim green LED), then black Silence (blue LED). Trigger an offer: the box refuses it, offer_blocked appears in the log.
4) Offer to change something live: vibration pattern, Defer length, or USB to Wi-Fi.
Say once: the three conditions, live hints and the device are implemented; frozen hint ladders for the study are still in development.`);
}

// =====================================================================
// 4. Verification
// =====================================================================
{
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Prototype & Hardware" });
  head(s, "VERIFICATION ON THE BOXED DEVICE", "The Boxed Device Works in Real Time", null, false);
  const cards = [
    ["V1 · LATENCY", "14.9 ms", "median round trip (USB)", "Wi-Fi 15.0 ms; all 150 trips < 100 ms", "p95 < 200 ms"],
    ["V2 · BUTTONS", "150/150", "presses received", "no double presses, none lost", "50 / 50 per button"],
    ["V3 · VIBRATION", E3 ? "Felt" : "Fixed", E3 ? "after the fix (E3)" : "burst made longer", "E1, E2 found it weak → burst 4×220 → 4×450 ms", "noticed without looking"],
    ["V4 · AI FILTER", "9/9", "state steps correct", "offers blocked while Silenced / Deferred", "device = screen"],
    ["V5 · FAILOVER", "2.25 s", "USB → Wi-Fi switch", "back in 0.09 s, no reset", "no crash, no lost events"],
  ];
  cards.forEach((c, i) => {
    const w = 1.68, x = 0.5 + i * (w + 0.15), y = 1.22, h = 2.7;
    box(s, x, y, w, h, { shadow: true });
    txt(s, c[0], x + 0.14, y + 0.14, w - 0.24, 0.2, { fontFace: MONO, fontSize: 8, bold: true, color: P.teal });
    txt(s, c[1], x + 0.14, y + 0.42, w - 0.24, 0.5, { fontSize: 24, bold: true, color: P.teal, valign: "middle" });
    txt(s, c[2], x + 0.14, y + 0.96, w - 0.24, 0.4, { fontSize: 10, bold: true });
    txt(s, c[3], x + 0.14, y + 1.38, w - 0.24, 0.62, { fontSize: 9, color: P.mutedL });
    s.addShape(pres.shapes.LINE, { x: x + 0.14, y: y + 2.06, w: w - 0.28, h: 0, line: { color: P.lineL, width: 0.75 } });
    txt(s, [{ text: "Target: ", options: { bold: true } }, { text: c[4] }], x + 0.14, y + 2.12, w - 0.24, 0.3, { fontSize: 8.5, color: P.mutedL });
    pill(s, "PASS", x + 0.14, y + 2.44, 0.6, 0.18, P.tealT, P.teal, { fontSize: 7.5 });
  });
  box(s, 0.5, 4.16, 9.0, 0.72, { fill: P.tealT, line: P.tealT });
  txt(s, [
    { text: "Every round trip stayed under the 100 ms limit for an instant response ", options: { bold: true, color: P.teal } },
    { text: "(Miller, 1968; Nielsen, 1993). Targets were fixed before testing; script analysis/verify_hardware.py, raw logs in docs/VERIFICATION_RESULTS.md." },
  ], 0.68, 4.16, 8.7, 0.72, { fontSize: 10, valign: "middle" });

  s.addNotes(`(~40 s). We measured instead of assuming. The median round trip over USB is 14.9 ms, and all 150 measured trips stayed under the 100 ms limit for an instant response. 150 of 150 button presses arrived, with no doubles. The device blocked offers correctly in 9 of 9 steps, and switching from USB to Wi-Fi mid-task took 2.25 s without a reset. V3: the first two experts found the vibration weak through the case, so we made it longer; the third expert felt it clearly.`);
}

// =====================================================================
// 5. Study protocol
// =====================================================================
pres.addSection({ title: "Evaluation" });
{
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Evaluation" });
  head(s, "STUDY PROTOCOL", "Study Protocol: 3 Conditions × 3 Tasks, ≈ 55 min", "P4", false);
  const cards = [
    ["Participants & recruitment", P.teal, [
      ["n = 30 ", "(at least 24) first-year IF100 / CS201 students"],
      ["Recruited via TAs; ", "voluntary, no effect on grades"],
    ]],
    ["Conditions & tasks", P.blue, [
      ["Everyone uses A, B and C ", "(within-subjects)"],
      ["3 tasks per condition: ", "1\u00A0easy, 1\u00A0medium, 1\u00A0hard"],
      ["Latin square ", "balances the condition order"],
    ]],
    ["Consent, privacy & ethics", P.amber, [
      ["Written consent; ", "can stop at any time"],
      ["Anonymous IDs; ", "no recordings, no grades"],
      ["Ethics form submitted; ", "until confirmed, no students tested"],
    ]],
  ];
  cards.forEach((c, i) => {
    const w = 2.88, x = 0.5 + i * (w + 0.18);
    box(s, x, 1.2, w, 2.12, { shadow: true });
    s.addShape(pres.shapes.OVAL, { x: x + 0.16, y: 1.33, w: 0.14, h: 0.14, fill: { color: c[1] }, line: { color: c[1], width: 0 } });
    txt(s, c[0], x + 0.38, 1.27, w - 0.5, 0.26, { fontSize: 11.5, bold: true, valign: "middle" });
    txt(s, paras(c[2], { bullet: true, gap: 6 }), x + 0.16, 1.66, w - 0.3, 1.62, { fontSize: 10.5, color: P.txtL });
  });

  txt(s, "ONE SESSION, STEP BY STEP (≈ 55 MIN, AT MOST ≈ 90)", 0.5, 3.5, 6, 0.2, { fontFace: MONO, fontSize: 8.5, bold: true, color: P.teal });
  const flow = [
    ["Consent +\nbackground", "5 min", 1.5, "E4EAEC", P.txtL],
    ["Practice with\nthe device", "5 min · not measured", 1.65, "E4EAEC", P.txtL],
    ["× 3 blocks:  easy ≤ 5  →  medium ≤ 7  →  hard ≤ 10 min\nexplain each bug  →  LCQ-6 · SUS · Raw TLX  →  break", "≈ 15 min per block, one condition each", 4.6, P.teal, "FFFFFF"],
    ["Debrief", "2 min", 1.49, "E4EAEC", P.txtL],
  ];
  let fx = 0.5;
  flow.forEach((f, i) => {
    s.addText(f[0], { x: fx, y: 3.76, w: f[2], h: 0.62, shape: i === 0 ? pres.shapes.PENTAGON : pres.shapes.CHEVRON, fill: { color: f[3] },
      line: { color: f[3], width: 0 }, fontFace: F, fontSize: 9, bold: true, color: f[4], align: "center", valign: "middle",
      margin: [0, 4, 0, 4], isTextBox: true });
    txt(s, f[1], fx + 0.1, 4.42, f[2] - 0.2, 0.2, { fontSize: 8, color: P.mutedL, align: "center" });
    fx += f[2] - 0.08;
  });
  box(s, 0.5, 4.72, 9.0, 0.42, { fill: P.tealT, line: P.tealT });
  txt(s, [{ text: "Logged automatically: ", options: { bold: true, color: P.teal } },
    { text: "success, time, hint levels, offers, every button press, and behaviour metrics M1–M5 (next slide)." }],
    0.68, 4.72, 8.7, 0.42, { fontSize: 10.5, valign: "middle" });

  s.addNotes(`(~45 s). Our study: 30 first-year IF100 and CS201 students, at least 24, recruited through TAs, voluntary, with no effect on grades. Everyone uses all three conditions. Following our instructor's advice, each condition is a block of three tasks: one easy, one medium and one hard, so task difficulty can no longer favour one condition. A Latin square balances the condition order. A session takes about 55 minutes: consent and background questions, a practice task, then three blocks. Each task has a limit of 5, 7 or 10 minutes and is followed by explaining the bug; the three questionnaires come once per block, then a short break. Data is anonymous, with no recordings. Our ethics form is submitted; until confirmation arrives we test no students.`);
}

// =====================================================================
// 6. Measures & analysis
// =====================================================================
{
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Evaluation" });
  head(s, "MEASURES & ANALYSIS", "Every Hypothesis Has a Scale and an App Metric", null, false);
  const am = (t) => ({ text: t, options: { color: P.teal, bold: true } });
  const none = { text: "already a log measure", options: { color: P.mutedL, italic: true } };
  table(s, [
    ["Hypothesis (H₀: no difference)", "Primary measure", "App metric (supporting)", "Published reliability"],
    [B("H1 · success differs"), "Share of 3 tasks solved (log)", none, "objective"],
    [B("H2 · C > A, understanding"), "Explain-the-bug, 2 blind raters", am("Edits after help (C\u00A0>\u00A0A)\npasted help text (A\u00A0>\u00A0C)"), "target κ ≥ .61"],
    [B("H3 · C > A, autonomy"), "LCQ-6 (Williams & Deci, 1996)", am("Time before the first help (C > A)"), "α = .93–.96"],
    [B("H4 · C faster than B"), "Time to fix, 3 tasks (log)", none, "objective"],
    [B("Secondary"), "SUS · Raw NASA-TLX", am("Pauses, deletions (B highest) · refused actions"), "SUS α = .91 (Bangor, 2008)"],
  ], 0.5, 1.18, 9.0, [1.95, 2.3, 2.9, 1.85], { fs: 9, hfs: 9, rowH: [0.3, 0.3, 0.42, 0.3, 0.3, 0.32] });
  txt(s, [{ text: "In our data: ", options: { bold: true, color: P.teal } }, { text: "Cronbach's α per condition; below .70 → treated as exploratory.", options: { breakLine: true } },
    { text: "App metrics: ", options: { bold: true, color: P.teal } }, { text: "one Holm family, linked to the scales by repeated-measures correlation (Bakdash & Marusich, 2017)." }],
    0.5, 3.26, 9.0, 0.44, { fontSize: 9.5 });

  box(s, 0.5, 3.86, 3.45, 1.28, { shadow: true });
  txt(s, "Test selection (α = .05, Holm)", 0.66, 3.93, 3.2, 0.24, { fontSize: 10.5, bold: true });
  txt(s, "Shapiro-Wilk in each condition decides:", 0.66, 4.18, 3.2, 0.2, { fontSize: 9, color: P.mutedL });
  [["Normal", "RM-ANOVA → paired t", "E7F6EC", P.pGreen], ["Not normal", "Friedman → Wilcoxon (time: log first)", P.amberT, P.amber]].forEach((f, i) => {
    const y = 4.42 + i * 0.35;
    box(s, 0.66, y, 3.14, 0.3, { fill: f[2], line: f[2], r: 0.05 });
    txt(s, [{ text: f[0] + "  ", options: { bold: true, color: f[3] } }, { text: f[1] }], 0.76, y, 3.0, 0.3, { fontSize: 9, valign: "middle" });
  });

  box(s, 4.1, 3.86, 3.3, 1.28, { fill: P.blueT, line: P.blueT });
  txt(s, "CHANGED AFTER PP1", 4.26, 3.93, 3.0, 0.2, { fontFace: MONO, fontSize: 8, bold: true, color: P.blue });
  txt(s, paras([
    "\"C ≥ A\" is now a two-sided test (H1)",
    "Non-significant = \"no evidence of a difference\"",
    "Instructor: an app metric per hypothesis",
  ], { bullet: true, gap: 3 }), 4.26, 4.17, 3.05, 0.95, { fontSize: 9.5 });

  box(s, 7.55, 3.86, 1.95, 1.28, { fill: P.tealT, line: P.tealT });
  txt(s, "SAMPLE SIZE", 7.7, 3.93, 1.7, 0.2, { fontFace: MONO, fontSize: 8, bold: true, color: P.teal });
  txt(s, [{ text: "n\u00A0=\u00A030 → power\u00A0.84", options: { bold: true, breakLine: true } },
    { text: "n\u00A0=\u00A024 → power\u00A0.74", options: { breakLine: true } },
    { text: "medium effect, α\u00A0=\u00A0.05", options: { color: P.mutedL } }],
    7.7, 4.2, 1.72, 0.86, { fontSize: 10, paraSpaceAfter: 2 });

  s.addNotes(`(~45 s). Every hypothesis has a null hypothesis and a test fixed in advance. After our instructor's feedback, every hypothesis now has two kinds of evidence: a validated questionnaire as the primary measure, and a behaviour metric that the app logs by itself. For autonomy: LCQ-6, plus how long learners work before they ask for help. For understanding: the rubric, plus whether they keep editing after a hint or paste the help text. We link the two with repeated-measures correlation. We compute Cronbach's alpha in our own data, and, as in the course, Shapiro-Wilk in each condition decides between RM-ANOVA and Friedman. A non-significant result means no evidence of a difference, never 'as good as'. 30 participants give .84 power for a medium effect.`);
}

// =====================================================================
// 7. Expert evaluation
// =====================================================================
{
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Evaluation" });
  const nFind = 8 + (E3 ? E3.sev.reduce((a, b) => a + b, 0) : 0);
  head(s, "EVALUATION SO FAR", E3 ? "Expert Walkthroughs: 10 Issues, 8 Fixed, 2 Mitigated" : "Expert Walkthroughs: 8 Issues, 6 Fixed, 2 Mitigated", "P4", false);

  box(s, 0.5, 1.2, 4.1, 3.94, { shadow: true });
  txt(s, "Method: heuristic walkthrough (Nielsen, 1994)", 0.66, 1.28, 3.8, 0.26, { fontSize: 11, bold: true });
  txt(s, paras([
    "Think-aloud through all 3 conditions on the real device",
    "Each issue: Nielsen heuristic + severity 0–4",
    "Every finding checked against the event log",
  ], { bullet: true, gap: 5 }), 0.66, 1.62, 3.8, 1.2, { fontSize: 10 });
  const evs = [
    ["E1", "UI / UX evaluator", "28 Nov · first version · 6 findings", P.teal, false],
    ["E2", "Senior CS student, Python domain", "29 Nov · after E1 fixes · 2 findings", P.blue, false],
    ["E3", E3 ? E3.role : "Python domain evaluator (IF100 / CS201)", E3 ? `${E3.date} · after E2 fixes · 2 findings (event log)` : "30 Nov evening · results added after the session", E3 ? P.amber : P.sev1, !E3],
  ];
  evs.forEach((e, i) => {
    const y = 2.98 + i * 0.7;
    box(s, 0.66, y, 3.78, 0.6, { fill: e[4] ? "FFFFFF" : "F0F4F5", line: e[4] ? P.sev1 : "F0F4F5", dash: e[4] ? "dash" : undefined, r: 0.05 });
    num(s, e[0], 0.76, y + 0.1, 0.4, e[3], "FFFFFF", 9);
    txt(s, e[1], 1.26, y + 0.07, 3.1, 0.22, { fontSize: 9.5, bold: true });
    txt(s, e[2], 1.26, y + 0.31, 3.1, 0.22, { fontSize: 8.5, color: P.mutedL });
  });

  // chart
  box(s, 4.8, 1.2, 4.7, 2.3, { shadow: true });
  txt(s, "Findings by severity: no Major or Catastrophe after E1's fixes", 4.95, 1.27, 4.45, 0.24, { fontSize: 10, bold: true });
  const labels = ["4 · Catastrophe", "3 · Major", "2 · Minor", "1 · Cosmetic"];
  const series = [{ name: "E1 (first version)", labels, values: [1, 1, 3, 1] }, { name: "E2 (after fixes)", labels, values: [0, 0, 2, 0] }];
  if (E3) series.push({ name: "E3 (after E2 fixes)", labels, values: E3.sev });
  s.addChart(pres.charts.BAR, series, {
    x: 4.9, y: 1.52, w: 4.5, h: 1.6, barDir: "col", barGrouping: "clustered", barGapWidthPct: 60,
    chartColors: ["0F7B6C", "2449C9", "B45309"].slice(0, series.length),
    showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 8, dataLabelColor: "12202A", dataLabelFontFace: "+mn-lt",
    catAxisLabelFontSize: 8, catAxisLabelColor: "55656D", catAxisLabelFontFace: "+mn-lt", catGridLine: { style: "none" },
    valAxisHidden: true, valAxisMinVal: 0, valAxisMaxVal: 4, valGridLine: { style: "none" },
    showLegend: true, legendPos: "t", legendFontSize: 8, legendFontFace: "+mn-lt", legendColor: "55656D",
  });
  txt(s, E3 ? "E3's findings come from the event log (severity rated by the team). One evaluator each: a design signal, not statistics." : "Onboarding: 2 min 17 s (E1) → 62 s (E2) to the first dial input. Different evaluators, one each: a design signal, not a statistical result.",
    4.95, 3.1, 4.45, 0.38, { fontSize: 7.5, italic: true, color: P.mutedL });

  box(s, 4.8, 3.62, 4.7, 1.52, { fill: P.sev2T, line: P.sev2T });
  txt(s, E3 ? "WHAT THE 3 EXPERTS SAW (NOT STATISTICAL)" : "OBSERVED ACROSS CONDITIONS (2 EXPERTS · QUALITATIVE ONLY)", 4.95, 3.68, 4.45, 0.2, { fontFace: MONO, fontSize: 7.5, bold: true, color: P.sev2 });
  txt(s, paras(E3 ? [
    ["A · Full answer: ", "solved fast, little learning (E3: \"I just past the answer.\")"],
    ["B · Hint-only: ", "one hint was often not enough"],
    ["C · Calibrated: ", "steps helped (E3: \"guides IF100 students very well\")"],
  ] : [
    ["A · Full answer: ", "both solved quickly but reported little learning (E1: \"I didn't use my brain much\")"],
    ["B · Hint-only: ", "E1 needed 24 runs; E2 could not solve the task"],
    ["C · Calibrated: ", "both found the stepwise hints helpful (E2: \"calibrated is very good\")"],
  ], { bullet: true, gap: 4 }), 4.95, 3.92, 4.45, 0.98, { fontSize: 9.5 });
  txt(s, "Quotes translated from Turkish where needed.", 4.95, 4.9, 4.45, 0.2, { fontSize: 7.5, italic: true, color: P.mutedL });

  s.addNotes(`(~55 s). Before testing students, three external experts walked through all three conditions on the real device, thinking aloud. We tagged every issue with a Nielsen heuristic and a severity from 0 to 4, and checked it against the event log. E1 found six issues, including a catastrophe: the screen colours did not match the physical buttons. We fixed them, and E2 then found no major issue. E3, a senior student with an A in IF100, revealed two policy problems in the log. Across conditions, all three learned little from the full answer, and E3 said the calibrated mode guides IF100 students very well. But that is three people: an observation, not evidence.`);
}

// =====================================================================
// 8. Design iterations
// =====================================================================
pres.addSection({ title: "Iteration & Plan" });
{
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Iteration & Plan" });
  head(s, "DESIGN ITERATION", "What Changed Since PP1, and the Evidence Behind It", null, false);
  const since = [["Breadboard", "3D-printed box"], ["Wireframes", "working IDE"], ["Own items", "LCQ-6 scale"], ["Surveys only", "+ app metrics"]];
  since.forEach((c, i) => {
    const w = 2.13, x = 0.5 + i * (w + 0.16);
    box(s, x, 1.16, w, 0.44, { fill: P.tealT, line: P.tealT, r: 0.06 });
    txt(s, [{ text: c[0], options: { color: P.mutedL } }, { text: "  →  ", options: { color: P.teal, bold: true } }, { text: c[1], options: { bold: true } }],
      x + 0.12, 1.16, w - 0.2, 0.44, { fontSize: 9.5, valign: "middle" });
  });
  const sev = (n, t) => ({ text: t, options: { bold: true, color: [P.sev1, P.sev1, P.sev2, P.sev3, P.sev4][n], fill: { color: [P.sev1T, P.sev1T, P.sev2T, P.sev3T, P.sev4T][n] } } });
  table(s, [
    ["Finding", "Problem", "Evidence", "Change (✓ = re-checked)"],
    [sev(4, "HE-1 · Sev 4"), "Screen colours ≠ buttons (E1)", "Screen teal / grey, box green / red / black", "Colours matched ✓"],
    [sev(3, "HE-2 · Sev 3"), "\"Continue\" hard to find (E1)", "58 s searching", "Button moved into results ✓"],
    [sev(2, "HE-3 · Sev 2"), "Unclear start (E1)", "2 min 17 s to first input", "3-step onboarding → 62 s ✓"],
    [sev(2, "HE-4 / 10 · Sev 2"), "No offers at confidence 4–5 while stuck (E1, E3)", "11 offers suppressed in 36 failed runs", "Help after 6 failed edits ✓"],
    [sev(2, "HE-9 · Sev 2"), "Clicking Run escalated help (E3)", "38 of 39 runs: unchanged code", "Only edited runs count ✓"],
    [sev(2, "HE-7 · Sev 2"), "Dial turned the wrong way (E2)", "Counter-clockwise raised it", "Reversed in firmware ✓"],
    [sev(2, "HE-5 / 8 · Sev 2"), "Vibration weak through case (E1, E2)", "2 of 2 evaluators", "Longer burst; E3 felt it ✓"],
    [{ text: "Instructor · Dec", options: { bold: true, color: P.blue, fill: { color: P.blueT } } }, "Task difficulty mixed with condition",
      "T3: 3 / 3 experts needed L4 or failed", "Easy, medium, hard per condition"],
  ], 0.5, 1.74, 9.0, [1.35, 2.75, 2.75, 2.15], { fs: 9, hfs: 9, rowH: [0.28, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3] });
  box(s, 0.5, 4.62, 9.0, 0.5, { fill: "E4EAEC", line: "E4EAEC" });
  txt(s, [
    { text: "16 logged iterations: ", options: { bold: true, color: P.teal } },
    { text: "the 7 expert rows, larger text (HE-6) and 7 from our hardware tests (docs/VERIFICATION_RESULTS.md). The instructor change is checked in the pilot." },
  ], 0.68, 4.62, 8.7, 0.5, { fontSize: 10, valign: "middle" });

  s.addNotes(`(~60 s, can be split in two) Since PP1 the breadboard became a boxed device, the wireframes a working IDE, and our own autonomy items were replaced by LCQ-6. Every change follows the same rule: problem, log evidence, change, re-check. E1 needed 58 seconds to find Continue, so the button now sits where the eyes already are, and onboarding dropped from 2 minutes 17 seconds to about one minute.
E3 pressed Run 38 times without changing the code, and each run still counted toward help, so you could get help just by clicking. Now only edited runs count. Offers also stayed silent at confidence 5 although E3 failed 36 times; now, after 6 failed attempts, help comes anyway, but Silence and Defer are always respected. We verified this by replaying E3's real log.
The last row came from our instructor this week: with one task per condition, task difficulty was mixed up with the condition, and T3 was far harder for all three experts. Now every condition gets one easy, one medium and one hard task.`);
}

// =====================================================================
// 9. Findings, risks, plan
// =====================================================================
{
  const s = pres.addSlide({ masterName: "DARK", sectionTitle: "Iteration & Plan" });
  head(s, "FINDINGS · RISKS · PLAN", "What We Know, What Could Fail, How We Finish", "P5", true);
  const finds = [
    ["Hardware works in real time", "All 5 checks passed; every trip < 100 ms", "Measured"],
    [E3 ? "Iteration improved usability" : "Iteration improved usability", E3 ? "Serious issues (E1) gone in E2 and E3" : "E1: 1 catastrophe + 1 major → E2: none on the fixed version", "Expert evidence"],
    ["Pedagogy: early signal only", E3 ? "Experts liked C; the study will test it" : "2 experts preferred calibrated hints; the n = 30 study tests it", "Not yet evidence"],
  ];
  finds.forEach((f, i) => {
    const w = 2.88, x = 0.5 + i * (w + 0.18);
    box(s, x, 1.18, w, 1.0, { fill: P.cardD, line: P.lineD });
    pill(s, f[2], x + 0.14, 1.28, 1.3, 0.22, i === 2 ? "3A2E12" : "123A33", i === 2 ? "FCD34D" : "6EE7B7", { fontSize: 7.5 });
    txt(s, f[0], x + 0.14, 1.56, w - 0.26, 0.24, { fontSize: 10.5, bold: true, color: "FFFFFF" });
    txt(s, f[1], x + 0.14, 1.82, w - 0.26, 0.34, { fontSize: 9.5, color: P.mutedD });
  });

  const rk = (t) => ({ text: t, options: { bold: true, color: P.tealBr } });
  const dk = { fill: { color: P.cardD }, color: P.txtD };
  const rows = [
    ["Challenge", "Risk", "Mitigation"],
    [rk("Technical"), "Live hints may give away the answer", "Reviewed, frozen hints in the study"],
    [rk("Usability"), "Vibration can still be missed", "Light + screen as backup; re-test in the pilot"],
    [rk("Evaluation"), "Ethics delay → fewer participants", "Minimum n = 24 (power .74)"],
    ...(E3 ? [[rk("Study design"), "9 tasks: fatigue; difficulty labels are our estimate", "Caps 5 / 7 / 10 min, breaks; the pilot checks solve rates"]] : []),
  ].map((r, ri) => ri === 0 ? r : r.map((c) => typeof c === "string" ? { text: c, options: dk } : { text: c.text, options: Object.assign({}, dk, c.options) }));
  table(s, rows, 0.5, 2.34, 9.0, [1.4, 3.6, 4.0], { fs: 10, rowH: [0.28, 0.34, 0.34, 0.34, 0.34], hdrFill: "0A1418", border: P.lineD });

  const plan = [
    ["WEEK 10 · NOW", E3 ? "Ethics confirmation · freeze hints · 2–3 student pilot (difficulty, caps)" : "E3 fixes · written ethics confirmation · freeze hint ladders · 2–3 student pilot"],
    ["WEEKS 11–12", "Study with 24–30 students · blind scoring"],
    ["WEEKS 13–14", "Analysis · final demo · report"],
  ];
  plan.forEach((p, i) => {
    const w = 2.88, x = 0.5 + i * (w + 0.18);
    const py = E3 ? 4.2 : 3.82;
    box(s, x, py, w, 5.12 - py, { fill: i === 0 ? "123A33" : P.cardD, line: i === 0 ? P.tealBr : P.lineD });
    txt(s, p[0], x + 0.14, py + 0.1, w - 0.26, 0.2, { fontFace: MONO, fontSize: 8.5, bold: true, color: P.tealBr });
    txt(s, p[1], x + 0.14, py + 0.36, w - 0.26, 5.0 - py - 0.36, { fontSize: 10.5, color: P.txtD });
    if (i < 2) s.addShape(pres.shapes.LINE, { x: x + w + 0.02, y: py + 0.45, w: 0.14, h: 0, line: { color: P.tealBr, width: 1.25, endArrowType: "triangle" } });
  });

  s.addNotes(`(~40 s). What we know: the hardware works in real time, and iteration removed the serious usability problems. What we do not know yet is whether calibrated feedback improves learning; that is what the study will test. Risks: live hints can leak the answer, so the study uses frozen, reviewed hints. Nine tasks can tire participants, so the tasks have time limits and there is a break after each block; and our easy, medium and hard labels are still our own estimate, so the pilot checks the solve rates first. Next: ethics confirmation, a pilot, then the study in weeks 11 and 12. Thank you. We are happy to take questions, or to change the hardware live.`);
}

// =====================================================================
// 10. References (backup)
// =====================================================================
pres.addSection({ title: "Backup" });
{
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Backup" });
  head(s, "BACKUP · FOR Q&A", "References", null, false);
  const refs = [
    "Adamczyk, P. D., & Bailey, B. P. (2004). If not now, when? Effects of interruption at different moments within task execution. CHI 2004.",
    "Bakdash, J. Z., & Marusich, L. R. (2017). Repeated measures correlation. Frontiers in Psychology, 8, 456.",
    "Baker, R. S., Corbett, A. T., Koedinger, K. R., & Wagner, A. Z. (2004). Off-task behavior in the cognitive tutor classroom: When students \"game the system\". CHI 2004.",
    "Bangor, A., Kortum, P. T., & Miller, J. T. (2008). An empirical evaluation of the System Usability Scale. IJHCI, 24(6).",
    "Bastani, H., et al. (2025). Generative AI without guardrails can harm learning: Evidence from high school mathematics. PNAS.",
    "Black, A. E., & Deci, E. L. (2000). Instructors' autonomy support and students' autonomous motivation. Science Education, 84.",
    "Brewster, S., & Brown, L. M. (2004). Tactons: Structured tactile messages for non-visual information display. AUIC 2004.",
    "Brooke, J. (1996). SUS: A \"quick and dirty\" usability scale. Usability Evaluation in Industry.",
    "Demirkol, D., & Şeneler, Ç. (2018). A Turkish translation of the System Usability Scale: The SUS-TR. UUSBD, 11(3).",
    "Hart, S. G., & Staveland, L. E. (1988). Development of NASA-TLX. Human Mental Workload.",
    "Hart, S. G. (2006). NASA-Task Load Index (NASA-TLX); 20 years later. HFES Annual Meeting.",
    "Kazemitabaar, M., et al. (2024). CodeAid: Evaluating a classroom deployment of an LLM-based programming assistant. CHI 2024.",
    "Lakens, D. (2017). Equivalence tests. Social Psychological and Personality Science, 8(4).",
    "Landis, J. R., & Koch, G. G. (1977). The measurement of observer agreement for categorical data. Biometrics, 33.",
    "Liffiton, M., Sheese, B., Savelka, J., & Denny, P. (2023). CodeHelp: LLMs with guardrails for programming classes. Koli Calling 2023.",
    "Liu, R., et al. (2024). Teaching CS50 with AI. SIGCSE 2024.",
    "McFarlane, D. C. (2002). Comparison of four primary methods for coordinating the interruption of people in HCI. HCI, 17(1).",
    "Miller, R. B. (1968). Response time in man-computer conversational transactions. AFIPS Fall Joint Computer Conference.",
    "Nielsen, J. (1993). Usability Engineering. Academic Press.",
    "Nielsen, J. (1994). Heuristic evaluation. In J. Nielsen & R. L. Mack (Eds.), Usability Inspection Methods. Wiley.",
    "Prather, J., et al. (2023). \"It's weird that it knows what I want\": Usability and interactions with Copilot for novice programmers. ACM TOCHI.",
    "Williams, G. C., & Deci, E. L. (1996). Internalization of biopsychosocial values by medical students. JPSP, 70.",
    "Wood, D., Bruner, J. S., & Ross, G. (1976). The role of tutoring in problem solving. Journal of Child Psychology and Psychiatry, 17.",
  ];
  const half = Math.ceil(refs.length / 2);
  [refs.slice(0, half), refs.slice(half)].forEach((col, i) => {
    txt(s, col.map((r, j) => ({ text: r, options: { breakLine: j < col.length - 1, paraSpaceAfter: 5 } })), 0.5 + i * 4.6, 1.2, 4.4, 3.95, { fontSize: 8, color: P.txtL });
  });
  s.addNotes("Backup slide, not presented. Open it if the jury asks for a source.");
}

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
