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
  if (speaker) pill(s, "Speaker: " + speaker, 8.2, 0.26, 1.3, 0.26, dark ? P.cardD : "E4EAEC", dark ? P.tealBr : P.mutedL);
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
  pill(s, "Speaker: P5", 8.2, 0.32, 1.3, 0.26, P.cardD, P.tealBr);
  txt(s, "Calibrated AI Feedback for Novice Programmers", 0.5, 0.64, 9.0, 0.52, { fontSize: 26, bold: true, color: "FFFFFF", valign: "middle" });
  txt(s, "Hint depth adapts to the learner's confidence and debugging actions; the learner controls interruptions with a physical Request · Defer · Silence device",
    0.5, 1.2, 9.0, 0.44, { fontSize: 12, color: P.mutedD });

  box(s, 0.5, 1.76, 9.0, 1.3, { fill: P.cardD, line: P.lineD });
  txt(s, "RESEARCH QUESTION", 0.7, 1.85, 4, 0.2, { fontFace: MONO, fontSize: 8.5, bold: true, color: P.tealBr });
  txt(s, "For first-year Python learners (IF100 / CS201), how does calibrated AI feedback with physical interruption control compare with full-answer (A) and hint-only (B) feedback on debugging success, bug understanding, perceived autonomy support, time, usability and workload?",
    0.7, 2.07, 8.6, 0.5, { fontSize: 10.5, color: P.txtD });
  txt(s, [
    { text: "Why: ", options: { bold: true, color: P.tealBr } },
    { text: "unrestricted AI help can improve practice yet harm later unaided performance (Bastani et al., 2025); novices struggle to regulate AI assistants (Prather et al., 2023); guardrailed tutors (CodeHelp, CodeAid, CS50 Duck) stay reactive chats with no learner-state calibration or eyes-free control." },
  ], 0.7, 2.64, 8.6, 0.36, { fontSize: 9, color: P.mutedD });

  const conds = [
    ["CONDITION A · BASELINE", "Full Answer", "One Request returns the complete fix (L4). No proactive offers, no Defer / Silence.", P.amber, P.amberT],
    ["CONDITION B · BASELINE", "Hint-Only (fixed L2)", "One Request returns one conceptual hint. It never escalates or adapts to a stuck learner.", P.blue, P.blueT],
    ["CONDITION C · PROPOSED", "Calibrated + Device", "L1 where → L2 concept → L3 targeted → L4 fix, driven by the dial and failed runs. Offers via LED + vibration; Defer / Silence on the device.", P.teal, P.tealT],
  ];
  conds.forEach((c, i) => {
    const x = 0.5 + i * 3.06, w = 2.88, y = 3.2;
    box(s, x, y, w, 1.52, { fill: "FFFFFF", line: "FFFFFF" });
    pill(s, c[0], x + 0.16, y + 0.14, 1.95, 0.24, c[4], c[3], { fontSize: 7.5 });
    txt(s, c[1], x + 0.16, y + 0.45, w - 0.32, 0.28, { fontSize: 13, bold: true });
    txt(s, c[2], x + 0.16, y + 0.76, w - 0.32, 0.72, { fontSize: 9.5, color: P.mutedL });
  });

  box(s, 0.5, 4.86, 9.0, 0.5, { fill: P.cardD, line: P.cardD });
  txt(s, "GROUP 18 · ALL MEMBERS PRESENT", 0.7, 4.91, 4, 0.16, { fontFace: MONO, fontSize: 7.5, bold: true, color: P.tealBr });
  txt(s, "Bekir Can Aracı  ·  Ongun Arda Münüsoğlu  ·  Cem Özbaş  ·  Ozan Muhcu  ·  Emir Ceylan", 0.7, 5.08, 6.9, 0.24, { fontSize: 11, bold: true, color: "FFFFFF" });
  txt(s, "3 December 2026", 7.6, 5.08, 1.7, 0.24, { fontSize: 10, color: P.mutedD, align: "right" });

  s.addNotes(`P5 (~35 s). Group 18, topic 2. Problem: beginners who get the full answer from AI solve the exercise but learn less (Bastani et al., 2025, PNAS); novices also struggle to regulate Copilot-style help (Prather et al., 2023). Guardrailed tutors such as CodeHelp, CodeAid and CS50 Duck withhold code, but they are reactive chats: they do not adapt to how stuck the learner is and offer no eyes-free control. We compare three conditions: A full answer, B one fixed hint, C our calibrated ladder plus a physical device. Hand over to P1 for the hardware.`);
}

