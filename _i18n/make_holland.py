"""Build holland.html (wholesale import from the Netherlands) from bunches.html.
The two pages share all code; this swaps the data file, the wording, the cart key and the delivery rules.
Re-run after editing bunches.html, then run build_en.py.  usage: python3 _i18n/make_holland.py [SITE_DIR]"""
import re, os, sys, json

R = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SITE = 'https://www.awefloral.com'
s = open(os.path.join(R, 'bunches.html'), encoding='utf-8').read()

NL_JS = r"""function nlShip(){   // the next Tuesday shipment: orders in by Sunday 5 pm Riyadh time land in Riyadh that Tuesday, delivered to the customer on Wednesday
  const r = ryNow(), today = new Date(r.year, r.month - 1, r.day), now = new Date(r.year, r.month - 1, r.day, r.hour, r.minute || 0);
  const close = new Date(today); close.setDate(close.getDate() + (7 - today.getDay()) % 7); close.setHours(NL_CLOSE_H, 0, 0, 0);
  if(now >= close) close.setDate(close.getDate() + 7);
  const arrive = new Date(close.getFullYear(), close.getMonth(), close.getDate() + 2);
  const recv = new Date(arrive.getFullYear(), arrive.getMonth(), arrive.getDate() + 1);   // the customer receives it the day after the shipment lands
  return { close, arrive, recv, left: Math.round((close - now) / 6e4) };
}
function deliverDate(it){ return nlShip().recv; }
function nlDay(dt){ try { return new Intl.DateTimeFormat('ar-SA-u-ca-gregory-nu-latn', { weekday:'long', day:'numeric', month:'long' }).format(dt); } catch(e){ return iso(dt); } }
function nlWhen(){ return 'التوصيل المتوقع ' + nlDay(nlShip().recv) + ' إذا اكتملت الشحنة'; }
function nlTag(){ return 'حجز مسبق · ' + nlDay(nlShip().recv); }
function paintEta(){
  const el = $('#nlEta'); if(!el) return;
  const s = nlShip(), h = Math.floor(s.left / 60), m = s.left % 60;
  const when = s.left <= 24 * 60 ? 'الحجز يُقفل بعد ' + [h ? h + ' س' : '', m ? m + ' د' : ''].filter(Boolean).join(' ') : 'الحجز يُقفل الأحد 5 العصر';
  el.innerHTML = '<b>' + esc(nlWhen()) + '</b> · ' + esc(when) + ' · ' + esc('توصيل مجاني');
  const an = $('#announce'); if(an) an.textContent = nlWhen() + ' · ' + when;   // the dark top bar: the date and the countdown, first thing on the page
  const ce = $('#cEta'); if(ce){ ce.hidden = false; ce.innerHTML = '<b>' + esc(nlWhen()) + '</b> · ' + esc(when); }   // the same cut-off, next to the cart total
}"""
FAQ = """const FAQ = [
  ['متى يوصل الطلب؟', 'هولندا بالحجز المسبق. نجمع الحجوزات لين الأحد 5 العصر، وإذا اكتملت الشحنة توصل الرياض الثلاثاء ونوصلها لك الأربعاء. وإذا ما اكتملت، تختار الشحنة الجاية أو نرجع لك المبلغ كامل لنفس وسيلة الدفع.'],
  ['ليش الكمية بالربطة الكاملة؟', 'نطلب لك من المزارع والمزادات في هولندا بنفس الكمية اللي تنباع فيها هناك، والطلب هناك ما يتلغى. عشان كذا البيع بالربطة الكاملة.'],
  ['السعر يشمل إيش؟', 'سعر الغصن شامل الشحن من هولندا والتخليص والضريبة. أسعار هولندا تتغير كل يوم، والسعر اللي تدفعه هو المكتوب لحظة الدفع.'],
  ['لو ما توفر الصنف؟', 'السعر يثبت لك لحظة الدفع. وإذا ما توفر صنف من طلبك في هولندا، نرجع لك قيمته كاملة أو نعطيك بديل توافق عليه.'],
  ['كيف أدفع؟', 'تدفع من الموقع (مدى أو Apple Pay أو بطاقة أو تمارا)، والحجز يثبت بالدفع، وآخر موعد الأحد 5 العصر. إذا اكتملت الشحنة نطلبها من هولندا، وبعدها الطلب ما يتلغى. وإذا ما اكتملت، تختار الشحنة الجاية أو نرجع لك المبلغ كامل لنفس وسيلة الدفع.'],
  ['لو ما وصلت الشحنة؟', 'لو تأخرت الشحنة أو ما وصلت لأي سبب، نرجع لك المبلغ كامل أو نوصل طلبك مع الشحنة اللي بعدها، والخيار لك.'],
  ['كم رسوم التوصيل؟', 'التوصيل مجاني داخل الرياض.'],
  ['اللون بيكون نفس الصورة؟', 'الورد طبيعي، فاللون والشكل ممكن يختلف شوي حسب الموسم والشحنة. الصورة توضح الصنف.'],
  ['وصلني ورد فيه مشكلة؟', 'إذا وصل مكسور أو ذابل أو غير اللي طلبته، صوّره وأرسله لنا خلال 6 ساعات من الاستلام، ونبدله أو نرجع لك المبلغ.']
];"""

