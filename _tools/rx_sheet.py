"""Per-box receiving check (PDF) for a supplier shipment, for Jaja to print and fill when the boxes arrive.
Khalid, 3 Dec 2026: «المفروض يطلع نفسه على كل شحنة وتروح لجاجا».
usage: python3 rx_sheet.py shipment.json out.pdf
shipment.json: {"supplier": "FAMA ROSES", "invoice": "RAW-1-26", "awb": "703-13775646",
  "lines": [{"box": 1, "variety": "Explorer", "length": "60", "kind": "rose|spray|garden", "colour": "RED", "stems": 150, "per": 25}, ...]}
  "photos": {"Explorer": "https://<supplier site>/....jpg", ...}  (the supplier's own photos only; missing = empty box)
  colour: PINK, WHITE, RED, YELLOW, ORANGE, PURPLE, HOT PINK, BICOLOR, GREEN, PEACH, CREAM, LAVENDER.  per: stems in a bunch (roses 25, spray 10 unless the packing list says else).
Then: POST /agent/team/doc {pdf: base64, name, caption} sends it to the staff team group."""
import json, sys, html as H
from collections import OrderedDict
SITE = 'https://www.awefloral.com'
AR = {'PINK': 'وردي', 'WHITE': 'أبيض', 'RED': 'أحمر', 'YELLOW': 'أصفر', 'ORANGE': 'برتقالي', 'PURPLE': 'بنفسجي', 'HOT PINK': 'وردي غامق',
  'BICOLOR': 'ملوّن', 'GREEN': 'أخضر', 'PEACH': 'خوخي', 'CREAM': 'كريمي', 'LAVENDER': 'لافندر'}
KIND = {'rose': 'Rose', 'spray': 'Spray rose', 'garden': 'Garden rose'}
# grade codes as the farm's packing list writes them (FAMA, 3 Dec 2026)
GRADE = {'ST': ('Standard', 'عادي'), 'P': ('Premium', 'مميز'), 'SP': ('Super Premium', 'ممتاز'), 'GAR': ('Garden rose', 'جاردن روز'), 'SPR': ('Spray rose', 'سبراي روز')}
def money(S, x):
    # optional per line: "grade": "P", "price": {"60": 0.34} (USD a stem, FOB, by length), "split": {"60": 50} (stems by length)
    if not x.get('price'): return '<td class="gp"></td>'
    fx = float(S.get('fx') or 3.75); fr = float(S.get('freight') or 0) / max(1, sum(int(l['stems']) for l in S['lines']))
    g = GRADE.get(x.get('grade'), (x.get('grade') or '', ''))
    per = int(x.get('per') or 25); ps = ''
    for L, p in x['price'].items():
        n = (x.get('split') or {}).get(L)
        ps += (f'<span><b>{L} cm · ${p:.2f}</b> = {p * fx:.2f} SAR/stem' + (f' · {n} st' if n and len(x['price']) > 1 else '') +
               f'<br><small>bunch of {per}: {p * fx * per:.2f} SAR · with freight {(p + fr) * fx:.2f}/stem</small></span>')
    return f'<td class="gp"><em class="g g{e(x.get("grade", ""))}">{e(x.get("grade", ""))} · {e(g[0])} · {e(g[1])}</em>{ps}</td>'
e = lambda s: H.escape(str(s))

# supplier's own photos only (Khalid, 3 Dec 2026): shipment.json "photos": {"Variety": "https://farm-site/... or local file"}; none = empty box
key = lambda v: ' '.join(str(v).lower().replace("'", '').split())
def photo(S, l):
    P = {key(k): v for k, v in (S.get('photos') or {}).items()}
    src = P.get(key(l.get('variety', '')))
    if src and not src.startswith('http'):
        import base64, mimetypes, os
        src = 'data:' + (mimetypes.guess_type(src)[0] or 'image/jpeg') + ';base64,' + base64.b64encode(open(src, 'rb').read()).decode()
    return src

def boxusd(S, L):
    v = sum(float(x.get('usd') or 0) for x in L)
    return f'<b>${v:,.2f}</b> = {v * float(S.get("fx") or 3.75):,.2f} SAR' if v else ''

def head_money(S):
    v = sum(float(x.get('usd') or 0) for x in S['lines'])
    if not v: return ''
    fx = float(S.get('fx') or 3.75); fr = float(S.get('freight') or 0); n = sum(int(l['stems']) for l in S['lines'])
    leg = ' · '.join(f'<b>{k}</b> {a} ({b})' for k, (a, b) in GRADE.items() if any(l.get('grade') == k for l in S['lines']))
    return (f'<div class="how"><b>Invoice value:</b> flowers ${v:,.2f} (FOB) + freight ${fr:,.2f} = <b>${v + fr:,.2f} = {(v + fr) * fx:,.2f} SAR</b> · '
            f'freight {fr / n * fx:.2f} SAR a stem · rate {fx} SAR/USD · customs and clearance not included.<br><b>Grade (packing list code):</b> {leg}</div>')