// =====================================================================
// 2. Hardware integration
// =====================================================================
pres.addSection({ title: "Prototype & Hardware" });
{
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Prototype & Hardware" });
  head(s, "HARDWARE · SOFTWARE · INTERFACE INTEGRATION (20%)", "The Device Owns Help State and Filters the AI", "P1", false);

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
    ["1 · PHYSICAL ACTION", "Press green Request, or turn the confidence dial", P.tealT, P.teal],
    ["2 · HARDWARE SIGNAL", "ESP32 debounces and sends a numbered JSON event (median 15 ms)", P.blueT, P.blue],
    ["3 · SOFTWARE", "Policy picks the hint level from confidence + run history", "EEF1F4", P.txtL],
    ["4 · INTERFACE", "Hint card in the IDE; offers return as LED + vibration", P.amberT, P.amber],
  ];
  chain.forEach((c, i) => {
    const x = 4.42 + i * 1.25, w = 1.08;
    box(s, x, 1.66, w, 1.36, { fill: c[2], line: c[2] });
    txt(s, c[0], x + 0.08, 1.74, w - 0.16, 0.3, { fontFace: MONO, fontSize: 7, bold: true, color: c[3] });
    txt(s, c[1], x + 0.08, 2.06, w - 0.16, 0.92, { fontSize: 8.5, color: P.txtL });
    if (i < 3) s.addShape(pres.shapes.LINE, { x: x + w + 0.02, y: 2.34, w: 0.13, h: 0, line: { color: P.mutedL, width: 1.25, endArrowType: "triangle" } });
  });

  // right bottom: why active
  box(s, 4.25, 3.3, 5.25, 1.82, { fill: P.tealT, line: P.tealT, name: "why panel" });
  txt(s, "Why the hardware changes the interaction", 4.42, 3.38, 4.9, 0.26, { fontSize: 12, bold: true, color: P.teal });
  const why = [
    ["Filters the AI on the device. ", "While Deferred or Silenced, the ESP32 itself rejects AI offers (offer_blocked): no popup, no buzz (McFarlane, 2002; Adamczyk & Bailey, 2004)."],
    ["Eyes-free cues. ", "Yellow breathing LED + 4 × 450 ms vibration burst while the eyes stay on the code (Brewster & Brown, 2004)."],
    ["Reconfigurable live. ", "Vibration pattern, Defer length and USB ↔ Wi-Fi change mid-task without a reset."],
  ];
  why.forEach((w, i) => {
    const y = 3.7 + i * 0.47;
    num(s, i + 1, 4.42, y + 0.02, 0.24, P.teal, "FFFFFF", 9);
    txt(s, [{ text: w[0], options: { bold: true } }, { text: w[1] }], 4.76, y, 4.6, 0.46, { fontSize: 9 });
  });

  s.addNotes(`P1 (~45 s). The box holds an ESP32, three buttons (green Request, red Defer, black Silence), a confidence dial, an RGB LED and a vibration motor. Walk the chain: I press Request -> the ESP32 debounces and sends a numbered JSON event (median 15 ms) -> the policy chooses the hint level from my confidence and my run history -> the hint appears; when the policy wants to offer help, the offer comes back to the box as a yellow LED and a vibration burst. Why it is not a passive remote: the Silence and Defer state lives on the ESP32, and the device itself refuses AI offers while I am deferred or silenced. Interruption research (McFarlane 2002; Adamczyk & Bailey 2004) is the basis for letting the learner decide when help may interrupt.`);
}

// =====================================================================
// 3. Live demo
// =====================================================================
{
  const s = pres.addSlide({ masterName: "DARK", sectionTitle: "Prototype & Hardware" });
  head(s, "WORKING PROTOTYPE · LIVE DEMO (25%)", "Live Demo: One Debugging Task, End to End", "P1 + P2", true);
  const steps = [
    ["Rate & run", "Dial to 2 → run buggy T1 in the browser (Pyodide) → tests fail"],
    ["Proactive offer", "Low confidence + failed run → yellow LED + vibration burst"],
    ["Ask for help", "Green REQUEST → L1 where → L2 concept → L3 targeted hint"],
    ["Block offers", "Red DEFER or black SILENCE → the next offer is rejected on the device"],
    ["Change it live", "The jury picks: vibration pattern, Defer length, USB ↔ Wi-Fi"],
  ];
  steps.forEach((st, i) => {
    const w = 1.68, x = 0.5 + i * (w + 0.15), y = 1.2;
    box(s, x, y, w, 1.5, { fill: P.cardD, line: i === 4 ? P.tealBr : P.lineD });
    num(s, i + 1, x + 0.14, y + 0.14, 0.3, P.teal, "FFFFFF", 11);
    txt(s, st[0], x + 0.52, y + 0.14, w - 0.6, 0.3, { fontSize: 11, bold: true, color: "FFFFFF", valign: "middle" });
    txt(s, st[1], x + 0.14, y + 0.56, w - 0.26, 0.88, { fontSize: 9.5, color: P.mutedD });
    if (i < 4) s.addShape(pres.shapes.LINE, { x: x + w + 0.015, y: y + 0.75, w: 0.12, h: 0, line: { color: P.tealBr, width: 1.25, endArrowType: "triangle" } });
  });

  const panels = [
    ["IF THE JURY ASKS…", P.tealBr, P.cardD, [
      ["“Longer / different vibration” ", "→ Settings → Device, or hold DEFER + SILENCE for 2 s"],
      ["“Defer for 10 s” ", "→ the device acknowledges and ends the deferral on its own"],
      ["“Switch the protocol” ", "→ USB ↔ Wi-Fi mid-task; event numbers continue, no reset"],
    ]],
    ["IMPLEMENTED", "6EE7B7", "123A33", [
      "3 conditions (A / B / C) in the browser IDE",
      "Calibration policy + live L1–L4 hints (local LLM)",
      "Device fw 2.0: dual transport, live configuration",
      "In-app LCQ-6, SUS, Raw TLX + JSON event log",
      "On-screen fallback buttons",
    ]],
    ["STILL IN DEVELOPMENT", "FCD34D", "3A2E12", [
      "Frozen, reviewed hint ladders (JSON) for the study",
      "Background items (B1–B4) moved into the app",
      "Enclosure v2: motor coupled to the side wall",
    ]],
  ];
  const pw = [3.3, 3.1, 2.3];
  let px = 0.5;
  panels.forEach((p, i) => {
    const y = 2.88, h = 2.24, w = pw[i];
    box(s, px, y, w, h, { fill: p[2], line: i === 0 ? P.lineD : p[2] });
    txt(s, p[0], px + 0.16, y + 0.12, w - 0.3, 0.2, { fontFace: MONO, fontSize: 8.5, bold: true, color: p[1] });
    txt(s, paras(p[3], { bullet: i > 0, gap: 4, labelColor: "FFFFFF" }), px + 0.16, y + 0.42, w - 0.3, h - 0.52, { fontSize: 9.5, color: P.txtD });
    px += w + 0.15;
  });

  s.addNotes(`P2 drives the screen, P1 the box (~2 min). Before: server + serial_bridge.py + local Ollama running, app.html in Condition C with T1 loaded, box on USB, hotspot ready, backup video open in a tab.
1) P1 turns the dial to 2; the IDE shows confidence 2. P2 presses Run, tests fail.
2) Low confidence + failed run: yellow breathing LED and the 4 x 450 ms burst.
3) P1 presses green Request: L1 (where to look), again: L2 (which concept), again: L3 targeted. L4 stays locked until one more run after L3.
4) P1 presses red Defer (LED dim green), presses again to cancel (toggle), then black Silence (LED blue). Trigger another offer: the ESP32 refuses it, offer_blocked appears in the log.
5) Invite the jury to change something (protocol 5.2). Name what is implemented and what is still in development.`);
}

