/* LadybugOS v2 apps: Quotes, GIF Studio, TV Guide, Anime Today, Notes, Calculator, wallpapers, widget, right-click menu. Loaded after os.js. */
const jget = async p => { const r = await fetch(p, { headers: { 'X-API-Key': key() } }); const d = await r.json().catch(() => ({})); if (!r.ok) throw new Error(d.detail || r.status); return d; };
const toast = m => { let t = $('#toast'); if (!t) { t = el('div', { id: 'toast' }); document.body.append(t); } t.textContent = m; t.classList.add('on'); clearTimeout(t._t); t._t = setTimeout(() => t.classList.remove('on'), 1800); };
const copy = (t, m = 'Copied') => navigator.clipboard.writeText(t).then(() => toast(m));
const err = e => el('p', { style: 'color:#ff7a68' }, `${e.message}. ${key() ? '' : 'Add your API key in Settings.'}`);
const ESC = s => String(s ?? '');

/* Quotes */
function quotesApp() {
  const pane = el('div', { class: 'pane' }), q = el('input', { placeholder: 'word or author', style: 'flex:1' });
  const card = x => el('div', { class: 'qcard' }, el('p', {}, `\u201c${x.quote}\u201d`), el('small', {}, x.author), el('div', { class: 'row' }, el('button', { class: 'btn alt', onclick: () => copy(`"${x.quote}" - ${x.author}`) }, 'Copy'), el('button', { class: 'btn alt', onclick: () => open1(`https://wa.me/?text=${encodeURIComponent(`"${x.quote}" - ${x.author}`)}`) }, 'WhatsApp')));
  const show = async p => { pane.textContent = 'Loading...'; try { const d = await jget(p); const l = d.quotes || [d]; pane.textContent = ''; l.forEach(x => pane.append(card(x))); if (!l.length) pane.textContent = 'No quotes found.'; } catch (e) { pane.textContent = ''; pane.append(err(e)); } };
  const s = e => { e?.preventDefault(); show('/v1/ntandomods/quotes/random?count=5' + (q.value ? '&q=' + encodeURIComponent(q.value) : '')); };
  const f = el('form', { class: 'tools', onsubmit: s }, q, el('button', {}, 'Random 5'), el('button', { type: 'button', class: 'alt', onclick: () => show('/v1/ntandomods/quotes/daily') }, 'Quote of the day'));
  setTimeout(() => show('/v1/ntandomods/quotes/daily'), 0); return el('div', { class: 'app' }, f, pane);
}
const open1 = u => window.open(u, '_blank', 'noopener');

/* GIF Studio */
function gifApp() {
  const sel = el('select', {}, ...['hug', 'pat', 'kiss', 'dance', 'laugh', 'cry', 'wave', 'highfive', 'slap', 'poke', 'smug', 'sleep', 'blush', 'happy', 'wink', 'yeet'].map(a => el('option', {}, a)));
  const pane = el('div', { class: 'pane' });
  const go = async () => { pane.textContent = 'Loading...'; try { const d = await jget(`/v1/ntandomods/gifs?action=${sel.value}&count=9`); pane.textContent = ''; pane.append(el('div', { class: 'gifs' }, d.gifs.map(g => el('figure', { title: 'Click to copy link', onclick: () => copy(g.url, 'GIF link copied') }, el('img', { src: g.url, loading: 'lazy', alt: sel.value }), el('figcaption', {}, g.anime || sel.value))))); } catch (e) { pane.textContent = ''; pane.append(err(e)); } };
  sel.onchange = go; setTimeout(go, 0);
  return el('div', { class: 'app' }, el('div', { class: 'tools' }, sel, el('button', { onclick: go }, 'More GIFs'), el('span', { style: 'color:var(--ink2);font-size:12px' }, 'Click a GIF to copy its link')), pane);
}

