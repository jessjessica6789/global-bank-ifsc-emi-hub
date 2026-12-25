#!/usr/bin/env python3
import os, re, json, html, datetime
from pathlib import Path
from urllib.parse import quote

BASE = "https://global-bank-ifsc-emi-hub.onrender.com"
SITE = "India Banking Information & EMI Calculator Hub"
WA = "919827060887"
KEY = "7eb957f3545445daae0adcbab99f28df"
GSC = "bNEd929pKWnv3eiyLRpK56n4W0SSEIggL_geAzB2jk4"
TODAY = datetime.date.today().isoformat()
OUT = Path("dist")

CSS = """
*{box-sizing:border-box}
body{margin:0;background:#f5f7f6;color:#17251d;font:16px/1.65 system-ui,sans-serif}
header,main,footer{max-width:1000px;margin:auto;padding:16px}
header{background:#102c20;color:white;max-width:none}
header a{color:white;text-decoration:none;margin-right:14px}
h1{font-size:clamp(1.8rem,5vw,2.7rem);line-height:1.2}
h2{line-height:1.3;margin-top:28px}
a{color:#08783d}
.hero,.card,.calculator,.notice{background:white;border:1px solid #dce5df;border-radius:14px;padding:20px;margin:16px 0}
.hero{background:#e8f2eb}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px}
.metric{background:#edf5ef;border-radius:10px;padding:13px;margin:8px 0}
.metric b{display:block;font-size:1.35rem;overflow-wrap:anywhere}
label{display:block;font-weight:600;margin-top:16px}
input[type=range]{width:100%;accent-color:#138347}
button,.btn{display:inline-block;background:#147c43;color:white;border:0;border-radius:8px;padding:12px 17px;text-decoration:none;font-weight:700;cursor:pointer;margin:5px 5px 5px 0}
table{width:100%;border-collapse:collapse}
td,th{padding:10px;border:1px solid #dce5df;text-align:left}
footer{font-size:.9rem;color:#536258}
.small{font-size:.9rem;color:#536258}
"""

JS = r"""
(function(){
const $=id=>document.getElementById(id);
const money=n=>'₹'+Math.round(n).toLocaleString('en-IN');
const today=$('today');
if(today)today.textContent=new Date().toLocaleDateString('en-IN',{day:'numeric',month:'long',year:'numeric'});
function simulate(P,r,payment,extra){
 let bal=P,interest=0,months=0;
 while(bal>0.01&&months<1200){
  let charge=bal*r;
  interest+=charge;
  let principal=Math.min(bal,payment+extra-charge);
  if(principal<=0)return {interest:Infinity,months:Infinity};
  bal-=principal;
  months++;
 }
 return {interest,months};
}
function calculate(){
 if(!$('amount'))return;
 let P=+$('amount').value;
 let years=+$('years').value;
 let annual=+$('rate').value;
 let extra=+$('extra').value;
 let n=years*12,r=annual/1200;
 let emi=r===0?P/n:P*r*Math.pow(1+r,n)/(Math.pow(1+r,n)-1);
 let normal=simulate(P,r,emi,0);
 let faster=simulate(P,r,emi,extra);
 $('amountValue').textContent=money(P);
 $('yearsValue').textContent=years+' years';
 $('rateValue').textContent=annual.toFixed(2)+'%';
 $('extraValue').textContent=money(extra);
 $('emi').textContent=money(emi);
 $('interestSaved').textContent=money(Math.max(0,normal.interest-faster.interest));
 $('monthsSaved').textContent=normal.months-faster.months;
}
['amount','years','rate','extra'].forEach(id=>{
 if($(id))$(id).addEventListener('input',calculate);
});
calculate();
})();
"""

CALCULATOR = """
<section class="calculator" id="calculator">
<h2>Loan EMI and prepayment calculator</h2>
<p>Estimate your monthly EMI and how additional monthly payments may reduce interest and loan duration.</p>
<label>Loan amount: <span id="amountValue"></span></label>
<input id="amount" type="range" min="50000" max="10000000" step="50000" value="2500000">
<label>Loan tenure: <span id="yearsValue"></span></label>
<input id="years" type="range" min="1" max="30" step="1" value="20">
<label>Annual interest rate: <span id="rateValue"></span></label>
<input id="rate" type="range" min="1" max="30" step="0.05" value="8.5">
<label>Extra monthly prepayment: <span id="extraValue"></span></label>
<input id="extra" type="range" min="0" max="100000" step="500" value="5000">
<div class="grid">
<div class="metric">Estimated monthly EMI<b id="emi"></b></div>
<div class="metric">Estimated interest saved<b id="interestSaved"></b></div>
<div class="metric">Months saved<b id="monthsSaved"></b></div>
</div>
<p class="small">Illustrative estimate only. Actual EMI, interest, fees, prepayment limits and savings depend on your lender's terms.</p>
<button onclick="window.print()">Print / Save PDF</button>
</section>
"""