// =====================================================================
// 4. Verification
// =====================================================================
{
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Prototype & Hardware" });
  head(s, "VERIFICATION ON THE BOXED DEVICE · 27–29 NOV 2026", "V1, V2, V4, V5 Passed on the Boxed ESP32", "P1", false);
  const stats = [
    ["14.9 ms", "V1 · USB median round trip", "p95 16.1 ms · 100 / 100 pings"],
    ["150 / 150", "V2 · presses registered", "0 double presses · 0 lost"],
    ["9 / 9", "V4 · state & AI-filter steps", "offer_blocked on the device"],
    ["2.25 s", "V5 · USB → Wi-Fi failover", "back to USB in 0.09 s · 0 resets"],
  ];
  stats.forEach((st, i) => {
    const w = 2.13, x = 0.5 + i * (w + 0.16);
    box(s, x, 1.2, w, 1.12, { shadow: true });
    txt(s, st[0], x + 0.16, 1.28, w - 0.3, 0.46, { fontSize: 24, bold: true, color: P.teal, valign: "middle" });
    txt(s, st[1], x + 0.16, 1.76, w - 0.3, 0.22, { fontSize: 9.5, bold: true });
    txt(s, st[2], x + 0.16, 1.98, w - 0.3, 0.22, { fontSize: 8.5, color: P.mutedL });
  });
  const pass = (t) => ({ text: t, options: { bold: true, color: P.teal, fill: { color: P.tealT }, align: "center" } });
  const warn = (t) => ({ text: t, options: { bold: true, color: P.sev2, fill: { color: P.sev2T }, align: "center" } });
  const v3res = E3 ? "E1, E2: subtle through PLA → burst 4×220 → 4×450 ms (HE-8); E3 felt the new burst clearly" :
    "LED noticed 2/2; vibration subtle through PLA 2/2 → burst 4×220 → 4×450 ms (HE-8); E3 re-check 30 Nov";
  table(s, [
    ["Test", "Procedure (analysis/verify_hardware.py)", "Pass criterion", "Measured result", "Status"],
    [B("V1 · Latency"), "100 USB + 50 Wi-Fi pings", "p95 < 200 ms, all < 1 s", "USB med 14.91 / p95 16.10 / max 25.58 ms · Wi-Fi med 14.98 / p95 30.06 / max 86.18 ms", pass("PASS")],
    [B("V2 · Debounce"), "50 presses × 3 buttons", "50/50 each, no doubles, no loss", "150/150, 0 bounces, 0 lost (after USB JSON-recovery fix)", pass("PASS")],
    [B("V3 · Haptic cue"), "Experts notice offers with eyes on the code", "Noticed without looking", v3res, E3 ? pass("PASS (E3)") : warn("MITIGATED")],
    [B("V4 · State / filter"), "9-step scripted Silence / Defer / offer sequence", "Device = UI after every step", "9/9; autonomous defer expiry 4.79 s; 17/17 continuous seq", pass("PASS")],
    [B("V5 · Failover"), "USB → Wi-Fi → USB in the middle of a task", "No crash, continuous seq", "2.25 s / 0.09 s, 0 resets, seq 5 → 84 unbroken", pass("PASS")],
  ], 0.5, 2.48, 9.0, [1.2, 2.05, 1.6, 3.2, 0.95], { fs: 8.5, rowH: [0.28, 0.42, 0.34, 0.42, 0.34, 0.34] });
  txt(s, "All 150 measured round trips stayed under the 100 ms limit for an \"instantaneous\" response (Miller, 1968; Nielsen, 1993). Raw logs: docs/VERIFICATION_RESULTS.md",
    0.5, 4.92, 9.0, 0.26, { fontSize: 8.5, italic: true, color: P.mutedL });

  s.addNotes(`P1 (~45 s). We measured instead of assuming. V1: 100 USB pings, median 14.9 ms, p95 16.1 ms; Wi-Fi p95 30 ms; every round trip under the 100 ms instantaneous-response limit (Miller 1968; Nielsen 1993). V2: 50 presses per button, 150/150 events, no double presses after we added JSON recovery in the serial bridge. V4: 9/9 scripted steps, the device blocks offers while silenced or deferred and ends a deferral on its own. V5: USB to Wi-Fi in 2.25 s and back in 0.09 s mid-task, no reset, sequence numbers unbroken. V3 is the honest one: E1 and E2 noticed the LED but found the vibration subtle through the PLA case, so we made the burst longer (4 x 450 ms); E3, the first evaluator on the new burst, felt it clearly. That is one person, so the pilot re-tests it.`);
}