def build(S):
    boxes = OrderedDict()
    for l in S['lines']: boxes.setdefault(int(l['box']), []).append(l)
    tst = sum(int(l['stems']) for l in S['lines']); tbn = sum(int(l['stems']) // int(l.get('per') or 25) for l in S['lines'])
    blocks = ''
    for b, L in boxes.items():
        st = sum(int(x['stems']) for x in L); bn = sum(int(x['stems']) // int(x.get('per') or 25) for x in L); rows = ''
        for x in L:
            img = photo(S, x); per = int(x.get('per') or 25); c = str(x.get('colour', '')).upper()
            ph = f'<img src="{e(img)}"><i>farm photo</i>' if img else '<div class="nop">no farm photo</div>'
            rows += (f'<tr><td class="ph">{ph}</td><td class="it"><b>{e(x["variety"])}</b><span>{KIND.get(x.get("kind"), "Rose")} · {e(x.get("length", ""))} cm</span>'
                     f'<span class="c">{e(c)} · <em>{AR.get(c, "")}</em></span></td>{money(S, x)}<td class="ex"><b>{int(x["stems"])}</b><small>stems</small><span>{int(x["stems"]) // per} bunches</span></td>'
                     '<td class="w"></td><td class="w"></td><td class="w"></td><td class="ok"><span>☐ OK</span><span>☐ Short</span><span>☐ Wrong colour</span></td></tr>')
        blocks += (f'<section class="box"><div class="bh"><h2>BOX {b}</h2><span>Expected: <b>{st} stems · {bn} bunches · {len(L)} varieties</b></span><span>Box arrived: ☐ Yes ☐ No</span>'
                   f'<span>Box condition: ☐ OK ☐ Wet ☐ Crushed</span><span>☐ Photo of box taken</span></div><table><tr><th>Photo</th><th>Variety</th><th>Grade · price (FOB)</th><th>Expected</th><th>Bunches counted</th>'
                   f'<th>Stems counted</th><th>Damaged</th><th>Match</th></tr>{rows}<tr class="tot"><td></td><td>Box {b} total</td><td class="gp">{boxusd(S, L)}</td><td class="ex"><b>{st}</b></td><td class="w"></td><td class="w"></td><td class="w"></td><td></td></tr></table></section>')
    css = open(__file__.replace('rx_sheet.py', 'rx_sheet.css'), encoding='utf-8').read().replace('FONTS', SITE + '/assets/fonts')
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body><div class="top"><h1>Delivery received · {e(S.get("supplier", ""))} · per box</h1>'
            f'<div class="meta"><span>Invoice / Packing: <b>{e(S.get("invoice", ""))}</b></span><span>AWB: <b>{e(S.get("awb", ""))}</b></span><span>Expected: <b>{len(boxes)} boxes · {tbn} bunches · {tst:,} stems</b></span>'
            '<span>Date: <span class="fill"></span></span><span>Boxes received: <span class="fill"></span> / ' + str(len(boxes)) + '</span><span>Received by: <span class="fill"></span></span></div>'
            '<div class="how"><b>How:</b> open one box at a time. Check each variety against the photo and the colour. Count bunches, then stems. Write damaged stems. Tick OK / Short / Wrong colour. '
            'Photos are the farm’s own. No photo: check the colour on the box label. Then enter the same numbers in the bot: <b>Receive stock → ' + e(S.get('supplier', '')) + '</b>, with a photo of each colour.</div>' + head_money(S) + '</div>'
            f'{blocks}<section class="box"><div class="bh"><h2>TOTAL</h2><span>Expected {tst:,} stems · {tbn} bunches · {len(boxes)} boxes</span></div><table class="sum"><tr><th>Boxes received</th>'
            '<th>Bunches counted</th><th>Stems counted</th><th>Damaged stems</th><th>Checked by / signature</th></tr><tr><td></td><td></td><td></td><td></td><td></td></tr></table></section></body></html>'), tst

if __name__ == '__main__':
    S = json.load(open(sys.argv[1], encoding='utf-8')); out = sys.argv[2]
    doc, tst = build(S)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(); pg.set_content(doc, wait_until='networkidle'); pg.pdf(path=out, format='A4', print_background=True, prefer_css_page_size=True); b.close()
    print('ok', out, tst, 'stems')