pages = [
("/", "India Banking Information & EMI Calculator",
 "Independent banking information, loan EMI and prepayment calculators.",
 """<section class="hero"><h1>Banking information and loan calculators for India</h1>
<p>Understand banking codes, estimate loan repayments and learn how to check information directly with your bank.</p>
<a class="btn" href="/emi-calculator/">Calculate your EMI</a>
<a class="btn" href="/odisha-banking-guide/">Odisha banking guide</a></section>
<h2>Explore the information centre</h2>
<div class="grid">
<div class="card"><h3>EMI calculator</h3><p>Estimate monthly loan payments.</p><a href="/emi-calculator/">Open calculator</a></div>
<div class="card"><h3>Loan prepayment</h3><p>Estimate interest and tenure savings from extra payments.</p><a href="/loan-prepayment-calculator/">Explore prepayment</a></div>
<div class="card"><h3>IFSC guide</h3><p>Understand the structure and use of IFSC codes.</p><a href="/ifsc-code-guide/">Read guide</a></div>
<div class="card"><h3>MICR guide</h3><p>Learn what MICR codes mean.</p><a href="/micr-code-guide/">Read guide</a></div>
<div class="card"><h3>SWIFT guide</h3><p>Understand international bank identification.</p><a href="/swift-code-guide/">Read guide</a></div>
<div class="card"><h3>Banking safety</h3><p>Protect your account and personal information.</p><a href="/banking-safety/">Read safety guide</a></div>
</div>
<h2>Important information</h2>
<p>This is an independent information website. It is not a bank, lender, credit bureau or government service. It does not verify individual bank branches or publish an unverified branch directory.</p>"""),
("/emi-calculator/", "Loan EMI Calculator India",
 "Estimate monthly loan instalments using loan amount, tenure and annual interest rate.",
 "<h1>Loan EMI calculator</h1><p>Change the loan amount, tenure and interest rate to estimate your monthly instalment.</p>"+CALCULATOR),
("/loan-prepayment-calculator/", "Loan Prepayment and Interest Savings Calculator",
 "Estimate potential interest and tenure savings from additional monthly loan payments.",
 "<h1>Loan prepayment calculator</h1><p>Compare a regular repayment schedule with one that includes an additional monthly payment.</p>"+CALCULATOR),
("/ifsc-code-guide/", "IFSC Code Guide India",
 "Understand IFSC format, bank transfers and how to verify a code.",
 """<h1>IFSC code guide</h1>
<p>IFSC means Indian Financial System Code. It is an alphanumeric identifier used to identify a bank branch for electronic payment systems such as NEFT, RTGS and IMPS.</p>
<h2>How to verify an IFSC</h2>
<ul><li>Check the code using your bank's official website or mobile application.</li>
<li>Confirm the beneficiary name and branch details before transferring money.</li>
<li>Check the code against official bank documentation if you are unsure.</li>
<li>Do not rely on a guessed code or an unverified online listing.</li></ul>
<h2>Important</h2><p>This website does not currently maintain a verified branch-level IFSC database. Do not use example codes for financial transfers.</p>"""),
("/micr-code-guide/", "MICR Code Guide India",
 "Learn what MICR codes identify and how to check bank cheque details.",
 """<h1>MICR code guide</h1>
<p>MICR means Magnetic Ink Character Recognition. MICR information is printed on cheques and helps banking systems identify cheque-processing information.</p>
<h2>Where to check a MICR code</h2>
<p>Check the cheque leaf issued by your bank or ask the bank through its official customer-support channel. Confirm that the cheque and account details are current.</p>
<p>This website does not publish a verified branch-level MICR directory. Never rely on invented or sample MICR values.</p>"""),
("/swift-code-guide/", "SWIFT and BIC Code Guide",
 "Understand SWIFT and BIC identifiers for international payments.",
 """<h1>SWIFT and BIC code guide</h1>
<p>A SWIFT/BIC code identifies a financial institution for international financial messaging and payment routing. Codes may identify a bank or a particular office.</p>
<h2>Before receiving an international transfer</h2>
<ul><li>Ask your bank for its current incoming-remittance instructions.</li>
<li>Confirm the beneficiary name, account number, bank address and currency.</li>
<li>Ask whether an intermediary bank is required.</li>
<li>Check applicable charges and exchange rates.</li></ul>
<p>Do not use example SWIFT codes for real transfers. This website does not maintain a verified SWIFT directory.</p>"""),
("/odisha-banking-guide/", "Odisha Banking Information Guide",
 "Practical guidance for checking bank services and branch details in Odisha.",
 """<h1>Odisha banking information guide</h1>
<p>Use your bank's official channels to confirm branch addresses, working hours, IFSC codes, services and current charges in Odisha.</p>
<h2>Before visiting a branch</h2>
<ul><li>Check the branch address and opening hours directly with the bank.</li>
<li>Confirm whether the service you need is available at that branch.</li>
<li>Carry only the documents requested through official bank instructions.</li>
<li>Never disclose your OTP, PIN, password or full card credentials.</li></ul>
<h2>Loan enquiries</h2><p>Compare the annual interest rate, processing fees, tenure, prepayment conditions and total repayment amount. Ask the lender for a written Key Facts Statement where applicable.</p>
<p>Branch-level information on this website is not independently verified.</p>"""),
("/banking-safety/", "Banking and Digital Payment Safety",
 "Practical tips to protect your bank account, UPI payments and personal information.",
 """<h1>Banking and digital payment safety</h1>
<div class="notice"><strong>Never share your OTP, UPI PIN, ATM PIN or internet banking password.</strong></div>
<ul><li>Use your bank's official website or app.</li>
<li>Do not install remote-access applications at the request of unknown callers.</li>
<li>Do not pay advance fees to a personal account for a promised loan approval.</li>
<li>Verify loan agents and their authorisation directly with the lender.</li>
<li>Check the recipient name before approving a UPI payment.</li>
<li>Report suspicious transactions to your bank immediately.</li></ul>
<p>For suspected cyber financial fraud in India, contact the national cybercrime helpline at 1930 and use the official cybercrime reporting portal.</p>""")
]

