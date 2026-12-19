const $ = (s, r = document) => r.querySelector(s);
const el = (t, a = {}, ...k) => { const e = document.createElement(t); for (const [n, v] of Object.entries(a)) n === 'class' ? e.className = v : n === 'html' ? e.innerHTML = v : n.startsWith('on') ? e.addEventListener(n.slice(2), v) : e.setAttribute(n, v); e.append(...k.flat().filter(x => x != null)); return e; };
const key = () => localStorage.getItem('ladybug_key') || '';
const ICONS = { 'Ntandomods Quotes': ['💬', '#8a5cf6', '#3b1d8a'], 'Ntandomods Anime': ['🎌', '#ec4899', '#7a1d4f'], 'Ntandomods Watch': ['🎬', '#0ea5e9', '#0b4a6f'], 'DStv': ['📺', '#F03A27', '#6e1109'], 'Images': ['🖼️', '#22c55e', '#14532d'], 'AI': ['🤖', '#14b8a6', '#0b4f48'], 'Cards': ['🪪', '#f59e0b', '#7a4a05'], 'More': ['🧰', '#64748b', '#1e293b'], 'Anime': ['🎌', '#ec4899', '#7a1d4f'], 'Music': ['🎵', '#a855f7', '#4c1d95'], 'Business': ['💼', '#10b981', '#064e3b'] };
const ico = g => ICONS[g] || ['📁', '#78716c', '#292524'];
const DESKTOP = ['DStv', 'Images', 'AI', 'Cards', 'Business'];
let TOOLS = [], z = 10, n = 0; const wins = new Map();

/* ---- windows ---- */
function focusWin(w) { wins.forEach(x => { x.el.classList.remove('focus'); x.task.classList.remove('on'); }); if (!w) return; w.el.style.zIndex = ++z; w.el.classList.add('focus'); w.task.classList.add('on'); w.el.classList.remove('min'); w.task.classList.remove('mn'); }
function openWin(id, title, content, o = {}) {
  if (wins.has(id)) { focusWin(wins.get(id)); return wins.get(id); }
  const W = Math.min(o.w || 760, innerWidth - 20), H = Math.min(o.h || 520, innerHeight - 80), off = (n++ % 8) * 28;
  const w = el('section', { class: 'win', style: `left:${Math.max(8, 70 + off)}px;top:${Math.max(8, 30 + off)}px;width:${W}px;height:${H}px` });
  const bar = el('div', { class: 'tbar' }, el('span', { class: 't' }, title),
    el('button', { title: 'Minimise', onclick: () => min() }, '–'), el('button', { title: 'Maximise', onclick: () => w.classList.toggle('max') }, '▢'), el('button', { class: 'x', title: 'Close', onclick: () => close() }, '✕'));
  const body = el('div', { class: 'body' }); body.append(content); w.append(bar, body); $('#wins').append(w);
  const task = el('button', { class: 'task', onclick: () => (w.classList.contains('min') || !w.classList.contains('focus')) ? focusWin(rec) : min() }, title); $('#tasks').append(task);
  const rec = { el: w, task }; wins.set(id, rec);
  const min = () => { w.classList.add('min'); task.classList.add('mn'); task.classList.remove('on'); w.classList.remove('focus'); };
  const close = () => { w.remove(); task.remove(); wins.delete(id); };
  w.addEventListener('pointerdown', () => focusWin(rec)); bar.addEventListener('dblclick', e => { if (e.target === bar || e.target.classList.contains('t')) w.classList.toggle('max'); });
  bar.addEventListener('pointerdown', e => {  // drag
    if (e.target.tagName === 'BUTTON' || w.classList.contains('max')) return;
    const sx = e.clientX - w.offsetLeft, sy = e.clientY - w.offsetTop; w.classList.add('drag'); bar.setPointerCapture(e.pointerId);
    const mv = ev => { w.style.left = Math.min(Math.max(ev.clientX - sx, -W + 80), innerWidth - 80) + 'px'; w.style.top = Math.min(Math.max(ev.clientY - sy, 0), innerHeight - 90) + 'px'; };
    const up = ev => { w.classList.remove('drag'); bar.removeEventListener('pointermove', mv); bar.removeEventListener('pointerup', up);
      const h = innerHeight - 46, x = ev.clientX;  // snap to edges
      if (ev.clientY <= 4) w.classList.add('max'); else if (x <= 4) Object.assign(w.style, { left: '0px', top: '0px', width: innerWidth / 2 + 'px', height: h + 'px' }); else if (x >= innerWidth - 5) Object.assign(w.style, { left: innerWidth / 2 + 'px', top: '0px', width: innerWidth / 2 + 'px', height: h + 'px' }); };
    bar.addEventListener('pointermove', mv); bar.addEventListener('pointerup', up);
  });
  focusWin(rec); return rec;
}
function openTool(t) {
  const f = el('iframe', { src: '/ui/index.html#' + t.id, title: t.name });
  f.addEventListener('load', () => { try { const d = f.contentDocument; const s = d.createElement('style'); s.textContent = '.top,#nav,.navtoggle{display:none!important}.shell{display:block!important}main{margin:0!important;max-width:none!important;width:100%!important}'; d.head.append(s); } catch {} });
  openWin('t:' + t.id, `${ico(t.g)[0]} ${t.name}`, f, { w: 820, h: 560 });
}
function openFolder(g) {
  const tools = TOOLS.filter(t => t.g === g);
  const box = el('div', { class: 'note' }, el('h2', {}, `${ico(g)[0]} ${g}`), el('p', {}, `${tools.length} apps`),
    el('div', { style: 'display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px' }, tools.map(t => el('button', { class: 'icon', style: 'border-color:#3a2f27', onclick: () => openTool(t) }, el('span', { class: 'ico', style: `--c1:${ico(g)[1]};--c2:${ico(g)[2]}` }, ico(g)[0]), t.name))));
  openWin('g:' + g, `${ico(g)[0]} ${g}`, box, { w: 560, h: 420 });
}