WHY_ITEMS = [
    ('انتظام التوريد', 'مواعيد وصول غير ثابتة تُربك التخطيط للأسبوع.',
     'شحنة أسبوعية ثابتة كل ثلاثاء، وآخر موعد للطلب الأحد الساعة 5 مساءً.'),
    ('توفّر الأصناف', 'تشكيلة محدودة لدى المورّد المحلي، ومتشابهة بين المحلات.',
     'آلاف الأصناف من سوق هولندا، تختارها باللون والطول وبلد المنشأ.'),
    ('تلبية طلبات العملاء', 'الاعتذار عن طلبات بسبب نقص صنف بعينه.',
     'تطلب الصنف المحدد الذي يريده عميلك بالكرتون، بدون ما تاخذ شحنة كاملة.'),
    ('تكلفة الاستيراد والهدر', 'شحنات كبيرة لخفض التكلفة، ينتهي جزء منها تالفاً.',
     'شحنة مشتركة تتوزّع عليها التكاليف، وتدفع ثمن ما طلبته فقط، بسعر يشمل الشحن والتخليص والضريبة.'),
    ('ثبات الجودة', 'تفاوت الجودة من شحنة إلى أخرى.',
     'شحن جوي مباشر من هولندا إلى الرياض، ومواصفات واضحة لكل صنف قبل الطلب.'),
    ('التخزين المبرد', 'مساحة تبريد محدودة، والشحنة تصل دفعة واحدة.',
     'نحفظ شحنتك في ثلاجتنا على درجتين مئويتين، ونوصلها على دفعات خلال أربعة أيام من وصولها، دون رسوم إضافية.'),
]
WHY_CSS = ('<style>'
    '.why{margin-top:8px;padding-top:26px;border-top:1px solid var(--ink)}'
    '.why .eb{font-size:12px;letter-spacing:.04em;color:var(--muted);margin:0 0 10px}'
    '.why h2{font-size:25px;line-height:1.6;font-weight:700;margin:0 0 14px;white-space:normal;max-width:620px}'
    '.why .wl{color:#3A3A3A;font-size:15px;line-height:2;margin:0 0 26px;max-width:680px}'
    '.why .stats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px;margin:0 0 8px;padding:18px 0;border-block:1px solid var(--line)}'
    '.why .stats b{display:block;font-family:var(--f-logo);font-weight:400;font-size:32px;line-height:1.1;margin-bottom:6px}'
    '.why .stats span{display:block;font-size:12.5px;line-height:1.7;color:#555}'
    '.why .src{font-size:11.5px;color:var(--muted);margin:0 0 30px}'
    '.why h3{font-size:16px;font-weight:700;margin:0 0 4px}'
    '.why .ch{list-style:none;margin:0 0 30px;padding:0;counter-reset:c}'
    '.why .ch li{display:grid;grid-template-columns:38px minmax(0,1fr);gap:4px 10px;padding:16px 0;border-bottom:1px solid var(--line);counter-increment:c}'
    '.why .ch li::before{content:"0" counter(c);font-size:12.5px;color:var(--muted);padding-top:3px;font-variant-numeric:tabular-nums}'
    '.why .ch dl{margin:8px 0 0;display:grid;grid-template-columns:52px minmax(0,1fr);gap:6px 10px;font-size:14px;line-height:1.8}'
    '.why .ch dt{color:var(--muted);font-size:12.5px;padding-top:2px}.why .ch dd{margin:0}.why .ch dd.s{color:var(--ink);font-weight:500}.why .ch dd.p{color:#666}'
    '.why .flow{list-style:none;margin:12px 0 18px;padding:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;counter-reset:f}'
    '.why .flow li{border-top:2px solid var(--ink);padding-top:10px;counter-increment:f;font-size:13px;line-height:1.7;color:#555}'
    '.why .flow li b{display:block;color:var(--ink);font-size:14.5px;margin-bottom:2px}'
    '.why .cta{font-size:13.5px;color:#555;margin:0}.why .cta a{color:var(--ink);font-weight:600}'
    '@media(max-width:560px){.why h2{font-size:20px}.why .stats{grid-template-columns:1fr;gap:14px}.why .stats b{font-size:28px}.why .flow{grid-template-columns:repeat(2,minmax(0,1fr))}}'
    '</style>')
WHY_HTML = (
    '\n    <section class="why" aria-labelledby="whyH">' + WHY_CSS +
    '\n      <p class="eb">لمحلات الورد ومنسّقي المناسبات</p>'
    '\n      <h2 id="whyH">التنوّع الذي يحتاجه محلك، دون أعباء الاستيراد</h2>'
    '\n      <p class="wl">يعتمد السوق المحلي في معظمه على الجوري الكيني والإثيوبي، بينما تأتي الأصناف التي تصنع الفارق من هولندا. '
    'غير أن استيرادها بشكل مستقل يفرض كمية كاملة من كل صنف، وتكاليف شحن وتخليص ثابتة على كل شحنة؛ فيضطر المحل إلى شراء ما يفوق حاجته، ويتحمّل الهدر في النهاية.</p>'
    '\n      <div class="stats"><div><b>71%</b><span>من واردات المملكة من الورد مصدرها كينيا وإثيوبيا</span></div>'
    '<div><b dir="ltr">16%</b><span>فقط من هولندا، مصدر التنوّع في الأصناف</span></div>'
    '<div><b dir="ltr">20,000+</b><span>صنف من سوق هولندا متاح للطلب كل أسبوع</span></div></div>'
    '\n      <p class="src">المصدر: بيانات التجارة الدولية لواردات الزهور المقطوفة إلى المملكة، 2023.</p>'
    '\n      <h3>ستة تحديات، ونموذج واحد يعالجها</h3>'
    '\n      <ol class="ch">' + ''.join(
        f'<li><div><h3 style="font-size:15.5px">{t}</h3><dl><dt>التحدي</dt><dd class="p">{p}</dd><dt>الحل</dt><dd class="s">{s}</dd></dl></div></li>'
        for t, p, s in WHY_ITEMS) + '</ol>'
    '\n      <h3>كيف يعمل النموذج</h3>'
    '\n      <ol class="flow"><li><b>الطلب</b>طوال الأسبوع عبر الموقع</li><li><b>التجميع</b>نوحّد طلبات المحلات في طلب واحد</li>'
    '<li><b>الشحن</b>جواً مع شحنة الثلاثاء</li><li><b>التسليم</b>تخليص وتوصيل مجاني داخل الرياض</li></ol>'
    '\n      <p class="cta">للطلب الدوري، يمكنك <a href="/business.html">فتح حساب للمحلات</a> والشراء من رصيدك.</p>'
    '\n    </section>')