OUT.mkdir(exist_ok=True)
for old in OUT.rglob("*.html"):
    old.unlink()

def make_page(path,title,desc,body):
    url=BASE+path
    message=quote("Hello, I have an enquiry about the independent banking information website.")
    graph={"@context":"https://schema.org","@type":"WebPage","name":title,"url":url,"dateModified":TODAY}
    contact=f'<a class="btn" href="https://wa.me/{WA}?text={message}" rel="nofollow">WhatsApp website enquiry</a> <a class="btn" href="tel:+{WA}">Call website contact</a>'
    doc=f"""<!doctype html>
<html lang="en-IN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc,quote=True)}">
<link rel="canonical" href="{url}">
<meta name="google-site-verification" content="{GSC}">
<meta name="robots" content="index,follow">
<link rel="stylesheet" href="/app.css">
<script type="application/ld+json">{json.dumps(graph,ensure_ascii=False).replace("</","<\\/")}</script>
</head><body><header><a href="/">Banking Information Hub</a>
<a href="/emi-calculator/">EMI</a><a href="/ifsc-code-guide/">IFSC</a>
<a href="/odisha-banking-guide/">Odisha</a><a href="/banking-safety/">Safety</a></header>
<main>{body}<section class="card"><h2>Independent website enquiries</h2>
<p>Contact for website-related enquiries only. This number is not a bank helpline and does not represent a lender.</p>{contact}</section></main>
<footer><p>Independent educational information website. Not a bank, lender, financial adviser or government service.</p>
<p>Verify all bank codes, rates, fees and payment instructions directly with the relevant bank or lender.</p>
<p>Page generated {TODAY}. Today: <span id="today"></span>.</p></footer>
<script src="/app.js"></script></body></html>"""
    target=OUT/("index.html" if path=="/" else path.strip("/")+"/index.html")
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(doc,encoding="utf-8")

for path,title,desc,body in pages:
    make_page(path,title,desc,body)

(OUT/"app.css").write_text(CSS,encoding="utf-8")
(OUT/"app.js").write_text(JS,encoding="utf-8")
(OUT/(KEY+".txt")).write_text(KEY,encoding="utf-8")

urls=[BASE+p[0] for p in pages]
sitemap='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(
    '<url><loc>'+html.escape(u)+'</loc><lastmod>'+TODAY+'</lastmod></url>' for u in urls)+'</urlset>'
(OUT/"sitemap.xml").write_text(sitemap,encoding="utf-8")
(OUT/"robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: "+BASE+"/sitemap.xml\n",encoding="utf-8")
(OUT/"_headers").write_text("/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n",encoding="utf-8")

files=list(OUT.rglob("*.html"))
tag='<meta name="google-site-verification" content="'+GSC+'">'
missing=[str(p) for p in files if tag not in p.read_text(encoding="utf-8")]
print("Pages generated:",len(files))
print("Sitemap URLs:",len(urls))
print("Google verification pages:",len(files)-len(missing))
print("Pages missing verification:",len(missing))
print("Fake branch pages generated: 0")
print("WhatsApp contact configured:", "+91 9827060887")
if missing:
    raise SystemExit("ERROR: Verification tag missing from some pages.")