/* ---- built-in apps ---- */
function terminal() {
  const out = el('pre', {}), inp = el('input', { autocomplete: 'off', spellcheck: 'false', autofocus: '' });
  const hist = []; let hi = 0;
  const print = (t, c) => { out.append(el('span', { class: c || '' }, t + '\n')); out.scrollTop = out.scrollHeight; };
  print('LadybugOS terminal. Type "help".', 'c-a');
  const run = async line => {
    const [cmd, ...a] = line.trim().split(/\s+/); const arg = a.join(' ');
    const call = async p => { try { const r = await fetch(p, { headers: { 'X-API-Key': key() } }); const ct = r.headers.get('content-type') || ''; const t = ct.includes('json') ? JSON.stringify(await r.json(), null, 2) : await r.text(); print(t.slice(0, 6000) + (t.length > 6000 ? '\n... (truncated)' : ''), r.ok ? '' : 'c-r'); } catch (e) { print(String(e), 'c-r'); } };
    const e = encodeURIComponent;
    switch (cmd) {
      case '': return;
      case 'help': return print('help  clear  date  whoami\nget /v1/...            raw GET request\nquote [word]           random Ntandomods quote\ngif <action>           anime GIF (hug, pat, dance...)\nzim                    anime airing today (Harare time)\nshow <name>            search a TV show\nmovie <name>           search a film\ndstv                   DStv free channels\nzbc                    ZBC TV / News\ntest                   run the API test (plays the test video)\nfree [country]         free live channels (default ZA)\napps                   list every app\nopen <app name>        open an app\nkey <your-key>         save your API key', 'c-g');
      case 'clear': out.textContent = ''; return;
      case 'date': return print(new Date().toLocaleString('en-ZW', { timeZone: 'Africa/Harare' }) + ' CAT');
      case 'whoami': return print(key() ? 'api key set (' + key().slice(0, 4) + '...)' : 'guest, no API key');
      case 'get': return call(arg);
      case 'quote': return call('/v1/ntandomods/quotes/random' + (arg ? '?q=' + e(arg) : ''));
      case 'gif': return call('/v1/ntandomods/gifs?action=' + e(arg || 'hug'));
      case 'zim': return call('/v1/ntandomods/zim/today?limit=10');
      case 'show': return call('/v1/ntandomods/watch/shows/search?limit=3&q=' + e(arg));
      case 'movie': return call('/v1/ntandomods/watch/movies/search?limit=3&q=' + e(arg));
      case 'test': return fetch('/v1/test/video?format=json', { headers: { 'X-API-Key': key() } }).then(r => r.json()).then(d => { print(JSON.stringify(d, null, 2), d.ok ? 'c-g' : 'c-r'); if (d.ok) BUILTIN.find(b => b[0] === 'API Test')?.[4](); });
      case 'dstv': return call('/v1/dstv/channels');
      case 'zbc': return call('/v1/dstv/zbc');
      case 'free': return call('/v1/dstv/free?streams=false&limit=30&country=' + e(arg || 'ZA'));
      case 'apps': return print(TOOLS.map(t => `${t.g} / ${t.name}`).join('\n'));
      case 'open': { const t = TOOLS.find(t => t.name.toLowerCase().includes(arg.toLowerCase()) || t.id === arg); return t ? (openTool(t), print('opened ' + t.name, 'c-g')) : print('no such app', 'c-r'); }
      case 'key': if (!arg) return print('usage: key <your-key>', 'c-r'); localStorage.setItem('ladybug_key', arg); checkKey(); return print('key saved', 'c-g');
      default: print(`${cmd}: command not found`, 'c-r');
    }
  };
  const f = el('form', {}, el('span', {}, '$'), inp);
  f.addEventListener('submit', e => { e.preventDefault(); const v = inp.value; inp.value = ''; if (v.trim()) { hist.push(v); hi = hist.length; } print('$ ' + v, 'c-a'); run(v); });
  inp.addEventListener('keydown', e => { if (e.key === 'ArrowUp' && hi > 0) inp.value = hist[--hi]; if (e.key === 'ArrowDown') inp.value = hist[++hi] || ''; });
  const t = el('div', { class: 'term', onclick: () => inp.focus() }, out, f); setTimeout(() => inp.focus(), 50); return t;
}
function settings() {
  const i = el('input', { value: key(), placeholder: 'Paste your API key', autocomplete: 'off' });
  const m = el('p', {}); const b = el('button', { onclick: () => { localStorage.setItem('ladybug_key', i.value.trim()); m.textContent = 'Saved.'; checkKey(); } }, 'Save key');
  return el('div', { class: 'note' }, el('h2', {}, 'Settings'), el('p', {}, 'Your API key is stored only in this browser and shared with every app window.'), i, b, m);
}
const about = () => el('div', { class: 'note' }, el('h2', {}, 'About LadybugOS'), el('p', {}, 'Micro desktop for the Ladybug API. Every app is a live tool from the console. Drag windows, double-click a title bar to maximise, press ', el('code', {}, 'Ctrl+Space'), ' for the Start menu.'), el('p', {}, 'Made by Ntandomods, Zimbabwe.'));
const BUILTIN = [
  ['Terminal', '⌨️', '#334155', '#0f172a', () => openWin('term', '⌨️ Terminal', terminal(), { w: 640, h: 420 })],
  ['Settings', '⚙️', '#78716c', '#292524', () => openWin('set', '⚙️ Settings', settings(), { w: 460, h: 300 })],
  ['Full console', '🐞', '#F03A27', '#6e1109', () => { location.href = '/ui/index.html'; }],
  ['About', 'ℹ️', '#3b82f6', '#1e3a8a', () => openWin('about', 'ℹ️ About', about(), { w: 420, h: 260 })],
];