REPL = [
    ('<title>ورد جملة الرياض · بنشات ورد طبيعي بدون حد أدنى | أو فلورا</title>',
     '<title>ورد هولندي بالجملة في الرياض · استيراد مباشر أسبوعي | أو فلورا</title>'),
    (re.compile(r'<meta name="description" content="[^"]*">'),
     '<meta name="description" content="استيراد مباشر من هولندا بالجملة: رانونكولس، كالا، توليب، أنيمون، فاوانيا، بروتيا وغيرها. شحنة كل ثلاثاء للرياض، والسعر شامل الشحن والتخليص والضريبة.">'),
    ('content="ورد جملة الرياض · بنشات ورد طبيعي | أو فلورا"', 'content="ورد هولندي بالجملة · استيراد مباشر | أو فلورا"'),
    (re.compile(r'<meta property="og:description" content="[^"]*">'),
     '<meta property="og:description" content="أصناف هولندية مميزة بالجملة، شحنة كل ثلاثاء للرياض، شامل الشحن والتخليص والضريبة.">'),
    (SITE + '/bunches.html', SITE + '/holland.html'),                     # canonical, og:url, hreflang, JSON-LD
    ('"name": "ورد جملة الرياض"', '"name": "ورد هولندي بالجملة"'),
    ('"name": "الجملة", "item": "' + SITE + '/holland.html"',
     '"name": "الجملة", "item": "' + SITE + '/bunches.html"}, {"@type": "ListItem", "position": 3, "name": "استيراد من هولندا", "item": "' + SITE + '/holland.html"'),
    ('href="/en/bunches.html"', 'href="/en/holland.html"'),
    (SITE + '/en/bunches.html', SITE + '/en/holland.html'),               # hreflang="en" points at the English Holland page
    ('<p>بنشات الورد بالجملة</p>', '<p>استيراد من هولندا بالجملة</p>'),
    ('<div class="announce" id="announce">جملة · بدون حد أدنى · توصيل مجاني داخل الرياض</div>',
     '<div class="announce" id="announce">حجز مسبق · الحجز يُقفل الأحد 5 العصر · نأكد الشحنة بعدها</div>'),
    ('<span>بنشات الورد</span></a>', '<span>استيراد هولندا</span></a>'),
    ('<a href="holland.html">هولندا</a></nav>', '<a href="holland.html" aria-current="page">هولندا</a></nav>'),
    ('placeholder="ابحث: هدرنجا، توليب، Avalanche…"', 'placeholder="ابحث: رانونكولس، كالا، توليب…"'),
    ('<h1>بنشات الورد</h1>', '<h1>ورد هولندي بالجملة</h1>'),
    ('صنف من هولندا وكينيا وكولومبيا والسعودية</p>', 'صنف من مزارع ومزادات هولندا</p>'),
    ('بالربطة الكاملة · توصيل مجاني · بدون سجل تجاري · شامل الضريبة',
     'بالربطة الكاملة · توصيل مجاني داخل الرياض · شامل الشحن والتخليص والضريبة'),
    ('<p class="bulkn" id="bulkNote" hidden></p>', '<p id="nlEta" style="margin:4px 0 0;padding:9px 12px;border-radius:8px;background:#EEF6F0;color:#1F6B3A;font-size:14px;line-height:1.5"><b>حجز مسبق</b> · الحجز يُقفل الأحد 5 العصر · إذا اكتملت الشحنة نوصلها الأربعاء · توصيل مجاني</p>' + '<p class="bulkn" id="bulkNote" hidden></p>'),   # the shipment date sits right under the page title
    ('<p id="promise" style="margin:4px 0 0;padding:9px 12px;border-radius:8px;background:#EEF6F0;color:#1F6B3A;font-size:14px;line-height:1.5">توصيل مجاني داخل الرياض في اليوم التالي من 9 الصبح إلى 10 الليل، ومستعجل خلال 3 إلى 4 ساعات بـ 30 ريال.</p>',
     '<p class="hint" style="margin:0">حجز مسبق: الحجز يثبت بالدفع ويُقفل الأحد 5 العصر. إذا ما اكتملت الشحنة، تختار الشحنة الجاية أو نرجع لك المبلغ كامل لنفس وسيلة الدفع.</p>'
     '<p id="toBn" hidden style="margin:4px 0 0;font-size:13px"><a href="bunches.html">تبي ورد يوصل بكرة؟ شوف الجملة المتوفرة في الرياض ←</a></p>'),
    (re.compile(r'\n\s*<a class="nl" href="holland\.html".*?<!--/nl-->', re.S), ''),   # the Holland banner links here, so drop it
    # consulting-style section for florists and buyers: the supply problems, then how the weekly shared shipment solves them
    ('\n    <section>\n      <div class="head"><h2>كيف تطلب</h2></div>', WHY_HTML + '\n    <section>\n      <div class="head"><h2>كيف تطلب</h2></div>'),
    ('<div class="field"><label for="fNote">ملاحظات</label>',
     '<label class="field" style="display:flex;gap:10px;align-items:flex-start;cursor:pointer"><input type="checkbox" id="fSplit" style="margin-top:4px">'
     '<span><b style="font-weight:600">التوصيل على دفعات، مجاناً</b><br><span style="color:var(--muted);font-size:13px">نحفظ شحنتك مبردة ونوصلها على دفعات خلال أربعة أيام من وصولها، وننسق معك الأيام. الأصناف الاستوائية تُسلَّم مع أول دفعة.</span></span></label>'
     '<div class="field"><label for="fNote">ملاحظات</label>'),
    ('<span>البيع بالربطة الكاملة، والسعر المكتوب للغصن.</span>', '<span>تُباع بالربطة الكاملة كما تُشحن من هولندا، والسعر المعروض للساق الواحدة.</span>'), ('<b>اختر الأصناف والكميات</b>', '<b>اختر أصنافك</b>'),
    ('<b>ادفع من الموقع</b><span>مدى أو Apple Pay أو بطاقة، من الموقع مباشرة.</span>',
     '<b>احجز أو ادفع</b><span>احجز بدون دفع ونرسل لك رابط الدفع بعد التأكيد، أو ادفع الحين بمدى أو Apple Pay أو بطاقة أو تمارا. نطلب من هولندا بعد الدفع، وبعدها الطلب ما يتلغى.</span>'),
    ('<b>نجهّز طلبك ونوصله</b><span>داخل الرياض، والتوصيل مجاني.</span>',
     '<b>حجز مسبق وشحنة مجمّعة</b><span>الحجز يُقفل الأحد 5 مساءً. إذا اكتملت الشحنة نوصلها الأربعاء مجاناً داخل الرياض. وإذا ما اكتملت، تختار الشحنة الجاية أو نرجع لك المبلغ كامل لنفس وسيلة الدفع.</span>'),
    ("const PAY_OK_NOTE = '", "const PAY_OK_NOTE = 'حجزك ثابت. نقفل الحجز الأحد 5 العصر، وإذا اكتملت الشحنة نوصله لك الأربعاء. وإذا ما اكتملت، تختار الشحنة الجاية أو نرجع لك المبلغ كامل لنفس وسيلة الدفع.'; const PAY_OK_NOTE_RIYADH = '"),
    ("const PEND_KEY = 'awe_bpending';", "const PEND_KEY = 'awe_hpending';"),
    # «تبي أقل من …؟ سجّل الكمية» is off (Khalid, 8 Nov)
    ("const SHUT_KEY = 'bn';", "const SHUT_KEY = '';"),   # the Riyadh pause switch does not apply to the Holland page   # «أقل من كرتون»: interest that we put together into one box
    ('<span>الأسعار شاملة ضريبة القيمة المضافة. ولو نقص صنف بعد الدفع، نعرض عليك بديل أو نرجع قيمته كاملة</span>',
     '<span>الأسعار شاملة الشحن من هولندا والتخليص والضريبة، والسعر يثبت لك لحظة الدفع</span>'),
    ("const IMG = '/img/n/';", "const IMG = '';   // holland.json carries /img/f|b/<code> paths\nconst NL_CLOSE_H = 17;   // weekly shipment: orders close Sunday 5 pm Riyadh time, the shipment lands in Riyadh on Tuesday"),
    ("fetch('catalog.json'", "fetch('holland.json'"),
    ("const newOrderId = () => { const d = new Date(); return 'BN-'", "const newOrderId = () => { const d = new Date(); return 'NL-'"),   # NL orders: no online payment, price confirmed first
    ("const PAGE_KEY = 'bunches';", "const PAGE_KEY = 'holland';"),
    ("const MIN_ORDER = 0;", "const MIN_ORDER = 0;"),   # Holland pre-orders: at least 3,000 SAR incl. VAT (Khalid, 8 Dec; was 1,000)
    # reserve-now-pay-later is off (Khalid, 8 Nov): Holland orders pay online at checkout
    ('🔒 دفع آمن · لو نقص صنف من طلبك نرجع قيمته كاملة · تحتاج مساعدة؟', '🔒 دفع آمن · لو ما وصلت الشحنة أو نقص صنف نرجع قيمته كاملة · تحتاج مساعدة؟'),   # book now, pay from the link once confirmed (Khalid, 2026-10-27)
    ("kind:'bunch'", "kind:'holland'"),
    ("'awe_bcart'", "'awe_hcart'"),
    (re.compile(r'function deliverDate\(it\)\{.*?\n  return dt;\n\}', re.S), lambda m: NL_JS),   # weekly import: the Tuesday shipment
    ("function paintPromise(){\n  if(!SAME_DAY) return;", "function paintPromise(){\n  if(!SAME_DAY) return paintEta();"),
    ('<li>نوصل داخل الرياض كل أيام الأسبوع، حتى الجمعة.</li>', '<li>الحجز يُقفل الأحد 5 العصر، وإذا اكتملت الشحنة نوصلها داخل الرياض الأربعاء. وإذا ما اكتملت، تختار الشحنة الجاية أو نرجع لك المبلغ كامل لنفس وسيلة الدفع.</li>'),   # weekly import: no 1 pm rule
    ("const SAME_DAY = true;", "const SAME_DAY = false;"),   # same-day rule is for Riyadh stock only
    ('`<button class="chip" type="button" data-f="express" aria-pressed="${state.express}">${esc(dayLabel(iso(deliverDate({ x:true }))))}</button>`', "''"),
    ('${esc(dayLabel(iso(deliverDate(it))))}', '${esc(nlWhen())}'),
    ('<span class="tag${it.x ? \' ex\' : \'\'}">${esc(nlWhen())}</span>', '<span class="tag${it.x ? \' ex\' : \'\'}">${esc(nlTag())}</span>'),   # short pre-order tag on the cards
    ('<span class="pv-badge${it.x ? \' ex\' : \'\'}">${esc(nlWhen())}</span>', '<span class="pv-badge${it.x ? \' ex\' : \'\'}">${esc(nlTag())}</span>'),
    ("<span>شامل الضريبة · ${urgOn() ? 'توصيل مستعجل داخل الرياض' : 'التوصيل مجاني داخل الرياض'}</span>", '<span>شامل الشحن من هولندا والتخليص والضريبة · التوصيل مجاني داخل الرياض</span>'),
    ('`السلام عليكم، طلب بنشات من موقع ${STORE.name}`', '`السلام عليكم، طلب جملة استيراد من هولندا من موقع ${STORE.name}`, \'الطلب ما يتلغى بعد الدفع\''),
    ('<label for="fDate">يوم التوصيل</label>', '<label for="fDate">التاريخ المناسب لك</label>'),
    ('<div class="field" id="dateF"><label for="fDate">التاريخ المناسب لك</label>', '<div class="field" id="dateF" hidden><label for="fDate">التاريخ المناسب لك</label>'),   # pre-order: no date to pick (Khalid, 28 Nov)
    ('<span class="hint" id="dateHint">نوصل كل أيام الأسبوع، حتى الجمعة</span>', '<span class="hint" id="dateHint">نأكد لك موعد التوصيل على الواتساب بعد ما تكتمل الشحنة</span>'),
    ('<p class="hint" style="margin:0">حجز مسبق: الحجز يثبت بالدفع',      # prices move every day: say so up front
     '<p style="margin:2px 0 0;padding:8px 10px;border-radius:8px;background:#FFF6EC;color:#8A5A1F;font-size:13px">'
     'الأسعار تتغير يومياً حسب سوق هولندا والموسم والكميات، والسعر اللي تدفعه هو المكتوب لحظة الدفع.</p>'
     '<p class="hint" style="margin:0">حجز مسبق: الحجز يثبت بالدفع'),
]