// =====================================================================
// 5. Study protocol
// =====================================================================
pres.addSection({ title: "Evaluation" });
{
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Evaluation" });
  head(s, "USER INTERACTION & EVALUATION PROTOCOL (20%)", "Study Protocol: 3 Conditions in One 50-min Session", "P4", false);
  const cards = [
    ["Participants & recruitment", P.teal, [
      ["n = 30 target ", "(minimum 24, a multiple of 6) first-year IF100 / CS201 students"],
      ["Recruited ", "through course TAs and lab announcements; voluntary, no effect on grades"],
      ["Exclusions fixed now: ", "only technical failure (> 30 s down) or withdrawal"],
    ]],
    ["Conditions & tasks", P.blue, [
      ["Within-subjects: ", "every participant uses A, B and C"],
      ["3 short buggy Python programs ", "(T1–T3) + 1 unmeasured practice task"],
      ["6-order Latin square ", "balances condition order and task pairing"],
    ]],
    ["Consent, privacy & ethics", P.amber, [
      ["Written consent first; ", "can stop at any time"],
      ["Anonymous IDs; ", "only code, test results and button / hint events are logged; no recordings, no grades"],
      ["Status: ", "low-risk ethics form submitted, written confirmation pending → no students tested yet"],
    ]],
  ];
  cards.forEach((c, i) => {
    const w = 2.88, x = 0.5 + i * (w + 0.18);
    box(s, x, 1.2, w, 2.12, { shadow: true });
    s.addShape(pres.shapes.OVAL, { x: x + 0.16, y: 1.33, w: 0.14, h: 0.14, fill: { color: c[1] }, line: { color: c[1], width: 0 } });
    txt(s, c[0], x + 0.38, 1.27, w - 0.5, 0.26, { fontSize: 11.5, bold: true, valign: "middle" });
    txt(s, paras(c[2], { bullet: true, gap: 4 }), x + 0.16, 1.62, w - 0.3, 1.66, { fontSize: 9.5, color: P.txtL });
  });

  txt(s, "ONE SESSION, STEP BY STEP (≈ 50 MIN)", 0.5, 3.5, 6, 0.2, { fontFace: MONO, fontSize: 8.5, bold: true, color: P.teal });
  const flow = [
    ["Consent +\nbackground", "5 min", 1.5, "E4EAEC", P.txtL],
    ["Practice with\nthe device", "5 min · not measured", 1.65, "E4EAEC", P.txtL],
    ["× 3 tasks:  confidence 1–5  →  debug (≤ 10 min)  →\nexplain the bug  →  LCQ-6 · SUS · Raw TLX", "≈ 13 min each, one per condition", 4.6, P.teal, "FFFFFF"],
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
    { text: "success (tests pass ≤ 10 min), time, runs, hint levels, offers accepted / blocked, every button event with a sequence number." }],
    0.68, 4.72, 8.7, 0.42, { fontSize: 9.5, valign: "middle" });

  s.addNotes(`P4 (~45 s). Participants: 30 first-year IF100/CS201 students (minimum 24, a multiple of 6 so the six Latin-square orders are balanced), recruited through TAs and lab announcements, voluntary, no grade effect. Within-subjects: everyone uses A, B and C on three different buggy programs, order counterbalanced. Session about 50 minutes: consent and background, an unmeasured practice task to learn the device, then three tasks; each task: confidence rating, up to 10 minutes of debugging, explain the bug in their own words, then LCQ-6, SUS and Raw TLX. Ethics: written consent, anonymous IDs, only task code and interaction events, no recordings. Our low-risk ethics form is submitted; until written confirmation arrives we have tested no students, which is why we ran an expert evaluation first.`);
}