/* ---- desktop, start menu, tray ---- */
function icon(label, glyph, c1, c2, fn) { return el('button', { class: 'icon', onclick: fn, ondblclick: fn }, el('span', { class: 'ico', style: `--c1:${c1};--c2:${c2}` }, glyph), label); }
function buildDesktop() {
  const box = $('#icons'); box.textContent = '';
  BUILTIN.forEach(([l, g, a, b, f]) => box.append(icon(l, g, a, b, f)));
  DESKTOP.filter(g => TOOLS.some(t => t.g === g)).forEach(g => box.append(icon(g.replace('Ntandomods ', ''), ico(g)[0], ico(g)[1], ico(g)[2], () => openFolder(g))));
}
let sel = 0;
function buildMenu(q = '') {
  const list = $('#mlist'); list.textContent = ''; q = q.toLowerCase();
  const items = []; const add = (h, name, fn) => { if (!q || name.toLowerCase().includes(q) || h.toLowerCase().includes(q)) items.push([h, name, fn]); };
  BUILTIN.forEach(([l, g, , , f]) => add('System', `${g} ${l}`, f));
  TOOLS.forEach(t => add(t.g, `${ico(t.g)[0]} ${t.name}`, () => openTool(t)));
  let last = ''; items.forEach(([h, name, fn]) => { if (h !== last) { list.append(el('h4', {}, h)); last = h; } list.append(el('button', { onclick: () => { toggleMenu(false); fn(); } }, name)); });
  sel = 0; list.querySelector('button')?.classList.add('sel');
}
function toggleMenu(on) { const m = $('#menu'); on = on ?? m.hidden; m.hidden = !on; $('#start').classList.toggle('on', on); if (on) { $('#msearch').value = ''; buildMenu(); $('#msearch').focus(); } }
async function checkKey() {
  const s = $('#keystat'); if (!key()) { s.textContent = 'no key'; s.className = 'bad'; return; }
  try { const r = await fetch('/v1/ntandomods/quotes/daily', { headers: { 'X-API-Key': key() } }); s.textContent = r.ok ? 'key ok' : 'key rejected'; s.className = r.ok ? 'ok' : 'bad'; } catch { s.textContent = 'offline'; s.className = 'bad'; }
}
function clock() { $('#clock').textContent = new Date().toLocaleTimeString('en-GB', { timeZone: 'Africa/Harare', hour: '2-digit', minute: '2-digit' }) + ' CAT'; }

