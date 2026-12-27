/* Ladybug Simple (Beta v0.1): one card per task, one form per card. Talks to the same /v1 API as the full console. */
(() => {
  const $ = s => document.querySelector(s);
  const KEY = 'ladybug_key';
  const getKey = () => localStorage.getItem(KEY) || '';
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const qs = o => new URLSearchParams(Object.entries(o).filter(([, v]) => v !== '' && v != null)).toString();
  const toast = t => { const e = $('#toast'); e.textContent = t; e.classList.add('on'); clearTimeout(toast.t); toast.t = setTimeout(() => e.classList.remove('on'), 2600); };

  async function api(path, { method = 'GET', json, form } = {}) {
    if (!getKey()) throw new Error('Add your API key at the top first. "Get free key" gives you 50 free requests.');
    const h = { 'X-API-Key': getKey() }; let body;
    if (json) { h['Content-Type'] = 'application/json'; body = JSON.stringify(json); }
    if (form) body = form;
    let r;
    try { r = await fetch(path, { method, headers: h, body }); } catch { throw new Error('Could not reach the server. Check your connection and try again.'); }
    if (!r.ok) {
      let d = ''; try { const j = await r.json(); d = typeof j.detail === 'string' ? j.detail : JSON.stringify(j.detail || j); } catch { d = r.statusText; }
      if (r.status === 401 || r.status === 403) d = d || 'Your key was not accepted.';
      if (r.status === 429) d = 'Slow down a little: ' + d;
      throw new Error(d || 'Request failed');
    }
    const ct = r.headers.get('content-type') || '';
    return ct.includes('json') ? r.json() : { blob: await r.blob(), type: ct };
  }
  const save = (blob, name) => { const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name; a.click(); };
  const dl = (blob, name) => `<div style="margin-top:10px"><button class="btn ghost" data-save="${esc(name)}" type="button">Save ${esc(name.split('.').pop().toUpperCase())}</button></div>`;
  function withSave(box, blob, name) { const b = box.querySelector('[data-save]'); if (b) b.onclick = () => save(blob, name); }

  const T = (k, label, o = {}) => ({ k, label, type: 'text', ...o });
  const S = (k, label, opts, o = {}) => ({ k, label, type: 'select', opts, ...o });

  const TOOLS = [
    { id: 'qr', cat: 'Make', ic: '▦', name: 'QR code', tag: 'live', desc: 'Turn any link or text into a QR code image.', cta: 'Make a QR',
      fields: [T('content', 'Link or text', { ph: 'https://yourshop.com', req: 1 }), S('width', 'Size', [['300', 'Medium'], ['600', 'Large'], ['180', 'Small']])],
      run: async (v, out) => { const { blob } = await api('/v1/tta/qr?' + qs(v)); const u = URL.createObjectURL(blob); out.innerHTML = `<div class="res"><img class="big" src="${u}" alt="QR code">${dl(blob, 'qr.png')}</div>`; withSave(out, blob, 'qr.png'); } },
    { id: 'barcode', cat: 'Make', ic: '▥', name: 'Barcode', tag: 'live', desc: 'Product barcodes: Code 128, EAN-13, UPC-A and more.', cta: 'Make a barcode',
      fields: [T('content', 'Number', { def: '123456789012', req: 1 }), S('type', 'Type', [['code128', 'Code 128'], ['ean13', 'EAN-13'], ['upca', 'UPC-A'], ['code39', 'Code 39']])],
      run: async (v, out) => { const { blob } = await api('/v1/tta/barcode?' + qs({ ...v, includeText: 'true' })); const u = URL.createObjectURL(blob); out.innerHTML = `<div class="res"><img class="big" src="${u}" alt="Barcode">${dl(blob, 'barcode.png')}</div>`; withSave(out, blob, 'barcode.png'); } },
    { id: 'pdf', cat: 'Make', ic: '⎙', name: 'HTML to PDF', tag: 'beta', desc: 'Invoices, labels, certificates: paste HTML, get a PDF. Free plan adds a small preview stamp.', cta: 'Make a PDF',
      fields: [{ k: 'html', label: 'HTML', type: 'textarea', def: '<h1>Invoice #1001</h1><p>Thank you for your order.</p>', req: 1 }, S('format', 'Paper', [['A4', 'A4'], ['Letter', 'Letter'], ['A5', 'A5']])],
      run: async (v, out) => { const { blob } = await api('/v1/tta/pdf', { method: 'POST', json: { html: v.html, format: v.format, margin: 24 } }); const u = URL.createObjectURL(blob); out.innerHTML = `<div class="res"><iframe src="${u}" title="PDF preview"></iframe>${dl(blob, 'document.pdf')}</div>`; withSave(out, blob, 'document.pdf'); } },
    { id: 'ocr', cat: 'Make', ic: '✎', name: 'Read text from a photo', tag: 'beta', desc: 'Upload an image or scan and get the text in it (OCR).', cta: 'Read the text',
      fields: [{ k: 'file', label: 'Image', type: 'file', req: 1 }, T('language', 'Language code', { def: 'eng', ph: 'eng, deu, hun, fra' })],
      run: async (v, out) => { const f = new FormData(); f.append('image', v.file); f.append('language', v.language || 'eng'); f.append('mode', 'text'); const d = await api('/v1/tta/ocr', { method: 'POST', form: f }); out.innerHTML = `<div class="res"><pre style="white-space:pre-wrap;margin:0">${esc(d.text || d.result || JSON.stringify(d, null, 2))}</pre></div>`; } },
    { id: 'shot', cat: 'Web', ic: '▭', name: 'Website screenshot', tag: 'live', desc: 'Capture any public page, top of page or the whole thing.', cta: 'Take a screenshot',
      fields: [T('url', 'Page address', { ph: 'https://yourshop.com', req: 1 }), S('full_page', 'Capture', [['false', 'Top of the page'], ['true', 'Whole page']])],
      run: async (v, out) => { const { blob } = await api('/v1/screenshot?' + qs({ url: v.url, full_page: v.full_page })); const u = URL.createObjectURL(blob); out.innerHTML = `<div class="res"><img class="big" src="${u}" alt="Screenshot">${dl(blob, 'screenshot.png')}</div>`; withSave(out, blob, 'screenshot.png'); } },
    { id: 'sc', cat: 'Music', ic: '♫', name: 'Find music on SoundCloud', tag: 'live', desc: 'Search tracks, playlists, albums or artists.', cta: 'Search music',
      fields: [T('term', 'What to look for', { ph: 'lofi beats', req: 1 }), S('tool', 'In', [['search_tracks', 'Tracks'], ['search_playlists', 'Playlists'], ['search_albums', 'Albums'], ['search_users', 'Artists']])],
      run: async (v, out) => {
        const d = await api('/v1/soundcloud/' + v.tool + '?' + qs({ term: v.term, limit: 8 }));
        const list = (d.tracks || d.playlists || d.albums || d.users || {}).items || [];
        out.innerHTML = list.length ? list.map(m => `<div class="res row">${(m.artworkUrl || m.avatarUrl) ? `<img src="${esc(m.artworkUrl || m.avatarUrl)}" alt="" loading="lazy" referrerpolicy="no-referrer">` : ''}<div><h3>${esc(m.title || m.name)}</h3><small>${esc([m.user && m.user.name, m.durationText].filter(Boolean).join(' · '))}</small><br><a href="${esc(m.permalink || m.permalinkUrl || '#')}" target="_blank" rel="noopener">Open on SoundCloud</a></div></div>`).join('') : '<div class="res">Nothing found. Try another word.</div>';
      } },
    { id: 'split', cat: 'Music', ic: '≋', name: 'Split a song into stems', tag: 'live', desc: 'Upload a song, get vocals, drums, bass and the rest as separate tracks. Takes a minute or two.', cta: 'Split my song',
      fields: [{ k: 'file', label: 'Song (mp3, wav)', type: 'file', req: 1 }],
      run: async (v, out) => {
        const f = new FormData(); f.append('file', v.file); const d = await api('/v1/splitbeat/split', { method: 'POST', form: f });
        const rows = [['vocals_url', 'Vocals'], ['drums_url', 'Drums'], ['bass_url', 'Bass'], ['other_url', 'Other']].filter(([k]) => d[k]);
        out.innerHTML = rows.map(([k, l]) => `<div class="res"><h3>${l}</h3><audio controls preload="none" src="${esc(d[k])}"></audio><a href="${esc(d[k])}" target="_blank" rel="noopener">Open / save</a></div>`).join('') + '<small>Files are hosted by the provider, so save them soon.</small>';
      } },
    { id: 'bot', cat: 'AI', ic: '☺', name: 'Chat with RoboMatic', tag: 'live', desc: 'A friendly chatbot that remembers the conversation.', cta: 'Start chatting', chat: true,
      fields: [{ k: 'message', label: 'Say something', type: 'textarea', def: "What's 2 plus 5?", req: 1 }],
      run: async (v, out, st) => {
        const d = await api('/v1/robomatic/chat', { method: 'POST', json: { message: v.message, session_id: st.session || null } }); st.session = d.session_id;
        out.insertAdjacentHTML('beforeend', `<div class="bub me">${esc(v.message)}</div><div class="bub bot">${esc(d.text || '(no answer)')}</div>`);
      } },
  ];

  /* ---------- home grid ---------- */
  const cats = ['All', ...new Set(TOOLS.map(t => t.cat))];
  let cat = 'All';
  function drawChips() { $('#chips').innerHTML = cats.map(c => `<button class="chip" role="tab" aria-selected="${c === cat}" data-c="${c}" type="button">${c}</button>`).join(''); }
  function drawGrid() {
    $('#grid').innerHTML = TOOLS.filter(t => cat === 'All' || t.cat === cat).map(t => `<button class="card" data-id="${t.id}" type="button"><span class="ic" aria-hidden="true">${t.ic}</span><span class="tag ${t.tag}">${t.tag === 'live' ? 'Ready' : 'Beta'}</span><b>${t.name}</b><span class="d">${t.desc}</span><span class="go">${t.cta} →</span></button>`).join('');
  }
  $('#chips').addEventListener('click', e => { const b = e.target.closest('[data-c]'); if (!b) return; cat = b.dataset.c; drawChips(); drawGrid(); });
  $('#grid').addEventListener('click', e => { const b = e.target.closest('[data-id]'); if (b) openTool(b.dataset.id); });

  /* ---------- tool sheet ---------- */
  let cur = null, st = {};
  function openTool(id, push = true) {
    cur = TOOLS.find(t => t.id === id); if (!cur) return; st = {};
    $('#st').textContent = cur.name; $('#sd').textContent = cur.desc;
    const tg = $('#stag'); tg.className = 'tag ' + cur.tag; tg.textContent = cur.tag === 'live' ? 'Ready' : 'Beta';
    $('#form').innerHTML = cur.fields.map(f => {
      const c = `name="${f.k}" id="f_${f.k}" ${f.req ? 'required' : ''}`;
      const input = f.type === 'textarea' ? `<textarea ${c}>${esc(f.def || '')}</textarea>`
        : f.type === 'select' ? `<select ${c}>${f.opts.map(([v, l]) => `<option value="${v}">${l}</option>`).join('')}</select>`
        : f.type === 'file' ? `<input type="file" ${c} accept="${cur.id === 'split' ? 'audio/*' : 'image/*,application/pdf'}">`
        : `<input type="text" ${c} value="${esc(f.def || '')}" placeholder="${esc(f.ph || '')}">`;
      return `<label for="f_${f.k}">${f.label}${input}</label>`;
    }).join('') + `<button class="btn" id="run" type="submit">${cur.cta}</button>`;
    $('#out').innerHTML = '';
    $('#sheet').hidden = $('#bg').hidden = false;
    if (push) history.pushState(null, '', '#' + id);
    drawApi();
    const first = $('#form input,#form textarea'); if (first) first.focus();
  }
  function closeTool(fromNav) { $('#sheet').hidden = $('#bg').hidden = true; if (!fromNav && location.hash) history.pushState(null, '', location.pathname); cur = null; }
  addEventListener('popstate', () => { const h = location.hash.slice(1); if (h) openTool(h, false); else closeTool(true); });
  $('#close').onclick = $('#bg').onclick = () => closeTool();
  addEventListener('keydown', e => { if (e.key === 'Escape' && cur) closeTool(); });
  $('#form').addEventListener('submit', async e => {
    e.preventDefault(); if (!cur) return;
    const v = {}; cur.fields.forEach(f => { const el = $('#f_' + f.k); v[f.k] = f.type === 'file' ? el.files[0] : el.value.trim(); });
    for (const f of cur.fields) if (f.req && !v[f.k]) { toast('Please fill in: ' + f.label); return; }
    const btn = $('#run'), out = $('#out'), label = btn.textContent; btn.disabled = true; btn.textContent = 'Working…';
    const holder = cur.chat ? null : out; if (holder) out.innerHTML = '<div class="res"><span class="dots"><i></i><i></i><i></i></span> Working on it…</div>';
    try { await cur.run(v, out, st); if (cur.chat) { $('#f_message').value = ''; out.scrollIntoView({ block: 'end' }); } }
    catch (err) { if (!cur.chat) out.innerHTML = ''; out.insertAdjacentHTML('beforeend', `<div class="err">${esc(err.message)}</div>`); }
    finally { btn.disabled = false; btn.textContent = label; }
  });


  /* ---------- API address of each tool (shown under the form, updates as you type) ---------- */
  const ORIGIN = location.origin;
  const APIS = {
    qr: v => ({ m: 'GET', path: '/v1/tta/qr', q: { content: v.content || 'https://yourshop.com', width: v.width } }),
    barcode: v => ({ m: 'GET', path: '/v1/tta/barcode', q: { content: v.content || '123456789012', type: v.type, includeText: 'true' } }),
    pdf: v => ({ m: 'POST', path: '/v1/tta/pdf', json: { html: v.html || '<h1>Hello</h1>', format: v.format, margin: 24 } }),
    ocr: v => ({ m: 'POST', path: '/v1/tta/ocr', form: { image: '@photo.png', language: v.language || 'eng', mode: 'text' } }),
    shot: v => ({ m: 'GET', path: '/v1/screenshot', q: { url: v.url || 'https://yourshop.com', full_page: v.full_page } }),
    sc: v => ({ m: 'GET', path: '/v1/soundcloud/' + (v.tool || 'search_tracks'), q: { term: v.term || 'lofi beats', limit: 8 } }),
    split: () => ({ m: 'POST', path: '/v1/splitbeat/split', form: { file: '@song.mp3' } }),
    bot: v => ({ m: 'POST', path: '/v1/robomatic/chat', json: { message: v.message || 'Hello', session_id: null } }),
  };
  function apiInfo(tool, v) {
    const a = APIS[tool.id](v), q = a.q ? '?' + qs(a.q) : '', url = ORIGIN + a.path + q;
    let curl = `curl ${a.m === 'POST' ? '-X POST ' : ''}"${url}" \\\n  -H "X-API-Key: YOUR_API_KEY"`;
    if (a.json) curl += ` \\\n  -H "Content-Type: application/json" \\\n  -d '${JSON.stringify(a.json)}'`;
    if (a.form) curl += Object.entries(a.form).map(([k, x]) => ` \\\n  -F "${k}=${x}"`).join('');
    if (a.m === 'GET') curl += ' \\\n  -o result';
    return { method: a.m, url, curl };
  }
  function formValues() { const v = {}; if (!cur) return v; cur.fields.forEach(f => { const el = $('#f_' + f.k); if (el && f.type !== 'file') v[f.k] = el.value.trim(); }); return v; }
  function drawApi() {
    if (!cur) return; const i = apiInfo(cur, formValues());
    $('#apiurl').innerHTML = `<div class="apirow"><span class="verb">${i.method}</span><code id="apiu">${esc(i.url)}</code><button class="btn ghost sm" type="button" data-copy="url">Copy URL</button></div>
      <details><summary>Show curl example</summary><pre id="apic">${esc(i.curl)}</pre><button class="btn ghost sm" type="button" data-copy="curl">Copy curl</button></details>
      <small>Send your key in the <b>X-API-Key</b> header. Same address works from any code or no-code tool.</small>`;
    $('#apiurl').dataset.url = i.url; $('#apiurl').dataset.curl = i.curl;
  }
  $('#apiurl').addEventListener('click', async e => {
    const b = e.target.closest('[data-copy]'); if (!b) return;
    try { await navigator.clipboard.writeText($('#apiurl').dataset[b.dataset.copy]); toast('Copied'); } catch { toast('Select the text and copy it by hand'); }
  });
  $('#form').addEventListener('input', drawApi);
  $('#share').addEventListener('click', async () => { try { await navigator.clipboard.writeText(location.href); toast('Page link copied'); } catch { toast(location.href); } });

  /* ---------- key ---------- */
  const keyIn = $('#key'); keyIn.value = getKey();
  $('#savekey').onclick = () => { const v = keyIn.value.trim(); if (!v) { localStorage.removeItem(KEY); toast('Key removed'); } else { localStorage.setItem(KEY, v); toast('Key saved in this browser'); } };
  const fp = () => { let f = localStorage.getItem('lb_fp'); if (!f) { f = Math.random().toString(36).slice(2) + Date.now().toString(36); localStorage.setItem('lb_fp', f); } return f; };
  $('#freekey').onclick = async e => {
    const b = e.currentTarget; b.disabled = true; const l = b.textContent; b.textContent = 'Creating…';
    try {
      const r = await fetch('/v1/pricing/free-key', { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-LB-FP': fp() }, body: JSON.stringify({ fingerprint: fp() }) });
      const d = await r.json().catch(() => ({}));
      if (!r.ok || !d.key) toast(/already/i.test(d.detail || '') ? 'You already claimed your free key. See Pricing for more.' : 'Could not create a key right now.');
      else { localStorage.setItem(KEY, d.key); keyIn.value = d.key; toast(d.reused ? 'Your free key is loaded' : 'Free key created: 50 free requests'); }
    } catch { toast('Could not reach the server.'); }
    b.disabled = false; b.textContent = l;
  };

  drawChips(); drawGrid();
  const h = location.hash.slice(1); if (h) openTool(h, false);
})();
