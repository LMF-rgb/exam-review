/* 期末复习 · 前端逻辑 */
(function () {
  "use strict";

  const DATA = window.DATA;
  const KEY = "exam_review_v1";
  const $ = (s, r) => (r || document).querySelector(s);

  // ---------------- 存储 ----------------
  function norm(d) {
    return { cards: d.cards || {}, wrong: d.wrong || [], stats: d.stats || {}, lastSid: d.lastSid || "jpx" };
  }
  function load() {
    // 登录状态下只认服务端进度，避免同一台设备上串到别人的 localStorage
    if (window.__USER__) {
      return norm(window.__PROGRESS__ && typeof window.__PROGRESS__ === "object" ? window.__PROGRESS__ : {});
    }
    try {
      const raw = localStorage.getItem(KEY);
      if (raw) return norm(JSON.parse(raw));
    } catch (e) {}
    return { cards: {}, wrong: [], stats: {}, lastSid: "jpx" };
  }
  const DB = load();

  let syncTimer = null;
  function save() {
    try { localStorage.setItem(KEY, JSON.stringify(DB)); } catch (e) {}
    if (!window.__USER__) return;
    clearTimeout(syncTimer);
    syncTimer = setTimeout(() => {
      fetch("/api/progress", {
        method: "PUT",
        credentials: "same-origin",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ payload: DB }),
      }).catch(() => {});
    }, 800);
  }

  // ---------------- 工具 ----------------
  const esc = (s) => String(s == null ? "" : s)
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

  function fmt(s) {
    return esc(s)
      .replace(/\*\*(.+?)\*\*/g, "<b>$1</b>")
      .replace(/`([^`]+)`/g, "<code>$1</code>")
      .replace(/\n/g, "<br>");
  }

  function fmtHtmlTrusted(s) { // 数据里自带 <b>/<br> 的（抽考卡背面）
    return String(s || "").replace(/\*\*(.+?)\*\*/g, "<b>$1</b>");
  }

  function subject(id) { return DATA.subjects.find((s) => s.id === id); }

  function cardKey(q) { return q; }
  function isKnown(sid, q) { return !!(DB.cards[sid] && DB.cards[sid][cardKey(q)]); }
  function setKnown(sid, q, v) {
    if (!DB.cards[sid]) DB.cards[sid] = {};
    if (v) DB.cards[sid][cardKey(q)] = 1;
    else delete DB.cards[sid][cardKey(q)];
    save();
  }

  function reciteCards(sid) {
    const out = [];
    (DATA.recite[sid] || []).forEach((sec) => {
      sec.cards.forEach((c) => out.push({ sec: sec.name, q: c.q, a: c.a }));
    });
    return out;
  }
  function knownCount(sid) {
    return reciteCards(sid).filter((c) => isKnown(sid, c.q)).length;
  }

  function groupItems(sid, gi) {
    const g = (DATA.quiz[sid] || [])[gi];
    return g ? g.items : [];
  }
  function totalQuiz(sid) {
    return (DATA.quiz[sid] || []).reduce((n, g) => n + g.items.length, 0);
  }

  function shade(hex, amt) { // 与白色混合，amt 0~1 越大越浅
    const n = parseInt(hex.slice(1), 16);
    let r = (n >> 16) & 255, g = (n >> 8) & 255, b = n & 255;
    r = Math.round(r + (255 - r) * amt);
    g = Math.round(g + (255 - g) * amt);
    b = Math.round(b + (255 - b) * amt);
    return "#" + ((1 << 24) + (r << 16) + (g << 8) + b).toString(16).slice(1);
  }

  function daysUntil(month, day) {
    const now = new Date();
    now.setHours(0, 0, 0, 0);
    let t = new Date(now.getFullYear(), month - 1, day);
    if (t < now) t = new Date(now.getFullYear() + 1, month - 1, day);
    return Math.round((t - now) / 86400000);
  }

  // ---------------- Markdown 渲染 ----------------
  function inlineMd(s) {
    return esc(s)
      .replace(/\*\*(.+?)\*\*/g, "<b>$1</b>")
      .replace(/`([^`]+)`/g, "<code>$1</code>")
      .replace(/\[(.+?)\]\((.+?)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>');
  }

  function mdToHtml(md) {
    const lines = md.replace(/\r/g, "").split("\n");
    const out = [];
    let i = 0;
    const isTableRow = (l) => /^\s*\|.*\|\s*$/.test(l);
    const isSep = (l) => /^\s*\|[\s:|-]+\|\s*$/.test(l);

    while (i < lines.length) {
      const line = lines[i];
      if (!line.trim()) { i++; continue; }

      // 代码块
      if (/^\s*```/.test(line)) {
        i++;
        const buf = [];
        while (i < lines.length && !/^\s*```/.test(lines[i])) { buf.push(lines[i]); i++; }
        i++;
        out.push("<pre><code>" + esc(buf.join("\n")) + "</code></pre>");
        continue;
      }

      // 标题
      const h = line.match(/^(#{1,6})\s+(.*)$/);
      if (h) {
        const lv = Math.min(h[1].length, 6);
        out.push(`<h${lv}>${inlineMd(h[2])}</h${lv}>`);
        i++; continue;
      }

      // 分隔线
      if (/^\s*---+\s*$/.test(line)) { out.push("<hr>"); i++; continue; }

      // 表格
      if (isTableRow(line) && i + 1 < lines.length && isSep(lines[i + 1])) {
        const head = line.split("|").slice(1, -1).map((c) => c.trim());
        i += 2;
        const rows = [];
        while (i < lines.length && isTableRow(lines[i])) {
          rows.push(lines[i].split("|").slice(1, -1).map((c) => c.trim()));
          i++;
        }
        let t = "<table><thead><tr>" + head.map((c) => `<th>${inlineMd(c)}</th>`).join("") + "</tr></thead><tbody>";
        t += rows.map((r) => "<tr>" + r.map((c) => `<td>${inlineMd(c)}</td>`).join("") + "</tr>").join("");
        t += "</tbody></table>";
        out.push(t);
        continue;
      }

      // 引用
      if (/^\s*>/.test(line)) {
        const buf = [];
        while (i < lines.length && /^\s*>/.test(lines[i])) { buf.push(lines[i].replace(/^\s*>\s?/, "")); i++; }
        out.push("<blockquote>" + buf.map(inlineMd).join("<br>") + "</blockquote>");
        continue;
      }

      // 无序列表
      if (/^\s*[-*+]\s+/.test(line)) {
        const items = [];
        while (i < lines.length && /^\s*[-*+]\s+/.test(lines[i])) {
          items.push(lines[i].replace(/^\s*[-*+]\s+/, "")); i++;
        }
        out.push("<ul>" + items.map((x) => `<li>${inlineMd(x)}</li>`).join("") + "</ul>");
        continue;
      }

      // 有序列表
      if (/^\s*\d+\.\s+/.test(line)) {
        const items = [];
        while (i < lines.length && /^\s*\d+\.\s+/.test(lines[i])) {
          items.push(lines[i].replace(/^\s*\d+\.\s+/, "")); i++;
        }
        out.push("<ol>" + items.map((x) => `<li>${inlineMd(x)}</li>`).join("") + "</ol>");
        continue;
      }

      // 段落
      const para = [];
      while (i < lines.length && lines[i].trim() &&
        !/^(#{1,6})\s/.test(lines[i]) && !isTableRow(lines[i]) &&
        !/^\s*>/.test(lines[i]) && !/^\s*[-*+]\s+/.test(lines[i]) &&
        !/^\s*\d+\.\s+/.test(lines[i]) && !/^\s*---+\s*$/.test(lines[i])) {
        para.push(lines[i]); i++;
      }
      out.push("<p>" + para.map(inlineMd).join("<br>") + "</p>");
    }
    return out.join("\n");
  }

  // ---------------- 状态 ----------------
  const S = {
    page: "home",
    sid: DB.lastSid || "jpx",
    noteSid: null,
    rec: { list: [], idx: 0, flipped: false, filter: "all", done: 0, right: 0 },
    quiz: {
      sid: DB.lastSid || "jpx", gi: 0, list: [], idx: 0,
      answered: false, sel: [], judged: false,
      session: { right: 0, total: 0, wrong: [] },
      finished: false, drawFlipped: false, drawOrder: [],
    },
  };

  const PAGE_TITLES = { home: "期末复习", recite: "背诵", quiz: "刷题", wrong: "错题本", note: "提纲" };

  // ---------------- Header ----------------
  function setHeader(opt) {
    const hd = $("#appHeader");
    const accent = opt.color || "#1a6cff";
    hd.style.setProperty("--accent", accent);
    hd.style.setProperty("--accent-2", shade(accent, 0.42));
    $("#headerBadge").textContent = opt.badge || "复";
    $("#headerTitle").textContent = opt.title || "期末复习";
    $("#headerSub").textContent = opt.sub || "";
    $("#headerRight").innerHTML = opt.right || "";
    $("#headerExtra").innerHTML = opt.extra || "";
    const back = $("#headerExtra .js-back");
    if (back) back.onclick = () => { S.page = "home"; render(); };
  }

  // ---------------- 路由 ----------------
  function go(page) {
    S.page = page;
    if (page === "recite") buildReciteList();
    if (page === "quiz") buildQuizList();
    render();
  }

  function render() {
    document.querySelectorAll(".page").forEach((p) => p.classList.remove("active"));
    const el = $("#page-" + S.page);
    if (el) el.classList.add("active");
    document.querySelectorAll(".nav-item").forEach((b) =>
      b.classList.toggle("active", b.dataset.page === S.page));
    $("#appMain").scrollTop = 0;
    if (S.page === "home") renderHome();
    else if (S.page === "recite") renderRecite();
    else if (S.page === "quiz") renderQuiz();
    else if (S.page === "wrong") renderWrong();
    else if (S.page === "note") renderNote();
  }

  // ---------------- 首页 ----------------
  function renderHome() {
    const subj = S.sid;
    const d20 = daysUntil(12, 20);
    const wrongN = DB.wrong.length;
    const priority = DATA.subjects[0];

    setHeader({
      title: "期末复习",
      sub: "2026 秋 · 大一上 · " + DATA.subjects.length + " 科",
      badge: "复",
      color: "#1a6cff",
      right: wrongN ? `<span class="header-chip">错题 ${wrongN}</span>` : "",
    });

    const u = window.__USER__;
    const adminLink = u && u.role === "admin"
      ? `<a class="ub-link" href="admin.html">管理后台</a>` : "";
    const userBar = u ? `
      <div class="user-bar">
        <div class="ub-left">
          <span class="ub-avatar">${esc((u.nickname || "同").slice(0, 1))}</span>
          <span class="ub-name">${esc(u.nickname || "同学")}</span>
        </div>
        <div class="ub-right">
          ${adminLink}
          <button class="ub-link as-btn" data-action="logout">退出</button>
        </div>
      </div>` : "";

    let html = userBar + `
      <div class="countdown">
        <div class="cd-label">距离思政实践作业截止</div>
        <div class="cd-num">${d20}<span>天</span></div>
        <div class="cd-note">12 月 20 日 · 1000 字稿 + ≥4 分钟视频 · 学习通提交</div>
      </div>

      <div class="card">
        <div class="card-title">近期硬截止</div>
        <ul class="deadline-list">
          <li>
            <div class="dl-day ${d20 <= 7 ? "urgent" : ""}">${d20} 天</div>
            <div class="dl-body"><b>思政实践作业</b><small>12/20 · 党史我来讲</small></div>
          </li>
          <li>
            <div class="dl-day">第 14 周</div>
            <div class="dl-body"><b>思政阶段测试</b><small>开卷 · 占平时 25%</small></div>
          </li>
          <li>
            <div class="dl-day">第 20 周</div>
            <div class="dl-body"><b>英语机考</b><small>60 分钟 · 填空 + 单选 + 阅读</small></div>
          </li>
          <li>
            <div class="dl-day">随时</div>
            <div class="dl-body"><b>学习通章节刷到 100%</b><small>解剖平时分直接挂钩</small></div>
          </li>
        </ul>
      </div>

      <div class="card">
        <div class="card-title">今天从哪开始 <small>按挂科风险排</small></div>
        <ul class="deadline-list">
          <li><div class="dl-day" style="background:#e8f0ff;color:#0d4fd6">1</div><div class="dl-body"><b>${priority.name}</b><small>${priority.tip}</small></div></li>
          <li><div class="dl-day" style="background:#f5f0ff;color:#6d46c0">2</div><div class="dl-body"><b>${DATA.subjects[1].name}</b><small>${DATA.subjects[1].tip}</small></div></li>
          <li><div class="dl-day" style="background:#eaf7f1;color:#0f7a52">3</div><div class="dl-body"><b>${DATA.subjects[2].name}</b><small>${DATA.subjects[2].tip}</small></div></li>
        </ul>
        <button class="btn btn-primary btn-block mt12" data-action="home-start">开始背 ${priority.short}</button>
      </div>

      <div class="card-title" style="margin:16px 4px 10px">全部科目</div>
      <div class="subj-list">`;

    DATA.subjects.forEach((s) => {
      const total = reciteCards(s.id).length;
      const known = knownCount(s.id);
      const pct = total ? Math.round((known / total) * 100) : 0;
      const st = DB.stats[s.id] || { c: 0, a: 0 };
      const acc = st.a ? Math.round((st.c / st.a) * 100) + "%" : "—";
      html += `
        <div class="subj-card" style="--sc:${s.color}" data-action="open-subj" data-sid="${s.id}">
          <div class="subj-top">
            <span class="subj-dot"></span>
            <span class="subj-name">${esc(s.name)}</span>
            <span class="subj-exam">${esc(s.exam)}</span>
          </div>
          <div class="subj-meta">
            <span>背诵 ${known}/${total}</span>
            <span>题库 ${totalQuiz(s.id)}</span>
            <span>正确率 ${acc}</span>
            <div class="subj-actions">
              ${(DATA.lessons || {})[s.id] ? `<button class="btn btn-ghost" data-action="go-lesson" data-sid="${s.id}">讲</button>` : ""}
              <button class="btn btn-ghost" data-action="go-recite" data-sid="${s.id}">背</button>
              <button class="btn btn-line" data-action="go-quiz" data-sid="${s.id}">练</button>
            </div>
          </div>
          <div class="progress mt8"><i style="width:${pct}%;background:${s.color}"></i></div>
        </div>`;
    });
    html += `</div>
      <div class="card mt12" style="background:#fbfcff">
        <div class="small muted" style="line-height:1.7">
          背诵单遮住答案自测 · 题库闭卷做完再对答案 · 错题自动进错题本，第二天和第七天重做
        </div>
      </div>`;
    $("#page-home").innerHTML = html;

    $("#page-home").onclick = (e) => {
      const t = e.target.closest("[data-action]");
      if (!t) return;
      const a = t.dataset.action;
      if (a === "go-recite") { S.sid = t.dataset.sid; DB.lastSid = S.sid; save(); buildReciteList(); go("recite"); }
      else if (a === "go-quiz") { S.sid = t.dataset.sid; DB.lastSid = S.sid; save(); S.quiz.sid = S.sid; S.quiz.gi = 0; S.quiz.finished = false; buildQuizList(); go("quiz"); }
      else if (a === "go-lesson") { S.noteSid = t.dataset.sid; S.noteMode = "lesson"; S.page = "note"; render(); }
      else if (a === "open-subj") { S.noteSid = t.dataset.sid; S.noteMode = ""; S.page = "note"; render(); }
      else if (a === "home-start") { S.sid = DATA.subjects[0].id; DB.lastSid = S.sid; save(); buildReciteList(); go("recite"); }
      else if (a === "logout") {
        fetch("/api/logout", { method: "POST", credentials: "same-origin" })
          .finally(() => location.replace("/login.html"));
      }
    };
  }

  // ---------------- 背诵 ----------------
  const REC_LIMIT = 9999;

  function buildReciteList() {
    const all = reciteCards(S.sid);
    let list = all;
    if (S.rec.filter === "unknown") list = all.filter((c) => !isKnown(S.sid, c.q));
    S.rec.list = list.slice(0, REC_LIMIT);
    S.rec.idx = 0;
    S.rec.flipped = false;
    S.rec.done = 0;
    S.rec.right = 0;
  }

  function renderRecite() {
    const s = subject(S.sid) || DATA.subjects[0];
    const total = reciteCards(s.id).length;
    const known = knownCount(s.id);

    const chips = DATA.subjects.map((x) =>
      `<button class="chip ${x.id === S.sid ? "active" : ""}" data-action="rec-sid" data-sid="${x.id}">
        <span class="dot" style="background:${x.color}"></span>${x.short}</button>`).join("");

    let extra = `<div class="chips">${chips}</div>`;
    $("#headerExtra").innerHTML = extra;

    setHeader({
      title: s.name,
      sub: "背诵单 · 已记住 " + known + "/" + total,
      badge: s.short.slice(0, 1),
      color: s.color,
      right: `<span class="header-chip">${total ? Math.round(known / total * 100) : 0}%</span>`,
    });
    $("#headerExtra").innerHTML = extra;
    const sidChips = $("#headerExtra");
    sidChips.onclick = (e) => {
      const b = e.target.closest("[data-action='rec-sid']");
      if (!b) return;
      S.sid = b.dataset.sid; DB.lastSid = S.sid; save();
      S.rec.filter = "all";
      buildReciteList();
      render();
    };

    const list = S.rec.list;
    if (!list.length) {
      $("#page-recite").innerHTML = `
        <div class="empty">
          <div class="big">✓</div>
          <div>${S.rec.filter === "unknown" ? "这一科没有未记住的卡了" : "还没有背诵卡"}</div>
          <button class="btn btn-ghost mt16" data-action="rec-filter" data-filter="all">背全部</button>
        </div>`;
      return;
    }
    if (S.rec.idx >= list.length) {
      const acc = S.rec.done ? Math.round((S.rec.right / S.rec.done) * 100) : 0;
      $("#page-recite").innerHTML = `
        <div class="card result-card">
          <div class="result-score">${acc}<small>%</small></div>
          <div class="result-note">本轮 ${S.rec.done} 张，记住 ${S.rec.right} 张</div>
          <div class="result-actions">
            <button class="btn btn-primary btn-block" data-action="rec-again">再背一轮</button>
            <button class="btn btn-ghost btn-block" data-action="rec-unknown">只背没记住的</button>
          </div>
        </div>`;
      return;
    }

    const c = list[S.rec.idx];
    $("#page-recite").innerHTML = `
      <div class="rec-topbar">
        <span><b>${S.rec.idx + 1}</b> / ${list.length}</span>
        <span>${esc(c.sec)}</span>
      </div>
      <div class="flashcard ${S.rec.flipped ? "flipped" : ""}" data-action="rec-flip">
        <div class="fc-inner">
          <div class="fc-face fc-front">
            <div class="fc-tag">${esc(c.sec)}</div>
            <div class="fc-q">${fmt(c.q)}</div>
            <div class="fc-hint">点卡片翻面看答案</div>
          </div>
          <div class="fc-face fc-back">
            <div class="fc-tag">答案</div>
            <div class="fc-a">${fmt(c.a)}</div>
            <div class="fc-hint">再点一下翻回来</div>
          </div>
        </div>
      </div>
      <div class="rec-btns">
        <button class="btn btn-warning" data-action="rec-forget">没记住</button>
        <button class="btn btn-success" data-action="rec-remember">记住了</button>
      </div>
      <div class="rec-foot">
        <button data-action="rec-filter" data-filter="${S.rec.filter === "unknown" ? "all" : "unknown"}">
          ${S.rec.filter === "unknown" ? "显示全部" : "只看没记住的"}
        </button>
        <button data-action="rec-shuffle">打乱顺序</button>
      </div>`;

    const page = $("#page-recite");
    page.onclick = (e) => {
      const t = e.target.closest("[data-action]");
      if (!t) return;
      const a = t.dataset.action;
      if (a === "rec-flip") { S.rec.flipped = !S.rec.flipped; $(".flashcard").classList.toggle("flipped", S.rec.flipped); return; }
      if (a === "rec-remember" || a === "rec-forget") {
        const ok = a === "rec-remember";
        setKnown(S.sid, list[S.rec.idx].q, ok);
        S.rec.done++;
        if (ok) S.rec.right++;
        S.rec.idx++;
        S.rec.flipped = false;
        renderRecite();
        return;
      }
      if (a === "rec-filter") { S.rec.filter = t.dataset.filter; buildReciteList(); render(); return; }
      if (a === "rec-again") { S.rec.filter = "all"; buildReciteList(); render(); return; }
      if (a === "rec-unknown") { S.rec.filter = "unknown"; buildReciteList(); render(); return; }
      if (a === "rec-shuffle") { S.rec.list.sort(() => Math.random() - 0.5); S.rec.idx = 0; S.rec.flipped = false; render(); return; }
    };
  }

  // ---------------- 刷题 ----------------
  function buildQuizList() {
    const g = (DATA.quiz[S.quiz.sid] || [])[S.quiz.gi];
    S.quiz.list = g ? g.items.slice() : [];
    S.quiz.idx = 0;
    S.quiz.answered = false;
    S.quiz.judged = false;
    S.quiz.sel = [];
    S.quiz.session = { right: 0, total: 0, wrong: [] };
    S.quiz.finished = false;
    S.quiz.drawFlipped = false;
    const isDraw = g && g.type === "practical";
    S.quiz.drawOrder = isDraw ? S.quiz.list.map((_, i) => i).sort(() => Math.random() - 0.5) : [];
    if (isDraw) S.quiz.idx = S.quiz.drawOrder[0] || 0;
  }

  function addWrong(sid, gtitle, item, your) {
    const key = sid + "|" + gtitle + "|" + item.n + "|" + (item.q || "").slice(0, 30);
    if (DB.wrong.some((w) => w.key === key)) return;
    DB.wrong.unshift({
      key, sid, gtitle, n: item.n, q: item.q, opts: item.opts || null,
      ans: item.ans || null, a: item.a || null, your: your || null,
      date: new Date().toISOString().slice(0, 10),
    });
    save();
  }
  function removeWrong(key) {
    DB.wrong = DB.wrong.filter((w) => w.key !== key);
    save();
  }
  function bumpStat(sid, ok) {
    if (!DB.stats[sid]) DB.stats[sid] = { c: 0, a: 0 };
    DB.stats[sid].a++;
    if (ok) DB.stats[sid].c++;
    save();
  }

  function renderQuiz() {
    const sid = S.quiz.sid;
    const s = subject(sid) || DATA.subjects[0];
    const groups = DATA.quiz[sid] || [];

    const subjChips = DATA.subjects.map((x) =>
      `<button class="chip ${x.id === sid ? "active" : ""}" data-action="qz-sid" data-sid="${x.id}">
        <span class="dot" style="background:${x.color}"></span>${x.short}</button>`).join("");

    let extra = `<div class="chips">${subjChips}</div>`;

    setHeader({
      title: s.name,
      sub: "刷题 · " + totalQuiz(sid) + " 题",
      badge: s.short.slice(0, 1),
      color: s.color,
      right: groups[S.quiz.gi] ? `<span class="header-chip">${esc(groups[S.quiz.gi].title)}</span>` : "",
    });
    $("#headerExtra").innerHTML = extra;
    $("#headerExtra").onclick = (e) => {
      const b = e.target.closest("[data-action='qz-sid']");
      if (!b) return;
      S.quiz.sid = b.dataset.sid; S.quiz.gi = 0; DB.lastSid = S.quiz.sid; save();
      buildQuizList(); render();
    };

    if (!groups.length) { $("#page-quiz").innerHTML = `<div class="empty">这一科还没有题库</div>`; return; }

    const g = groups[S.quiz.gi];
    const gChips = groups.map((grp, i) =>
      `<button class="chip ${i === S.quiz.gi ? "active" : ""}" data-action="qz-group" data-gi="${i}">
        ${esc(grp.title)}<span style="opacity:.65"> ${grp.items.length}</span></button>`).join("");

    let body = `<div class="chips" style="margin-bottom:12px">${gChips}</div>`;

    if (S.quiz.finished) {
      body += resultHtml();
    } else if (g.type === "practical") {
      body += drawHtml(g);
    } else if (g.type === "judge") {
      body += judgeHtml(g);
    } else if (g.type === "fill" || g.type === "essay" || g.type === "case") {
      body += selfCheckHtml(g);
    } else {
      body += choiceHtml(g);
    }

    $("#page-quiz").innerHTML = body;
    $("#page-quiz").onclick = onQuizClick;
  }

  // ---------- 卡片增强：图 / 考点 / 解析 ----------
  function figHtml(it) {
    if (!it || !it.img) return "";
    return `<a class="q-figure" href="${esc(it.img)}" target="_blank" rel="noopener">
      <img src="${esc(it.img)}" alt="题目示意图" loading="lazy">
      <span class="q-figure-tip">点击看大图</span>
    </a>`;
  }
  function figDrawHtml(it) {
    if (!it || !it.img) return "";
    return `<div class="draw-figure"><img src="${esc(it.img)}" alt="示意图" loading="lazy"></div>`;
  }
  function kpointHtml(it) {
    return it && it.tag ? `<span class="q-kpoint">${esc(it.tag)}</span>` : "";
  }
  function explainHtml(it) {
    if (!it || (!it.a && !it.src)) return "";
    return `<div class="explain">
      <div class="explain-label">解析</div>
      ${it.a ? `<div class="explain-main">${fmt(it.a)}</div>` : ""}
      ${it.src ? `<div class="explain-src">出处：${esc(it.src)}</div>` : ""}
    </div>`;
  }

  function choiceHtml(g) {
    const list = S.quiz.list;
    if (S.quiz.idx >= list.length) { S.quiz.finished = true; return resultHtml(); }
    const it = list[S.quiz.idx];
    const isMulti = g.type === "multi";
    const answered = S.quiz.answered;
    const letters = Object.keys(it.opts || {});

    let opts = letters.map((L) => {
      let cls = "opt";
      if (isMulti) {
        if (S.quiz.sel.includes(L)) cls += " sel";
      } else if (S.quiz.sel.includes(L)) cls += " sel";
      if (answered) {
        cls += " disabled";
        if (it.ans && String(it.ans).includes(L)) cls += " right";
        else if (S.quiz.sel.includes(L) && !(it.ans && String(it.ans).includes(L))) cls += " wrong";
      }
      return `<button class="${cls}" data-action="qz-opt" data-l="${L}">
        <span class="ol">${L}</span><span>${fmt(it.opts[L])}</span></button>`;
    }).join("");

    let verdict = "";
    if (answered) {
      const ok = isMulti
        ? S.quiz.sel.slice().sort().join("") === String(it.ans).split("").sort().join("")
        : S.quiz.sel[0] === it.ans;
      if (isMulti) {
        verdict = ok
          ? `<div class="verdict ok">✓ 正确，答案 <b>${esc(it.ans)}</b></div>`
          : `<div class="verdict no">✗ 正确答案是 <b>${esc(it.ans)}</b></div>`;
      } else {
        verdict = ok ? `<div class="verdict ok">✓ 答对了</div>`
          : `<div class="verdict no">✗ 正确答案是 <b>${esc(it.ans)}</b></div>`;
      }
    }

    const multiSubmit = isMulti && !answered
      ? `<button class="btn btn-primary btn-block mt12" data-action="qz-submit">提交答案</button>` : "";
    const nextBtn = answered
      ? `<div class="q-nav mt12"><button class="btn btn-primary btn-block" data-action="qz-next">
          ${S.quiz.idx + 1 >= list.length ? "看结果" : "下一题"}</button></div>` : "";

    return `
      <div class="q-head">
        <span class="q-count"><b>${S.quiz.idx + 1}</b> / ${list.length}</span>
        <span class="q-meta">${kpointHtml(it)}<span class="q-type-tag">${g.type === "multi" ? "多选" : "单选"}</span></span>
      </div>
      <div class="q-card">
        <div class="q-stem"><span class="qnum">${it.n}.</span>${fmt(it.q)}</div>
        ${figHtml(it)}
        <div class="opts">${opts}</div>
        ${verdict}
        ${answered ? explainHtml(it) : ""}
        ${multiSubmit}
        ${nextBtn}
      </div>
      ${sessionFoot()}`;
  }

  function judgeHtml(g) {
    const list = S.quiz.list;
    if (S.quiz.idx >= list.length) { S.quiz.finished = true; return resultHtml(); }
    const it = list[S.quiz.idx];
    const answered = S.quiz.answered;
    const pick = S.quiz.sel[0];
    const ok = pick === it.ans;
    const btn = (v, label) => {
      let cls = "opt";
      if (pick === v) cls += answered ? (ok ? " right" : " wrong") : " sel";
      if (answered) {
        cls += " disabled";
        if (v === it.ans && !ok) cls += " right";
      }
      return `<button class="${cls}" data-action="qz-judge" data-v="${v}">
        <span class="ol">${v}</span><span>${label}</span></button>`;
    };
    let verdict = "";
    if (answered) {
      verdict = ok
        ? `<div class="verdict ok">✓ 答对了</div>`
        : `<div class="verdict no">✗ 正确答案是 <b>${it.ans === "T" ? "正确" : "错误"}</b></div>`;
    }
    const nextBtn = answered
      ? `<div class="q-nav mt12"><button class="btn btn-primary btn-block" data-action="qz-next">
          ${S.quiz.idx + 1 >= list.length ? "看结果" : "下一题"}</button></div>` : "";
    return `
      <div class="q-head">
        <span class="q-count"><b>${S.quiz.idx + 1}</b> / ${list.length}</span>
        <span class="q-meta">${kpointHtml(it)}<span class="q-type-tag">判断</span></span>
      </div>
      <div class="q-card">
        <div class="q-stem"><span class="qnum">${it.n}.</span>${fmt(it.q)}</div>
        ${figHtml(it)}
        <div class="opts">${btn("T", "正确")}${btn("F", "错误")}</div>
        ${verdict}
        ${answered ? explainHtml(it) : ""}
        ${nextBtn}
      </div>
      ${sessionFoot()}`;
  }

  function sessionFoot() {
    const st = S.quiz.session;
    if (!st.total) return "";
    const acc = Math.round((st.right / st.total) * 100);
    return `<div class="rec-foot"><span>本组已做 ${st.total} 题 · 正确 ${st.right}</span><span>${acc}%</span></div>`;
  }

  function selfCheckHtml(g) {
    const list = S.quiz.list;
    if (S.quiz.idx >= list.length) { S.quiz.finished = true; return resultHtml(); }
    const it = list[S.quiz.idx];
    const shown = S.quiz.answered;
    return `
      <div class="q-head">
        <span class="q-count"><b>${S.quiz.idx + 1}</b> / ${list.length}</span>
        <span class="q-meta">${kpointHtml(it)}<span class="q-type-tag">${{ fill: "填空", essay: "简答", case: "案例" }[g.type]}</span></span>
      </div>
      <div class="q-card">
        <div class="q-stem"><span class="qnum">${it.n}.</span>${fmt(it.q)}</div>
        ${figHtml(it)}
        <div class="answer-box ${shown ? "show" : ""}">
          <div class="ab-label">参考答案</div>
          <div>${fmt(it.a)}</div>
        </div>
        ${!shown ? `<button class="btn btn-ghost btn-block mt12" data-action="qz-show">看答案</button>` : ""}
        ${shown ? `<div class="self-btns">
          <button class="btn btn-warning" data-action="qz-self-wrong">没记全</button>
          <button class="btn btn-success" data-action="qz-self-ok">答对了</button>
        </div>` : ""}
      </div>
      ${sessionFoot()}`;
  }

  function drawHtml(g) {
    const list = S.quiz.list;
    if (S.quiz.idx >= list.length || !list.length) { S.quiz.finished = true; return resultHtml(); }
    const it = list[S.quiz.idx];
    const pos = Math.max(0, S.quiz.drawOrder.indexOf(S.quiz.idx));
    return `
      <div class="q-head">
        <span class="q-count">已抽 <b>${pos + 1}</b> / ${list.length}</span>
        <span class="q-type-tag">${esc(g.title)}</span>
      </div>
      <div class="draw-card" data-action="qz-draw-flip">
        <div class="draw-code">${esc(it.n)} · ${esc(it.group)}</div>
        ${figDrawHtml(it)}
        <div class="draw-front">${fmt(it.q.replace(/^[ABC]\d+\s*/, ""))}</div>
        ${S.quiz.drawFlipped ? `<div class="draw-back">${fmtHtmlTrusted(it.a)}</div>` : `<div class="draw-hint">先自己摸 / 说一遍，点卡片看要点</div>`}
      </div>
      <div class="rec-btns">
        <button class="btn btn-warning" data-action="qz-self-wrong">没记住</button>
        <button class="btn btn-success" data-action="qz-self-ok">记住了</button>
      </div>
      <div class="rec-foot">
        <button data-action="qz-draw-next">换一张</button>
        <span>剩余 ${list.length - pos - 1}</span>
      </div>
      ${sessionFoot()}`;
  }

  function resultHtml() {
    const st = S.quiz.session;
    const acc = st.total ? Math.round((st.right / st.total) * 100) : 0;
    return `
      <div class="card result-card">
        <div class="result-score">${acc}<small>%</small></div>
        <div class="result-note">本组 ${st.total} 题 · 对 ${st.right} · 错 ${st.total - st.right}</div>
        ${st.total - st.right > 0 ? `<div class="small muted mt8">错题已自动进错题本，明天再练一遍</div>` : `<div class="small muted mt8">全对，去下一组或换一科</div>`}
        <div class="result-actions">
          <button class="btn btn-primary btn-block" data-action="qz-again">再练一遍</button>
          <button class="btn btn-ghost btn-block" data-action="qz-wrongbook">看错题本</button>
        </div>
      </div>`;
  }

  function judgeChoice(g, it, sel) {
    if (g.type === "multi") {
      return sel.slice().sort().join("") === String(it.ans || "").split("").sort().join("");
    }
    return sel[0] === it.ans;
  }

  function onQuizClick(e) {
    const t = e.target.closest("[data-action]");
    if (!t) return;
    const a = t.dataset.action;
    const g = (DATA.quiz[S.quiz.sid] || [])[S.quiz.gi];
    const it = S.quiz.list[S.quiz.idx];

    if (a === "qz-group") {
      S.quiz.gi = +t.dataset.gi; buildQuizList(); render(); return;
    }
    if (a === "qz-opt") {
      if (S.quiz.answered) return;
      const L = t.dataset.l;
      if (g.type === "multi") {
        if (S.quiz.sel.includes(L)) S.quiz.sel = S.quiz.sel.filter((x) => x !== L);
        else S.quiz.sel.push(L);
        renderQuiz(); return;
      }
      S.quiz.sel = [L];
      S.quiz.answered = true;
      const ok = judgeChoice(g, it, S.quiz.sel);
      S.quiz.session.total++; if (ok) S.quiz.session.right++;
      bumpStat(S.quiz.sid, ok);
      if (!ok) addWrong(S.quiz.sid, g.title, it, L);
      else removeWrong(S.quiz.sid + "|" + g.title + "|" + it.n + "|" + (it.q || "").slice(0, 30));
      renderQuiz(); return;
    }
    if (a === "qz-submit") {
      if (!S.quiz.sel.length) return;
      S.quiz.answered = true;
      const ok = judgeChoice(g, it, S.quiz.sel);
      S.quiz.session.total++; if (ok) S.quiz.session.right++;
      bumpStat(S.quiz.sid, ok);
      const key = S.quiz.sid + "|" + g.title + "|" + it.n + "|" + (it.q || "").slice(0, 30);
      if (!ok) addWrong(S.quiz.sid, g.title, it, S.quiz.sel.join(""));
      else removeWrong(key);
      renderQuiz(); return;
    }
    if (a === "qz-next") {
      S.quiz.idx++; S.quiz.answered = false; S.quiz.sel = [];
      renderQuiz(); return;
    }
    if (a === "qz-judge") {
      if (S.quiz.answered) return;
      const v = t.dataset.v;
      S.quiz.sel = [v];
      S.quiz.answered = true;
      const ok = v === it.ans;
      S.quiz.session.total++; if (ok) S.quiz.session.right++;
      bumpStat(S.quiz.sid, ok);
      const key = S.quiz.sid + "|" + g.title + "|" + it.n + "|" + (it.q || "").slice(0, 30);
      if (!ok) addWrong(S.quiz.sid, g.title, it, v);
      else removeWrong(key);
      renderQuiz(); return;
    }
    if (a === "qz-show") { S.quiz.answered = true; renderQuiz(); return; }
    if (a === "qz-self-ok" || a === "qz-self-wrong") {
      const ok = a === "qz-self-ok";
      S.quiz.session.total++; if (ok) S.quiz.session.right++;
      bumpStat(S.quiz.sid, ok);
      const key = S.quiz.sid + "|" + g.title + "|" + it.n + "|" + (it.q || "").slice(0, 30);
      if (!ok) addWrong(S.quiz.sid, g.title, it, null);
      else removeWrong(key);
      if (g.type === "practical") nextDraw(); else {
        S.quiz.idx++; S.quiz.answered = false;
      }
      renderQuiz(); return;
    }
    if (a === "qz-draw-flip") { S.quiz.drawFlipped = !S.quiz.drawFlipped; renderQuiz(); return; }
    if (a === "qz-draw-next") { nextDraw(); renderQuiz(); return; }
    if (a === "qz-again") { buildQuizList(); render(); return; }
    if (a === "qz-wrongbook") { go("wrong"); return; }
  }

  function nextDraw() {
    S.quiz.drawFlipped = false;
    const pos = S.quiz.drawOrder.indexOf(S.quiz.idx);
    if (pos >= 0 && pos + 1 < S.quiz.drawOrder.length) S.quiz.idx = S.quiz.drawOrder[pos + 1];
    else S.quiz.idx = S.quiz.list.length; // 触发结算
  }

  // ---------------- 错题本 ----------------
  function renderWrong() {
    setHeader({
      title: "错题本",
      sub: DB.wrong.length ? DB.wrong.length + " 道待复盘" : "还没有错题",
      badge: "错",
      color: "#e05b5b",
      right: DB.wrong.length ? `<span class="header-chip">${DB.wrong.length} 道</span>` : "",
    });

    if (!DB.wrong.length) {
      $("#page-wrong").innerHTML = `
        <div class="empty">
          <div class="big">★</div>
          <div>做错的选择题会自动出现在这里</div>
          <button class="btn btn-primary mt16" data-action="wrong-go-quiz">去刷题</button>
        </div>`;
      $("#page-wrong").onclick = (e) => {
        if (e.target.closest("[data-action='wrong-go-quiz']")) go("quiz");
      };
      return;
    }

    const bySid = {};
    DB.wrong.forEach((w) => { (bySid[w.sid] = bySid[w.sid] || []).push(w); });

    let html = `<div class="card small muted" style="line-height:1.7">
      规则：只复盘做错的、蒙对的、犹豫超过 10 秒的。第二天做一遍，第七天再做一遍，两次都对才算过。
    </div>`;

    Object.keys(bySid).forEach((sid) => {
      const s = subject(sid) || { name: sid, color: "#888" };
      html += `<div class="card"><div class="card-title">
        <span><span class="subj-dot" style="background:${s.color};display:inline-block;margin-right:6px"></span>${esc(s.name)}</span>
        <small>${bySid[sid].length} 道</small></div>`;
      bySid[sid].forEach((w) => {
        const right = w.opts && w.ans ? w.opts[w.ans] : (w.a || w.ans || "");
        html += `<div class="wrong-item">
          <div class="wrong-q">${fmt(w.q)}</div>
          <div class="wrong-meta">
            ${w.your ? `<span class="tag-your">你选 ${esc(w.your)}</span>` : ""}
            <span class="tag-right">正确 ${esc(w.ans || "见答案")}${w.opts && w.ans && w.opts[w.ans] ? " · " + esc(String(w.opts[w.ans]).slice(0, 30)) : ""}</span>
            <span class="tag-date">${esc(w.date || "")}</span>
            <div class="wrong-actions">
              <button class="btn btn-ghost btn-sm" data-action="wrong-ref" data-key="${esc(w.key)}">再看</button>
              <button class="btn btn-line btn-sm" data-action="wrong-done" data-key="${esc(w.key)}">已掌握</button>
            </div>
          </div>
          <div class="answer-box" data-ref="${esc(w.key)}">
            <div class="ab-label">参考</div>
            <div>${fmt(w.a || (w.opts && w.ans ? w.ans + ". " + w.opts[w.ans] : w.ans || ""))}</div>
          </div>
        </div>`;
      });
      html += `</div>`;
    });
    $("#page-wrong").innerHTML = html;

    $("#page-wrong").onclick = (e) => {
      const t = e.target.closest("[data-action]");
      if (!t) return;
      const a = t.dataset.action;
      if (a === "wrong-done") { removeWrong(t.dataset.key); render(); return; }
      if (a === "wrong-ref") {
        const box = document.querySelector(`.answer-box[data-ref="${CSS.escape(t.dataset.key)}"]`);
        if (box) box.classList.toggle("show");
        return;
      }
      if (a === "wrong-go-quiz") go("quiz");
    };
  }

  // ---------------- 提纲 ----------------
  function renderNote() {
    const sid = S.noteSid || S.sid;
    const s = subject(sid) || DATA.subjects[0];
    const lessonMd = (DATA.lessons || {})[sid] || "";
    const mode = S.noteMode === "outline" ? "outline" : (lessonMd ? "lesson" : "outline");
    const isLesson = mode === "lesson";
    setHeader({
      title: s.short + (isLesson ? " · 讲课" : " · 提纲"),
      sub: s.name,
      badge: s.short.slice(0, 1),
      color: s.color,
      right: `<button class="back-btn" title="返回" onclick="void 0">←</button>`,
      extra: `<div class="js-back" style="display:none"></div>`,
    });
    $("#headerRight").innerHTML = `<button class="back-btn" data-action="note-back">←</button>`;
    const md = isLesson ? lessonMd : (DATA.notes[sid] || "");
    const tabs = lessonMd
      ? `<div class="lesson-tabs">
           <button class="lesson-tab ${isLesson ? "active" : ""}" data-action="note-mode" data-mode="lesson">讲课</button>
           <button class="lesson-tab ${!isLesson ? "active" : ""}" data-action="note-mode" data-mode="outline">提纲</button>
         </div>`
      : "";
    $("#page-note").innerHTML = tabs + `<div class="note-body">${mdToHtml(md)}</div>`;
    $("#page-note").onclick = (e) => {
      const t = e.target.closest("[data-action='note-mode']");
      if (!t) return;
      S.noteMode = t.dataset.mode;
      renderNote();
      $("#appMain").scrollTop = 0;
    };
    $("#headerRight").onclick = (e) => {
      if (e.target.closest("[data-action='note-back']")) { S.page = "home"; render(); }
    };
  }

  // ---------------- 初始化 ----------------
  document.querySelectorAll(".nav-item").forEach((b) => {
    b.addEventListener("click", () => {
      const p = b.dataset.page;
      if (p === S.page) { $("#appMain").scrollTop = 0; return; }
      go(p);
    });
  });

  // 默认科目校验
  if (!subject(S.sid)) S.sid = DATA.subjects[0].id;
  if (!subject(S.quiz.sid)) S.quiz.sid = S.sid;

  render();

  if ("serviceWorker" in navigator) {
    window.addEventListener("load", () => {
      navigator.serviceWorker.register("./sw.js").catch(() => {});
    });
  }
})();