async function loadTools() {
  try {
    const src = await (await fetch('/ui/app.js')).text(); const seen = new Set();
    for (const m of src.matchAll(/\{ g: '([^']+)', id: '([^']+)', name: '([^']+)'/g)) if (!seen.has(m[2])) { seen.add(m[2]); TOOLS.push({ g: m[1], id: m[2], name: m[3].replace(/\\'/g, "'") }); }
  } catch {}
}
$('#start').addEventListener('click', e => { e.stopPropagation(); toggleMenu(); });
$('#msearch').addEventListener('input', e => buildMenu(e.target.value));
$('#msearch').addEventListener('keydown', e => {
  const b = [...$('#mlist').querySelectorAll('button')]; if (!b.length) return;
  if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); b[sel]?.classList.remove('sel'); sel = (sel + (e.key === 'ArrowDown' ? 1 : -1) + b.length) % b.length; b[sel].classList.add('sel'); b[sel].scrollIntoView({ block: 'nearest' }); }
  if (e.key === 'Enter') b[sel].click(); if (e.key === 'Escape') toggleMenu(false);
});
document.addEventListener('pointerdown', e => { if (!e.target.closest('#menu,#start')) toggleMenu(false); });
document.addEventListener('keydown', e => { if (e.ctrlKey && e.code === 'Space') { e.preventDefault(); toggleMenu(); } });
$('#mkey').onclick = () => { toggleMenu(false); BUILTIN[1][4](); };
$('#mfull').onclick = () => { location.href = '/ui/index.html'; };
$('#mlock').onclick = () => location.reload();
(async () => { await loadTools(); buildDesktop(); clock(); setInterval(clock, 15000); checkKey(); setTimeout(() => $('#boot').classList.add('off'), 1500); })();