// =====================================================================
// 6. Measures & analysis
// =====================================================================
{
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Evaluation" });
  head(s, "MEASURES & ANALYSIS · FIXED BEFORE DATA COLLECTION", "Validated Scales and a Pre-Registered Test Plan", "P3", false);
  table(s, [
    ["Hypothesis (H₁ vs H₀: no difference)", "Measure / instrument", "Reliability in the source", "Check in our data"],
    [B("H1 · success differs (two-sided)"), "Tests pass ≤ 10 min (0/1), from the log", "Objective log measure", "—"],
    [B("H2 · C > A, bug understanding"), "Explain-the-bug rubric 0–2, two blind raters", "Agreement target κ ≥ .61 (Landis & Koch, 1977)", "Quadratic-weighted κ"],
    [B("H3 · C > A, autonomy support"), "LCQ-6, referent → \"the AI tutor\" (Williams & Deci, 1996)", "α = .93–.94 (Black & Deci, 2000); .96 (1996)", "α per condition; also without item 4"],
    [B("H4 · C faster than B"), "Time to fix (unsolved = 600 s)", "Objective log measure", "—"],
    [B("Secondary · usability, workload"), "SUS (Brooke, 1996) · Raw NASA-TLX (Hart, 2006)", "SUS α = .91 (Bangor et al., 2008); SUS-TR .84 · TLX test–retest ICC .71–.81", "α per condition; < .70 → exploratory"],
  ], 0.5, 1.2, 5.75, [1.5, 1.55, 1.6, 1.1], { fs: 8.5, rowH: [0.34, 0.4, 0.46, 0.5, 0.4, 0.56] });

  // right: test flow
  box(s, 6.45, 1.2, 3.05, 2.72, { shadow: true });
  txt(s, "Test selection (α = .05, Holm)", 6.6, 1.28, 2.8, 0.26, { fontSize: 11, bold: true });
  const flow = [
    ["Binary outcome (H1)", "Cochran's Q → exact McNemar pairs", P.tealT, P.teal],
    ["Continuous / scale (H2–H4, SUS, TLX)", "Shapiro-Wilk on residuals + Q-Q plot", P.blueT, P.blue],
    ["Normal", "RM-ANOVA (GG) → paired t, Cohen's dz", "E7F6EC", P.pGreen],
    ["Not normal", "Friedman → Wilcoxon, rank-biserial r", P.amberT, P.amber],
  ];
  flow.forEach((f, i) => {
    const y = 1.6 + i * 0.57;
    box(s, 6.6, y, 2.75, 0.5, { fill: f[2], line: f[2], r: 0.05 });
    txt(s, f[0], 6.7, y + 0.04, 2.6, 0.2, { fontSize: 8.5, bold: true, color: f[3] });
    txt(s, f[1], 6.7, y + 0.24, 2.6, 0.22, { fontSize: 8, color: P.txtL });
  });

  box(s, 0.5, 4.08, 5.75, 1.06, { fill: P.blueT, line: P.blueT });
  txt(s, "HYPOTHESIS DISCIPLINE (CHANGED AFTER PP1)", 0.66, 4.15, 5.4, 0.2, { fontFace: MONO, fontSize: 8, bold: true, color: P.blue });
  txt(s, paras([
    "H1 rewritten as a two-sided test: our PP1 claim \"C ≥ A\" would need an equivalence test (TOST; Lakens, 2017)",
    "A non-significant result is reported as \"no evidence of a difference\" + 95% CI, never as equivalence",
    "Confidence (1–5) only feeds the policy; it is never tested as an outcome",
  ], { bullet: true, gap: 2 }), 0.66, 4.38, 5.45, 0.74, { fontSize: 8.5 });

  box(s, 6.45, 4.08, 3.05, 1.06, { fill: P.tealT, line: P.tealT });
  txt(s, "SAMPLE SIZE", 6.6, 4.15, 2.8, 0.2, { fontFace: MONO, fontSize: 8, bold: true, color: P.teal });
  txt(s, [{ text: "n = 30 → power .84", options: { bold: true, breakLine: true } },
    { text: "for a medium effect (f = .25); n = 24 → .74, reported if we fall short. analysis/analyze.py tested on synthetic logs.", options: { color: P.mutedL } }],
    6.6, 4.37, 2.8, 0.75, { fontSize: 8.5 });

  s.addNotes(`P3 (~45 s). Each hypothesis has an H0 and a measure fixed before data collection. Only validated scales: LCQ-6 for autonomy support (alpha .93-.94 in Black & Deci 2000), SUS (alpha .91, Bangor et al. 2008; Turkish SUS-TR .84), Raw NASA-TLX. Because a validated scale is not automatically reliable in our sample, analyze.py computes Cronbach's alpha per condition; below .70 we treat that scale as exploratory. Bug understanding is our rubric, so its reliability is inter-rater agreement: two blind raters, weighted kappa, target .61. Tests: Cochran's Q then McNemar for success; Shapiro-Wilk decides RM-ANOVA or Friedman for the rest; Holm for pairwise. H1 was rewritten after PP1: failing to reject H0 does not prove "as good as". 30 participants give .84 power for a medium effect.`);
}