/* Anime Today (Harare time) */
function animeApp() {
  const pane = el('div', { class: 'pane' }); const mood = el('select', {}, ...['hype', 'chill', 'funny', 'emotional', 'romance', 'dark', 'classic', 'starter', 'sports'].map(m => el('option', {}, m)));
  const rows = l => el('div', { class: 'lst' }, l.map(a => el('div', { class: 'row2' }, a.cover ? el('img', { src: a.cover, alt: '' }) : null, el('div', { class: 'nm' }, ESC(a.title), el('small', {}, a.harare_time ? `Ep ${a.episode} · ${a.harare_time}` : `${a.year || ''} · ${a.score ? a.score + '/100' : ''} · ${(a.genres || []).slice(0, 3).join(', ')}`)), a.url ? el('a', { href: a.url, target: '_blank', rel: 'noopener' }, 'Open') : null)));
  const load = async (p, k = 'results') => { pane.textContent = 'Loading...'; try { const d = await jget(p); pane.textContent = ''; pane.append(rows(d[k])); } catch (e) { pane.textContent = ''; pane.append(err(e)); } };
  const tools = el('div', { class: 'tools' }, el('button', { onclick: () => load('/v1/ntandomods/zim/today?limit=30') }, 'Airing today'), el('button', { class: 'alt', onclick: () => load('/v1/ntandomods/zim/airing?days=7&limit=30') }, 'Next 7 days'), mood, el('button', { class: 'alt', onclick: () => load('/v1/ntandomods/zim/picks?mood=' + mood.value) }, 'Picks'));
  setTimeout(() => load('/v1/ntandomods/zim/today?limit=30'), 0); return el('div', { class: 'app' }, tools, pane);
}

/* TV Guide + free channel player */
function tvApp() {
  const pane = el('div', { class: 'pane' }), vid = el('video', { class: 'player', controls: '', playsinline: '', hidden: '' }), msg = el('p', { style: 'color:var(--ink2);font-size:12px;margin:6px 0' });
  const cc = el('input', { value: 'ZA', size: '3', maxlength: '2', style: 'text-transform:uppercase;width:52px' });
  let hls; const play = async url => {
    vid.hidden = false; msg.textContent = 'Starting stream... if it stays black the channel is offline or blocks browsers; use Open.';
    const start = () => { if (hls) hls.destroy(); if (vid.canPlayType('application/vnd.apple.mpegurl')) { vid.src = url; vid.play().catch(() => {}); } else if (window.Hls?.isSupported()) { hls = new Hls(); hls.loadSource(url); hls.attachMedia(vid); vid.play().catch(() => {}); } else msg.textContent = 'HLS not supported here, use Open.'; };
    if (!window.Hls && !vid.canPlayType('application/vnd.apple.mpegurl')) { await new Promise(r => { const s = el('script', { src: 'https://cdn.jsdelivr.net/npm/hls.js@1' }); s.onload = s.onerror = r; document.head.append(s); }); } start();
  };
  const row = (num, name, sub, streams, link) => el('div', { class: 'row2' }, el('span', { class: 'num' }, num ?? 'TV'), el('div', { class: 'nm' }, name, el('small', {}, sub)),
    streams?.length ? [el('span', { class: 'badge live' }, 'STREAM'), el('button', { onclick: () => play(streams[0].url) }, 'Play'), el('a', { href: streams[0].url, onclick: e => { e.preventDefault(); copy(streams[0].url, 'Stream link copied'); } }, 'Copy')] : (link ? el('a', { href: link, target: '_blank', rel: 'noopener' }, 'Watch on site') : el('span', { class: 'badge' }, 'no stream')));
  const dstv = async () => { pane.textContent = 'Loading...'; try { const d = await jget('/v1/dstv/channels?streams=true'); pane.textContent = ''; pane.append(el('div', { class: 'lst' }, d.channels.map(c => row(c.number ?? 'ZW', c.name, `${c.category} · ${c.country}${c.number_verified === false ? ' · number unverified' : ''}`, Array.isArray(c.streams) ? c.streams : [], c.watch_url)))); } catch (e) { pane.textContent = ''; pane.append(err(e)); } };
  const free = async () => { pane.textContent = 'Loading...'; try { const d = await jget('/v1/dstv/free?limit=100&country=' + (cc.value || 'ZA')); pane.textContent = ''; pane.append(el('div', { class: 'lst' }, d.channels.map(c => row(null, c.name, (c.categories || []).join(', ') || c.country, c.streams, c.website)))); if (!d.channels.length) pane.textContent = 'No free channels for that country.'; } catch (e) { pane.textContent = ''; pane.append(err(e)); } };
  const now = async () => { pane.textContent = 'Loading...'; try { const d = await jget('/v1/ntandomods/watch/live/now?limit=40&country=' + (cc.value || 'US')); pane.textContent = ''; pane.append(el('div', { class: 'lst' }, d.results.map(e => el('div', { class: 'row2' }, e.show.poster ? el('img', { src: e.show.poster, alt: '' }) : null, el('div', { class: 'nm' }, e.show.name, el('small', {}, `${e.show.network || ''} · S${e.season}E${e.number} ${e.name || ''} · ends in ${e.ends_in_min} min`)), el('span', { class: 'badge live' }, 'ON AIR'))))); if (!d.results.length) pane.textContent = 'Nothing on air for that country right now.'; } catch (e) { pane.textContent = ''; pane.append(err(e)); } };
  const tools = el('div', { class: 'tools' }, el('button', { onclick: dstv }, 'DStv free'), el('button', { class: 'alt', onclick: free }, 'Free live'), el('button', { class: 'alt', onclick: now }, 'On air now'), el('span', {}, 'Country'), cc);
  setTimeout(dstv, 0); return el('div', { class: 'app' }, tools, vid, msg, pane);
}

