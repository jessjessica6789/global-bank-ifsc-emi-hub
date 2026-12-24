#!/usr/bin/env python3
"""Static IFSC + loan calculator site.  python build.py  |  python build.py ping
Env: LIMIT=500 (test build), DATA_DATE=YYYY-MM-DD, INDEXNOW=1 (ping after build)."""
import csv, json, os, html, re, hashlib, random, math, urllib.request, datetime
import sys

BASE = "https://global-bank-ifsc-emi-hub.onrender.com"
SITE = "Global & India Bank IFSC, SWIFT, MICR & Loan Prepayment Calculator Hub"
KEY = "7eb957f3545445daae0adcbab99f28df"
WA = "919876543210"
COUPON = "VIP0PROC"
# Set ONLY to a page with the lender's written terms for this code. Empty = coupon hidden.
OFFER_TERMS_URL = ""
OUT, PAGE, MAXURL = "dist", 500, 10000
TODAY = datetime.date.today().isoformat()
DATA_DATE = os.environ.get("DATA_DATE", "")
E = lambda s: html.escape(str(s or ""), quote=True)

def slug(s):
    s = str(s or "").strip().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:100] or "x" + hashlib.md5(s.encode()).hexdigest()[:10]

def write(path, text):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full) or ".", exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)

def ld(graph):
    s = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))
    return '<script type="application/ld+json">%s</script>' % s.replace("<", "\\u003c")