// =====================================================================
// 7. Expert evaluation
// =====================================================================
{
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Evaluation" });
  const nFind = 8 + (E3 ? E3.sev.reduce((a, b) => a + b, 0) : 0);
  head(s, "EVALUATION CARRIED OUT SO FAR (20%)", E3 ? "Expert Walkthroughs: 10 Issues, 8 Fixed, 2 Mitigated" : "Expert Walkthroughs: 8 Issues, 6 Fixed, 2 Mitigated", "P4", false);

  box(s, 0.5, 1.2, 4.1, 3.94, { shadow: true });
  txt(s, "Method: heuristic walkthrough (Nielsen, 1994)", 0.66, 1.28, 3.8, 0.26, { fontSize: 11, bold: true });
  txt(s, paras([
    "Think-aloud run through all 3 conditions on the boxed device; buttons not explained beforehand",
    "Each issue tagged with a Nielsen heuristic (H1–H10) and severity 0–4",
    "Every finding cross-checked against the timestamped event log",
    "V3: are LED and vibration noticed with eyes on the code?",
  ], { bullet: true, gap: 3 }), 0.66, 1.58, 3.8, 1.3, { fontSize: 9 });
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
  txt(s, E3 ? "E3's findings come from the event log; severity rated by the team. Onboarding to first dial input: 2 min 17 s (E1) → 62 s (E2) → 74 s (E3). One evaluator each: a design signal, not a statistical result." : "Onboarding: 2 min 17 s (E1) → 62 s (E2) to the first dial input. Different evaluators, one each: a design signal, not a statistical result.",
    4.95, 3.1, 4.45, 0.38, { fontSize: 7.5, italic: true, color: P.mutedL });

  box(s, 4.8, 3.62, 4.7, 1.52, { fill: P.sev2T, line: P.sev2T });
  txt(s, E3 ? "OBSERVED ACROSS CONDITIONS (3 EXPERTS · NOT STATISTICAL)" : "OBSERVED ACROSS CONDITIONS (2 EXPERTS · QUALITATIVE ONLY)", 4.95, 3.68, 4.45, 0.2, { fontFace: MONO, fontSize: 7.5, bold: true, color: P.sev2 });
  txt(s, paras(E3 ? [
    ["A · Full answer: ", "all 3 solved fast, little learning (E3: \"I did not check the error. I just past the answer.\")"],
    ["B · Hint-only: ", "E1 needed 24 runs; E2 could not solve; E3 solved with the one L2 hint"],
    ["C · Calibrated: ", "all 3 found the steps helpful (E3: \"it guides IF100 students very well\"); E3 rated C highest (LCQ-6 5.8 vs 1.5 for A)"],
  ] : [
    ["A · Full answer: ", "both solved quickly but reported little learning (E1: \"I didn't use my brain much\")"],
    ["B · Hint-only: ", "E1 needed 24 runs; E2 could not solve the task"],
    ["C · Calibrated: ", "both found the stepwise hints helpful (E2: \"calibrated is very good\")"],
  ], { bullet: true, gap: 2 }), 4.95, 3.9, 4.45, 1.0, { fontSize: 8.5 });
  txt(s, "Quotes translated from Turkish where needed. To be tested with n = 30 students.", 4.95, 4.9, 4.45, 0.2, { fontSize: 7.5, italic: true, color: P.mutedL });

  s.addNotes(`P4 (~55 s). Because we have no written ethics confirmation yet, we ran a structured expert evaluation first (Nielsen 1994 heuristic evaluation). Each evaluator did a think-aloud walkthrough of all three conditions on the boxed device without us explaining the buttons; every issue got a heuristic and a 0-4 severity, and we checked each one against the event log. E1 (UI/UX) found 6 issues, including one catastrophe: the on-screen button colours did not match the physical green/red/black buttons. We fixed five of them the next day. E2 then tested the fixed version: no major or catastrophic issue, onboarding time dropped from 2 min 17 s to 62 s, and E2 found two hardware issues: an inverted dial and weak vibration. Across conditions both experts liked the calibrated hints and felt they learned little from the full answer, but this is two people: an observation, not evidence. That is what the n = 30 study is for.${E3 ? " E3, a senior CS student with an A in IF100, tested the version with both fixes: the stronger vibration was felt clearly, and the event log revealed two policy problems in Condition C: 38 of 39 runs repeated unchanged code, which still counted toward help offers, and 11 offers were suppressed because the dial stayed at 4-5 while E3 was clearly stuck. Same root cause as E1's HE-4. Both are fixed on the next slide." : " E3 is evaluating tonight (30 Nov)."}`);
}