/* Movies & shows */
function watchApp() {
  const q = el('input', { placeholder: 'Search a show or film', style: 'flex:1' }), pane = el('div', { class: 'pane' });
  const go = async e => { e.preventDefault(); if (!q.value.trim()) return; pane.textContent = 'Searching...'; try { const [s, m] = await Promise.all([jget('/v1/ntandomods/watch/shows/search?limit=6&q=' + encodeURIComponent(q.value)), jget('/v1/ntandomods/watch/movies/search?limit=5&q=' + encodeURIComponent(q.value)).catch(() => ({ results: [] }))]); pane.textContent = '';
    pane.append(el('h4', { style: 'margin:4px 0 8px;color:var(--ink2)' }, 'TV SHOWS'), el('div', { class: 'lst' }, s.results.map(x => el('div', { class: 'row2' }, x.poster ? el('img', { src: x.poster, alt: '' }) : null, el('div', { class: 'nm' }, x.name, el('small', {}, `${(x.premiered || '').slice(0, 4)} · ${x.network || ''} · ${x.status || ''}${x.rating ? ' · ★ ' + x.rating : ''}`), el('small', {}, ESC(x.summary).slice(0, 140))), x.url ? el('a', { href: x.url, target: '_blank', rel: 'noopener' }, 'Open') : null))),
      el('h4', { style: 'margin:14px 0 8px;color:var(--ink2)' }, 'FILMS'), el('div', { class: 'lst' }, m.results.map(x => el('div', { class: 'row2' }, x.poster ? el('img', { src: x.poster, alt: '' }) : null, el('div', { class: 'nm' }, x.title, el('small', {}, ESC(x.summary).slice(0, 160))), x.url ? el('a', { href: x.url, target: '_blank', rel: 'noopener' }, 'Open') : null)))); } catch (er) { pane.textContent = ''; pane.append(err(er)); } };
  return el('div', { class: 'app' }, el('form', { class: 'tools', onsubmit: go }, q, el('button', {}, 'Search')), pane);
}

/* Notes (saved in this browser) */
function notesApp() {
  let notes = JSON.parse(localStorage.getItem('lbos_notes') || '[{"t":"Welcome","b":"Notes are saved in this browser."}]'), cur = 0;
  const side = el('aside', {}), ta = el('textarea', { placeholder: 'Write something...' });
  const save = () => localStorage.setItem('lbos_notes', JSON.stringify(notes));
  const draw = () => { side.textContent = ''; side.append(el('button', { class: 'btn', style: 'width:100%;margin-bottom:6px', onclick: () => { notes.unshift({ t: 'New note', b: '' }); cur = 0; save(); draw(); ta.focus(); } }, '+ New'));
    notes.forEach((n, i) => side.append(el('button', { class: i === cur ? 'on' : '', onclick: () => { cur = i; draw(); } }, n.t || 'Untitled'))); side.append(el('button', { style: 'color:#ff7a68', onclick: () => { if (notes.length > 1) { notes.splice(cur, 1); cur = 0; save(); draw(); } } }, 'Delete note')); ta.value = notes[cur].b; };
  ta.addEventListener('input', () => { notes[cur].b = ta.value; notes[cur].t = ta.value.split('\n')[0].slice(0, 28) || 'Untitled'; save(); side.querySelectorAll('button')[cur + 1].textContent = notes[cur].t; });
  draw(); return el('div', { class: 'notes' }, side, ta);
}