for a, b in REPL:
    if isinstance(a, re.Pattern):
        s, n = a.subn(b, s)
    else:
        n = s.count(a); s = s.replace(a, b)
    if not n:
        raise SystemExit('not found: ' + (a.pattern if isinstance(a, re.Pattern) else a)[:90])

# static pages for the main types (holland/<slug>.html) and crawlable links to them under «كيف تطلب»
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_holland_types
MADE = make_holland_types.run() if os.path.exists(os.path.join(R, 'holland.json')) else []
if MADE:
    import make_holland_feed; make_holland_feed.run()   # holland-feed.xml for Google Merchant Center (free listings)
STEPS_END = '</ol>\n    </section>\n  </main>'
if s.count(STEPS_END) != 1:
    raise SystemExit('steps section end not found')
s = s.replace(STEPS_END, '</ol>\n    </section>' + make_holland_types.links_html(MADE) + '\n  </main>')

s, n = re.subn(r'const FAQ = \[.*?\n\];', FAQ.replace('\\', '\\\\'), s, count=1, flags=re.S)
if not n:
    raise SystemExit('FAQ not found')
open(os.path.join(R, 'holland.html'), 'w', encoding='utf-8').write(s)
print('holland.html written')

# small-orders page: the same catalogue, only flowers sold in boxes of up to 20 stems (Khalid, 2026-10-19)
S = 'https://www.awefloral.com'
k = s
SMALL = [
    ("const SMALL_MAX = 0;", "const SMALL_MAX = 20;"),
    ("const MIN_ORDER = 3000;", "const MIN_ORDER = 0;"),   # small-orders page: also 3,000 SAR (Khalid, 8 Dec: all Holland 3,000; was 150)
    (S + '/holland.html', S + '/holland-small.html'),
    (S + '/en/holland.html', S + '/en/holland-small.html'),
    ('href="/en/holland.html"', 'href="/en/holland-small.html"'),
    ('<title>ورد هولندي بالجملة في الرياض · استيراد مباشر أسبوعي | أو فلورا</title>',
     '<title>ورد هولندي بكميات صغيرة في الرياض · كرتون 20 غصن أو أقل | أو فلورا</title>'),
    ('<h1>ورد هولندي بالجملة</h1>', '<h1>ورد هولندي بكميات صغيرة</h1>'),
    ('<meta property="og:title" content="ورد هولندي بالجملة · استيراد مباشر | أو فلورا">',
     '<meta property="og:title" content="ورد هولندي بكميات صغيرة · كرتون 20 غصن أو أقل | أو فلورا">'),
    ('<p style="margin:0;font-size:13px;color:#3A3A3A">بالربطة الكاملة · توصيل مجاني داخل الرياض · شامل الشحن والتخليص والضريبة</p>',
     '<p style="margin:0;font-size:13px;color:#3A3A3A">كل صنف هنا يُطلب بكرتون 20 غصن أو أقل · توصيل مجاني داخل الرياض · شامل الشحن والتخليص والضريبة</p>'
     '<p style="margin:2px 0 0;font-size:13px"><a href="holland.html">تبي كميات أكبر وأسعار أقل للغصن؟ شوف كل أصناف هولندا ←</a></p>'),
    ('"name": "ورد هولندي بالجملة", "about"', '"name": "ورد هولندي بكميات صغيرة", "about"'),
]
for a, b in SMALL:
    n = k.count(a)
    if not n: raise SystemExit('small page: not found: ' + a[:80])
    k = k.replace(a, b)
k = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="ورد هولندي بكميات صغيرة للمحلات والمنسقين والمناسبات: أصناف تُطلب بكرتون 20 غصن أو أقل، من شحنة الثلاثاء للرياض. السعر شامل الشحن والتخليص والضريبة، والتوصيل مجاني.">', k, count=1)
k = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="أصناف هولندية تُطلب بكرتون 20 غصن أو أقل، شحنة كل ثلاثاء للرياض.">', k, count=1)
open(os.path.join(R, 'holland-small.html'), 'w', encoding='utf-8').write(k)
print('holland-small.html written')
# the main Holland page points to the small-orders page
HL = '<p style="margin:0;font-size:13px;color:#3A3A3A">بالربطة الكاملة · توصيل مجاني داخل الرياض · شامل الشحن والتخليص والضريبة</p>'
if s.count(HL) != 1: raise SystemExit('holland hero line not found')
s = s.replace(HL, HL + '<p style="margin:2px 0 0;font-size:13px"><a href="holland-small.html">تبي كمية صغيرة؟ أصناف تُطلب بكرتون 20 غصن أو أقل ←</a></p>')
open(os.path.join(R, 'holland.html'), 'w', encoding='utf-8').write(s)

# ---- the top of the page as one ad: moving photos + headline + two buttons; the details fold away (Khalid, 2026-10-19)
HERO_CSS = '''<style>
.adx-ph{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;border-radius:14px}.adx2{padding:4px 0 2px}.adx2 h1{margin:0;font-size:24px;line-height:1.3}.adx2 p{margin:4px 0 0;font-size:13px;color:var(--muted);line-height:1.6}.adx2 p a{color:inherit;text-decoration:underline;white-space:nowrap}
.adx-re{margin-top:10px;width:100%;padding:11px 14px;border:1px solid var(--ink,#1d1d1d);border-radius:10px;background:#fff;font:inherit;font-size:14px;font-weight:600;cursor:pointer;text-align:start}
.hero-ad #nlEta{display:none}#helpFab{display:none}#cats small.num{display:none}#shopMore{display:grid;gap:8px;margin:18px 0 0}
</style>
<script>
document.addEventListener('DOMContentLoaded', function(){
  var m = document.getElementById('shopMore'), l = document.getElementById('listSec'); if(m && l) l.after(m);   // shop terms under the list
  try { var o = (MY.all() || []).filter(function(x){ return x.kind === 'holland' && (x.lines || []).length; }).sort(function(a, b){ return (b.at || 0) - (a.at || 0); })[0], b = document.getElementById('reLast');
    if(o && b){ b.hidden = false; b.textContent = 'أعد طلبك السابق · ' + (o.lines.length === 1 ? 'صنف واحد' : o.lines.length === 2 ? 'صنفين' : o.lines.length + ' أصناف'); b.onclick = function(){ reorderFrom(o.id); }; } } catch(e){}
});
</script>
<style>
.hero-ad{gap:10px}
.adx{position:relative;border-radius:16px;overflow:hidden;aspect-ratio:16/11;background:#2B2622;color:#fff;isolation:isolate}
.adx-pics img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;animation:adxFade 20s infinite;transform-origin:50% 40%}
.adx-pics img:nth-child(1){animation-delay:0s;opacity:1}.adx-pics img:nth-child(2){animation-delay:4s}.adx-pics img:nth-child(3){animation-delay:8s}.adx-pics img:nth-child(4){animation-delay:12s}.adx-pics img:nth-child(5){animation-delay:16s}
@keyframes adxFade{0%{opacity:0;transform:scale(1)}4%{opacity:1}20%{opacity:1}26%{opacity:0;transform:scale(1.08)}100%{opacity:0}}
.adx::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(20,16,14,0) 30%,rgba(20,16,14,.78) 100%);z-index:1}
.adx-txt{position:absolute;inset:auto 0 0 0;z-index:2;padding:16px 16px 14px;display:grid;gap:6px}
.adx-txt small{font-size:12px;letter-spacing:.02em;opacity:.9}
.adx-txt h1{color:#fff;margin:0;font-size:clamp(24px,7vw,32px);line-height:1.15;text-wrap:balance}
.adx-txt p{margin:0;font-size:13px;opacity:.95}
.adx-cta{display:flex;gap:8px;flex-wrap:wrap;margin-top:4px}
.adx-cta a{display:inline-flex;align-items:center;min-height:40px;padding:0 16px;border-radius:999px;font-weight:700;font-size:14px;text-decoration:none}
.adx-go{background:#fff;color:#1E1A17}.adx-alt{background:rgba(255,255,255,.16);color:#fff;border:1px solid rgba(255,255,255,.45)}
.adx-cta a:focus-visible{outline:2px solid #fff;outline-offset:2px}
.hero-ad #nlEta{margin:0!important;font-size:13px!important;padding:8px 12px!important}
.adx-more{border:1px solid #E7E2DC;border-radius:12px;padding:0 12px;background:#fff}
.adx-more summary{cursor:pointer;padding:11px 0;font-size:13px;font-weight:600;color:#3A3A3A;list-style:none}
.adx-more summary::-webkit-details-marker{display:none}
.adx-more summary::after{content:"＋";float:left;color:#8A8178}.adx-more[open] summary::after{content:"−"}
.adx-more>*:not(summary){margin-bottom:10px}
@media (prefers-reduced-motion:reduce){.adx-pics img{animation:none}.adx-pics img:not(:first-child){display:none}}
</style>'''
PICS = ['peony-red', 'ranunculus-pink', 'hydrangea', 'dahlia-pink', 'peony-pink']

