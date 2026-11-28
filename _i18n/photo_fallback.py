"""Products whose grower has no photo (the photo store answers 404) get a stand-in photo, so no card is blank.
Order: the same variety from another farm (same photo, no label) -> the same type and colour -> (items with no colour only) the type's photo
(holland-typeimg.json) -> any photo of the same type. A coloured item with no photo in its colour gets a plain tile in that colour. Stand-ins that are not the same variety carry pi=1 and the
page labels them «صورة توضيحية». The grower's own code stays in i0, so a photo that appears later can be restored.
_i18n/photo_missing.txt lists the codes the photo store answered 404 for (refresh it with a HEAD check of every code).
usage: python3 _i18n/photo_fallback.py [SITE_DIR]"""
import json, os, sys
R = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
miss = {l.strip() for l in open(os.path.join(R, '_i18n', 'photo_missing.txt'), encoding='utf-8') if l.strip()}
p = os.path.join(R, 'holland.json'); D = json.load(open(p, encoding='utf-8')); its = D['items']
ti = json.load(open(os.path.join(R, 'holland-typeimg.json'), encoding='utf-8'))
for it in its:                                   # start from the grower's own photo every run
    if 'i0' in it: it['i'] = it.pop('i0'); it.pop('pi', None)
bad = lambda i: (not i) or (i[0] == '@' and i[1:] in miss)
good = [x for x in its if not bad(x['i'])]
by_n, by_tc, by_t = {}, {}, {}
for x in good:
    by_n.setdefault(x['n'], x['i']); by_tc.setdefault((x.get('ca'), x.get('c')), x['i']); by_t.setdefault(x.get('ca'), x['i'])
n = {'variety': 0, 'colour': 0, 'type': 0, 'any': 0, 'none': 0}
for it in its:
    if not bad(it['i']): continue
    k, t = None, it.get('ca')
    if it['n'] in by_n: k, how = by_n[it['n']], 'variety'
    elif (t, it.get('c')) in by_tc and it.get('c'): k, how = by_tc[(t, it.get('c'))], 'colour'
    elif it.get('c'): n['none'] += 1; it['i0'] = it['i']; it['i'] = ''; continue   # a photo of another colour would mislead: the page shows a tile in the item's own colour
    elif t in ti and os.path.exists(os.path.join(R, ti[t].lstrip('/') + '.webp')): k, how = ti[t], 'type'
    elif t in by_t: k, how = by_t[t], 'any'
    else: n['none'] += 1; continue
    n[how] += 1; it['i0'] = it['i']; it['i'] = k
    if how != 'variety': it['pi'] = 1
json.dump(D, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('photo stand-ins', n)