/* Calculator */
function calcApp() {
  let expr = ''; const out = el('output', {}, '0'); const upd = () => out.textContent = expr || '0';
  const keys = ['C', '(', ')', '/', '7', '8', '9', '*', '4', '5', '6', '-', '1', '2', '3', '+', '0', '.', '⌫', '='];
  const press = k => { if (k === 'C') expr = ''; else if (k === '⌫') expr = expr.slice(0, -1); else if (k === '=') { try { if (/^[\d+\-*/().\s]+$/.test(expr)) expr = String(Function('"use strict";return (' + expr + ')')()); else throw 0; } catch { expr = 'Error'; setTimeout(() => { expr = ''; upd(); }, 900); } } else expr = (expr === 'Error' ? '' : expr) + k; upd(); };
  const c = el('div', { class: 'calc' }, out, keys.map(k => el('button', { class: k === '=' ? 'eq' : '/*-+'.includes(k) ? 'op' : '', onclick: () => press(k) }, k)));
  c.tabIndex = 0; c.addEventListener('keydown', e => { if (/^[\d+\-*/().]$/.test(e.key)) press(e.key); else if (e.key === 'Enter') press('='); else if (e.key === 'Backspace') press('⌫'); }); return c;
}

/* Wallpapers + settings extension */
const WPS = { ember: 'linear-gradient(135deg,#F03A27,#2a0e08)', ocean: 'linear-gradient(135deg,#0ea5e9,#06141f)', forest: 'linear-gradient(135deg,#22c55e,#07140c)', violet: 'linear-gradient(135deg,#a855f7,#120a1f)', zim: 'linear-gradient(180deg,#006400 0 20%,#ffd200 20% 40%,#d40000 40% 60%,#000 60% 80%,#006400 80%)' };
const setWp = n => { document.body.dataset.wp = n; localStorage.setItem('lbos_wp', n); };
setWp(localStorage.getItem('lbos_wp') || 'ember');
function wallpapers() {
  const box = el('div', { class: 'note' }, el('h2', {}, 'Wallpaper'), el('p', {}, 'Pick a look for your desktop. Saved in this browser.'), el('div', { class: 'wps' }, Object.entries(WPS).map(([n, bg]) => el('button', { class: document.body.dataset.wp === n ? 'on' : '', style: `background:${bg}`, onclick: e => { setWp(n); box.querySelectorAll('.wps button').forEach(b => b.classList.remove('on')); e.target.classList.add('on'); } }, n))));
  return box;
}

/* API Test: runs a real authenticated call and plays the video the API sends back */
function testApp() {
  const vid = el('video', { controls: '', playsinline: '', style: 'width:100%;background:#000;border-radius:10px;aspect-ratio:16/9', hidden: '' }), st = el('p', { style: 'margin:10px 0;font-family:var(--mono);font-size:13px' }, 'Press Run test.');
  const run = async () => { st.textContent = 'Testing...'; vid.hidden = true; const t0 = performance.now();
    try { const r = await fetch('/v1/test/video', { headers: { 'X-API-Key': key() } }); if (!r.ok) throw new Error((await r.json().catch(() => ({}))).detail || r.status); const b = await r.blob(); vid.src = URL.createObjectURL(b); vid.hidden = false; vid.play().catch(() => {}); st.style.color = '#6fd49a'; st.textContent = `PASSED  ${r.status}  ${Math.round(performance.now() - t0)} ms  ${(b.size / 1024).toFixed(0)} KB mp4`; }
    catch (e) { st.style.color = '#ff7a68'; st.textContent = 'FAILED: ' + e.message + (key() ? '' : ' (add your API key in Settings)'); } };
  setTimeout(run, 0); return el('div', { class: 'note' }, el('h2', {}, 'API Test'), el('p', {}, 'Calls ', el('code', {}, 'GET /v1/test/video'), ' with your key. If it works, the API sends back a short video.'), vid, st, el('button', { onclick: run }, 'Run test again'));
}

