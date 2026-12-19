/* LadybugOS v3 apps: All Apps, API Explorer, AI, Weather, YouTube, Lyrics, Currency, Wiki, QR, Screenshot, Status, Jokes, Command Palette. Loaded after os-apps.js. */
(() => {
  const $k = (s, r = document) => r.querySelector(s);
  const E = (t, a = {}, ...k) => el(t, a, ...k);
  const api = async (path, opts = {}) => {
    const r = await fetch(path, { ...opts, headers: { 'X-API-Key': key(), ...(opts.headers || {}) } });
    const ct = r.headers.get('content-type') || '';
    if (ct.includes('json')) { const d = await r.json().catch(() => ({})); if (!r.ok) throw new Error(d.detail || ('HTTP ' + r.status)); return d; }
    if (!r.ok) throw new Error('HTTP ' + r.status);
    return r;
  };
  const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const loading = (pane, t = 'Loading…') => { pane.textContent = t; };

  /* ---------------- All Apps ---------------- */
  function allApps() {
    const pane = E('div', { class: 'pane' }), q = E('input', { placeholder: 'Search all apps…', style: 'flex:1' });
    const draw = () => {
      pane.textContent = '';
      const term = q.value.trim().toLowerCase();
      const groups = {};
      TOOLS.filter((t) => !term || t.name.toLowerCase().includes(term) || t.g.toLowerCase().includes(term) || t.id.toLowerCase().includes(term))
        .forEach((t) => { (groups[t.g] = groups[t.g] || []).push(t); });
      const names = Object.keys(groups).sort();
      if (!names.length) { pane.append(E('p', { style: 'color:var(--ink2)' }, 'No apps match.')); return; }
      names.forEach((g) => {
        const c = ico(g);
        pane.append(E('h4', { class: 'v3-h' }, `${c[0]} ${esc(g)} · ${groups[g].length}`));
        pane.append(E('div', { class: 'v3-grid' }, groups[g].map((t) => E('button', { class: 'v3-app', onclick: () => openTool(t), title: t.name },
          E('span', { class: 'ico', style: `--c1:${c[1]};--c2:${c[2]}` }, c[0]), E('span', {}, esc(t.name))))));
      });
    };
    q.addEventListener('input', draw);
    setTimeout(draw, 0);
    return E('div', { class: 'app' }, E('div', { class: 'tools' }, q), pane);
  }

  /* ---------------- API Explorer ---------------- */
  let SPEC = null;
  async function getSpec() { if (!SPEC) SPEC = await api('/openapi.json'); return SPEC; }
  function explorerApp() {
    const pane = E('div', { class: 'pane' }), q = E('input', { placeholder: 'Search endpoints (e.g. weather, yt, ai)…', style: 'flex:1' });
    const draw = async () => {
      loading(pane, 'Loading API spec…');
      try {
        const spec = await getSpec();
        const term = q.value.trim().toLowerCase();
        const rows = [];
        for (const [path, ops] of Object.entries(spec.paths || {})) {
          for (const [method, op] of Object.entries(ops)) {
            if (!['get', 'post', 'put', 'delete'].includes(method)) continue;
            const hay = `${method} ${path} ${op.summary || ''}`.toLowerCase();
            if (term && !hay.includes(term)) continue;
            rows.push({ method: method.toUpperCase(), path, op });
          }
        }
        pane.textContent = '';
        pane.append(E('p', { class: 'v3-meta' }, `${rows.length} endpoint(s) · click one to try it`));
        rows.slice(0, 300).forEach(({ method, path, op }) => {
          const params = (op.parameters || []).filter((p) => p.in === 'query' || p.in === 'path');
          const card = E('div', { class: 'v3-ep' });
          const head = E('button', { class: 'v3-ephead', onclick: () => { body.hidden = !body.hidden; } },
            E('span', { class: 'v3-m ' + method }, method), E('code', {}, path), E('small', {}, op.summary || ''));
          const body = E('div', { class: 'v3-epbody', hidden: '' });
          const inputs = {};
          if (params.length) {
            const form = E('div', { class: 'v3-form' });
            params.forEach((p) => {
              const inp = E('input', { placeholder: p.required ? p.name + ' (required)' : p.name, value: p.schema?.default != null ? String(p.schema.default) : '' });
              inputs[p.name] = { inp, p };
              form.append(E('label', { class: 'v3-f' }, E('span', {}, p.name + (p.required ? ' *' : '')), inp));
            });
            body.append(form);
          }
          const out = E('pre', { class: 'v3-out', hidden: '' });
          const run = E('button', { class: 'btn', onclick: async () => {
            const url = new URL('/' + path.replace(/^\//, ''), location.origin);
            for (const [name, { inp, p }] of Object.entries(inputs)) {
              if (!inp.value.trim()) continue;
              if (p.in === 'path') url.pathname = url.pathname.replace('{' + name + '}', encodeURIComponent(inp.value.trim()));
              else url.searchParams.set(name, inp.value.trim());
            }
            out.hidden = false; out.textContent = 'Calling ' + method + ' ' + url.pathname + url.search + ' …';
            try {
              if (method === 'GET') { const d = await api(url.pathname + url.search); out.textContent = typeof d === 'string' ? d.slice(0, 20000) : JSON.stringify(d, null, 2).slice(0, 20000); }
              else { const r = await fetch(url.pathname + url.search, { method, headers: { 'X-API-Key': key(), 'content-type': 'application/json' } }); const t = await r.text(); out.textContent = (r.ok ? '' : 'HTTP ' + r.status + '\n') + t.slice(0, 20000); }
            } catch (e) { out.textContent = 'Error: ' + e.message + (key() ? '' : '\nAdd your API key in Settings.'); }
          } }, 'Run');
          body.append(E('div', { class: 'v3-runrow' }, run, E('button', { class: 'btn alt', onclick: () => copy(location.origin + path, 'Endpoint copied') }, 'Copy path')));
          body.append(out);
          card.append(head, body); pane.append(card);
        });
      } catch (e) { pane.textContent = ''; pane.append(err(e)); }
    };
    let t; q.addEventListener('input', () => { clearTimeout(t); t = setTimeout(draw, 250); });
    setTimeout(draw, 0);
    return E('div', { class: 'app' }, E('div', { class: 'tools' }, q), pane);
  }

  /* ---------------- AI Chat ---------------- */
  function aiApp() {
    const pane = E('div', { class: 'pane v3-chat' }), q = E('input', { placeholder: 'Ask anything…', style: 'flex:1' });
    const add = (who, text) => { const b = E('div', { class: 'v3-msg ' + who }, E('small', {}, who === 'me' ? 'You' : 'Ladybug AI'), E('div', {}, esc(text))); pane.append(b); pane.scrollTop = pane.scrollHeight; return b; };
    const send = async (e) => {
      e.preventDefault(); const text = q.value.trim(); if (!text) return; q.value = '';
      add('me', text); const wait = add('ai', 'Thinking…');
      try { const d = await api('/v1/ai/ask?q=' + encodeURIComponent(text)); wait.lastChild.textContent = d.answer || d.text || d.response || JSON.stringify(d); }
      catch (er) { wait.lastChild.textContent = 'Error: ' + er.message + (key() ? '' : ' (add your API key in Settings)'); }
      pane.scrollTop = pane.scrollHeight;
    };
    add('ai', 'Hi! Ask me anything — answers come from the Ladybug AI endpoint.');
    return E('div', { class: 'app' }, pane, E('form', { class: 'tools', onsubmit: send }, q, E('button', {}, 'Send')));
  }

  /* ---------------- Weather ---------------- */
  function weatherApp() {
    const pane = E('div', { class: 'pane' }), q = E('input', { placeholder: 'City (e.g. Harare, London)', value: 'Harare', style: 'flex:1' });
    const go = async (e) => {
      e?.preventDefault(); loading(pane);
      try {
        const d = await api('/v1/info/weather?city=' + encodeURIComponent(q.value.trim() || 'Harare'));
        pane.textContent = '';
        const cur = d.current || d.now || d;
        const loc = d.location || d.city || q.value;
        const temp = cur.temperature ?? cur.temp ?? cur.temp_c ?? d.temperature;
        const desc = cur.description || cur.condition?.text || cur.weather || d.description || '';
        pane.append(E('div', { class: 'qcard' }, E('p', {}, `${esc(typeof loc === 'string' ? loc : loc.name || q.value)} · ${temp != null ? esc(temp) + '°' : ''}`), E('small', {}, esc(desc))));
        pane.append(E('pre', { class: 'v3-out' }, JSON.stringify(d, null, 2).slice(0, 8000)));
      } catch (er) { pane.textContent = ''; pane.append(err(er)); }
    };
    setTimeout(go, 0);
    return E('div', { class: 'app' }, E('form', { class: 'tools', onsubmit: go }, q, E('button', {}, 'Get weather')), pane);
  }

  /* ---------------- YouTube Search ---------------- */
  function ytApp() {
    const pane = E('div', { class: 'pane' }), q = E('input', { placeholder: 'Search YouTube…', style: 'flex:1' });
    const go = async (e) => {
      e?.preventDefault(); if (!q.value.trim()) return; loading(pane);
      try {
        const d = await api('/v1/yt/search?limit=12&query=' + encodeURIComponent(q.value.trim()));
        const list = d.results || d.videos || d.data || [];
        pane.textContent = '';
        if (!list.length) { pane.textContent = 'No results.'; return; }
        pane.append(E('div', { class: 'lst' }, list.map((v) => E('div', { class: 'row2' },
          v.thumbnail ? E('img', { src: v.thumbnail, alt: '' }) : null,
          E('div', { class: 'nm' }, esc(v.title || v.name), E('small', {}, `${esc(v.duration || v.timestamp || '')} ${esc(v.author?.name || v.author || v.channel || '')}`)),
          v.url ? E('a', { href: v.url, target: '_blank', rel: 'noopener' }, 'Open') : null))));
      } catch (er) { pane.textContent = ''; pane.append(err(er)); }
    };
    return E('div', { class: 'app' }, E('form', { class: 'tools', onsubmit: go }, q, E('button', {}, 'Search')), pane);
  }

  /* ---------------- Lyrics ---------------- */
  function lyricsApp() {
    const pane = E('div', { class: 'pane' }), q = E('input', { placeholder: 'Song name…', style: 'flex:1' });
    const go = async (e) => {
      e?.preventDefault(); if (!q.value.trim()) return; loading(pane);
      try {
        const d = await api('/v1/lyrics?query=' + encodeURIComponent(q.value.trim()));
        pane.textContent = '';
        pane.append(E('div', { class: 'qcard' }, E('p', {}, esc(d.title || q.value)), E('small', {}, esc(d.artist || ''))));
        pane.append(E('pre', { class: 'v3-out v3-lyrics' }, esc(d.lyrics || d.text || 'No lyrics found.')));
      } catch (er) { pane.textContent = ''; pane.append(err(er)); }
    };
    return E('div', { class: 'app' }, E('form', { class: 'tools', onsubmit: go }, q, E('button', {}, 'Find lyrics')), pane);
  }

  /* ---------------- Currency & Crypto ---------------- */
  function moneyApp() {
    const pane = E('div', { class: 'pane' });
    const from = E('input', { value: 'USD', style: 'width:80px', placeholder: 'USD' }), to = E('input', { value: 'ZAR', style: 'width:80px', placeholder: 'ZAR' }), amt = E('input', { value: '100', style: 'width:100px', placeholder: 'amount' });
    const cids = E('input', { value: 'bitcoin,ethereum', style: 'flex:1', placeholder: 'bitcoin,ethereum' }), vs = E('input', { value: 'usd', style: 'width:70px' });
    const conv = async (e) => {
      e?.preventDefault(); loading(pane);
      try { const d = await api(`/v1/utils/currency?from=${encodeURIComponent(from.value)}&to=${encodeURIComponent(to.value)}&amount=${encodeURIComponent(amt.value)}`); pane.textContent = ''; pane.append(E('div', { class: 'qcard' }, E('p', {}, `${esc(amt.value)} ${esc(from.value.toUpperCase())} = ${esc(d.result ?? d.amount ?? d.converted ?? JSON.stringify(d))} ${esc(to.value.toUpperCase())}`)), E('pre', { class: 'v3-out' }, JSON.stringify(d, null, 2).slice(0, 3000))); }
      catch (er) { pane.textContent = ''; pane.append(err(er)); }
    };
    const crypto = async (e) => {
      e?.preventDefault(); loading(pane);
      try { const d = await api(`/v1/info/crypto?ids=${encodeURIComponent(cids.value)}&vs=${encodeURIComponent(vs.value)}`); pane.textContent = ''; pane.append(E('pre', { class: 'v3-out' }, JSON.stringify(d, null, 2).slice(0, 8000))); }
      catch (er) { pane.textContent = ''; pane.append(err(er)); }
    };
    return E('div', { class: 'app' },
      E('form', { class: 'tools', onsubmit: conv }, 'Convert', amt, from, '→', to, E('button', {}, 'Convert')),
      E('form', { class: 'tools', onsubmit: crypto }, 'Crypto', cids, 'vs', vs, E('button', {}, 'Prices')),
      pane);
  }

  /* ---------------- Wiki & Dictionary ---------------- */
  function wikiApp() {
    const pane = E('div', { class: 'pane' }), q = E('input', { placeholder: 'Search Wikipedia…', style: 'flex:1' }), word = E('input', { placeholder: 'Dictionary word', style: 'flex:1' });
    const wiki = async (e) => {
      e?.preventDefault(); if (!q.value.trim()) return; loading(pane);
      try { const d = await api('/v1/info/wiki?q=' + encodeURIComponent(q.value.trim())); pane.textContent = ''; const c = E('div', { class: 'qcard' }, E('p', {}, esc(d.title || q.value)), E('small', {}, esc(d.description || ''))); pane.append(c); pane.append(E('div', { class: 'v3-article' }, esc(d.extract || d.summary || d.text || JSON.stringify(d).slice(0, 3000)))); }
      catch (er) { pane.textContent = ''; pane.append(err(er)); }
    };
    const dict = async (e) => {
      e?.preventDefault(); if (!word.value.trim()) return; loading(pane);
      try { const d = await api('/v1/info/dictionary?word=' + encodeURIComponent(word.value.trim())); pane.textContent = ''; pane.append(E('pre', { class: 'v3-out' }, JSON.stringify(d, null, 2).slice(0, 8000))); }
      catch (er) { pane.textContent = ''; pane.append(err(er)); }
    };
    return E('div', { class: 'app' }, E('form', { class: 'tools', onsubmit: wiki }, q, E('button', {}, 'Wikipedia')), E('form', { class: 'tools', onsubmit: dict }, word, E('button', { class: 'alt' }, 'Dictionary')), pane);
  }

  /* ---------------- QR ---------------- */
  function qrApp() {
    const pane = E('div', { class: 'pane v3-center' }), q = E('input', { placeholder: 'Text or URL to encode', value: 'https://lbapi.ntando.bbroot.com', style: 'flex:1' });
    const go = async (e) => {
      e?.preventDefault(); loading(pane);
      try {
        const r = await api('/v1/qr?size=320&data=' + encodeURIComponent(q.value.trim()));
        const ct = r.headers.get('content-type') || '';
        const blob = await r.blob(); const url = URL.createObjectURL(blob);
        pane.textContent = '';
        if (ct.includes('image')) pane.append(E('img', { src: url, alt: 'QR code', class: 'v3-qr' }));
        else { const t = await blob.text(); pane.append(E('pre', { class: 'v3-out' }, esc(t).slice(0, 6000))); }
      } catch (er) { pane.textContent = ''; pane.append(err(er)); }
    };
    setTimeout(go, 0);
    return E('div', { class: 'app' }, E('form', { class: 'tools', onsubmit: go }, q, E('button', {}, 'Make QR')), pane);
  }

  /* ---------------- Screenshot ---------------- */
  function shotApp() {
    const pane = E('div', { class: 'pane v3-center' }), q = E('input', { placeholder: 'https://example.com', style: 'flex:1' });
    const go = async (e) => {
      e?.preventDefault(); if (!q.value.trim()) return; loading(pane, 'Taking screenshot…');
      try {
        const r = await api('/v1/screenshot?url=' + encodeURIComponent(q.value.trim()));
        const blob = await r.blob(); const url = URL.createObjectURL(blob); pane.textContent = '';
        pane.append(E('img', { src: url, alt: 'Screenshot', class: 'v3-shot' }));
      } catch (er) { pane.textContent = ''; pane.append(err(er)); }
    };
    return E('div', { class: 'app' }, E('form', { class: 'tools', onsubmit: go }, q, E('button', {}, 'Capture')), pane);
  }

  /* ---------------- Status / Account ---------------- */
  function statusApp() {
    const pane = E('div', { class: 'pane' }), refresh = E('button', { onclick: load }, 'Refresh');
    async function load() {
      loading(pane);
      const out = [];
      for (const [label, path] of [['Health', '/health'], ['Ready', '/ready'], ['Account usage', '/v1/account/usage']]) {
        try { const d = await api(path); out.push([label, JSON.stringify(d, null, 2)]); }
        catch (e) { out.push([label, 'Error: ' + e.message]); }
      }
      pane.textContent = '';
      out.forEach(([label, text]) => pane.append(E('h4', { class: 'v3-h' }, label), E('pre', { class: 'v3-out' }, esc(text).slice(0, 4000))));
      pane.append(E('p', { class: 'v3-meta' }, key() ? 'API key set (' + key().slice(0, 4) + '…)' : 'No API key set — open Settings to add one.'));
    }
    setTimeout(load, 0);
    return E('div', { class: 'app' }, E('div', { class: 'tools' }, refresh), pane);
  }

  /* ---------------- Jokes & Memes ---------------- */
  function funApp() {
    const pane = E('div', { class: 'pane' });
    const joke = async () => { loading(pane); try { const d = await api('/v1/fun/joke'); pane.textContent = ''; pane.append(E('div', { class: 'qcard' }, E('p', {}, esc(d.joke || d.setup || JSON.stringify(d))), E('small', {}, esc(d.punchline || '')))); } catch (er) { pane.textContent = ''; pane.append(err(er)); } };
    const meme = async () => { loading(pane); try { const d = await api('/v1/fun/meme'); pane.textContent = ''; const url = d.url || d.image || d.meme; if (url) pane.append(E('img', { src: url, class: 'v3-meme', alt: 'meme' })); pane.append(E('p', { class: 'v3-meta' }, esc(d.title || ''))); } catch (er) { pane.textContent = ''; pane.append(err(er)); } };
    setTimeout(joke, 0);
    return E('div', { class: 'app' }, E('div', { class: 'tools' }, E('button', { onclick: joke }, 'Joke'), E('button', { class: 'alt', onclick: meme }, 'Meme')), pane);
  }

  /* ---------------- Register v3 apps ---------------- */
  const V3_APPS = [
    ['All Apps', '🧰', '#64748b', '#1e293b', () => openWin('allapps', '🧰 All Apps', allApps(), { w: 720, h: 560 })],
    ['API Explorer', '🔌', '#f97316', '#7c2d12', () => openWin('explorer', '🔌 API Explorer', explorerApp(), { w: 760, h: 600 })],
    ['AI Chat', '🤖', '#14b8a6', '#0b4f48', () => openWin('aichat', '🤖 AI Chat', aiApp(), { w: 560, h: 560 })],
    ['Weather', '🌤️', '#0ea5e9', '#075985', () => openWin('weather', '🌤️ Weather', weatherApp(), { w: 520, h: 480 })],
    ['YouTube', '▶️', '#ef4444', '#7f1d1d', () => openWin('yt', '▶️ YouTube Search', ytApp(), { w: 620, h: 560 })],
    ['Lyrics', '🎵', '#a855f7', '#4c1d95', () => openWin('lyrics', '🎵 Lyrics', lyricsApp(), { w: 560, h: 560 })],
    ['Currency', '💱', '#22c55e', '#14532d', () => openWin('money', '💱 Currency & Crypto', moneyApp(), { w: 560, h: 480 })],
    ['Wiki', '📚', '#eab308', '#713f12', () => openWin('wiki', '📚 Wiki & Dictionary', wikiApp(), { w: 620, h: 540 })],
    ['QR Code', '📱', '#334155', '#0f172a', () => openWin('qr', '📱 QR Code', qrApp(), { w: 460, h: 500 })],
    ['Screenshot', '📸', '#f43f5e', '#881337', () => openWin('shot', '📸 Screenshot', shotApp(), { w: 700, h: 560 })],
    ['Status', '📊', '#10b981', '#064e3b', () => openWin('status', '📊 Status & Account', statusApp(), { w: 560, h: 500 })],
    ['Jokes', '😄', '#f59e0b', '#78350f', () => openWin('fun', '😄 Jokes & Memes', funApp(), { w: 520, h: 480 })],
  ];
  BUILTIN.unshift(...V3_APPS);
  setTimeout(() => { if (typeof buildDesktop === 'function') buildDesktop(); }, 1700);

  /* ---------------- Command palette (Ctrl+K) ---------------- */
  const pal = E('div', { id: 'palette', hidden: '' });
  const pInput = E('input', { placeholder: 'Jump to an app or tool…', autocomplete: 'off', spellcheck: 'false' });
  const pList = E('div', { id: 'plist' });
  pal.append(pInput, pList); document.body.append(pal);
  let psel = 0;
  const palItems = () => {
    const term = pInput.value.trim().toLowerCase();
    const items = [];
    BUILTIN.forEach(([l, g, , , f]) => { if (!term || l.toLowerCase().includes(term)) items.push({ label: `${g} ${l}`, group: 'System', fn: f }); });
    TOOLS.forEach((t) => { if (!term || t.name.toLowerCase().includes(term) || t.g.toLowerCase().includes(term) || t.id.toLowerCase().includes(term)) items.push({ label: `${ico(t.g)[0]} ${t.name}`, group: t.g, fn: () => openTool(t) }); });
    return items.slice(0, 80);
  };
  const drawPal = () => {
    const items = palItems(); pList.textContent = '';
    if (!items.length) { pList.append(E('p', { class: 'v3-meta', style: 'padding:10px' }, 'No matches.')); return; }
    psel = Math.min(psel, items.length - 1); let last = '';
    items.forEach((it, i) => {
      if (it.group !== last) { pList.append(E('h4', {}, it.group)); last = it.group; }
      pList.append(E('button', { class: i === psel ? 'sel' : '', onclick: () => { closePal(); it.fn(); } }, it.label));
    });
  };
  const openPal = () => { pal.hidden = false; pInput.value = ''; psel = 0; drawPal(); pInput.focus(); };
  const closePal = () => { pal.hidden = true; };
  pInput.addEventListener('input', () => { psel = 0; drawPal(); });
  pInput.addEventListener('keydown', (e) => {
    const b = [...pList.querySelectorAll('button')]; if (!b.length) return;
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); b[psel]?.classList.remove('sel'); psel = (psel + (e.key === 'ArrowDown' ? 1 : -1) + b.length) % b.length; b[psel].classList.add('sel'); b[psel].scrollIntoView({ block: 'nearest' }); }
    if (e.key === 'Enter') { e.preventDefault(); b[psel]?.click(); }
    if (e.key === 'Escape') closePal();
  });
  pal.addEventListener('pointerdown', (e) => { if (e.target === pal) closePal(); });
  document.addEventListener('keydown', (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); pal.hidden ? openPal() : closePal(); }
  });
  // Add a Start menu shortcut for the palette
  const startBtn = $('#start');
  if (startBtn) {
    const hint = E('span', { id: 'palhint', title: 'Command palette (Ctrl+K)' }, '⌘K');
    hint.addEventListener('click', (e) => { e.stopPropagation(); openPal(); });
    $('#tray')?.prepend(hint);
  }
})();
