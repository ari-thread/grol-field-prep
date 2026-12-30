// Headless Chrome checks for the GROL practice app, formula calculator and unlock page.
// Usage: node tools/browser_test.mjs http://127.0.0.1:PORT
import { spawn } from "node:child_process";
import fs from "node:fs";

const BASE = process.argv[2] || "http://127.0.0.1:8791";
const PORT = 9400 + Math.floor(Math.random() * 400);
const profile = fs.mkdtempSync("/tmp/grol-chrome-");
const chrome = spawn("google-chrome", ["--headless=new", "--no-sandbox", "--disable-gpu", "--remote-debugging-port=" + PORT, "--user-data-dir=" + profile, "about:blank"], { stdio: "ignore" });
const sleep = ms => new Promise(r => setTimeout(r, ms));

async function wsUrl() {
  for (let i = 0; i < 50; i++) {
    try { const r = await fetch("http://127.0.0.1:" + PORT + "/json/version"); const j = await r.json(); return j.webSocketDebuggerUrl; } catch (_) { await sleep(200); }
  }
  throw new Error("chrome did not start");
}
const ws = new WebSocket(await wsUrl());
await new Promise(r => ws.onopen = r);
let id = 0; const pending = new Map(); const errors = [];
ws.onmessage = ev => {
  const m = JSON.parse(ev.data);
  if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
  if (m.method === "Page.javascriptDialogOpening") ws.send(JSON.stringify({ id: ++id, method: "Page.handleJavaScriptDialog", params: { accept: true }, sessionId: m.sessionId }));
  if (m.method === "Runtime.exceptionThrown") errors.push(m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text);
  if (m.method === "Runtime.consoleAPICalled" && m.params.type === "error") errors.push(JSON.stringify(m.params.args));
};
function send(method, params = {}, sessionId) {
  return new Promise(res => { const i = ++id; pending.set(i, res); ws.send(JSON.stringify({ id: i, method, params, sessionId })); });
}
const created = await send("Target.createTarget", { url: "about:blank" });
const sessionId = (await send("Target.attachToTarget", { targetId: created.result.targetId, flatten: true })).result.sessionId;
await send("Runtime.enable", {}, sessionId);
await send("Page.enable", {}, sessionId);
await send("Emulation.setDeviceMetricsOverride", { width: 390, height: 844, deviceScaleFactor: 2, mobile: true }, sessionId);

async function evaluate(expr) {
  const r = await send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true }, sessionId);
  if (r.result.exceptionDetails) { console.log(results.join("\n")); throw new Error(expr + " => " + (r.result.exceptionDetails.exception?.description || "eval error")); }
  return r.result.result.value;
}
async function goto(path) { await send("Page.navigate", { url: BASE + path }, sessionId); await sleep(900); }
const results = [];
function ok(cond, msg) { results.push((cond ? "PASS " : "FAIL ") + msg); if (!cond) process.exitCode = 1; }
const text = sel => evaluate(`(document.querySelector(${JSON.stringify(sel)}) || {}).textContent || ""`);
const click = sel => evaluate(`document.querySelector(${JSON.stringify(sel)}).click()`);

await goto("/index.html");
await evaluate("localStorage.clear()");
await goto("/index.html");
ok((await text("h1")).includes("GROL and MROP"), "home heading");
ok(await evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), "no horizontal scroll on phone width");
const panel = await text("#pro-panel");
ok(panel.includes("48 of the 144 Element 1") && panel.includes("200 of the 600 Element 3"), "price panel states free coverage per element");
ok(panel.includes("all 144 Element 1 questions and all 600 Element 3 questions"), "price panel states Pro coverage per element");
ok(panel.includes("$15, paid once"), "price panel shows $15");

// diagnostic
await click("[data-action=diagnostic]");
ok((await text("#main")).includes("Question 1 of 12"), "diagnostic has 12 questions: " + (await text("#main")).slice(0, 300));
for (let i = 0; i < 12; i++) {
  await click(".answer");
  if (i < 11) await click("[data-action=next]");
}
await evaluate("window.confirm = () => true");
await click("[data-action=finish]");
ok((await text("h1")) === "Quick diagnostic", "diagnostic result shown");
ok((await text("#main")).includes("Element 1:") && (await text("#main")).includes("Element 3:"), "diagnostic result by element");

// free practice: locked questions excluded
await goto("/index.html?practice=e3#practice");
ok((await text("#main")).includes("200 of 600 questions in this selection are available"), "free Element 3 practice limited to 200");
await evaluate("document.querySelector('#practice-length').value = 'all'; document.querySelector('#practice-length').dispatchEvent(new Event('change', { bubbles: true }))");
await click("[data-action=start-practice]");
ok((await text("#main")).includes("Question 1 of 200"), "free all-available session has 200 questions: " + (await text("#main")).slice(0,300));
await click(".answer");
ok(await evaluate("!!document.querySelector('.feedback')"), "practice shows feedback");
ok((await text(".feedback")).includes("Official answer"), "feedback shows official answer");

// exams locked for free
await click("[data-nav=exam]");
ok(await evaluate("!document.querySelector('[data-action=start-exam]')"), "exams locked without Pro");

