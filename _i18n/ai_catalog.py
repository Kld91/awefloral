"""The product list the WhatsApp and site assistants read (ai-catalog.json): every product on the site, with its size
(SPECS, or «الارتفاع … والعرض …» in the description) and what is in it (the florist's recipe in _i18n/recipes.json).
Products the assistants know nothing about get handed to the team, so this runs with every product change.
usage: python3 _i18n/ai_catalog.py SITE_DIR"""
import json, re, sys, os
R = sys.argv[1] if len(sys.argv) > 1 else '.'
s = open(os.path.join(R, 'index.html'), encoding='utf-8').read()
def grab(name):
    i = s.index('const ' + name + ' = ') + len('const ' + name + ' = ')
    return json.JSONDecoder().raw_decode(s[i:])[0]
GIFTS, SPECS = grab('GIFTS'), grab('SPECS')
old = json.load(open(os.path.join(R, 'ai-catalog.json'), encoding='utf-8'))
by = {p['id']: p for p in old}
try: REC = json.load(open(os.path.join(R, '_i18n', 'recipes.json'), encoding='utf-8'))
except Exception: REC = {}
NM = [('R50-', 'جوري'), ('SPR-', 'سبراي روز'), ('GAR-', 'جوري حديقة'), ('CAR-', 'قرنفل'), ('CHY-', 'كريز سبراي'), ('CHS-', 'كريز سانتيني'), ('MUM-', 'كريز'),
      ('POM-', 'بومبون'), ('LIL-', 'ليليوم'), ('LIS-', 'ليسيانثوس'), ('HYD-', 'هدرنجا'), ('GER-', 'جربيرا'), ('ORC-', 'أوركيد'), ('SUN-', 'دوار الشمس'),
      ('SOL', 'سوليداغو'), ('NEW-', 'زهور موسمية')]
COL = {'RED': 'أحمر', 'PIN': 'وردي', 'LPI': 'وردي فاتح', 'WHI': 'أبيض', 'YEL': 'أصفر', 'ORA': 'برتقالي', 'PEA': 'خوخي', 'LAV': 'موف', 'PUR': 'بنفسجي',
       'BUR': 'عنابي', 'GRE': 'أخضر', 'BLU': 'أزرق', 'FUC': 'فوشي', 'SAL': 'سلموني', 'MIX': 'مشكّل', 'PLU': 'برقوقي'}
def contents(key):
    out = []
    for l in REC.get(key) or []:
        c, q = l.get('code', ''), l.get('qty', 0)
        n = next((a for p, a in NM if c.startswith(p)), None)
        if not n or not q: continue
        col = COL.get(c.split('-')[-1], '')
        out.append(f"{q} {n}{(' ' + col) if col else ''}")
    return '، '.join(out)
new, seen = [], set()
for g in GIFTS:
    pid = 'g' + str(g['id']); seen.add(pid); o = by.get(pid, {})
    parts = []
    sp = SPECS.get(pid)
    if sp and sp[0] and sp[1]: parts.append(f"المقاس {sp[0]} × {sp[1]} سم تقريباً")
    else:
        m = re.search(r'(?:الارتفاع|المقاس)\s*(\d+)\s*(?:سم)?\s*(?:والعرض|في|×)\s*(\d+)', g.get('d', ''))
        if m: parts.append(f"المقاس {m.group(1)} × {m.group(2)} سم تقريباً")
    # the florist's recipe stays internal (Khalid, 15 Dec): the assistants say only what the product page shows
    if sp and sp[2]: parts.append(f"{sp[2]} {sp[3]} {sp[5]}".strip())
    new.append({'id': pid, 'name': g.get('ar') or o.get('name', ''), 'price': g.get('p'), 'cat': g.get('c') or o.get('cat', ''),
                'ck': o.get('ck', []), 'colors': o.get('colors', []), 'spec': ' · '.join(parts) or re.sub(r'\s*·?\s*فيها:.*$', '', o.get('spec', '')), 'desc': g.get('d', '')})
keep = [p for p in old if not str(p['id']).startswith('g')]   # colour products (baby, lily…) are built elsewhere
out = keep + new
txt = json.dumps(out, ensure_ascii=False, indent=1)
p = os.path.join(R, 'ai-catalog.json')
if open(p, encoding='utf-8').read() != txt:
    open(p, 'w', encoding='utf-8').write(txt); print('changed')
print(len(out), 'products;', sum(1 for x in new if 'المقاس' in x['spec']), 'with size;', sum(1 for x in new if 'فيها:' in x['spec']), 'with contents')