// =====================================================================
// 8. Design iterations
// =====================================================================
pres.addSection({ title: "Iteration & Plan" });
{
  const s = pres.addSlide({ masterName: "LIGHT", sectionTitle: "Iteration & Plan" });
  head(s, "EVIDENCE-BASED DESIGN ITERATION (20%)", "What Changed Since PP1, and the Evidence Behind It", "P2 + P3", false);
  const since = [["Breadboard", "3D-printed box, fw 2.0"], ["Figma wireframes", "working IDE, 3 conditions"], ["Self-written items", "validated LCQ-6"], ["\"C ≥ A\" claim", "two-sided H1"]];
  since.forEach((c, i) => {
    const w = 2.13, x = 0.5 + i * (w + 0.16);
    box(s, x, 1.16, w, 0.44, { fill: P.tealT, line: P.tealT, r: 0.06 });
    txt(s, [{ text: "PP1: " + c[0], options: { color: P.mutedL, breakLine: true } },
      { text: "→ ", options: { color: P.teal, bold: true } }, { text: "PP2: " + c[1], options: { bold: true } }], x + 0.12, 1.16, w - 0.2, 0.44, { fontSize: 8.5, valign: "middle" });
  });
  const sev = (n, t) => ({ text: t, options: { bold: true, color: [P.sev1, P.sev1, P.sev2, P.sev3, P.sev4][n], fill: { color: [P.sev1T, P.sev1T, P.sev2T, P.sev3T, P.sev4T][n] } } });
  table(s, [
    ["Finding", "Problem (who · heuristic)", "Evidence", "Change", "Re-check"],
    [sev(4, "HE-1 · Sev 4"), "Screen colours ≠ physical buttons (E1 · H4)", "Tutorial teal / grey vs green / red / black box", "All UI colours aligned to the device", "E2: no mapping confusion"],
    [sev(3, "HE-2 · Sev 3"), "Could not find \"Continue\" after practice (E1 · H1)", "58 s searching (log events 42–52)", "Large call-to-action inside the results panel", "E2: clean transition"],
    [sev(2, "HE-3 · Sev 2"), "Unclear start and dial meaning (E1 · H10)", "2 min 17 s to the first dial input", "3-step onboarding banner", "E2: 62 s"],
    ...(E3 ? [
      [sev(2, "HE-4 / 10 · Sev 2"), "Offers paused at confidence 4–5 while stuck (E1, E3 · H1)", "E1 event 142; E3: 11 offers suppressed in 36 failed runs", "Status indicator; offer anyway after 6 failed edits (Silence / Defer respected)", "E3 log replay ✓"],
      [sev(2, "HE-9 · Sev 2"), "Re-running unchanged code escalated help (E3 · log)", "38 of 39 T3 runs had identical code", "Only edited runs count toward offers", "Replay + 7 scenarios ✓"],
    ] : [[sev(2, "HE-4 · Sev 2"), "Offers silently paused at confidence 4 (E1 · H1)", "offer_suppressed: high_confidence (event 142)", "Live offer-status indicator", "State always visible"]]),
    [sev(2, "HE-7 · Sev 2"), "Dial turned the \"wrong\" way (E2 · H2)", "Counter-clockwise raised confidence", "Dial reading inverted in firmware", "Clockwise = 1 → 5 ✓"],
    [sev(2, "HE-5 / 8 · Sev 2"), "Vibration subtle through the PLA case (E1 + E2)", "2 / 2 evaluators; the LED compensated", "Burst 4 × 220 → 4 × 450 ms", E3 ? "Live ✓ · E3 ✓" : "Live ✓ · E3 re-check"],
  ], 0.5, 1.74, 9.0, [1.2, 2.2, 2.05, 2.2, 1.35], { fs: 8, hfs: 8.5, rowH: [0.26, 0.36, 0.36, 0.3, 0.42, 0.36, 0.3, 0.36] });
  box(s, 0.5, 4.6, 9.0, 0.54, { fill: "E4EAEC", line: "E4EAEC" });
  txt(s, [
    { text: (E3 ? "16" : "14") + " logged iterations in total. ", options: { bold: true, color: P.teal } },
    { text: "Also HE-6 (larger text). Our hardware tests added 7: Defer toggle, LED state reset, vibration cut-off bug, USB JSON recovery, brownout fix, echo-storm lock (Wi-Fi p95 131.9 → 30.1 ms), firewall rule (docs/VERIFICATION_RESULTS.md)." },
  ], 0.68, 4.6, 8.7, 0.54, { fontSize: 8.5, valign: "middle" });

  s.addNotes(`P2 (~30 s) on the UI rows: since PP1 the breadboard became a boxed device with firmware 2.0, the Figma wireframes became a working IDE with all three conditions, and the self-written autonomy items were replaced with LCQ-6. Every change in the table follows one rule: problem, evidence from the log, change, re-check. HE-1 was rated catastrophic because the on-screen tutorial used teal and grey for buttons that are physically green, red and black (H4 consistency); we aligned the colours and E2 had no confusion. HE-2: E1 spent 58 s looking for Continue, so the call-to-action now sits where the eyes already are. HE-3: 2 min 17 s before the first dial input became 62 s.
P3 (~30 s) on HE-4, HE-7, HE-5/8 and the hardware iterations: the offer was suppressed by our own high-confidence rule, which looked like broken vibration, so the state is now visible. The dial was wired backwards; fixed in firmware. Vibration was subtle for both experts, so the burst is now 4 x 450 ms. ${E3 ? " E3's log showed two more policy problems. HE-9: 38 of 39 runs repeated unchanged code, and each still counted toward an offer, so pressing Run could escalate help without any effort (gaming the system); now only edited runs count. HE-10: offers stayed suppressed at confidence 4-5 although E3 failed 36 times, the same root cause as E1's HE-4; now after 6 failed edited attempts an offer comes anyway, but Silence and Defer are always respected. We verified both by replaying E3's real log through the old and new policy code: the old code reproduces the logged offers exactly." : ""} Plus 7 iterations from our own hardware tests, e.g. an ack echo storm that pushed Wi-Fi p95 to 132 ms; after the fix it is 30 ms.`);
}