def ad_hero(page, h1, eyebrow, alt_href, alt_txt):
    m = re.search(r'<section class="hero" id="hero">(.*?)\n    </section>', page, re.S)
    if not m: raise SystemExit('hero not found')
    body = m.group(1)
    def take(rx):
        x = re.search(rx, body, re.S)
        if not x: raise SystemExit('hero piece not found: ' + rx[:40])
        return x.group(0)
    shut = take(r'<div class="shut" id="shut" hidden>.*?</div>')
    eta = take(r'<p id="nlEta".*?</p>')
    bulk = take(r'<p class="bulkn" id="bulkNote" hidden></p>')
    shop = take(r'<p class="bulkn" id="shopNote" hidden></p>')
    biz = take(r'<a class="bizc" id="bizCard".*?</a>')
    note = take(r'<p style="margin:2px 0 0;padding:8px 10px;border-radius:8px;background:#FFF6EC.*?</p>')
    hint = take(r'<p class="hint" style="margin:0">حجز مسبق: الحجز يثبت بالدفع.*?</p>')
    tobn = take(r'<p id="toBn" hidden.*?</p>')
    xbtn = take(r'<button class="btn xall" type="button" id="xBtn" hidden></button>')
    pics = ''.join(f'<img src="/img/hero/{p}.webp" alt="" width="960" height="600"' + (' fetchpriority="high"' if i == 0 else ' loading="lazy"') + ' decoding="async">' for i, p in enumerate(PICS))
    # first screen: a short title, then search and the flower types straight away; the shop terms move under the list
    new = f'''
      {shut}
      <img class="adx-ph" src="/img/ws/gerbera-box.webp" alt="كرتون جربيرا من شحنة هولندا" width="960" height="540" fetchpriority="high" decoding="async">
      <div class="adx2"><span id="heroCount" hidden></span><h1>{h1}</h1><p>{eyebrow} · <a href="{alt_href}">{alt_txt}</a></p>
      <button class="adx-re" type="button" id="reLast" hidden></button></div>
      {eta}{shop}
      <div id="shopMore">{xbtn}{tobn}{bulk}
      <details class="adx-more"><summary>للمحلات والشركات · الأسعار · طريقة الطلب</summary>
      {biz}
      {note}{hint}
      </details></div>'''
    page = page[:m.start(1)] + new + page[m.end(1):]
    page = page.replace('<section class="hero" id="hero">', '<section class="hero hero-ad" id="hero">', 1)
    return page.replace('</head>', HERO_CSS + '\n</head>', 1)

# the cleanest supplier photo per flower type (fewest boxes and logos), picked by the private pipeline
_ti = os.path.join(R, 'holland-typeimg.json')
if os.path.exists(_ti):
    _tj = {k: v for k, v in json.load(open(_ti, encoding='utf-8')).items() if os.path.exists(os.path.join(R, v.lstrip('/') + '.webp'))}   # a photo that is gone: the type falls back to its first variety's photo
    _tj = json.dumps(_tj, ensure_ascii=False, separators=(',', ':'))
    s = s.replace('const TYPE_IMG = {};', 'const TYPE_IMG = ' + _tj + ';', 1)