/* API Status: pings every new endpoint and shows latency */
function statusApp() {
  const T = [['Health', '/health'], ['Test video', '/v1/test/video?format=json'], ['Quotes', '/v1/ntandomods/quotes/daily'], ['Anime GIFs', '/v1/ntandomods/gifs?action=hug'], ['Zim Anime', '/v1/ntandomods/zim/today?limit=1'], ['TV shows', '/v1/ntandomods/watch/shows/search?q=lucifer&limit=1'], ['Movies', '/v1/ntandomods/watch/movies/search?q=inception&limit=1'], ['On air now', '/v1/ntandomods/watch/live/now?limit=1'], ['DStv channels', '/v1/dstv/channels'], ['ZBC', '/v1/dstv/zbc'], ['Free ZA streams', '/v1/dstv/free?limit=1&streams=false']];
  const tb = el('tbody', {}), sum = el('p', { style: 'margin:8px 0;color:var(--ink2)' });
  const run = async () => { tb.textContent = ''; let ok = 0; await Promise.all(T.map(async ([n, p], i) => { const tr = el('tr', {}, el('td', {}, n), el('td', { class: 'bad' }, '...'), el('td', {}, '')); tb.append(tr); const t0 = performance.now();
    try { const r = await fetch(p, { headers: { 'X-API-Key': key() } }); const g = r.ok; if (g) ok++; tr.children[1].className = g ? 'ok' : 'bad'; tr.children[1].textContent = g ? 'OK ' + r.status : 'FAIL ' + r.status; } catch { tr.children[1].textContent = 'OFFLINE'; } tr.children[2].textContent = Math.round(performance.now() - t0) + ' ms'; })); sum.textContent = `${ok} of ${T.length} endpoints healthy`; };
  setTimeout(run, 0); return el('div', { class: 'note' }, el('h2', {}, 'API Status'), sum, el('table', { class: 'stat' }, tb), el('button', { onclick: run }, 'Check again'));
}

/* Register apps (BUILTIN is declared in os.js) */
const NEW_APPS = [
  ['Quotes', '💬', '#8a5cf6', '#3b1d8a', () => openWin('quotes', '💬 Quotes', quotesApp(), { w: 520, h: 520 })],
  ['GIF Studio', '🎞️', '#ec4899', '#7a1d4f', () => openWin('gifs', '🎞️ GIF Studio', gifApp(), { w: 640, h: 540 })],
  ['Anime Today', '🎌', '#f43f5e', '#6b1130', () => openWin('anime', '🎌 Anime Today (Harare)', animeApp(), { w: 600, h: 520 })],
  ['TV Guide', '📺', '#F03A27', '#6e1109', () => openWin('tv', '📺 TV Guide and Free Channels', tvApp(), { w: 700, h: 600 })],
  ['Movies', '🎬', '#0ea5e9', '#0b4a6f', () => openWin('watch', '🎬 Movies and Shows', watchApp(), { w: 640, h: 540 })],
  ['Notes', '📝', '#eab308', '#713f12', () => openWin('notes', '📝 Notes', notesApp(), { w: 560, h: 380 })],
  ['Calculator', '🧮', '#14b8a6', '#134e4a', () => openWin('calc', '🧮 Calculator', calcApp(), { w: 300, h: 400 })],
  ['API Test', '✅', '#22c55e', '#14532d', () => openWin('apitest', '✅ API Test', testApp(), { w: 520, h: 440 })],
  ['API Status', '📡', '#06b6d4', '#164e63', () => openWin('status', '📡 API Status', statusApp(), { w: 520, h: 470 })],
  ['Wallpaper', '🎨', '#f59e0b', '#7a4a05', () => openWin('wp', '🎨 Wallpaper', wallpapers(), { w: 460, h: 300 })],
];
BUILTIN.unshift(...NEW_APPS);
// the desktop was built before? rebuild when ready
const _rb = () => { if (typeof buildDesktop === 'function' && TOOLS.length) buildDesktop(); };
setTimeout(_rb, 1600);