// =====================================================================
// 9. Findings, risks, plan
// =====================================================================
{
  const s = pres.addSlide({ masterName: "DARK", sectionTitle: "Iteration & Plan" });
  head(s, "PRELIMINARY FINDINGS · RISKS · PLAN (15%)", "What We Know, What Could Fail, How We Finish", "P5", true);
  const finds = [
    ["Hardware works in real time", "V1, V2, V4, V5 passed, V3 fixed; all round trips < 100 ms", "Measured"],
    [E3 ? "Iteration improved usability" : "Iteration improved usability", E3 ? "E1: 1 catastrophe + 1 major → E2, E3: none on the fixed versions" : "E1: 1 catastrophe + 1 major → E2: none on the fixed version", "Expert evidence"],
    ["Pedagogy: early signal only", E3 ? "3 experts favoured calibrated hints; the n = 30 study tests it" : "2 experts preferred calibrated hints; the n = 30 study tests it", "Not yet evidence"],
  ];
  finds.forEach((f, i) => {
    const w = 2.88, x = 0.5 + i * (w + 0.18);
    box(s, x, 1.18, w, 1.0, { fill: P.cardD, line: P.lineD });
    pill(s, f[2], x + 0.14, 1.28, 1.3, 0.22, i === 2 ? "3A2E12" : "123A33", i === 2 ? "FCD34D" : "6EE7B7", { fontSize: 7.5 });
    txt(s, f[0], x + 0.14, 1.56, w - 0.26, 0.24, { fontSize: 10.5, bold: true, color: "FFFFFF" });
    txt(s, f[1], x + 0.14, 1.8, w - 0.26, 0.36, { fontSize: 8.5, color: P.mutedD });
  });

  const rk = (t) => ({ text: t, options: { bold: true, color: P.tealBr } });
  const dk = { fill: { color: P.cardD }, color: P.txtD };
  const rows = [
    ["Challenge", "Risk", "Mitigation"],
    [rk("Technical"), "Live LLM hints vary or leak the answer at L3", "Freeze manually reviewed L1–L4 ladders (JSON) for every study session"],
    [rk("Usability"), "Vibration still easy to miss through the case", "LED + screen redundancy; motor on the side wall in enclosure v2; V3 re-test in the pilot"],
    [rk("Evaluation"), "Ethics confirmation delayed → fewer than 30 participants", "Follow-up sent; minimum n = 24 (power .74); TA lab announcements ready"],
    ...(E3 ? [[rk("Study design"), "T3 is hard on purpose: all 3 experts needed L4 or failed", "Kept so help is needed; Latin square spreads T3 over A / B / C; success reported per task; pilot checks the 10-min limit"]] : []),
  ].map((r, ri) => ri === 0 ? r : r.map((c) => typeof c === "string" ? { text: c, options: dk } : { text: c.text, options: Object.assign({}, dk, c.options) }));
  table(s, rows, 0.5, 2.34, 9.0, [1.2, 3.3, 4.5], { fs: 9, rowH: [0.26, 0.34, 0.34, 0.34, 0.34], hdrFill: "0A1418", border: P.lineD });

  const plan = [
    ["WEEK 10 · NOW", E3 ? "Written ethics confirmation · freeze hint ladders · 2–3 student pilot (V3 + HE-9/10 re-check)" : "E3 fixes · written ethics confirmation · freeze hint ladders · 2–3 student pilot"],
    ["WEEKS 11–12", "Run n = 24–30 sessions · blind two-rater rubric scoring"],
    ["WEEKS 13–14", "analyze.py (α, tests, effect sizes) · final package + video · Demo Day · report"],
  ];
  plan.forEach((p, i) => {
    const w = 2.88, x = 0.5 + i * (w + 0.18);
    const py = E3 ? 4.2 : 3.82;
    box(s, x, py, w, 5.12 - py, { fill: i === 0 ? "123A33" : P.cardD, line: i === 0 ? P.tealBr : P.lineD });
    txt(s, p[0], x + 0.14, py + 0.1, w - 0.26, 0.2, { fontFace: MONO, fontSize: 8.5, bold: true, color: P.tealBr });
    txt(s, p[1], x + 0.14, py + 0.34, w - 0.26, 5.0 - py - 0.34, { fontSize: 9.5, color: P.txtD });
    if (i < 2) s.addShape(pres.shapes.LINE, { x: x + w + 0.02, y: py + 0.45, w: 0.14, h: 0, line: { color: P.tealBr, width: 1.25, endArrowType: "triangle" } });
  });

  s.addNotes(`P5 (~35 s). What we know: the hardware works in real time (measured), and iteration removed the serious usability problems (expert evidence). What we do not know yet: whether calibrated feedback improves learning. Three experts favouring it is not evidence, and we will not claim it. Risks: live LLM hints can leak the answer, so study sessions use frozen, reviewed ladders; vibration can still be missed, so the LED and screen stay redundant and V3 is re-tested in the pilot; if ethics confirmation is late we may reach only 24 participants, which gives .74 power and we will report that.${E3 ? " T3 is deliberately hard: all three experts needed the full answer or failed, and E3 said IF100 students would probably not solve it alone. We keep it because it forces help-seeking, which is exactly what the ladder is for (scaffolding, Wood, Bruner & Ross 1976); the Latin square spreads T3 evenly over A, B and C, we report success per task, and the pilot checks whether 10 minutes is enough." : ""} Plan: week 10 freeze and pilot, weeks 11-12 the study, weeks 13-14 analysis, demo and report. We are ready for questions, and for any live change you want to make to the hardware.`);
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
