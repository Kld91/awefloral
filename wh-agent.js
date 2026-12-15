/* Order assistant for the wholesale pages (holland, holland-small, bunches): the customer says what they need,
   the assistant picks from what is on the page now (with each item's delivery date) and adds it to the cart.
   It reads the page's own globals: ITEMS, addCart, lines, minQ, unitPrice, nlTag/dayLabel, colorName, qWord, arN. */
(function(){
  if (window.__whAgent) return; window.__whAgent = 1;
  const EN = document.documentElement.lang === 'en';
  const T = EN ? { btn:'Order assistant', cta:'Not sure what to pick? Ask the order assistant', title:'Order assistant', ph:'e.g. white flowers for a wedding, budget 500', send:'Send', add:'Add', added:'Added ✓', hi:'Hi! Tell me what you need (type, colour, quantity, budget, or the day you need it) and I will pick from what is available, with the delivery date of each item.', err:'Something went wrong, try again or message us on WhatsApp 0539804321', wait:'Thinking…', per:'each', min:'min' }
                 : { btn:'مساعد الطلب', cta:'محتار وش تختار؟ اسأل مساعد الطلب', title:'مساعد الطلب', ph:'مثلاً: ورد أبيض لعرس بميزانية 500', send:'إرسال', add:'أضف', added:'أُضيف ✓', hi:'هلا! قل لي وش تحتاج (النوع، اللون، الكمية، الميزانية، أو اليوم اللي تبيه فيه) وأختار لك من المتوفر، مع تاريخ توصيل كل صنف.', err:'صار خلل، جرّب مرة ثانية أو راسلنا على الواتساب 0539804321', wait:'لحظة…', per:'للحبة', min:'أقل كمية' };
  const URL_ = 'https://www.awefloral.com/card/askw';
  /* the page's own top-level names (classic-script globals, so let/const are visible here too) */
  const G = {
    ITEMS: () => typeof ITEMS !== 'undefined' ? ITEMS : undefined, addCart: () => typeof addCart !== 'undefined' ? addCart : undefined,
    lines: () => typeof lines !== 'undefined' ? lines : undefined, minQ: () => typeof minQ !== 'undefined' ? minQ : undefined,
    unitPrice: () => typeof unitPrice !== 'undefined' ? unitPrice : undefined, nlTag: () => typeof nlTag !== 'undefined' ? nlTag : undefined,
    nlWhen: () => typeof nlWhen !== 'undefined' ? nlWhen : undefined, dayLabel: () => typeof dayLabel !== 'undefined' ? dayLabel : undefined,
    iso: () => typeof iso !== 'undefined' ? iso : undefined, deliverDate: () => typeof deliverDate !== 'undefined' ? deliverDate : undefined,
    colorName: () => typeof colorName !== 'undefined' ? colorName : undefined, qWord: () => typeof qWord !== 'undefined' ? qWord : undefined,
    arN: () => typeof arN !== 'undefined' ? arN : undefined, beacon: () => typeof beacon !== 'undefined' ? beacon : undefined, SM: () => typeof SM !== 'undefined' ? SM : undefined
  };
  const g = n => { try { return G[n] ? G[n]() : undefined; } catch(e){ return undefined; } };
  const escH = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const norm = s => { const f = g('arN'); return f ? f(String(s || '')) : String(s || '').toLowerCase(); };
  const cname = c => { const f = g('colorName'); try { return f ? f(c || '') : (c || ''); } catch(e){ return c || ''; } };
  const tagOf = it => { try { const a = g('nlTag'); if (a) return a(it); const d = g('dayLabel'), i = g('iso'), dd = g('deliverDate'); if (d && i && dd) return d(i(dd(it))); } catch(e){} return ''; };
  const minOf = it => { const f = g('minQ'); return f ? f(it) : Math.max(it.m || 1, it.s || 1); };
  const priceOf = it => { const f = g('unitPrice'); try { return f ? f(it, minOf(it)) : it.p1; } catch(e){ return it.p1; } };
  const nameOf = it => ((it.ca || it.ga || '') + ' ' + (it.n || '')).trim();
  const STOP = new Set(['ابي','ابغى','ابغي','عندكم','عندك','فيه','في','لو','سمحت','كم','متى','وش','ودي','حق','لي','من','على','الى','او','و','ورد','زهور','i','want','need','the','a','for','some','do','you','have','please','with']);
  function pick(text){
    const items = (g('ITEMS') || []).filter(it => it && it.id);
    const t = norm(text).replace(/[؟?!.,،]/g, ' '), ws = t.split(/\s+/).filter(w => w.length > 1 && !STOP.has(w));
    const qW = g('qWord');
    let sc = [];
    if (ws.length) for (const it of items) {
      const tt = norm(it.n + ' ' + (it.ca || '') + ' ' + (it.ga || '') + ' ' + (it.g || '') + ' ' + cname(it.c) + ' ' + (it.c || '') + ' ' + (it.l || ''));
      let s = 0; for (const w of ws) { let ok = false; try { ok = qW ? qW(it, w, tt) : tt.includes(w); } catch(e){ ok = tt.includes(w); } if (ok) s++; }
      if (s) sc.push([s, it]);
    }
    sc.sort((a, b) => b[0] - a[0] || (+(g('deliverDate') ? g('deliverDate')(a[1]) : 0)) - (+(g('deliverDate') ? g('deliverDate')(b[1]) : 0)) || a[1].p1 - b[1].p1);
    let out = sc.length ? sc.filter(x => x[0] >= Math.max(1, sc[0][0] - 1)).map(x => x[1]).slice(0, 45) : [];
    if (out.length < 8) {   // nothing (or little) matched: one cheapest item of each kind so the assistant can still suggest
      const seen = new Set(out.map(x => x.id)), by = {};
      for (const it of items) { const k = it.ca || it.g; if (!by[k] || it.p1 < by[k].p1) by[k] = it; }
      for (const it of Object.values(by)) { if (out.length >= 45) break; if (!seen.has(it.id)) out.push(it); }
    }
    return out;
  }
  const line = it => [it.id, nameOf(it), cname(it.c), it.l || '', (Math.round(priceOf(it) * 100) / 100) + (EN ? ' SAR' : ' ر.س'), minOf(it), tagOf(it), it.st || ''].join(' | ');
  const cartLines = () => { try { return (g('lines') ? g('lines')() : []).map(({c, it}) => line(it) + ' × ' + c.q); } catch(e){ return []; } };
  let M = []; try { M = JSON.parse(sessionStorage.getItem('wh_agent_m') || '[]'); if (!Array.isArray(M)) M = []; } catch(e){ M = []; }
  const save = () => { try { sessionStorage.setItem('wh_agent_m', JSON.stringify(M.slice(-20))); } catch(e){} };

  const css = `.wha-b{display:flex;gap:8px;align-items:center;justify-content:center;box-sizing:border-box;width:calc(100% - 2 * var(--gut, 16px));margin:10px var(--gut, 16px) 4px;border:1px solid #2E3350;border-radius:12px;padding:11px 14px;background:#F4F4F8;color:#2E3350;font:600 14px/1.3 inherit;font-family:inherit;cursor:pointer}
.wha-b.fl{position:fixed;inset-inline-end:14px;bottom:calc(84px + env(safe-area-inset-bottom));z-index:40;width:auto;margin:0;background:#2E3350;color:#fff;border-radius:999px;box-shadow:0 6px 18px rgba(0,0,0,.18)}
.wha-b svg{width:18px;height:18px}
.wha-p{position:fixed;inset:auto 0 0 0;margin-inline:auto;width:min(460px,100%);height:min(78vh,640px);z-index:60;background:var(--paper,#fff);color:var(--ink,#111);border:1px solid var(--line,#ddd);border-radius:16px 16px 0 0;box-shadow:0 -10px 30px rgba(0,0,0,.18);display:flex;flex-direction:column;font-family:inherit}
.wha-p[hidden]{display:none}
.wha-h{display:flex;align-items:center;justify-content:space-between;padding:12px 16px;border-bottom:1px solid var(--line,#ddd);font-weight:700}
.wha-h button{border:0;background:none;font-size:22px;line-height:1;cursor:pointer;color:inherit;padding:4px 8px}
.wha-l{flex:1;overflow:auto;padding:12px 14px;display:flex;flex-direction:column;gap:10px}
.wha-m{max-width:88%;padding:9px 12px;border-radius:14px;font-size:14px;line-height:1.6;white-space:pre-wrap;word-break:break-word}
.wha-m.u{align-self:flex-end;background:#2E3350;color:#fff}
.wha-m.a{align-self:flex-start;background:#F3F1EC}
.wha-k{align-self:stretch;display:grid;gap:6px}
.wha-i{display:grid;grid-template-columns:48px minmax(0,1fr) auto;gap:10px;align-items:center;border:1px solid var(--line,#ddd);border-radius:12px;padding:8px}
.wha-i img{width:48px;height:48px;object-fit:cover;border-radius:8px;background:#eee}
.wha-i b{display:block;font-size:13.5px;font-weight:600}
.wha-i small{display:block;font-size:12px;color:#555}
.wha-i .d{color:#1F6B3A;font-weight:600}
.wha-i button{border:1px solid #2E3350;background:#fff;color:#2E3350;border-radius:10px;padding:8px 10px;font:600 13px inherit;font-family:inherit;cursor:pointer;white-space:nowrap}
.wha-i button[disabled]{background:#EEF6F0;border-color:#1F6B3A;color:#1F6B3A}
.wha-f{display:flex;gap:8px;padding:10px 12px calc(10px + env(safe-area-inset-bottom));border-top:1px solid var(--line,#ddd)}
.wha-f input{flex:1;min-width:0;border:1px solid var(--line,#ccc);border-radius:10px;padding:11px 12px;font:15px inherit;font-family:inherit}
.wha-f button{border:0;border-radius:10px;padding:0 16px;background:#2E3350;color:#fff;font:600 14px inherit;font-family:inherit;cursor:pointer}`;
  const st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
  const btn = document.createElement('button'); btn.type = 'button'; btn.className = 'wha-b';
  btn.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/></svg>' + escH(T.cta);
  const P = document.createElement('div'); P.className = 'wha-p'; P.hidden = true; P.setAttribute('role', 'dialog'); P.setAttribute('aria-label', T.title);
  P.innerHTML = `<div class="wha-h"><span>${escH(T.title)}</span><button type="button" aria-label="close">×</button></div><div class="wha-l"></div><form class="wha-f"><input type="text" maxlength="500" placeholder="${escH(T.ph)}" aria-label="${escH(T.ph)}"><button type="submit">${escH(T.send)}</button></form>`;
  const anchor = document.getElementById('filters');   // under the search and filter chips, so it never covers an item or its date
  if (anchor && anchor.parentNode) anchor.parentNode.insertBefore(btn, anchor.nextSibling); else { btn.classList.add('fl'); document.body.appendChild(btn); }
  document.body.appendChild(P);
  const L = P.querySelector('.wha-l'), F = P.querySelector('form'), I = P.querySelector('input');
  const imgOf = it => { const i = String(it.i || ''); if (!i) return ''; const f = g('SM'); try { return f ? f(i) : ''; } catch(e){ return ''; } };
  function bubble(r, t){ const d = document.createElement('div'); d.className = 'wha-m ' + r; d.textContent = t; L.appendChild(d); L.scrollTop = L.scrollHeight; return d; }
  function cards(picks){
    const items = g('ITEMS') || [], k = document.createElement('div'); k.className = 'wha-k';
    for (const p of picks) {
      const it = items.find(x => String(x.id) === String(p.id)); if (!it) continue;
      const mq = minOf(it), q = Math.max(mq, Math.ceil((p.q || mq) / mq) * mq);
      const row = document.createElement('div'); row.className = 'wha-i';
      const im = imgOf(it);
      row.innerHTML = `${im ? `<img src="${escH(im)}" alt="" loading="lazy" onerror="this.style.visibility='hidden'">` : '<span></span>'}<div><b>${escH(nameOf(it))}</b><small>${escH([cname(it.c), it.l].filter(Boolean).join(' · '))}</small><small>${escH((Math.round(priceOf(it) * 100) / 100) + (EN ? ' SAR ' : ' ر.س ') + T.per + ' · ' + q + (EN ? ' pcs' : ' حبة'))}</small><small class="d">${escH(tagOf(it))}</small></div><button type="button">${escH(T.add)}</button>`;
      const b = row.querySelector('button');
      b.addEventListener('click', () => { try { g('addCart')(it.id, q); b.textContent = T.added; b.disabled = true; try { g('beacon') && g('beacon')('agent_add', { pid:'b:' + it.id }); } catch(e){} } catch(e){ b.textContent = '!'; } });
      k.appendChild(row);
    }
    if (k.childNodes.length) { L.appendChild(k); L.scrollTop = L.scrollHeight; }
  }
  function paint(){ L.innerHTML = ''; bubble('a', T.hi); for (const m of M) { bubble(m.r === 'a' ? 'a' : 'u', m.t); if (m.p && m.p.length) cards(m.p); } }
  let busy = false;
  async function send(text){
    if (busy || !text.trim()) return; busy = true;
    M.push({ r:'u', t:text.trim() }); save(); bubble('u', text.trim());
    const w = bubble('a', T.wait);
    const hist = M.map(m => m.t).filter((x, i) => M[i].r === 'u').slice(-3).join(' ');
    let info = ''; try { info = g('nlWhen') ? g('nlWhen')() : ''; } catch(e){}
    try {
      const r = await fetch(URL_, { method:'POST', headers:{ 'content-type':'text/plain' }, body: JSON.stringify({ m: M.slice(-10).map(m => ({ r:m.r, t:m.t })), p: location.pathname.replace(/^\//, '') || 'rawnbatat', w: info, i: pick(hist).map(line), c: cartLines() }) });
      const j = await r.json();
      w.remove();
      const t = String(j.reply || T.err); M.push({ r:'a', t, p: j.picks || [] }); save();
      bubble('a', t); if (j.picks && j.picks.length) cards(j.picks);
    } catch(e){ w.textContent = T.err; }
    busy = false;
  }
  btn.addEventListener('click', () => { P.hidden = false; if (!L.childNodes.length) paint(); setTimeout(() => I.focus(), 50); try { g('beacon') && g('beacon')('agent_open', {}); } catch(e){} });
  P.querySelector('.wha-h button').addEventListener('click', () => { P.hidden = true; });
  F.addEventListener('submit', e => { e.preventDefault(); const v = I.value; I.value = ''; send(v); });
})();