// unlock page without session does not unlock
await goto("/unlock.html");
ok(!(await text("#unlock-status")).includes("unlocked in this browser"), "plain unlock visit does not unlock");
await goto("/unlock.html?session_id=bogus");
ok((await text("#unlock-status")).includes("did not unlock"), "invalid session id does not unlock");
await goto("/index.html");
ok((await text("#pro-button")) === "Unlock Pro · $15", "still free after unlock visits");

// simulate Pro via stored license matching config
const cfg = await evaluate("JSON.stringify(window.GROL_CONFIG.stripe)");
const stripe = JSON.parse(cfg);
if (stripe.productId) {
  await evaluate(`(() => { const st = JSON.parse(localStorage.getItem("grol-field-prep-v1") || "{}"); st.license = { provider: "stripe", key: "cs_test_grolcheck", productId: ${JSON.stringify(stripe.productId)}, verifiedAt: Date.now() }; localStorage.setItem("grol-field-prep-v1", JSON.stringify(st)); })()`);
  await goto("/index.html?r=" + Date.now() + "#exam");
  ok(await evaluate("document.querySelectorAll('[data-action=start-exam]').length") === 2, "Pro sees both exams");



  for (const [el, n, need] of [[1, 24, 18], [3, 100, 75]]) {
    await click(`[data-action=start-exam][data-element="${el}"]`);
    ok((await text("#main")).includes("Question 1 of " + n), `Element ${el} exam has ${n} questions`);
    const topics = await evaluate(`(() => { const s = JSON.parse(localStorage.getItem("grol-field-prep-v1")).session; const by = Object.fromEntries(window.GROL_QUESTIONS.map(q => [q.id, q])); const t = s.items.map(i => by[i.id].topicNum); return JSON.stringify([new Set(t).size, s.items.every(i => by[i.id].element === ${el})]); })()`);
    const [uniq, sameEl] = JSON.parse(topics);
    ok(uniq === n && sameEl, `Element ${el} exam draws one question from each of ${n} key topics`);
    // answer every question with the correct choice
    for (let i = 0; i < n; i++) {
      await evaluate(`(() => { const s = JSON.parse(localStorage.getItem("grol-field-prep-v1")).session; const q = window.GROL_QUESTIONS.find(q => q.id === s.items[s.index].id); document.querySelectorAll(".answer")[q.answerIndex].click(); })()`);
      if (i < n - 1) await click("[data-action=next]");
    }
    await click("[data-action=finish]");
    ok((await text(".score-big")).startsWith(n + " / " + n), `Element ${el} exam scored ${n}/${n}`);
    ok((await text("#main")).includes(need + " correct is needed"), `Element ${el} pass mark ${need} shown`);
    await goto("/index.html?r=" + Date.now() + "#exam");
  }
  // figure question renders image
  await goto("/index.html?practice=e3-B#practice");
  await evaluate("document.querySelector('#practice-length').value = 'all'; document.querySelector('#practice-length').dispatchEvent(new Event('change', { bubbles: true }))");
  await click("[data-action=start-practice]");
  let sawFig = false;
  for (let i = 0; i < 60; i++) {
    if (await evaluate("!!document.querySelector('.figure img')")) { await evaluate("document.querySelector('.figure img').decode().catch(() => {})"); sawFig = await evaluate("document.querySelector('.figure img').naturalWidth > 0"); break; }
    await click(".answer");
    await click("[data-action=next]");
  }
  ok(sawFig, "figure image loads in practice");
  await goto("/index.html#review");
  ok((await text("#main")).includes("Progress history"), "review page shows history section for Pro");
  await goto("/index.html#weak");
  ok(await evaluate("!!document.querySelector('table')"), "weak areas table for Pro");
} else {
  results.push("SKIP Pro checks: product not configured yet");
}

// formulas
await goto("/grol-electronics-formulas.html");
const cases = [
  ["xl", "xl-out", "314"],
  ["xc", "xc-out", "245"],
  ["res", "res-out", "4.48"],
  ["dbp", "dbp-out", "3.01"],
  ["dbv", "dbv-out", "6.02"],
  ["swr", "swr-out", "2:1"],
  ["ohm", "ohm-out", "R = 6 Ω"],
];
for (const [c, o, expect] of cases) {
  await click(`[data-calc=${c}]`);
  const t = await text("#" + o);
  ok(t.includes(expect), `${c}: ${t}`);
}
ok((await text("#ohm-out")).includes("24 W"), "ohm power 24 W");
ok((await text("#swr-out")).includes("0.333"), "swr reflection coefficient");
await evaluate("document.querySelector('#swr-mode').value = 'pf'; document.querySelector('#swr-mode').dispatchEvent(new Event('change', { bubbles: true }))");
await click("[data-calc=swr]");
ok((await text("#swr-out")).includes("1.9925:1"), "swr from power: " + (await text("#swr-out")));

console.log(results.join("\n"));
ok(errors.length === 0, "no page errors: " + errors.join(" | "));
ws.close(); chrome.kill();
process.exit(process.exitCode || 0);
