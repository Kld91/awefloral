"""Holland pages: the product list starts with the Holland specials, in the same order as the type tiles (Khalid, 28 Nov 2026).
Adds the «المميز أولاً» sort (default) and a shared typeRank(). Run by make_holland.py; safe to run twice."""
import os, sys
SUB = [
    ('<option value="pack" selected>أقل مبلغ للطلب</option>', '<option value="feat" selected>المميز أولاً</option>\n          <option value="pack">أقل مبلغ للطلب</option>'),
    ("sort:'pack', bud:0", "sort:'feat', bud:0"),
    ("const by = { soon:", "const by = { feat:(x,y) => typeRank(typeKey(x)) - typeRank(typeKey(y)) || packP(x)-packP(y) || x.p1-y.p1, soon:"),
    ("  const PRI = ['قراند روز',", "  const PRI = TYPE_PRI;\n  const _unused = ['قراند روز',"),
    ("/* ---------- browse by flower type ---------- */", "/* ---------- browse by flower type ---------- */\nconst TYPE_PRI = ['قراند روز', 'هدرنجا', 'رانونكولس', 'توليب', 'ليسيانثوس', 'أنيمون', 'دلفينيوم', 'أوركيد فاندا', 'قراند بيبي روز', 'أماريليس', 'كريز سبراي', 'قرنفل', 'جبسوفيلا', 'ليليوم'], TYPE_LAST = /مجفف|محفوظ|أوراق|أغصان|عشب|صنوبر|هليون/;\nfunction typeRank(k){ const i = TYPE_PRI.indexOf(k); return i >= 0 ? i : TYPE_LAST.test(k) ? 999 : 99; }   // Holland specials first, basics next, dried and greenery last"),
]
def apply(h):
    if 'function typeRank(' in h: return h
    for a, b in SUB:
        if h.count(a) != 1: raise SystemExit('feat_sort: not found once: ' + a[:60])
        h = h.replace(a, b)
    return h
if __name__ == '__main__':
    R = sys.argv[1] if len(sys.argv) > 1 else '.'
    for f in ('holland.html', 'holland-small.html'):
        p = os.path.join(R, f); h = apply(open(p, encoding='utf-8').read())   # read and change first, then write: a failed change never empties the page
        open(p, 'w', encoding='utf-8').write(h); print('feat sort:', f)
