"use strict";
/* iPAS AIAP 考古題練習 — 最小靜態網站（vanilla JS，無 build step）
   資料：data/questions-full.json（部署時由 workflow 自 repo 的 data/ 複製進 site/data/）
   localStorage schema（與 DEPLOYMENT.md 一致）：
     ipas.progress.v1    { answered: { [id]: {choice, correct, at} } }
     ipas.wrong.v1       { [id]: {count, lastAt, level, subject} }
     ipas.mockHistory.v1 [ {at, level, subjects:[{subject,score,correct,total}], passed} ]
     ipas.state.v1       { level, subject, source, batch, order }
*/
const LS = { progress: "ipas.progress.v1", wrong: "ipas.wrong.v1",
             mockHistory: "ipas.mockHistory.v1", state: "ipas.state.v1" };
const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) =>
  ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const load = (k, dflt) => { try { return JSON.parse(localStorage.getItem(k)) ?? dflt; } catch { return dflt; } };
const save = (k, v) => localStorage.setItem(k, JSON.stringify(v));
const shuffle = (a) => { a = [...a]; for (let i = a.length - 1; i > 0; i--) {
  const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

let BANK = [];
let pool = [];        // 目前練習題列
let idx = 0;
let wrongOnly = false;
let state = load(LS.state, { level: "初級", subject: "", source: "", batch: "", order: "seq" });
let mock = null;      // {level, sections:[{subject, questions}], answers:Map, deadline, timerId}

const SUBJECTS = {
  "初級": ["人工智慧基礎概論", "生成式AI應用與規劃"],
  "中級": ["人工智慧技術應用與規劃", "大數據處理分析與應用", "機器學習技術與應用"],
};
const LETTERS = ["A", "B", "C", "D"];

/* ---------- 模擬考組卷（純函式，供抽測） ---------- */
function buildMockPaper(bank, level, electiveSubject) {
  const subjects = level === "初級"
    ? SUBJECTS["初級"]
    : ["人工智慧技術應用與規劃", electiveSubject];
  const minutesPerSubject = level === "初級" ? 75 : 90;
  const sections = subjects.map((subject) => {
    const candidates = bank.filter((q) =>
      q.level === level && q.subject === subject && !(q.duplicate_of && q.duplicate_of.length));
    if (candidates.length < 50) throw new Error(`題庫不足：${level} ${subject} 僅 ${candidates.length} 題`);
    return { subject, questions: shuffle(candidates).slice(0, 50) };
  });
  return { level, sections, minutesPerSubject, totalMinutes: minutesPerSubject * sections.length };
}
function gradeMock(paper, answers) { // answers: Map id -> choice index
  const subjects = paper.sections.map((sec) => {
    const correct = sec.questions.filter((q) => answers.get(q.id) === q.answer_index).length;
    return { subject: sec.subject, correct, total: sec.questions.length,
             score: Math.round((correct / sec.questions.length) * 100) };
  });
  const passed = paper.level === "初級"
    ? (subjects.reduce((s, x) => s + x.score, 0) / subjects.length >= 70 &&
       subjects.every((x) => x.score >= 60))
    : subjects.every((x) => x.score >= 70);
  return { subjects, passed };
}
if (typeof module !== "undefined") module.exports = { buildMockPaper, gradeMock };

/* ---------- 共用 ---------- */
function recordAnswer(q, choice) {
  const progress = load(LS.progress, { answered: {} });
  progress.answered[q.id] = { choice, correct: choice === q.answer_index, at: new Date().toISOString() };
  save(LS.progress, progress);
  const wrong = load(LS.wrong, {});
  if (choice !== q.answer_index) {
    const w = wrong[q.id] || { count: 0, level: q.level, subject: q.subject };
    w.count += 1; w.lastAt = new Date().toISOString(); w.level = q.level; w.subject = q.subject;
    wrong[q.id] = w;
  } else if (wrongOnly && wrong[q.id]) {
    delete wrong[q.id]; // 錯題重練答對 → 移出清單（已克服）
  }
  save(LS.wrong, wrong);
  renderWrongCount();
}
function metaHtml(q) {
  const dup = q.duplicate_of && q.duplicate_of.length
    ? `｜與學習指引範例重疊（${esc(q.duplicate_of.join(", "))}）` : "";
  const img = q.has_image ? `｜附圖題${q.image_note ? "：" + esc(q.image_note) : ""}` : "";
  return `<div class="meta">${esc(q.level)}｜${esc(q.batch)}｜${esc(q.subject)}｜${esc(q.source_type)}｜${esc(q.topic)}${dup}${img}<br>
    來源：<a href="${esc(q.source_url)}" target="_blank" rel="noopener">${esc(q.source_name)}</a></div>`;
}
function renderWrongCount() {
  const n = Object.keys(load(LS.wrong, {})).length;
  $("#wrong-count").textContent = n ? `(${n})` : "";
}

/* ---------- 練習模式 ---------- */
function fillFilter(sel, values, current) {
  sel.innerHTML = `<option value="">全部</option>` +
    values.map((v) => `<option ${v === current ? "selected" : ""}>${esc(v)}</option>`).join("");
}
function refreshFilters() {
  const inLevel = BANK.filter((q) => q.level === state.level);
  fillFilter($("#filter-subject"), SUBJECTS[state.level], state.subject);
  fillFilter($("#filter-source"), [...new Set(inLevel.map((q) => q.source_type))], state.source);
  fillFilter($("#filter-batch"), [...new Set(inLevel.map((q) => q.batch))], state.batch);
  $("#filter-order").value = state.order;
  document.querySelectorAll(".level-btn").forEach((b) =>
    b.classList.toggle("active", b.dataset.level === state.level));
}
function rebuildPool() {
  if (wrongOnly) {
    const wrong = load(LS.wrong, {});
    pool = BANK.filter((q) => wrong[q.id]);
  } else {
    pool = BANK.filter((q) => q.level === state.level &&
      (!state.subject || q.subject === state.subject) &&
      (!state.source || q.source_type === state.source) &&
      (!state.batch || q.batch === state.batch));
  }
  if (state.order === "random") pool = shuffle(pool);
  idx = 0;
  renderPractice();
}
function renderPractice() {
  const card = $("#practice-card");
  const answered = load(LS.progress, { answered: {} }).answered;
  const done = pool.filter((q) => answered[q.id]).length;
  $("#practice-progress").textContent = pool.length
    ? `${wrongOnly ? "錯題重練" : "練習"}：共 ${pool.length} 題，第 ${idx + 1} 題；本範圍已作答 ${done} 題`
    : "";
  if (!pool.length) { card.innerHTML = "<p>此篩選條件下沒有題目。</p>"; return; }
  const q = pool[idx];
  card.innerHTML = `${metaHtml(q)}
    <div class="question">${esc(q.question)}</div>
    <div class="options">${q.options.map((o, i) =>
      `<button type="button" class="option" data-choice="${i}">${LETTERS[i]}. ${esc(o)}</button>`).join("")}
    </div><div class="feedback" hidden></div>`;
  card.querySelectorAll(".option").forEach((btn) => btn.addEventListener("click", () => {
    const choice = Number(btn.dataset.choice);
    const correct = choice === q.answer_index;
    recordAnswer(q, choice);
    card.querySelectorAll(".option").forEach((b, i) => {
      b.disabled = true;
      if (i === q.answer_index) b.classList.add("correct");
      else if (i === choice) b.classList.add("wrong");
    });
    const fb = card.querySelector(".feedback");
    fb.hidden = false;
    fb.innerHTML = `<span class="${correct ? "ok" : "bad"}">${correct ? "答對" : "答錯"}，正解 ${LETTERS[q.answer_index]}</span>\n${esc(q.explanation)}`;
    renderPracticeProgressOnly();
  }));
}
function renderPracticeProgressOnly() {
  const answered = load(LS.progress, { answered: {} }).answered;
  const done = pool.filter((q) => answered[q.id]).length;
  $("#practice-progress").textContent =
    `${wrongOnly ? "錯題重練" : "練習"}：共 ${pool.length} 題，第 ${idx + 1} 題；本範圍已作答 ${done} 題`;
}

/* ---------- 模擬考 ---------- */
function renderMockHistory() {
  const hist = load(LS.mockHistory, []);
  $("#mock-history").innerHTML = hist.length
    ? `<h3>模擬考歷史</h3><table><tr><th>日期</th><th>級等</th><th>各科成績</th><th>結果</th></tr>${
        hist.slice().reverse().map((h) => `<tr><td>${esc(h.at.slice(0, 10))}</td><td>${esc(h.level)}</td>
          <td>${h.subjects.map((s) => `${esc(s.subject)} ${s.score}`).join("；")}</td>
          <td>${h.passed ? "合格" : "未合格"}</td></tr>`).join("")}</table>`
    : "";
}
function startMock() {
  const level = $("#mock-level").value;
  const paper = buildMockPaper(BANK, level, $("#mock-elective").value);
  mock = { paper, answers: new Map(), deadline: Date.now() + paper.totalMinutes * 60000, timerId: null };
  $("#mock-setup").hidden = true; $("#mock-result").hidden = true; $("#mock-exam").hidden = false;
  $("#mock-questions").innerHTML = paper.sections.map((sec, si) =>
    `<h2>${esc(level)} ${esc(sec.subject)}（50 題）</h2>` + sec.questions.map((q, qi) =>
      `<article class="card">${metaHtml(q)}
        <div class="question">${qi + 1}. ${esc(q.question)}</div>
        <div class="options">${q.options.map((o, i) =>
          `<label class="option"><input type="radio" name="mq-${esc(q.id)}" value="${i}"> ${LETTERS[i]}. ${esc(o)}</label>`).join("")}
        </div></article>`).join("")).join("");
  $("#mock-questions").querySelectorAll("input[type=radio]").forEach((r) =>
    r.addEventListener("change", () => {
      mock.answers.set(r.name.slice(3), Number(r.value));
      $("#mock-answered").textContent = `已作答 ${mock.answers.size} / 100`;
    }));
  $("#mock-answered").textContent = "已作答 0 / 100";
  const tick = () => {
    const remain = Math.max(0, mock.deadline - Date.now());
    const m = Math.floor(remain / 60000), s = Math.floor((remain % 60000) / 1000);
    $("#mock-timer").textContent = `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
    if (remain <= 0) submitMock();
  };
  tick(); mock.timerId = setInterval(tick, 1000);
  window.scrollTo(0, 0);
}
function submitMock() {
  if (!mock) return;
  clearInterval(mock.timerId);
  const { paper, answers } = mock;
  const result = gradeMock(paper, answers);
  paper.sections.forEach((sec) => sec.questions.forEach((q) => {
    if (answers.has(q.id)) recordAnswer(q, answers.get(q.id));
    else recordAnswer(q, -1); // 未作答計入錯題
  }));
  const hist = load(LS.mockHistory, []);
  hist.push({ at: new Date().toISOString(), level: paper.level,
              subjects: result.subjects, passed: result.passed });
  save(LS.mockHistory, hist);
  $("#mock-exam").hidden = true;
  const el = $("#mock-result"); el.hidden = false;
  el.innerHTML = `<div class="card"><h2>模擬考結果（${esc(paper.level)}）：${result.passed ? "合格" : "未合格"}</h2>
    <table><tr><th>科目</th><th>答對</th><th>成績</th></tr>
    ${result.subjects.map((s) => `<tr><td>${esc(s.subject)}</td><td>${s.correct} / ${s.total}</td><td>${s.score}</td></tr>`).join("")}
    </table>
    <p class="muted">${paper.level === "初級"
      ? "合格標準：平均 70 分且每科 ≥60 分。" : "合格標準：兩科各 70 分。"}</p>
    <button type="button" id="btn-mock-again" class="primary">再考一次</button></div>
    <h2>逐題檢討</h2>` +
    paper.sections.map((sec) => `<h3>${esc(sec.subject)}</h3>` + sec.questions.map((q, qi) => {
      const choice = answers.get(q.id);
      const ok = choice === q.answer_index;
      return `<article class="card">${metaHtml(q)}
        <div class="question">${qi + 1}. ${esc(q.question)}</div>
        <div class="options">${q.options.map((o, i) =>
          `<div class="option ${i === q.answer_index ? "correct" : (i === choice ? "wrong" : "")}">${LETTERS[i]}. ${esc(o)}</div>`).join("")}</div>
        <div class="feedback"><span class="${ok ? "ok" : "bad"}">${choice === undefined ? "未作答" : ok ? "答對" : "答錯"}，正解 ${LETTERS[q.answer_index]}</span>\n${esc(q.explanation)}</div>
      </article>`;
    }).join("")).join("");
  $("#btn-mock-again").addEventListener("click", () => {
    el.hidden = true; $("#mock-setup").hidden = false; renderMockHistory();
  });
  mock = null;
  window.scrollTo(0, 0);
}

/* ---------- 錯題清單 ---------- */
function renderWrongList() {
  const wrong = load(LS.wrong, {});
  const items = BANK.filter((q) => wrong[q.id]);
  $("#wrong-list").innerHTML = items.length
    ? items.map((q) => `<div class="card wrong-item"><div>
        <div class="meta">${esc(q.level)}｜${esc(q.subject)}｜${esc(q.topic)}｜答錯 ${wrong[q.id].count} 次</div>
        <div>${esc(q.question.slice(0, 120))}${q.question.length > 120 ? "…" : ""}</div></div>
        <button type="button" data-remove="${esc(q.id)}">移除</button></div>`).join("")
    : "<p>目前沒有錯題。</p>";
  $("#wrong-list").querySelectorAll("[data-remove]").forEach((b) =>
    b.addEventListener("click", () => {
      const w = load(LS.wrong, {}); delete w[b.dataset.remove]; save(LS.wrong, w);
      renderWrongCount(); renderWrongList();
    }));
}

/* ---------- 初始化 ---------- */
function switchMode(mode) {
  document.querySelectorAll(".tab").forEach((t) => t.classList.toggle("active", t.dataset.mode === mode));
  $("#view-practice").hidden = mode !== "practice";
  $("#view-mock").hidden = mode !== "mock";
  $("#view-wrong").hidden = mode !== "wrong";
  if (mode === "wrong") renderWrongList();
  if (mode === "mock") renderMockHistory();
}
async function init() {
  const res = await fetch("data/questions-full.json");
  if (!res.ok) throw new Error(`題庫載入失敗：HTTP ${res.status}`);
  BANK = await res.json();
  const b = BANK.filter((q) => q.level === "初級").length;
  const m = BANK.filter((q) => q.level === "中級").length;
  const dup = BANK.filter((q) => q.duplicate_of && q.duplicate_of.length).length;
  $("#bank-stats").textContent =
    `題庫共 ${BANK.length} 題（初級 ${b}、中級 ${m}；樣題與指引重疊 ${dup} 題，淨題幹 ${BANK.length - dup}）`;
  refreshFilters(); rebuildPool(); renderWrongCount();

  document.querySelectorAll(".tab").forEach((t) =>
    t.addEventListener("click", () => { wrongOnly = false; switchMode(t.dataset.mode); }));
  document.querySelectorAll(".level-btn").forEach((btn) => btn.addEventListener("click", () => {
    state = { ...state, level: btn.dataset.level, subject: "", source: "", batch: "" };
    wrongOnly = false; save(LS.state, state); refreshFilters(); rebuildPool();
  }));
  const onFilter = () => {
    state = { ...state, subject: $("#filter-subject").value, source: $("#filter-source").value,
              batch: $("#filter-batch").value, order: $("#filter-order").value };
    wrongOnly = false; save(LS.state, state); rebuildPool();
  };
  ["filter-subject", "filter-source", "filter-batch", "filter-order"].forEach((id) =>
    document.getElementById(id).addEventListener("change", onFilter));
  $("#btn-reshuffle").addEventListener("click", rebuildPool);
  $("#btn-prev").addEventListener("click", () => { if (idx > 0) { idx--; renderPractice(); } });
  $("#btn-next").addEventListener("click", () => { if (idx < pool.length - 1) { idx++; renderPractice(); } });
  $("#mock-level").addEventListener("change", (e) =>
    { $("#mock-elective-wrap").hidden = e.target.value !== "中級"; });
  $("#btn-start-mock").addEventListener("click", startMock);
  $("#btn-submit-mock").addEventListener("click", submitMock);
  $("#btn-practice-wrong").addEventListener("click", () => {
    wrongOnly = true; switchMode("practice"); rebuildPool();
  });
  $("#btn-clear-wrong").addEventListener("click", () => {
    save(LS.wrong, {}); renderWrongCount(); renderWrongList();
  });
}
if (typeof document !== "undefined") {
  init().catch((e) => { $("#bank-stats").textContent = `載入失敗：${e.message}（請確認 data/questions-full.json 已部署，見 DEPLOYMENT.md）`; });
}
