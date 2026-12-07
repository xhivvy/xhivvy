/* Page behaviour: copy buttons, sidebar (filter, highlight, phone menu)
   and the snippet search. You normally don't need to touch this file. */

/* ---------- copy buttons on code windows ---------- */
document.querySelectorAll("figure.code .copy").forEach(btn => {
  btn.addEventListener("click", () => {
    const text = btn.closest("figure.code").querySelector("pre.src").innerText;
    const done = ok => {
      btn.textContent = ok ? "Copied ✓" : "Select & copy";
      btn.classList.toggle("ok", ok);
      setTimeout(() => { btn.textContent = "Copy"; btn.classList.remove("ok"); }, 1600);
    };
    const fallback = () => {
      try {
        const ta = document.createElement("textarea");
        ta.value = text; ta.style.position = "fixed"; ta.style.opacity = "0";
        document.body.appendChild(ta); ta.select();
        const ok = document.execCommand("copy"); ta.remove(); done(ok);
      } catch (_) { done(false); }
    };
    try { navigator.clipboard.writeText(text).then(() => done(true), fallback); }
    catch (_) { fallback(); }
  });
});

/* ---------- phone menu ---------- */
(function () {
  const btn = document.querySelector(".mobilebar button");
  const scrim = document.querySelector(".scrim");
  if (!btn) return;
  const set = open => { document.body.classList.toggle("nav-open", open); btn.setAttribute("aria-expanded", open); };
  btn.addEventListener("click", () => set(!document.body.classList.contains("nav-open")));
  if (scrim) scrim.addEventListener("click", () => set(false));
  document.querySelectorAll(".sidebar a").forEach(a => a.addEventListener("click", () => set(false)));
  document.addEventListener("keydown", e => { if (e.key === "Escape") set(false); });
})();

/* ---------- sidebar: keep the current page in view ---------- */
(function () {
  const cur = document.querySelector('.sidebar [aria-current="page"]');
  const bar = document.querySelector(".sidebar");
  if (cur && bar) {
    const r = cur.getBoundingClientRect(), b = bar.getBoundingClientRect();
    if (r.bottom > b.bottom - 40) bar.scrollTop += r.top - b.top - 120;
  }
})();

/* ---------- sidebar: highlight the section you're reading ---------- */
(function () {
  const links = [...document.querySelectorAll(".sidebar ul.sub a")];
  if (!links.length || !("IntersectionObserver" in window)) return;
  const byId = Object.fromEntries(links.map(a => [a.getAttribute("href").split("#")[1], a]));
  const io = new IntersectionObserver(entries => {
    entries.forEach(en => {
      if (en.isIntersecting && byId[en.target.id]) {
        links.forEach(a => a.classList.remove("active"));
        byId[en.target.id].classList.add("active");
      }
    });
  }, { rootMargin: "-15% 0px -75% 0px" });
  document.querySelectorAll("section.s[id]").forEach(s => io.observe(s));
})();

/* ---------- sidebar: "Jump to" filter ---------- */
(function () {
  const input = document.querySelector(".jump input");
  if (!input) return;
  const groups = [...document.querySelectorAll(".side-nav .g")];
  input.addEventListener("input", () => {
    const q = input.value.trim().toLowerCase();
    groups.forEach(g => {
      const items = [...g.querySelectorAll("li")];
      let any = false;
      items.forEach(li => {
        const hit = !q || li.textContent.toLowerCase().includes(q);
        li.hidden = !hit; if (hit) any = true;
      });
      const headHit = !q || g.querySelector(".g-head").textContent.toLowerCase().includes(q);
      g.hidden = !(any || headHit);
      if (q && g.tagName === "DETAILS") g.open = true;
      if (q) g.querySelectorAll("li").forEach(li => { if (!li.hidden) { let p = li.parentElement.closest("li"); while (p) { p.hidden = false; p = p.parentElement.closest("li"); } } });
    });
  });
  input.addEventListener("keydown", e => {
    if (e.key === "Enter") { const first = document.querySelector(".side-nav li:not([hidden]) a"); if (first) first.click(); }
    if (e.key === "Escape") { input.value = ""; input.dispatchEvent(new Event("input")); input.blur(); }
  });
})();

/* ---------- snippet library: search + tag filter ---------- */
document.querySelectorAll(".lib").forEach(lib => {
  const input = lib.querySelector("input[type=search]");
  const bar = lib.querySelector(".filters");
  const snips = [...lib.querySelectorAll(".snip")];
  const empty = lib.querySelector(".empty");
  let tag = "all";
  ["all", ...new Set(snips.flatMap(s => s.dataset.tags.split(" ")))].forEach(t => {
    const b = document.createElement("button");
    b.type = "button"; b.textContent = t === "all" ? "All" : t;
    b.setAttribute("aria-pressed", t === "all");
    b.addEventListener("click", () => { tag = t; bar.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", x === b)); apply(); });
    bar.appendChild(b);
  });
  function apply() {
    const q = (input.value || "").trim().toLowerCase();
    let shown = 0;
    snips.forEach(s => {
      const ok = (tag === "all" || s.dataset.tags.split(" ").includes(tag)) && (!q || s.innerText.toLowerCase().includes(q));
      s.hidden = !ok; if (ok) shown++;
    });
    if (empty) { empty.hidden = shown > 0; empty.textContent = `Nothing matches "${q}".`; }
  }
  input.addEventListener("input", apply);
});

/* "/" focuses the sidebar's Jump box */
document.addEventListener("keydown", e => {
  const box = document.querySelector(".jump input");
  if (e.key === "/" && box && !/input|textarea/i.test(document.activeElement.tagName)) { e.preventDefault(); box.focus(); }
});

/* ---------- syntax highlighting ---------- */
try { if (window.Prism) Prism.highlightAll(); } catch (_) {}