/* Desktop widget: clock, date, quote of the day */
const wd = el('div', { id: 'widget' }, el('div', { class: 'tm', id: 'wtm' }), el('div', { class: 'dt', id: 'wdt' }), el('q', { id: 'wq' }, 'Loading quote...'), el('small', { id: 'wa' }));
$('#desktop').append(wd);
const tick = () => { const d = new Date(); $('#wtm').textContent = d.toLocaleTimeString('en-GB', { timeZone: 'Africa/Harare', hour: '2-digit', minute: '2-digit' }); $('#wdt').textContent = d.toLocaleDateString('en-GB', { timeZone: 'Africa/Harare', weekday: 'long', day: 'numeric', month: 'long' }) + ' · Harare'; };
tick(); setInterval(tick, 15000);
jget('/v1/ntandomods/quotes/daily').then(d => { $('#wq').textContent = `\u201c${d.quote}\u201d`; $('#wa').textContent = d.author; }).catch(() => { $('#wq').textContent = 'Add your API key in Settings to see the quote of the day.'; });

/* Right-click menu */
const ctx = el('div', { id: 'ctx', hidden: '' }); document.body.append(ctx);
$('#desktop').addEventListener('contextmenu', e => {
  if (e.target.closest('.win')) return; e.preventDefault(); ctx.textContent = '';
  [['New note', () => NEW_APPS.find(a => a[0] === 'Notes')[4]()], ['Open terminal', () => BUILTIN.find(b => b[0] === 'Terminal')[4]()], ['Change wallpaper', () => NEW_APPS.find(a => a[0] === 'Wallpaper')[4]()], ['Refresh', () => location.reload()]].forEach(([l, f]) => ctx.append(el('button', { onclick: () => { ctx.hidden = true; f(); } }, l)));
  ctx.hidden = false; ctx.style.left = Math.min(e.clientX, innerWidth - 200) + 'px'; ctx.style.top = Math.min(e.clientY, innerHeight - 190) + 'px';
});
document.addEventListener('pointerdown', e => { if (!e.target.closest('#ctx')) ctx.hidden = true; });
document.addEventListener('keydown', e => { if (e.key === 'Escape') ctx.hidden = true; if (e.altKey && e.key === 'w') { const f = [...wins.values()].find(x => x.el.classList.contains('focus')); f?.el.querySelector('.x')?.click(); } });

/* Login screen when no key is saved */
function loginScreen() {
  if (key()) return; const msg = el('em', {}), inp = el('input', { placeholder: 'Paste your API key', autocomplete: 'off', spellcheck: 'false' });
  const box = el('div', { id: 'login' }, el('form', {}, el('img', { src: '/ui/brand/icon.svg', width: '60', height: '60', alt: '' }), el('h2', {}, 'Welcome to LadybugOS'), el('p', {}, 'Enter your API key to unlock the desktop.'), inp, msg, el('button', {}, 'Unlock'), el('button', { type: 'button', class: 'skip', onclick: () => box.remove() }, 'Continue without a key')));
  box.querySelector('form').addEventListener('submit', async e => { e.preventDefault(); const k = inp.value.trim(); if (!k) return; msg.textContent = 'Checking...'; try { const r = await fetch('/v1/test', { headers: { 'X-API-Key': k } }); if (!r.ok) throw 0; localStorage.setItem('ladybug_key', k); box.remove(); checkKey(); toast('Unlocked'); setTimeout(() => location.reload(), 400); } catch { msg.textContent = 'That key was rejected. Try again.'; } });
  document.body.append(box); setTimeout(() => inp.focus(), 1700);
}
setTimeout(loginScreen, 1500);

/* Deep links: /os#tv, /os#status, /os#terminal ... open that app on load */
setTimeout(() => { const h = decodeURIComponent(location.hash.slice(1)).toLowerCase().replace(/[-_]/g, ' '); if (!h) return; const t = BUILTIN.find(b => b[0].toLowerCase() === h || b[0].toLowerCase().replace(/ /g, '') === h.replace(/ /g, '')); if (t) t[4](); }, 1800);