def crumbs(items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": n, "item": BASE + u} for i, (n, u) in enumerate(items, 1)]}

CSS = """*{box-sizing:border-box}body{margin:0;font:16px/1.55 system-ui,sans-serif;background:#f6f8f7;color:#14231a;padding-bottom:76px}
main,header,footer{max-width:760px;margin:auto;padding:12px}h1{font-size:1.55rem;line-height:1.2}h2{font-size:1.15rem;margin-top:28px}
a{color:#11703a}.box{background:#fff;border:1px solid #d5e0d9;border-radius:8px;padding:14px;margin:12px 0}
.answer{border-left:5px solid #16a34a}button,.btn{display:inline-block;background:#16a34a;color:#fff;border:0;border-radius:6px;padding:11px 14px;margin:4px 4px 4px 0;font-weight:700;text-decoration:none;cursor:pointer}
input[type=range],select{width:100%;margin:6px 0 14px;accent-color:#16a34a;min-height:32px}.out b{font-size:1.3rem;display:block}
table{width:100%;border-collapse:collapse;font-size:.9rem}td,th{border:1px solid #d5e0d9;padding:6px;text-align:left}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px;padding:0;list-style:none}
.grid a{display:block;background:#fff;border:1px solid #d5e0d9;border-radius:6px;padding:9px}
.bar{position:fixed;bottom:0;left:0;right:0;display:flex;gap:8px;padding:8px;background:#fff;border-top:1px solid #d5e0d9}.bar a{flex:1;text-align:center;margin:0}
@media print{body *{visibility:hidden}#amort,#amort *{visibility:visible}#amort{position:absolute;top:0;left:0;width:100%}}"""

JS = r"""(function(){
var B=document.body,D=B.dataset,$=function(i){return document.getElementById(i)};
var inr=function(n){return '₹'+Math.round(n).toLocaleString('en-IN')};
var t=$('today');if(t)t.textContent=new Date().toLocaleDateString('en-IN',{day:'numeric',month:'long',year:'numeric'});
function sim(P,r,n,x){var e=r?P*r*Math.pow(1+r,n)/(Math.pow(1+r,n)-1):P/n,b=P,I=0,m=0,y=[],yi=0,yp=0;
 while(b>0.5&&m<n){var i=b*r,p=Math.min(b,e-i+x);b-=p;I+=i;yi+=i;yp+=p;m++;if(m%12==0||b<=0.5||m==n){y.push([y.length+1,yp,yi,Math.max(b,0)]);yi=yp=0}}
 return{e:e,I:I,m:m,y:y}}
function calc(){if(!$('amt'))return;var P=+$('amt').value,n=12*$('yrs').value,x=+$('pre').value,r=$('rate').value/1200;
 var a=sim(P,r,n,0),b=sim(P,r,n,x);
 $('vamt').textContent=inr(P);$('vyrs').textContent=n/12;$('vpre').textContent=inr(x);$('vrate').textContent=(+$('rate').value).toFixed(2);
 $('emi').textContent=inr(a.e);$('saved').textContent=inr(a.I-b.I);$('months').textContent=a.m-b.m;
 $('amort').innerHTML='<h2>Amortization summary</h2><p>'+inr(P)+' at '+$('rate').value+'% for '+n/12+' years, extra '+inr(x)+'/month. Estimate only.</p><table><tr><th>Year</th><th>Principal</th><th>Interest</th><th>Balance</th></tr>'+
 b.y.map(function(v){return '<tr><td>'+v[0]+'</td><td>'+inr(v[1])+'</td><td>'+inr(v[2])+'</td><td>'+inr(v[3])+'</td></tr>'}).join('')+'</table>'}
['amt','yrs','pre','rate'].forEach(function(i){if($(i))$(i).addEventListener('input',calc)});calc();
document.addEventListener('click',function(ev){var el=ev.target.closest('[data-copy]');if(!el)return;
 navigator.clipboard.writeText(el.dataset.copy).then(function(){el.textContent='Copied'})});
function waUrl(msg){return 'https://wa.me/'+window.EMPIRE_ACTIVE_WA+'?text='+encodeURIComponent(msg)}
window.EMPIRE_ACTIVE_WA=D.defaultWa;window.EMPIRE_ACTIVE_PHONE=D.defaultWa;window.EMPIRE_COUPON=D.coupon;
window.updateLead=function(){
 var ty=$('ltype'),inc=$('income');
 var msg='Hello, I want help with '+(ty?ty.value:D.service||'a loan')+(inc?', monthly income '+inc.value:'')+' near '+(D.locality||'my area')+' '+(D.pincode||'')+(window.EMPIRE_COUPON?'. Code: '+window.EMPIRE_COUPON:'');
 document.querySelectorAll('.wa').forEach(function(a){a.href=waUrl(msg)});
 document.querySelectorAll('.call').forEach(function(a){a.href='tel:+'+String(window.EMPIRE_ACTIVE_PHONE).replace(/\D/g,'')})};
['ltype','income'].forEach(function(i){if($(i))$(i).addEventListener('change',window.updateLead)});
var s=$('share');if(s)s.href='https://wa.me/?text='+encodeURIComponent(document.title+' '+location.href);
window.updateLead();})();"""

def page(path, title, desc, body, graph, attrs=None):
    a = dict(attrs or {}, **{"default-wa": WA, "coupon": COUPON if OFFER_TERMS_URL else ""})
    data = " ".join('data-%s="%s"' % (k, E(v)) for k, v in a.items())
    url = BASE + path
    graph = graph + [{"@type": "WebPage", "@id": url, "url": url, "name": title, "dateModified": TODAY}]
    write(path.strip("/") + "/index.html" if path != "/" else "index.html",
        '<!doctype html><html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>%s</title><meta name="description" content="%s"><link rel="canonical" href="%s"><link rel="stylesheet" href="/app.css">%s</head>'
        '<body %s><header><a href="/">IFSC &amp; EMI Hub</a> | <a href="/banks/">Banks</a> | <a href="/cities/">Cities</a> | <a href="/pincodes/">Pincodes</a></header>'
        '<main>%s</main><footer><p>Page built %s%s. Today: <span id="today"></span>.</p>'
        '<p>Independent information site, not a bank. Confirm codes, rates and charges with your bank before paying or applying. '
        'WhatsApp enquiries may be shared with a sponsoring loan agent.</p></footer><script src="/app.js"></script></body></html>'
        % (E(title), E(desc), E(url), ld(graph), data, body, TODAY, ("; data dated " + E(DATA_DATE)) if DATA_DATE else "", ))

def slider(i, v, label, lo, hi, step, val, unit=""):
    return '<label for="%s">%s: <strong id="%s"></strong>%s</label><input type="range" id="%s" min="%s" max="%s" step="%s" value="%s">' % (i, label, v, unit, i, lo, hi, step, val)

def calculator(rate):
    return ('<section class="box"><h2>Loan EMI and prepayment calculator</h2>'
        + slider("amt", "vamt", "Loan amount", 50000, 10000000, 50000, 2500000)
        + slider("yrs", "vyrs", "Tenure", 1, 30, 1, 20, " years")
        + slider("pre", "vpre", "Extra monthly prepayment", 0, 25000, 500, 5000)
        + slider("rate", "vrate", "Interest rate", 5, 24, 0.05, rate, "% a year")
        + '<div class="out">Monthly EMI<b id="emi"></b>Total interest saved<b id="saved"></b>Months shaved off<b id="months"></b></div>'
        '<button onclick="window.print()">Print or save PDF</button><a class="btn" id="share">Share on WhatsApp</a></section>')

LEAD = ('<section class="box"><h2>Check what to ask for</h2><label>1. Loan or account type<select id="ltype"><option>Home loan</option><option>Personal loan</option>'
    '<option>Loan balance transfer</option><option>Savings account</option></select></label><label>2. Monthly income<select id="income"><option>under ₹25,000</option>'
    '<option>₹25,000–50,000</option><option>₹50,000–1,00,000</option><option>over ₹1,00,000</option></select></label>'
    '<a class="btn wa">Send my enquiry on WhatsApp</a><p>This is an enquiry, not an approval.</p></section>'
    '<h2>Applying direct or through an agent</h2><table><tr><th></th><th>Bank or its authorised DSA</th><th>Other agent</th></tr>'
    '<tr><td>Identity</td><td>Ask for DSA code and check it with the bank</td><td>May have none</td></tr>'
    '<tr><td>Fees</td><td>Listed in the bank\'s schedule of charges</td><td>May add their own</td></tr>'
    '<tr><td>Safety</td><td colspan="2">Never share an OTP or PIN, or pay into a personal account</td></tr></table>')

def coupon_box():
    if not OFFER_TERMS_URL:
        return ""
    return ('<section class="box"><h2>Offer code %s</h2><p>Zero processing fee aur 0.25%% rate concession ke liye yeh code poochhein. '
        'Lender approval aur <a href="%s">terms</a> lagu.</p><button data-copy="%s">Copy code</button></section>') % (COUPON, E(OFFER_TERMS_URL), COUPON)

def sponsor(city):
    return ('<div id="empire-sponsor-slot" class="box"><small>Advertisement</small><p><strong>Loan DSA or financial advisor in %s?</strong> '
        'Yahan apna sponsored listing lagayein. Partner spot enquiry ke liye message karein.</p>'
        '<a class="btn" href="https://wa.me/%s?text=%s">Ask about sponsoring</a></div>') % (
        E(city), WA, urllib.request.quote("Sponsor enquiry for " + city))

def links(items):
    return '<ul class="grid">%s</ul>' % "".join('<li><a href="%s">%s</a></li>' % (E(u), E(n)) for u, n in items)

def hub(base, title, items, urls):
    pages = max(1, math.ceil(len(items) / PAGE))
    for p in range(pages):
        path = base if p == 0 else "%s%d/" % (base, p + 1)
        nav = links([(base if i == 0 else "%s%d/" % (base, i + 1), "Page %d" % (i + 1)) for i in range(pages)]) if pages > 1 else ""
        t = title + (" (page %d)" % (p + 1) if p else "")
        page(path, t, t + ": branch codes and contacts.", "<h1>%s</h1>%s%s" % (E(t), links(items[p * PAGE:(p + 1) * PAGE]), nav),
             [crumbs([("Home", "/"), (title, base)])])
        urls.append(path)

def branch(r, by_pin, by_city, by_state):
    g = lambda k: (r.get(k) or "").strip()
    name = "%s %s, %s" % (g("bank_name"), g("branch_name"), g("city"))
    path = "/%s/" % r["_slug"]
    codes = [(k, g(c)) for k, c in (("IFSC", "ifsc_code"), ("MICR", "micr_code"), ("SWIFT", "swift_code")) if g(c)]
    answer = "%s: %s. Address landmark: %s, %s, %s %s. Listed interest rate range: %s. Confirm with the bank before use." % (
        name, ", ".join("%s %s" % c for c in codes), g("landmark"), g("locality"), g("city"), g("pincode"), g("interest_rate_range") or "not listed")
    m = re.search(r"\d+(\.\d+)?", g("interest_rate_range"))
    rate = min(24, max(5, float(m.group()))) if m else 8.5
    rng = random.Random(r["_slug"])
    pool = [x for x in by_pin[g("pincode")] if x is not r]
    if len(pool) < 3:
        pool += [x for x in by_city[slug(g("city"))] if x is not r and x not in pool]
    near = rng.sample(pool, min(3, len(pool)))
    cities = [c for c in by_state[g("state")] if c != slug(g("city"))]
    cities = rng.sample(cities, min(3, len(cities)))
    body = ['<h1>%s IFSC code</h1><div class="box answer">%s</div>' % (E(name), E(answer)),
        "".join('<button data-copy="%s">Copy %s</button>' % (E(v), k) for k, v in codes),
        calculator(rate), '<div id="amort"></div>', sponsor(g("city")),
        "<h2>Branch details</h2><table>%s</table>" % "".join("<tr><th>%s</th><td>%s</td></tr>" % (l, E(g(k))) for l, k in (
            ("Service", "service"), ("State", "state"), ("Turnaround", "turnaround"), ("Phone", "phone"), ("WhatsApp", "whatsapp")) if g(k)),
        LEAD, coupon_box()]
    org = {"@type": ["BankOrCreditUnion", "FinancialService"], "name": name, "url": BASE + path,
           "address": {"@type": "PostalAddress", "streetAddress": g("landmark") + ", " + g("locality"), "addressLocality": g("city"),
                       "addressRegion": g("state"), "postalCode": g("pincode")}}
    if g("phone"):
        org["telephone"] = g("phone")
    graph = [crumbs([("Home", "/"), (g("city"), "/city/%s/" % slug(g("city"))), (name, path)]), org]
    if g("faq_q") and g("faq_a"):
        body.append("<h2>%s</h2><p>%s</p>" % (E(g("faq_q")), E(g("faq_a"))))
        graph.append({"@type": "FAQPage", "dateModified": TODAY, "mainEntity": [{"@type": "Question", "name": g("faq_q"),
                      "acceptedAnswer": {"@type": "Answer", "text": g("faq_a")}}]})
    if near:
        body.append("<h2>Nearby branches</h2>" + links([("/%s/" % x["_slug"], "%s %s" % (x["bank_name"], x["branch_name"])) for x in near]))
    if cities:
        body.append("<h2>Other cities in %s</h2>" % E(g("state")) + links([("/city/%s/" % c, by_city[c][0]["city"]) for c in cities]))
    body.append('<div class="bar"><a class="btn call">Call loan desk</a><a class="btn wa">WhatsApp</a></div>')
    page(path, "%s IFSC, MICR, SWIFT | EMI calculator" % name, answer[:158], "".join(body), graph,
         {"slug": r["_slug"], "locality": g("locality"), "service": g("service"), "pincode": g("pincode"), "landmark": g("landmark")})
    return path

def ping():
    urls = []
    for f in sorted(os.listdir(OUT)):
        if re.fullmatch(r"sitemap-\d+\.xml", f):
            with open(os.path.join(OUT, f), encoding="utf-8") as h:
                urls += [html.unescape(u) for u in re.findall(r"<loc>(.*?)</loc>", h.read())]
    for i in range(0, len(urls), MAXURL):
        body = json.dumps({"host": BASE.split("//")[1], "key": KEY, "keyLocation": "%s/%s.txt" % (BASE, KEY), "urlList": urls[i:i + MAXURL]}).encode()
        try:
            q = urllib.request.Request("https://api.indexnow.org/indexnow", body, {"Content-Type": "application/json; charset=utf-8"})
            with urllib.request.urlopen(q, timeout=10) as res:
                print("IndexNow batch", i // MAXURL + 1, res.status)
        except Exception as ex:
            print("IndexNow failed (build unaffected):", ex)

def build():
    rows, seen = [], {"city", "pincode", "bank", "banks", "cities", "pincodes"}
    by_pin, by_city, by_bank, by_state = {}, {}, {}, {}
    with open("data.csv", newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if os.environ.get("LIMIT") and len(rows) >= int(os.environ["LIMIT"]):
                break
            r = {k: (v or "").strip() for k, v in r.items() if k}
            s = base = slug(r.get("slug"))
            n = 2
            while s in seen:
                s, n = "%s-%d" % (base, n), n + 1
            seen.add(s)
            r["_slug"] = s
            rows.append(r)
            by_pin.setdefault(r["pincode"], []).append(r)
            by_city.setdefault(slug(r["city"]), []).append(r)
            by_bank.setdefault(slug(r["bank_name"]), []).append(r)
            by_state.setdefault(r["state"], {})[slug(r["city"])] = 1
    by_state = {k: list(v) for k, v in by_state.items()}
    write("app.css", CSS)
    write("app.js", JS)
    urls = []
    for i, r in enumerate(rows, 1):
        urls.append(branch(r, by_pin, by_city, by_state))
        if i % 10000 == 0:
            print(i, "branch pages", flush=True)
    home = ["<h1>%s</h1>" % E(SITE), calculator(8.5), '<div id="amort"></div>']
    for kind, plural, label, groups, field in (("bank", "banks", "Banks", by_bank, "bank_name"),
            ("city", "cities", "Cities", by_city, "city"), ("pincode", "pincodes", "Pincodes", None, "pincode")):
        groups = groups if groups is not None else {slug(k): v for k, v in by_pin.items()}
        items = []
        for key, members in sorted(groups.items()):
            href, title = "/%s/%s/" % (kind, key), members[0][field]
            items.append((href, title))
            hub(href, "%s %s branches" % (label[:-1] if kind != "city" else "City:", title),
                [("/%s/" % x["_slug"], "%s %s" % (x["bank_name"], x["branch_name"])) for x in members], urls)
        hub("/%s/" % plural, "All " + label.lower(), items, urls)
        top = sorted(items, key=lambda it: -len(groups[it[0].split("/")[2]]))[:48]
        home.append('<h2>%s</h2>%s<a href="/%s/">See all</a>' % (label, links(top), plural))
    page("/", SITE, "Find IFSC, MICR and SWIFT codes and estimate loan prepayment savings.", "".join(home), [crumbs([("Home", "/")])])
    urls.insert(0, "/")
    maps = []
    for n, i in enumerate(range(0, len(urls), MAXURL), 1):
        write("sitemap-%d.xml" % n, '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">%s</urlset>'
              % "".join("<url><loc>%s</loc><lastmod>%s</lastmod></url>" % (E(BASE + u), TODAY) for u in urls[i:i + MAXURL]))
        maps.append("sitemap-%d.xml" % n)
    write("sitemap-index.xml", '<?xml version="1.0" encoding="UTF-8"?><sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">%s</sitemapindex>'
          % "".join("<sitemap><loc>%s/%s</loc><lastmod>%s</lastmod></sitemap>" % (BASE, m, TODAY) for m in maps))
    write("robots.txt", "User-agent: *\nAllow: /\nSitemap: %s/sitemap-index.xml\n" % BASE)
    write("_headers", "/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n")
    write(KEY + ".txt", KEY)
    print("Done: %d branches, %d URLs, %d sitemaps" % (len(rows), len(urls), len(maps)))

if __name__ == "__main__":
    if sys.argv[1:] == ["ping"]:
        ping()
    else:
        build()
        if os.environ.get("INDEXNOW") == "1":
            ping()

# GOOGLE_SEARCH_CONSOLE_ALL_PAGES
from pathlib import Path as _GSCPath

_gsc_tag = '<meta name="google-site-verification" content="bNEd929pKWnv3eiyLRpK56n4W0SSEIggL_geAzB2jk4">'
_gsc_total = 0
_gsc_skipped = 0

for _gsc_file in _GSCPath("dist").rglob("*.html"):
    try:
        _gsc_html = _gsc_file.read_text(encoding="utf-8")
        if _gsc_tag not in _gsc_html:
            _gsc_head = _gsc_html.lower().find("<head")
            if _gsc_head < 0:
                _gsc_skipped += 1
                continue
            _gsc_end = _gsc_html.find(">", _gsc_head)
            if _gsc_end < 0:
                _gsc_skipped += 1
                continue
            _gsc_html = _gsc_html[:_gsc_end + 1] + "\\n" + _gsc_tag + _gsc_html[_gsc_end + 1:]
            _gsc_file.write_text(_gsc_html, encoding="utf-8")
        _gsc_total += 1
    except Exception as _gsc_error:
        print("GSC error:", _gsc_file, _gsc_error)

print("Google verification pages:", _gsc_total)
print("Pages without head:", _gsc_skipped)
