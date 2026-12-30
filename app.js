(function () {
  "use strict";
  const Q = window.GROL_QUESTIONS;
  const L = window.EPA_LICENSE;
  const CFG = window.GROL_CONFIG;
  const SUBS = window.GROL_SUBELEMENTS;
  const BY = Object.fromEntries(Q.map(q => [q.id, q]));
  const STORE = "grol-field-prep-v1";
  const DAY = 86400000;
  const LETTERS = ["A", "B", "C", "D"];
  const main = document.getElementById("main");
  const dialog = document.getElementById("unlock");

  function initialState() {
    return { version: 1, progress: {}, review: {}, history: [], license: null, session: null };
  }
  let storageOK = true;
  function load() {
    try {
      const raw = localStorage.getItem(STORE);
      if (!raw) return initialState();
      const data = JSON.parse(raw);
      if (!data || typeof data !== "object" || Array.isArray(data)) return initialState();
      const st = Object.assign(initialState(), data);
      for (const k of ["progress", "review"]) if (!st[k] || typeof st[k] !== "object" || Array.isArray(st[k])) st[k] = {};
      if (!Array.isArray(st.history)) st.history = [];
      for (const id of Object.keys(st.review)) if (!BY[id]) delete st.review[id];
      if (st.session && (!Array.isArray(st.session.items) || st.session.items.some(i => !BY[i.id]))) st.session = null;
      return st;
    } catch (_) { storageOK = false; return initialState(); }
  }
  let state = load();
  function save() {
    try { localStorage.setItem(STORE, JSON.stringify(state)); }
    catch (_) { if (storageOK) toast("Progress could not be saved. Browser storage is unavailable."); storageOK = false; }
  }

  const esc = v => String(v == null ? "" : v).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const isPro = () => L.storedLicenseValid(state.license, CFG, window.location);
  const allowed = q => isPro() || q.free;
  const subName = s => SUBS[s] ? "Element " + SUBS[s].element + " " + s.slice(3) + ": " + SUBS[s].name : s;
  const subKeys = el => Object.keys(SUBS).filter(k => !el || SUBS[k].element === el);

  function shuffle(arr) {
    const a = arr.slice();
    for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
    return a;
  }
  function toast(msg) {
    const el = document.getElementById("toast");
    el.textContent = msg;
    el.classList.add("show");
    clearTimeout(toast.t);
    toast.t = setTimeout(() => el.classList.remove("show"), 3200);
  }
  function fmtDate(ts) { return new Date(ts).toLocaleString("en-US", { month: "short", day: "numeric", hour: "numeric", minute: "2-digit" }); }
  function fmtTime(ms) { const t = Math.max(0, Math.ceil(ms / 1000)); return String(Math.floor(t / 60)).padStart(2, "0") + ":" + String(t % 60).padStart(2, "0"); }

  let view = "home";
  let result = null;
  let practiceChoice = { section: "all", length: "10" };

  function go(next) {
    view = next;
    if (location.hash !== "#" + next) history.pushState(null, "", "#" + next);
    render();
    window.scrollTo(0, 0);
    main.focus({ preventScroll: true });
  }

  function updateChrome() {
    document.querySelectorAll("[data-nav]").forEach(b => {
      const active = b.dataset.nav === view || (view === "history" && b.dataset.nav === "review");
      b.classList.toggle("active", active);
      if (active) b.setAttribute("aria-current", "page"); else b.removeAttribute("aria-current");
    });
    const count = Object.keys(state.review).length;
    document.querySelectorAll(".review-count").forEach(el => { el.textContent = count ? String(count) : ""; el.hidden = !count; });
    const btn = document.getElementById("pro-button");
    btn.textContent = isPro() ? "Pro active" : "Unlock Pro · $" + CFG.price;
  }

  function pageHead(kicker, title, desc) {
    return '<p class="kicker">' + esc(kicker) + '</p><h1>' + esc(title) + '</h1>' + (desc ? '<p class="lede">' + desc + '</p>' : "");
  }
  function resumeBanner() {
    const s = state.session;
    if (!s || view === "session") return "";
    return '<div class="notice">You have an unfinished session: ' + esc(s.title) + '. <button class="link" data-action="resume">Resume</button> · <button class="link" data-action="discard">Discard</button></div>';
  }
  function officialNote() {
    return '<p class="small">Every question here is an official FCC question. The FCC publishes both question pools, with answers, free on its <a href="https://www.fcc.gov/wireless/bureau-divisions/mobility-division/commercial-radio-operator-license-program/examinations" rel="noopener" target="_blank">examinations page</a>. Pro pays for the practice tools, not for the questions.</p>';
  }

  const freeCount = el => Q.filter(q => q.element === el && q.free).length;
  const totalCount = el => Q.filter(q => q.element === el).length;

  function pricePanel() {
    if (isPro()) return '<section class="panel" id="pro-panel"><h2>GROL Field Prep Pro is active</h2><p>Pro is saved in this browser. <a href="./unlock.html">Show or restore your purchase code</a>.</p></section>';
    return '<section class="panel" id="pro-panel"><h2>What is free, and what is Pro</h2><div class="price-grid">' +
      '<div class="card"><h3>Free</h3><ul>' +
      '<li>' + freeCount(1) + ' of the ' + totalCount(1) + ' Element 1 questions and ' + freeCount(3) + ' of the ' + totalCount(3) + ' Element 3 questions in the practice app, spread across every key topic</li>' +
      '<li>A ' + CFG.diagnosticQuestions + '-question diagnostic</li>' +
      '<li>Missed-question review for the free questions</li>' +
      '<li>The formula calculator, study guides, and the free practice test page</li></ul>' +
      '<p class="small">The FCC publishes both official question pools free.</p></div>' +
      '<div class="card"><h3>Pro: $' + CFG.price + ', paid once</h3><ul>' +
      '<li>The full bank in the practice app: all ' + totalCount(1) + ' Element 1 questions and all ' + totalCount(3) + ' Element 3 questions</li>' +
      '<li>Unlimited full-length timed practice exams: 24 questions for Element 1 and 100 for Element 3, drawn one per key topic like the pool outline</li>' +
      '<li>Missed-question review with spaced repetition across the full bank</li>' +
      '<li>Weak-area review by subelement</li>' +
      '<li>Progress history of finished sessions</li>' +
      '<li>A printable sheet of your missed questions</li></ul>' +
      '<p class="small">One payment, no subscription. Pro is saved in the browser you use. <a href="./unlock.html#restore">Restore a purchase</a>.</p>' +
      '<button class="btn primary" data-action="unlock">See Pro details</button></div>' +
      '</div></section>';
  }

  function stats() {
    const seen = Object.keys(state.progress).length;
    const last = Q.filter(q => state.progress[q.id] && state.progress[q.id].last).length;
    return '<div class="grid"><div class="card"><strong>' + seen + '</strong><br><span class="muted">questions tried</span></div>' +
      '<div class="card"><strong>' + last + '</strong><br><span class="muted">correct on last try</span></div>' +
      '<div class="card"><strong>' + Object.keys(state.review).length + '</strong><br><span class="muted">in missed-question review</span></div></div>';
  }

  function homeView() {
    return resumeBanner() +
      pageHead("FCC COMMERCIAL RADIO OPERATOR EXAMS", "GROL and MROP practice tests", "Practice with the official FCC Element 1 and Element 3 question pools. Element 1 is the written exam for the Marine Radio Operator Permit (MROP). The General Radiotelephone Operator License (GROL) requires Element 1 and Element 3.") +
      '<p>Element 1 has 24 questions and you need 18 correct to pass. Element 3 has 100 questions and you need 75 correct. <a href="./fcc-grol-practice-test.html">About the exams</a> · <a href="./mrop-vs-grol.html">MROP or GROL?</a></p>' +
      '<div class="grid">' +
      '<button class="mode-card" data-action="diagnostic"><span class="tag">FREE</span><strong>Quick diagnostic</strong><span>' + CFG.diagnosticQuestions + ' questions across both elements, with results by element.</span></button>' +
      '<button class="mode-card" data-nav="practice"><span class="tag">PRACTICE</span><strong>Topic practice</strong><span>Pick an element or subelement and get feedback after each answer.</span></button>' +
      '<button class="mode-card" data-nav="exam"><span class="tag">PRO</span><strong>Timed practice exams</strong><span>Full-length Element 1 (24) and Element 3 (100) exams.</span></button>' +
      '<button class="mode-card" data-nav="review"><span class="tag">REVIEW</span><strong>Missed questions</strong><span>Questions you missed come back on a spaced schedule.</span></button>' +
      '<a class="mode-card" href="./grol-electronics-formulas.html"><span class="tag">FREE TOOL</span><strong>Formula calculator</strong><span>Reactance, resonance, decibels, SWR, Ohm\'s law and power.</span></a>' +
      '</div>' +
      '<h2>Your progress</h2>' + stats() +
      pricePanel() + officialNote();
  }

  function sectionOptions() {
    let html = '<option value="all"' + (practiceChoice.section === "all" ? " selected" : "") + '>All questions</option>';
    for (const el of [1, 3]) {
      html += '<option value="e' + el + '"' + (practiceChoice.section === "e" + el ? " selected" : "") + '>Element ' + el + ' (all subelements)</option>';
      html += '<optgroup label="Element ' + el + ' subelements">' + subKeys(el).map(k => '<option value="' + k + '"' + (practiceChoice.section === k ? " selected" : "") + '>' + esc(subName(k)) + '</option>').join("") + '</optgroup>';
    }
    return html;
  }
  function sectionList(sec) {
    if (sec === "all") return Q.slice();
    if (sec === "e1") return Q.filter(q => q.element === 1);
    if (sec === "e3") return Q.filter(q => q.element === 3);
    return Q.filter(q => q.section === sec);
  }

  function practiceView() {
    const list = sectionList(practiceChoice.section);
    const avail = list.filter(allowed);
    return resumeBanner() + pageHead("PRACTICE", "Topic practice", "Answer choices appear in the official A to D order. You get feedback, the official answer, and any explanation or rule note after each question.") +
      '<div class="panel settings"><label for="practice-section">Questions from</label><select id="practice-section">' + sectionOptions() + '</select>' +
      '<label for="practice-length">Session length</label><select id="practice-length">' +
      [["5", "5 questions"], ["10", "10 questions"], ["20", "20 questions"], ["all", "All available (" + avail.length + ")"]].map(o => '<option value="' + o[0] + '"' + (practiceChoice.length === o[0] ? " selected" : "") + '>' + o[1] + '</option>').join("") +
      '</select><button class="btn primary" data-action="start-practice">Start practice</button></div>' +
      '<p class="muted">' + avail.length + ' of ' + list.length + ' questions in this selection are available' + (isPro() ? "." : " in the free version.") + '</p>' +
      (!isPro() ? '<p class="notice">The free version includes ' + Q.filter(q => q.free).length + ' questions, two from each key topic. <button class="link" data-action="unlock">Unlock Pro</button> to practice all ' + Q.length + '.</p>' : "") +
      officialNote();
  }

  function examView() {
    const card = el => {
      const e = CFG.exams[el];
      return '<div class="card"><h2>Element ' + el + ' practice exam</h2><p>' + e.questions + ' questions, one from each key topic, following the pool outline. ' + e.pass + ' correct (' + Math.round(e.pass / e.questions * 100) + '%) counts as a pass, matching the FCC pass mark.</p>' +
        (isPro() ? '<div class="settings"><label for="exam-timer-' + el + '">Practice timer</label><select id="exam-timer-' + el + '"><option value="0">No timer</option><option value="30">30 minutes</option><option value="60">60 minutes</option><option value="90">90 minutes</option><option value="120">120 minutes</option></select>' +
          '<button class="btn primary" data-action="start-exam" data-element="' + el + '">Start Element ' + el + ' exam</button></div>'
          : '<button class="btn primary" data-action="unlock">Unlock timed exams · $' + CFG.price + '</button>') + '</div>';
    };
    return resumeBanner() + pageHead("PRACTICE EXAMS", "Full-length practice exams", "No feedback until you submit. You can flag questions, move between them, and change answers.") +
      '<p class="muted">The FCC pages we checked list the number of questions and the pass mark, but not a time limit, so the timer is an optional practice setting.</p>' +
      '<div class="grid">' + card(1) + card(3) + '</div>' +
      (!isPro() ? '<p class="notice">Full-length practice exams are part of GROL Field Prep Pro. The free diagnostic and free practice questions stay available.</p>' : "");
  }

  function dueReviews(all) {
    const now = Date.now();
    return Object.keys(state.review).filter(id => BY[id] && allowed(BY[id]) && (all || state.review[id].due <= now)).map(id => BY[id]);
  }

  function reviewView() {
    const ids = Object.keys(state.review).filter(id => BY[id]);
    const locked = ids.filter(id => !allowed(BY[id])).length;
    const due = dueReviews(false).length;
    const open = dueReviews(true).length;
    let html = resumeBanner() + pageHead("REVIEW", "Missed-question review", "A question you miss is added here. Answer it correctly in two review sessions, spaced at least a day apart, and it leaves the list.");
    if (!ids.length) html += '<div class="panel"><p>No missed questions right now. Missed questions from practice, the diagnostic, and exams appear here.</p></div>';
    else {
      html += '<div class="panel"><p><strong>' + ids.length + '</strong> missed question' + (ids.length === 1 ? "" : "s") + ' · <strong>' + due + '</strong> due now</p>' +
        (open ? '<div class="actions"><button class="btn primary" data-action="start-review">Review ' + (due ? "due questions (" + due + ")" : "early") + '</button>' + (due && open > due ? '<button class="btn" data-action="start-review-all">Review all ' + open + '</button>' : "") + '</div>' : "") +
        (locked ? '<p class="notice">' + locked + ' missed question' + (locked === 1 ? " is" : "s are") + ' from the Pro part of the bank. <button class="link" data-action="unlock">Unlock Pro</button> to review them.</p>' : "") +
        (isPro() ? '<p><a href="#" data-action="print-missed">Open a printable sheet of missed questions</a></p>' : '<p class="small">A printable sheet of missed questions is part of Pro.</p>') +
        '</div>';
    }
    html += '<h2>Progress history</h2>';
    if (!isPro()) html += '<p class="notice">Progress history is part of GROL Field Prep Pro.</p>';
    else if (!state.history.length) html += '<p>No finished sessions yet.</p>';
    else html += historyTable();
    return html;
  }

  function historyTable() {
    return '<div class="table-wrap"><table><thead><tr><th>Date</th><th>Session</th><th>Score</th><th>Result</th></tr></thead><tbody>' +
      state.history.slice().reverse().map(h => '<tr><td>' + esc(fmtDate(h.at)) + '</td><td>' + esc(h.title) + '</td><td>' + h.correct + ' / ' + h.total + ' (' + h.percent + '%)</td><td>' + (h.passed === undefined ? "" : h.passed ? '<span class="pass">Pass</span>' : '<span class="fail">Below pass mark</span>') + '</td></tr>').join("") +
      '</tbody></table></div>';
  }

  function weakView() {
    let html = resumeBanner() + pageHead("WEAK AREAS", "Weak-area review", "Subelements are ranked by how often your latest answers were wrong.");
    if (!isPro()) return html + '<p class="notice">Weak-area review is part of GROL Field Prep Pro. <button class="link" data-action="unlock">See Pro details</button>.</p>';
    const rows = subKeys().map(k => {
      const list = Q.filter(q => q.section === k);
      const seen = list.filter(q => state.progress[q.id]);
      const wrong = seen.filter(q => !state.progress[q.id].last).length;
      return { k, seen: seen.length, wrong, rate: seen.length ? wrong / seen.length : -1 };
    }).filter(r => r.seen);
    if (!rows.length) return html + '<p>Answer some questions first. Your results by subelement will appear here.</p>';
    rows.sort((a, b) => b.rate - a.rate || b.wrong - a.wrong);
    html += '<div class="table-wrap"><table><thead><tr><th>Subelement</th><th>Tried</th><th>Wrong on last try</th><th></th></tr></thead><tbody>' +
      rows.map(r => '<tr><td>' + esc(subName(r.k)) + '</td><td>' + r.seen + '</td><td>' + r.wrong + ' (' + Math.round(r.rate * 100) + '%)</td><td>' + (r.wrong ? '<button class="btn small" data-action="start-weak" data-section="' + r.k + '">Practice misses</button>' : "") + '</td></tr>').join("") +
      '</tbody></table></div>';
    return html;
  }

  function missedSheetView() {
    if (!isPro()) return '<p class="notice">The printable missed-question sheet is part of Pro.</p>';
    const ids = Object.keys(state.review).filter(id => BY[id]);
    let html = pageHead("PRINTABLE", "Missed questions", ids.length + " question" + (ids.length === 1 ? "" : "s") + " in your review list.") +
      '<p class="no-print"><button class="btn primary" data-action="print">Print this sheet</button></p>';
    html += ids.map(id => {
      const q = BY[id];
      return '<div class="card" style="margin:10px 0"><p class="q-meta"><span>' + esc(q.id) + '</span><span>' + esc(subName(q.section)) + '</span></p><p><strong>' + esc(q.question) + '</strong></p>' +
        (q.figure ? '<div class="figure"><img src="./' + esc(q.figure) + '" alt="FCC figure for question ' + esc(q.id) + '"></div>' : "") +
        '<ol type="A">' + q.choices.map(c => '<li>' + esc(c) + '</li>').join("") + '</ol>' +
        '<p>Official answer: <strong>' + LETTERS[q.answerIndex] + '. ' + esc(q.choices[q.answerIndex]) + '</strong></p>' +
        (q.explanation ? '<p class="explain">' + esc(q.explanation) + '</p>' : "") +
        (q.ruleNote ? '<p class="note-rule"><strong>Current rule note:</strong> ' + esc(q.ruleNote) + '</p>' : "") + '</div>';
    }).join("");
    return html;
  }

  function canReplace() {
    if (!state.session) return true;
    if (window.confirm("You have a session in progress. Discard it and start a new one?")) { state.session = null; save(); return true; }
    return false;
  }

  function startSession(mode, title, list, opts = {}) {
    if (!list.length) { toast("No questions are available for this session."); return; }
    if (!canReplace()) return;
    state.session = {
      mode, title, element: opts.element || null,
      items: list.map(q => ({ id: q.id })), index: 0, answers: {}, flags: {},
      started: Date.now(), deadline: opts.minutes ? Date.now() + opts.minutes * 60000 : null
    };
    save();
    go("session");
  }

  function diagnosticList() {
    const pick = (el, n) => shuffle(Q.filter(q => q.element === el && q.free)).slice(0, n);
    return shuffle([...pick(1, CFG.diagnosticQuestions / 2), ...pick(3, CFG.diagnosticQuestions / 2)]);
  }

  function examList(el) {
    // One question from each key topic, which matches the "N key topics, N exam questions" pool outline.
    const byTopic = {};
    Q.filter(q => q.element === el).forEach(q => { (byTopic[q.topicNum] = byTopic[q.topicNum] || []).push(q); });
    return Object.keys(byTopic).map(Number).sort((a, b) => a - b).map(t => shuffle(byTopic[t])[0]);
  }

  function questionHtml(q, s, i) {
    const examLike = s.mode === "exam" || s.mode === "diagnostic";
    const answered = s.answers[i] !== undefined;
    const reveal = answered && !examLike;
    const chosen = s.answers[i];
    return '<p class="q-meta"><span>Question ' + (i + 1) + ' of ' + s.items.length + '</span><span>' + esc(q.id) + '</span><span>' + esc(subName(q.section)) + '</span><span>' + esc(q.topic) + '</span><span>Official FCC question</span></p>' +
      '<p class="q-text">' + esc(q.question) + '</p>' +
      (q.figure ? '<div class="figure"><img src="./' + esc(q.figure) + '" alt="FCC figure referred to in question ' + esc(q.id) + '"></div>' : "") +
      '<div class="answers" role="group" aria-label="Answer choices">' + q.choices.map((c, ci) => {
        let cls = "answer";
        if (reveal) { if (ci === q.answerIndex) cls += " correct"; else if (ci === chosen) cls += " wrong"; }
        else if (chosen === ci) cls += " chosen";
        return '<button class="' + cls + '" data-answer="' + ci + '"' + (reveal ? " disabled" : "") + ' aria-pressed="' + (chosen === ci) + '"><span class="letter">' + LETTERS[ci] + '.</span><span>' + esc(c) + '</span></button>';
      }).join("") + '</div>' +
      (reveal ? feedbackHtml(q, chosen === q.answerIndex) : "");
  }

  function feedbackHtml(q, correct) {
    return '<div class="feedback" role="status"><p><strong>' + (correct ? "Correct." : "Not quite.") + '</strong> Official answer: ' + LETTERS[q.answerIndex] + '. ' + esc(q.choices[q.answerIndex]) + '</p>' +
      (q.explanation ? '<p class="explain">' + esc(q.explanation) + '</p>' : "") +
      (q.ruleNote ? '<p class="note-rule"><strong>Current rule note:</strong> ' + esc(q.ruleNote) + '</p>' : "") + '</div>';
  }

  function sessionView() {
    const s = state.session;
    if (!s) return '<p>No session in progress.</p><p><button class="btn" data-nav="home">Back to dashboard</button></p>';
    const examLike = s.mode === "exam" || s.mode === "diagnostic";
    const i = s.index;
    const q = BY[s.items[i].id];
    const answered = s.answers[i] !== undefined;
    let html = '<div class="session-bar"><strong>' + esc(s.title) + '</strong>' + (s.deadline ? '<span class="timer" id="timer">' + fmtTime(s.deadline - Date.now()) + '</span>' : "") + '</div>' +
      '<div class="bar" aria-hidden="true"><span style="width:' + Math.round(Object.keys(s.answers).length / s.items.length * 100) + '%"></span></div>' +
      '<div class="panel" style="margin-top:12px">' + questionHtml(q, s, i) + '</div>';
    html += '<div class="nav-row">';
    if (examLike || i > 0) html += '<button class="btn" data-action="prev"' + (i === 0 ? " disabled" : "") + '>Previous</button>';
    if (examLike) html += '<button class="btn" data-action="flag">' + (s.flags[i] ? "Unflag" : "Flag") + '</button>';
    if (i < s.items.length - 1) html += '<button class="btn primary" data-action="next"' + (!examLike && !answered ? " disabled" : "") + '>Next</button>';
    if (examLike || answered) html += '<button class="btn' + (i === s.items.length - 1 ? " primary" : "") + '" data-action="finish">' + (examLike ? "Submit" : "Finish") + '</button>';
    html += '<button class="btn" data-nav="home">Leave</button></div>';
    if (examLike) {
      html += '<div class="qnav" aria-label="Question list">' + s.items.map((it, n) => '<button data-jump="' + n + '" class="' + (s.answers[n] !== undefined ? "done " : "") + (s.flags[n] ? "flagged " : "") + (n === i ? "current" : "") + '" aria-label="Go to question ' + (n + 1) + '">' + (n + 1) + '</button>').join("") + '</div>';
    }
    html += '<p class="fine">Keyboard: 1 to 4 answer' + (examLike ? ", arrow keys move, F flags" : ", right arrow goes to the next question") + '.</p>';
    return html;
  }

  function answer(ci) {
    const s = state.session;
    if (!s) return;
    const examLike = s.mode === "exam" || s.mode === "diagnostic";
    const i = s.index;
    if (!examLike && s.answers[i] !== undefined) return;
    s.answers[i] = ci;
    save();
    render();
  }

  function recordAnswer(q, correct, mode) {
    const p = state.progress[q.id] || { seen: 0, correct: 0, last: false, at: 0 };
    p.seen++; if (correct) p.correct++; p.last = !!correct; p.at = Date.now();
    state.progress[q.id] = p;
    if (!correct) {
      const old = state.review[q.id];
      state.review[q.id] = { stage: 0, due: Date.now(), misses: old ? old.misses + 1 : 1 };
    } else if (state.review[q.id] && mode === "review") {
      const r = state.review[q.id];
      r.stage++;
      if (r.stage >= 2) delete state.review[q.id]; else r.due = Date.now() + DAY;
    }
  }

  function finish(expired) {
    const s = state.session;
    if (!s) return;
    const examLike = s.mode === "exam" || s.mode === "diagnostic";
    if (examLike && !expired) {
      const unanswered = s.items.length - Object.keys(s.answers).length;
      if (unanswered && !window.confirm(unanswered + " question" + (unanswered === 1 ? " is" : "s are") + " unanswered. Submit anyway?")) return;
    }
    let correct = 0;
    const byEl = { 1: { total: 0, correct: 0 }, 3: { total: 0, correct: 0 } };
    s.items.forEach((it, i) => {
      const q = BY[it.id];
      const a = s.answers[i];
      const ok = a !== undefined && a === q.answerIndex;
      if (ok) correct++;
      byEl[q.element].total++; if (ok) byEl[q.element].correct++;
      if (a !== undefined || examLike) recordAnswer(q, ok, s.mode);
    });
    const total = s.items.length;
    const res = { mode: s.mode, title: s.title, element: s.element, items: s.items, answers: s.answers, correct, total, percent: Math.round(correct / total * 100), byEl, expired: !!expired };
    if (s.mode === "exam") { const e = CFG.exams[s.element]; res.needed = e.pass; res.passed = correct >= e.pass; }
    state.history.push({ at: Date.now(), title: s.title, mode: s.mode, correct, total, percent: res.percent, passed: res.passed });
    if (state.history.length > 100) state.history = state.history.slice(-100);
    state.session = null;
    result = res;
    save();
    go("result");
  }

  function resultView() {
    if (!result) return '<p>No results yet.</p><p><button class="btn" data-nav="home">Back to dashboard</button></p>';
    const r = result;
    let html = pageHead("RESULTS", r.title, "") + (r.expired ? '<p class="notice">Time ran out, so the exam was submitted automatically.</p>' : "") +
      '<p class="score-big">' + r.correct + ' / ' + r.total + ' <small>(' + r.percent + '%)</small></p>';
    if (r.mode === "exam") html += '<p class="' + (r.passed ? "pass" : "fail") + '"><strong>' + (r.passed ? "Pass." : "Below the pass mark.") + '</strong> ' + r.needed + ' correct is needed to pass Element ' + r.element + '.</p>';
    if (r.mode === "diagnostic") html += '<p>Element 1: ' + r.byEl[1].correct + ' of ' + r.byEl[1].total + ' · Element 3: ' + r.byEl[3].correct + ' of ' + r.byEl[3].total + '. Missed questions were added to review.</p>';
    const filter = r.filter || "all";
    html += '<div class="actions no-print"><button class="btn' + (filter === "all" ? " primary" : "") + '" data-filter="all">All</button><button class="btn' + (filter === "missed" ? " primary" : "") + '" data-filter="missed">Missed only</button><button class="btn" data-nav="review">Go to review</button><button class="btn" data-nav="home">Dashboard</button></div>';
    html += r.items.map((it, i) => {
      const q = BY[it.id];
      const a = r.answers[i];
      const ok = a !== undefined && a === q.answerIndex;
      if (filter === "missed" && ok) return "";
      return '<div class="card" style="margin:10px 0"><p class="q-meta"><span>' + (i + 1) + '.</span><span>' + esc(q.id) + '</span><span>' + esc(subName(q.section)) + '</span><span class="' + (ok ? "pass" : "fail") + '">' + (ok ? "Correct" : a === undefined ? "Not answered" : "Incorrect") + '</span></p>' +
        '<p><strong>' + esc(q.question) + '</strong></p>' +
        (q.figure ? '<div class="figure"><img src="./' + esc(q.figure) + '" alt="FCC figure for question ' + esc(q.id) + '" loading="lazy"></div>' : "") +
        '<p>Your answer: ' + (a === undefined ? "none" : LETTERS[a] + ". " + esc(q.choices[a])) + '<br>Official answer: <strong>' + LETTERS[q.answerIndex] + ". " + esc(q.choices[q.answerIndex]) + '</strong></p>' +
        (q.explanation ? '<p class="explain">' + esc(q.explanation) + '</p>' : "") +
        (q.ruleNote ? '<p class="note-rule"><strong>Current rule note:</strong> ' + esc(q.ruleNote) + '</p>' : "") + '</div>';
    }).join("");
    return html;
  }

  function render() {
    updateChrome();
    const views = { home: homeView, practice: practiceView, exam: examView, review: reviewView, weak: weakView, session: sessionView, result: resultView, missed: missedSheetView };
    main.innerHTML = (views[view] || homeView)();
  }

  function openUnlock(message) {
    const checkout = L.safeUrl(CFG.stripe.checkoutUrl);
    const body = document.getElementById("unlock-body");
    if (isPro()) {
      body.innerHTML = '<p class="kicker">GROL FIELD PREP PRO ACTIVE</p><h2 id="unlock-title">GROL Field Prep Pro is unlocked</h2><p>Your access is saved in this browser.</p><div class="actions"><button class="btn primary" data-action="close-unlock">Continue studying</button><a class="btn" href="./unlock.html#restore">Restore purchase on this device</a></div>';
    } else {
      body.innerHTML = '<p class="kicker">GROL FIELD PREP PRO · ONE-TIME PURCHASE</p><h2 id="unlock-title">Unlock the full GROL and MROP practice tools</h2>' +
        (message ? '<p>' + esc(message) + '</p>' : "") +
        '<p class="unlock-price">$' + CFG.price + ' <small>one payment · no subscription</small></p>' +
        '<p>Pro covers the full bank: all <strong>' + totalCount(1) + ' Element 1</strong> questions and all <strong>' + totalCount(3) + ' Element 3</strong> questions. The free version has ' + freeCount(1) + ' Element 1 and ' + freeCount(3) + ' Element 3 questions.</p>' +
        '<ul><li>Unlimited full-length practice exams (Element 1: 24 questions, Element 3: 100 questions)</li><li>Missed-question review with spaced repetition</li><li>Weak-area review by subelement</li><li>Progress history</li><li>Printable sheet of missed questions</li></ul>' +
        '<p class="small">The FCC publishes the official question pools free. Pro pays for these practice tools.</p>' +
        (checkout ? '<a class="btn primary wide" href="' + esc(checkout) + '">Buy GROL Field Prep Pro for $' + CFG.price + ' →</a>' : '<div class="notice">Checkout is not available yet.</div>') +
        '<a class="btn wide restore-link" href="./unlock.html#restore">Already purchased? Restore purchase on this device</a>';
    }
    if (!dialog.open) dialog.showModal();
  }

  document.querySelector(".skip").addEventListener("click", e => { e.preventDefault(); main.focus(); });

  document.addEventListener("click", e => {
    const t = e.target.closest("button, a[data-action], [data-nav]");
    if (!t) return;
    const d = t.dataset;
    if (d.nav && t.tagName === "BUTTON") { e.preventDefault(); go(d.nav); return; }
    if (d.answer !== undefined) { answer(Number(d.answer)); return; }
    if (d.jump !== undefined) { state.session.index = Number(d.jump); save(); render(); return; }
    if (d.filter) { result.filter = d.filter; render(); return; }
    switch (d.action) {
      case "unlock": e.preventDefault(); openUnlock(); break;
      case "close-unlock": dialog.close(); break;
      case "diagnostic": startSession("diagnostic", "Quick diagnostic", diagnosticList()); break;
      case "start-practice": {
        const list = shuffle(sectionList(practiceChoice.section).filter(allowed));
        const n = practiceChoice.length === "all" ? list.length : Math.min(list.length, Number(practiceChoice.length));
        startSession("practice", "Topic practice", list.slice(0, n));
        break;
      }
      case "start-exam": {
        if (!isPro()) { openUnlock(); break; }
        const el = Number(d.element);
        const sel = document.getElementById("exam-timer-" + el);
        startSession("exam", "Element " + el + " practice exam", examList(el), { element: el, minutes: sel ? Number(sel.value) : 0 });
        break;
      }
      case "start-review": { const due = dueReviews(false); startSession("review", "Missed-question review", shuffle(due.length ? due : dueReviews(true))); break; }
      case "start-review-all": startSession("review", "Missed-question review", shuffle(dueReviews(true))); break;
      case "start-weak": {
        if (!isPro()) { openUnlock(); break; }
        const list = Q.filter(q => q.section === d.section && state.progress[q.id] && !state.progress[q.id].last);
        startSession("practice", "Weak area: " + subName(d.section), shuffle(list));
        break;
      }
      case "print-missed": e.preventDefault(); go("missed"); break;
      case "print": window.print(); break;
      case "resume": go("session"); break;
      case "discard": state.session = null; save(); render(); break;
      case "prev": if (state.session && state.session.index > 0) { state.session.index--; save(); render(); } break;
      case "next": if (state.session && state.session.index < state.session.items.length - 1) { state.session.index++; save(); render(); } break;
      case "flag": if (state.session) { const s = state.session; s.flags[s.index] = !s.flags[s.index]; save(); render(); } break;
      case "finish": finish(false); break;
    }
  });

  document.addEventListener("change", e => {
    if (e.target.id === "practice-length") practiceChoice.length = e.target.value;
    if (e.target.id === "practice-section") { practiceChoice.section = e.target.value; render(); }
  });
  dialog.addEventListener("click", e => { if (e.target === dialog) dialog.close(); });

  document.addEventListener("keydown", e => {
    if (dialog.open || e.ctrlKey || e.metaKey || e.altKey) return;
    if (/^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName)) return;
    if (view === "session" && state.session) {
      const s = state.session;
      const n = Number(e.key);
      if (n >= 1 && n <= 4) { e.preventDefault(); answer(s.items[s.index].order ? s.items[s.index].order[n - 1] : n - 1); return; }
      const examLike = s.mode === "exam" || s.mode === "diagnostic";
      if (e.key === "ArrowRight" && s.index < s.items.length - 1 && (examLike || s.answers[s.index] !== undefined)) { s.index++; save(); render(); }
      else if (e.key === "ArrowLeft" && s.index > 0) { s.index--; save(); render(); }
      else if ((e.key === "f" || e.key === "F") && examLike) { s.flags[s.index] = !s.flags[s.index]; save(); render(); }
    }
  });

  setInterval(() => {
    const s = state.session;
    if (!s || !s.deadline) return;
    if (s.deadline - Date.now() <= 0) { finish(true); return; }
    const el = document.getElementById("timer");
    if (el) { el.textContent = fmtTime(s.deadline - Date.now()); el.classList.toggle("urgent", s.deadline - Date.now() < 60000); }
  }, 1000);

  function reloadLicense() { state = load(); render(); }
  window.addEventListener("storage", e => { if (e.key === STORE) reloadLicense(); });
  window.addEventListener("pageshow", e => { if (e.persisted) reloadLicense(); });

  function route() {
    const h = location.hash.slice(1);
    view = ["home", "practice", "exam", "review", "weak", "session", "result", "missed"].includes(h) ? h : "home";
    if (view === "session" && !state.session) view = "home";
    const p = new URLSearchParams(location.search).get("practice");
    if (p && (p === "all" || p === "e1" || p === "e3" || SUBS[p])) {
      practiceChoice.section = p;
      view = "practice";
      history.replaceState(null, "", location.pathname + "#practice");
    }
    render();
  }
  window.addEventListener("popstate", route);
  window.addEventListener("hashchange", route);
  route();

  // Recheck purchased licenses at most once a day when online. Keep offline access
  // if the network is unavailable; remove access only if the server rejects it.
  L.watch({
    cfg: CFG,
    get: () => state.license,
    set: lic => {
      const wasPro = isPro();
      state.license = lic;
      if (!lic && state.session && state.session.items.some(i => !BY[i.id] || !BY[i.id].free)) state.session = null;
      save();
      if (wasPro !== isPro()) {
        if (!isPro() && view === 'session' && !state.session) go('home');
        else render();
      }
    }
  });
})();