s = ad_hero(s, 'ورد هولندي بالجملة', 'بالربطة الكاملة · السعر شامل الشحن والتخليص والضريبة · توصيل مجاني بالرياض', 'holland-small.html', 'تبي كمية صغيرة؟')
s = s.replace('<a href="holland-small.html">تبي كمية صغيرة؟</a></p>', '<a href="holland-small.html">تبي كمية صغيرة؟</a> · <a href="accessories.html">إكسسوارات المنسّقين</a></p>', 1)
# Floranow mode (13 Dec 2026, Khalid): items come from Floranow, ordered after payment and delivered in 2–4 days;
# no minimum order and no weekly pre-order wording anywhere. The manager keeps a private preview link (?peek) for closed pages.
ETA = 'تاريخ التوصيل مكتوب على كل صنف · توصيل مجاني داخل الرياض'
PEEK_KEY = open(os.path.join(R, '_i18n', 'peek.key')).read().strip() if os.path.exists(os.path.join(R, '_i18n', 'peek.key')) else ''
def fn_mode(h):
    rep = [("function deliverDate(it){ return nlShip().recv; }", "function deliverDate(it){ const r = ryNow(); return new Date(r.year, r.month - 1, r.day + 4); }"),
     ("function nlWhen(){ return 'التوصيل المتوقع ' + nlDay(nlShip().recv) + ' إذا اكتملت الشحنة'; }", "function nlWhen(){ return 'يوصلك خلال 3 إلى 5 أيام'; }"),
     ("function nlTag(){ return 'حجز مسبق · ' + nlDay(nlShip().recv); }", "function nlTag(){ return 'يوصل خلال 3 إلى 5 أيام'; }"),
     ("  const when = s.left <= 24 * 60 ? 'الحجز يُقفل بعد ' + [h ? h + ' س' : '', m ? m + ' د' : ''].filter(Boolean).join(' ') : 'الحجز يُقفل الأحد 5 العصر';", "  const when = 'توصيل مجاني داخل الرياض';"),
     ("<li><div><b>حجز مسبق وشحنة مجمّعة</b><span>الحجز يُقفل الأحد 5 مساءً. إذا اكتملت الشحنة نوصلها الأربعاء مجاناً داخل الرياض. وإذا ما اكتملت، تختار الشحنة الجاية أو نرجع لك المبلغ كامل لنفس وسيلة الدفع.</span></div></li>", "<li><div><b>يوصلك خلال 3 إلى 5 أيام</b><span>نطلبه لك من هولندا بعد ما تدفع، ونوصله مجاناً داخل الرياض. بدون حد أدنى للطلب.</span></div></li>"),
     ("const PAY_OK_NOTE = 'حجزك ثابت. نقفل الحجز الأحد 5 العصر، وإذا اكتملت الشحنة نوصله لك الأربعاء. وإذا ما اكتملت، تختار الشحنة الجاية أو نرجع لك المبلغ كامل لنفس وسيلة الدفع.';", "const PAY_OK_NOTE = 'وصلنا طلبك. نطلبه لك من هولندا ويوصلك في التاريخ المكتوب على الأصناف، ولو احتجنا شي نتواصل معك على الواتساب.';"),
     ('أصناف هولندية مميزة بالجملة، شحنة كل ثلاثاء للرياض، شامل الشحن والتخليص والضريبة.', 'أصناف هولندية بالجملة، توصل الرياض خلال 3 إلى 5 أيام، بدون حد أدنى، شامل الشحن والضريبة.'),
     ("<li>الحجز يُقفل الأحد 5 العصر، وإذا اكتملت الشحنة نوصلها داخل الرياض الأربعاء. وإذا ما اكتملت، تختار الشحنة الجاية أو نرجع لك المبلغ كامل لنفس وسيلة الدفع.</li>", "<li>نطلب طلبك من هولندا بعد الدفع، ويوصلك داخل الرياض مجاناً في التاريخ المكتوب على كل صنف. ولو نقص صنف نرجع لك قيمته كاملة لنفس وسيلة الدفع.</li>"),
     ("وتدفع قبل الأحد 5 العصر عشان يلحق شحنة الثلاثاء.", "وأول ما تدفع نطلبه لك ويوصلك خلال 3 إلى 5 أيام."),
     ("ادفع قبل الأحد 5 العصر عشان يلحق شحنة الثلاثاء.", "أول ما تدفع نطلبه لك ويوصلك خلال 3 إلى 5 أيام."),
     ("لو ما وصلت الشحنة أو نقص صنف نرجع قيمته كاملة", "لو نقص صنف نرجع قيمته كاملة"),
     ('<p class="hint" style="margin:0">حجز مسبق: الحجز يثبت بالدفع ويُقفل الأحد 5 العصر. إذا ما اكتملت الشحنة، تختار الشحنة الجاية أو نرجع لك المبلغ كامل لنفس وسيلة الدفع.</p>', '<p class="hint" style="margin:0">بدون حد أدنى للطلب · يوصلك خلال 3 إلى 5 أيام · توصيل مجاني داخل الرياض.</p>'),
     ("['متى يوصل الطلب؟', 'هولندا بالحجز المسبق. نجمع الحجوزات لين الأحد 5 العصر، وإذا اكتملت الشحنة توصل الرياض الثلاثاء ونوصلها لك الأربعاء. وإذا ما اكتملت، تختار الشحنة الجاية أو نرجع لك المبلغ كامل لنفس وسيلة الدفع.']", "['متى يوصل الطلب؟', 'كل صنف مكتوب عليه تاريخ وصوله لك. نطلبه من هولندا بعد الدفع، ونوصله مجاناً داخل الرياض في هذا التاريخ.']"),
     ("['ليش الكمية بالربطة الكاملة؟', 'نطلب لك من المزارع والمزادات في هولندا بنفس الكمية اللي تنباع فيها هناك، والطلب هناك ما يتلغى. عشان كذا البيع بالربطة الكاملة.']", "['ليش الكمية بالربطة؟', 'نبيع بالربطة (10 أغصان في أغلب الأصناف) عشان تطلب الكمية اللي تحتاجها بس، بدون حد أدنى للطلب.']"),
     ("والحجز يثبت بالدفع، وآخر موعد الأحد 5 العصر. إذا اكتملت الشحنة نطلبها من هولندا، وبعدها الطلب ما يتلغى. وإذا ما اكتملت، تختار الشحنة الجاية أو نرجع لك المبلغ كامل لنفس وسيلة الدفع.", "وأول ما تدفع نطلب طلبك من هولندا، وبعدها الطلب ما يتلغى."),
     ("['لو ما وصلت الشحنة؟', 'لو تأخرت الشحنة أو ما وصلت لأي سبب، نرجع لك المبلغ كامل أو نوصل طلبك مع الشحنة اللي بعدها، والخيار لك.']", "['لو تأخر الطلب؟', 'لو تأخر أو ما وصل لأي سبب، نرجع لك المبلغ كامل أو ننتظره ونوصله لك، والخيار لك.']"),
     ('<li><b>الطلب</b>طوال الأسبوع عبر الموقع</li><li><b>التجميع</b>نوحّد طلبات المحلات في طلب واحد</li><li><b>الشحن</b>جواً مع شحنة الثلاثاء</li>', '<li><b>الطلب</b>أي يوم عبر الموقع، بدون حد أدنى</li><li><b>التوريد</b>نطلبه لك من هولندا بعد الدفع</li><li><b>الوصول</b>خلال 3 إلى 5 أيام</li>'),
     ('من شحنة الثلاثاء للرياض', 'توصل الرياض خلال 3 إلى 5 أيام')]
    for a, b in rep: h = h.replace(a, b)
    h = re.sub(r'\n\s*<img class="adx-ph"[^>]*>', '', h, count=1)
    h = re.sub(r'\n\s*<section class="why" aria-labelledby="whyH">.*?</section>', '', h, count=1, flags=re.S)   # no «why us» essay (Khalid, 13 Dec)   # no banner photo on the import pages (Khalid, 13 Dec)
    h = re.sub(r'(<div class="announce" id="announce">)[^<]*(</div>)', lambda m: m.group(1) + ETA + m.group(2), h, count=1)
    h = re.sub(r'(<p id="nlEta"[^>]*>).*?(</p>)', lambda m: m.group(1) + '<b>' + ETA + '</b>' + m.group(2), h, count=1)
    if PEEK_KEY and 'const PEEK' not in h:
        h = h.replace("if(DATA.closed || (LV", "if((DATA.closed && !PEEK) || (LV"); h = h.replace("function shut(){", "const PEEK = (()=>{ try { const k = new URLSearchParams(location.search).get('peek'); if(k === '%s') localStorage.setItem('awe_peek', k); return localStorage.getItem('awe_peek') === '%s'; } catch(e){ return false; } })();   // closed pages stay open for the manager's own browser\nfunction shut(){" % (PEEK_KEY, PEEK_KEY), 1)
    return h
s = fn_mode(s); k = fn_mode(k)
open(os.path.join(R, 'holland.html'), 'w', encoding='utf-8').write(s)
k = ad_hero(k, 'ورد هولندي بكميات صغيرة', 'كرتون 20 غصن أو أقل · السعر شامل الشحن والتخليص والضريبة · توصيل مجاني', 'holland.html', 'كل الأصناف')
open(os.path.join(R, 'holland-small.html'), 'w', encoding='utf-8').write(k)
print('ad hero on holland.html and holland-small.html')

