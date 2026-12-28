"""Daily Holland prices: the Florazul pull (dashboard worker /fz/prices, computed there with the dashboard price model)
re-prices the items already on the Holland pages and refreshes their stock. Items no longer offered by Florazul are removed (only when the pull is complete); new items are not added here.
usage: python3 _i18n/nl_reprice.py SITE_DIR [--check]   (--check: report only, write nothing)
Exit 3 when the pull is not ready for today (the workflow retries later)."""
import json, glob, collections, os, sys, urllib.request, datetime, math
R = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else '.'
CHECK = '--check' in sys.argv
API = 'https://awe-dashboard.le77en.workers.dev/fz/prices'
NL_B = {'مميز من هولندا', 'أوركيد واستوائي', 'بروتيا وجنوب أفريقيا', 'أغصان وتوت زينة', 'مجففات'}
MAX_JUMP = next((float(a[6:]) for a in sys.argv if a.startswith('--max=')), None) or (0.35 if '--first' in sys.argv else 0.15)   # a price that moves more than 15% in one go waits for Khalid (listed in the report, old price kept)

if json.load(open(os.path.join(R, 'holland.json'), encoding='utf-8')).get('source') in ('floranow', 'm'):
    print('holland.json is built from Floranow: Florazul repricing skipped'); sys.exit(0)
req = urllib.request.Request(API + '?v=' + str(int(datetime.datetime.now().timestamp())), headers={'user-agent': 'awe-nl-reprice'})
D = json.load(urllib.request.urlopen(req, timeout=60))
today = (datetime.datetime.utcnow() + datetime.timedelta(hours=3)).strftime('%Y-%m-%d')
if D.get('error') or D.get('day') != today:
    print('not ready', D.get('error'), D.get('day')); sys.exit(3)
P = D['items']

def gkey(it): return (it.get('gr') or '').strip().lower() + '|' + str(int(it.get('s') or it.get('m') or 0))
def hkey(it):
    h = it['i'].split('/')[-1]
    if it['i'].startswith('@f/'): h = h.split('-', 1)[-1]
    k = h + '|' + gkey(it)
    if k in P: return k
    return 'n:' + ' '.join((it.get('n') or '').strip().lower().split()) + '|' + gkey(it)
DROP = D.get('n', 0) > 20000 and '--keep' not in sys.argv   # a short pull never empties the pages

files = [os.path.join(R, 'holland.json')] + sorted(glob.glob(os.path.join(R, 'holland-all', '*.json')))
docs = {f: json.load(open(f, encoding='utf-8')) for f in files}
byid = {}
for d in docs.values():
    for it in d.get('items', []): byid.setdefault(it['id'], it)
G = collections.defaultdict(list)
for it in byid.values(): G[hkey(it)].append(it)

new, held, st_ = {}, [], collections.Counter()
for k, olds in G.items():
    cand = P.get(k)
    if not cand:
        st_['not_in_florazul'] += len(olds)
        if DROP:
            for it in olds: new[it['id']] = None
        continue
    for i, it in enumerate(sorted(olds, key=lambda x: x['p1'])):
        pa, pb, stock = cand[min(i, len(cand) - 1)]
        np_ = pb if it.get('g') in NL_B else pa
        s = max(1, int(it.get('s') or it.get('m') or 1)); stock = int(stock) - int(stock) % s
        old = float(it['p1'] or 0)
        if old and abs(np_ / old - 1) > MAX_JUMP:
            held.append((round(np_ / old - 1, 3), it['id'], it['n'], old, np_)); st_['held'] += 1
            new[it['id']] = (old, stock)
        else:
            new[it['id']] = (np_, stock); st_['up' if np_ > old else 'down' if np_ < old else 'same'] += 1

held.sort()
rep = dict(day=D['day'], items=len(byid), **st_, held_low=held[:10], held_high=held[-10:])
json.dump(rep, open(os.path.join(R, '_i18n', 'nl_reprice_report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in rep.items() if not k.startswith('held_')}, ensure_ascii=False))
if CHECK: sys.exit(0)

stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S+00:00')
gone = {k for k, v in new.items() if v is None}
total = 0
for f, d in docs.items():
    d['items'] = [it for it in d.get('items', []) if it['id'] not in gone]
    for it in d['items']:
        if it['id'] in new:
            p, s = new[it['id']]; it['p1'] = it['p2'] = p
            if s > 0: it['st'] = s
    if 'updated' in d: d['updated'] = stamp
    if f != files[0]: total += len(d['items'])
if isinstance(docs[files[0]].get('more'), dict): docs[files[0]]['more']['n'] = total
for f, d in docs.items():
    json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
for f in sorted(glob.glob(os.path.join(R, 'holland-all', 'p', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    for k in [k for k in d if k in gone]: del d[k]
    for k, a in d.items():
        if isinstance(a, list) and new.get(k):
            p, s = new[k]; a[0] = a[1] = p
            if s > 0 and len(a) > 4: a[4] = s
    json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('written')
