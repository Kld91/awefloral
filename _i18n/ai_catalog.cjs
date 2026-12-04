// builds ai-catalog.json: the product list the website assistant answers from (name, price, colours, url)
const fs = require('fs'); const { chromium } = require('playwright');
(async () => {
const root = process.argv[2] || '.';
const b = await chromium.launch(); const p = await b.newPage();
await p.route('**/*', r => { const u = new URL(r.request().url()); if (u.hostname !== 'localhost') return r.abort(); const f = root + (u.pathname === '/' ? '/index.html' : u.pathname); try { r.fulfill({ body: fs.readFileSync(f), contentType: f.endsWith('.html') ? 'text/html' : undefined }); } catch(e){ r.fulfill({ status: 404, body: '' }); } });
await p.goto('http://localhost/'); await p.waitForTimeout(800);
const out = await p.evaluate(() => Object.values(PRODUCTS).filter(x => x && x.name && x.price && !x.hidden).map(x => ({ id: x.id, name: x.name, price: x.price, cat: x.cat || '', ck: x.colors || [], colors: (x.colors || []).map(c => ((COLORS.find(k => k.k === c) || {}).name || (COLORS.find(k => k.k === c) || {}).ar) || c), spec: x.spec || '', desc: (x.desc || '').slice(0, 160) })));
fs.writeFileSync(root + '/ai-catalog.json', JSON.stringify(out));
console.log(out.length, 'products', JSON.stringify(out[0]).slice(0, 300));
await b.close();
})();