# ---- pro buyer layout (Khalid, 26 Nov 2026): like a wholesale webshop, in our own look ------------------------------
# - desktop (1024px+): wide page, a fixed side column with the sections and every filter, a dense grid of cards
# - every width: the price per stem is the big number; the pack total is the small line under it
# - the best sellers lead the type grid; each lot names the farm that grew it (never the trading platform)
PRO_CSS = r"""<style id="pro-ui">
.pr.bqt{display:flex;flex-direction:column;align-items:flex-start;gap:1px}
.t .pr.bqt small{order:-1;font-size:15.5px;font-weight:700;color:var(--ink)}
.t .pr.bqt b{display:none}
.type span:nth-of-type(2){color:var(--ink);font-weight:700;font-size:13.5px}
.type .tpk{display:none!important}
.t .gr{font-size:11.5px;color:var(--muted)}
.pro-side{display:none}
@media (min-width:1024px){
  :root{--col:min(1320px,calc(100vw - 48px))}
  .side{display:none!important}
  .app{box-shadow:none}
  body.pro .search{max-width:640px}
  body.pro #filters{display:none}
  body.pro main{display:grid;grid-template-columns:250px minmax(0,1fr);column-gap:32px;align-items:start}
  body.pro main>*:not(.pro-side){grid-column:2;min-width:0}
  body.pro .pro-side{display:grid;grid-column:1;grid-row:1/span 40;position:sticky;top:calc(var(--hh,150px) + 12px);max-height:calc(100vh - var(--hh,150px) - 24px);overflow:auto;padding:16px 2px 24px 0;gap:18px;align-content:start;scrollbar-width:thin}
  .pro-side #cats{display:flex;flex-direction:column;align-items:stretch;overflow:visible;white-space:normal;padding:0;margin:0;gap:4px}
  .pro-side #cats .chip{justify-content:space-between;border-radius:0;width:100%;text-align:start}
  .pro-side #fpanel{position:static;inset:auto;max-width:none;max-height:none;margin:0;padding:0;border:0;border-radius:0;box-shadow:none;animation:none;display:grid;gap:16px;background:none;z-index:auto}
  .pro-side .fend{display:none}
  .types{grid-template-columns:repeat(5,minmax(0,1fr));gap:24px 16px}
  .list{grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:18px 14px;margin-top:10px}
  .row{grid-template-columns:1fr;position:relative;border:1px solid var(--line);padding:0 0 12px;align-content:start;gap:8px}
  .row img,.row .ph{width:100%;height:auto;aspect-ratio:1/1}
  .row .t{padding:0 12px}
  .row .add{position:absolute;top:10px;inset-inline-end:10px}
  body.pro .hero .adx-ph{display:none!important}   /* a laptop screen goes straight to the flowers, not a big banner photo */
  .sheet{width:min(640px,100%)}
  #pSheet .sheet{width:min(860px,100%)}
  .cartbar{width:min(760px,100%)}
}
</style>"""
PRO_JS = r"""<script>
(function(){   // desktop: the sections and the filters move into a side column; back into the header on a narrow window
  const mq = matchMedia('(min-width:1024px)');
  function lay(){
    const m = document.querySelector('main'), p = document.getElementById('fpanel'), c = document.getElementById('cats'), h = document.querySelector('header.top'), f = document.getElementById('filters');
    if(!m || !p || !c || !h || !f) return;
    let a = document.getElementById('proSide');
    if(mq.matches){
      if(!a){ a = document.createElement('aside'); a.id = 'proSide'; a.className = 'pro-side'; m.prepend(a); }
      a.append(c, p); p.hidden = false; document.body.classList.add('pro'); document.body.classList.remove('fopen');
      document.documentElement.style.setProperty('--hh', h.offsetHeight + 'px');
    } else if(a){
      h.insertBefore(c, f); h.insertBefore(p, f.nextSibling); p.hidden = true; a.remove(); document.body.classList.remove('pro');
    }
  }
  lay(); mq.addEventListener('change', lay); addEventListener('load', lay);
})();
</script>"""
PRO_JS_SUB = [
    # best sellers first, then the old order (featured, then the biggest)
    ("return [...m.values()].sort((a, b) => (a.r < b.r ? -1 : a.r > b.r ? 1 : 0) || b.n - a.n || a.k.localeCompare(b.k, 'ar'));",
     "const PRI = ['قراند روز', 'هدرنجا', 'رانونكولس', 'توليب', 'ليسيانثوس', 'أنيمون', 'دلفينيوم', 'أوركيد فاندا', 'قراند بيبي روز', 'أماريليس', 'كريز سبراي', 'قرنفل', 'جبسوفيلا', 'ليليوم'], LAST = /مجفف|محفوظ|أوراق|أغصان|عشب|صنوبر|هليون/, pri = k => { const i = PRI.indexOf(k); return i >= 0 ? i : LAST.test(k) ? 999 : 99; };   // Holland specials first, then the basics, dried and greenery last (Khalid, 28 Nov)\n  return [...m.values()].sort((a, b) => pri(a.k) - pri(b.k) || (a.r < b.r ? -1 : a.r > b.r ? 1 : 0) || b.n - a.n || a.k.localeCompare(b.k, 'ar'));"),
    # the farm, on the card and in the details table
    ("it.q && it.q !== 'A1' ? esc(GRADE[it.q] || it.q) : ''].filter(Boolean).join(' · ')}</span>",
     "it.q && it.q !== 'A1' ? esc(GRADE[it.q] || it.q) : ''].filter(Boolean).join(' · ')}</span>${it.gr ? `<span class=\"gr\">${esc(it.gr)}</span>` : ''}"),
    ("    ['الحيوانات الأليفة', pets ? pets.t : '']\n  ].filter(", "    ['الحيوانات الأليفة', pets ? pets.t : ''], ['المزرعة', it.gr || '']\n  ].filter("),
    # a type's «from» price says what it is for: the stem, the bunch or the piece of its cheapest lot (Khalid, 27 Nov)
    ("if(it.p1 < t.min) t.min = it.p1;", "if(it.p1 < t.min){ t.min = it.p1; t.u = it.u; }"),
    ("t.u === 'pc' ? 'للقطعة' : 'للغصن'", "t.u === 'pc' ? 'للقطعة' : t.u === 'bunch' ? 'للربطة' : 'للغصن'"),
]
def pro_ui(page, name):
    for a, b in PRO_JS_SUB:
        if page.count(a) != 1: raise SystemExit(name + ': pro ui: not found once: ' + a[:70])
        page = page.replace(a, b)
    page = page.replace('</head>', PRO_CSS + '\n</head>', 1)
    i = page.rfind('</body>')
    return page[:i] + PRO_JS + '\n' + page[i:]
for _f in ('holland.html', 'holland-small.html'):
    _p = os.path.join(R, _f)
    _h = pro_ui(open(_p, encoding='utf-8').read(), _f)
    open(_p, 'w', encoding='utf-8').write(_h)
print('pro layout on holland.html and holland-small.html')
