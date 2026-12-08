"""BeállIT új oldal (C irány, a DESIGN.md szerint): főoldal, 3 szolgáltatás-aloldal, 404 és élesítési fájlok.
Futtatás: python3 build.py -> out/ (ez a Cloudflare Pages kimeneti mappája)"""
import json, re, shutil
from pathlib import Path

LATIN = "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD"
LATIN_EXT = "U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF"


def face(family, stem, weight):
    """Egy betűsúly latin és latin-ext fájlja, unicode-range-dzsel (az ő/ű a latin-extben van)."""
    return "\n".join(f"@font-face{{font-family:'{family}';font-style:normal;font-display:swap;font-weight:{weight};"
                     f"src:url(/fonts/{stem.format(sub=sub)}) format('woff2');unicode-range:{rng}}}"
                     for sub, rng in (("latin", LATIN), ("latin-ext", LATIN_EXT)))


FONTS = "\n".join([
    face("Bricolage Grotesque", "bricolage-grotesque-{sub}-600-normal.woff2", 600),
    face("Bricolage Grotesque", "bricolage-grotesque-{sub}-800-normal.woff2", 800),
    face("Manrope", "manrope-{sub}-400-normal.woff2", 400),
    face("Manrope", "manrope-{sub}-700-normal.woff2", 700),
])

CSS = """
:root{--bg:oklch(98.6% .004 250);--surface:oklch(100% 0 0);--ink:oklch(21.61% .0379 257.18);--muted:oklch(49.45% .0418 262.59);
--line:oklch(89.21% .0157 257.2);--line-strong:oklch(62.76% .0314 261.42);--accent:oklch(49.19% .244 266.37);
--accent-hover:oklch(42.64% .2158 266.32);--soft:oklch(93.35% .0289 275.15);--signal:oklch(85.3% .1628 85.16);
--r-xs:6px;--r-s:12px;--r-l:20px;--shadow:0 24px 48px -32px oklch(0% 0 0 / .22)}
/* G2-sarok csak ott, ahol a böngésző tudja; a squircle azonos sugárral szögletesebb, ezért nagyobb sugár (DESIGN.md) */
@supports (corner-shape:squircle){:root{--r-xs:10px;--r-s:20px;--r-l:36px}*{corner-shape:squircle}}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:400 18px/1.55 'Manrope',sans-serif}
a{color:inherit}
input,button{font:inherit}
:focus-visible{outline:3px solid var(--accent);outline-offset:3px}
h1,h2,h3,h4{text-wrap:balance}
p,li,dd{text-wrap:pretty}
.nw{white-space:nowrap}
.wrap{max-width:1200px;margin:0 auto;padding:0 48px}
.rise{animation:rise .7s cubic-bezier(.2,.7,.2,1) both}
.d1{animation-delay:.08s}.d2{animation-delay:.16s}.d3{animation-delay:.24s}.d4{animation-delay:.32s}
@keyframes rise{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:none}}
@media (prefers-reduced-motion:reduce){.rise{animation:none}*{transition:none!important}}

.top{background:var(--surface);border-bottom:1px solid var(--line)}
.top .wrap{position:relative;display:flex;align-items:center;justify-content:space-between;gap:24px;min-height:76px}
.logo{font-family:'Bricolage Grotesque',sans-serif;font-weight:800;font-size:26px;line-height:1;text-decoration:none;letter-spacing:-.02em}
.logo span{color:var(--accent)}
.nav-desk ul{display:flex;gap:4px;list-style:none;margin:0;padding:0}
.nav-desk a{display:inline-flex;align-items:center;min-height:44px;padding:0 12px;text-decoration:none;font-size:16px;font-weight:700;color:var(--muted)}
.nav-desk a:hover{color:var(--ink)}
.menu{display:none}
.menu summary{list-style:none;cursor:pointer;display:inline-flex;align-items:center;min-height:44px;padding:0 16px;
border:1.5px solid currentColor;border-radius:999px;font-weight:700;font-size:16px}
.menu summary::-webkit-details-marker{display:none}
.menu nav{position:absolute;left:24px;right:24px;top:calc(100% + 8px);z-index:10;background:var(--surface);
border:1px solid var(--line);border-radius:var(--r-l);padding:8px;box-shadow:var(--shadow)}
.menu ul{list-style:none;margin:0;padding:0}
.menu a{display:flex;align-items:center;min-height:48px;padding:0 16px;text-decoration:none;font-size:18px;font-weight:700;border-radius:var(--r-s)}
.menu a:hover{background:var(--soft)}

.btn{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:0 24px;border:0;border-radius:var(--r-s);
font:700 18px/1.2 'Manrope',sans-serif;text-decoration:none;cursor:pointer;transition:background-color .2s,color .2s}
.btn-primary{background:var(--accent);color:var(--surface)}
.btn-primary:hover{background:var(--accent-hover)}
.btn-line{background:none;color:var(--ink);border:1.5px solid var(--ink)}
.btn-line:hover{background:var(--ink);color:var(--surface)}
.btn-small{min-height:44px;padding:0 20px;font-size:16px}
.textlink{display:inline-flex;align-items:center;min-height:44px;font-weight:700;text-decoration:underline;
text-decoration-thickness:1.5px;text-underline-offset:5px}

h1{font-family:'Bricolage Grotesque',sans-serif;font-weight:800;font-size:50.5px;line-height:1.05;letter-spacing:-.03em;margin:0 0 32px}
h2{font-family:'Bricolage Grotesque',sans-serif;font-weight:800;font-size:42.6px;line-height:1.08;letter-spacing:-.02em;margin:0 0 16px}
h3{font-family:'Bricolage Grotesque',sans-serif;font-weight:600;font-size:32px;line-height:1.15;letter-spacing:-.01em;margin:0 0 12px}

.hero{padding:96px 0 64px}
.hero .wrap{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));grid-template-rows:auto auto auto 1fr;column-gap:32px}
.hero .wrap>*{grid-column:1/span 6}
.hero .demo{grid-column:8/span 5;grid-row:1/5;align-self:center;margin:0}
.lead{font-size:24px;line-height:1.45;color:var(--muted);max-width:30ch;margin:0 0 32px}
.actions{display:flex;flex-wrap:wrap;align-items:center;gap:16px 24px}
.meta{margin:48px 0 0;padding:0;list-style:none;display:grid;gap:12px;font-size:16px;color:var(--muted)}
.meta strong{color:var(--ink)}
mark{background:var(--signal);color:var(--ink);font-weight:700;padding:2px 8px;border-radius:var(--r-xs)}
.card{background:var(--surface);border:1px solid var(--line);border-radius:var(--r-l);padding:24px;box-shadow:var(--shadow)}
.card-head{display:flex;align-items:center;justify-content:space-between;margin-bottom:16px}
.salon{font-family:'Bricolage Grotesque',sans-serif;font-weight:600;font-size:20px}
.tag{font-size:14px;font-weight:700;color:var(--accent);background:var(--soft);padding:4px 8px;border-radius:var(--r-xs)}
.try{display:flex;width:100%;align-items:center;justify-content:center;min-height:48px;border:1.5px solid var(--ink);
border-radius:var(--r-s);background:none;color:var(--ink);font:700 18px/1.2 'Manrope',sans-serif;cursor:pointer}
.try:hover{background:var(--ink);color:var(--surface)}
.tabs{display:flex;gap:4px;padding:4px;margin:0 0 16px;background:var(--bg);border:1px solid var(--line);border-radius:var(--r-s)}
.tabs button{flex:1 1 auto;min-height:40px;padding:0 8px;border:0;background:none;border-radius:var(--r-xs);font-size:15px;font-weight:700;color:var(--muted);cursor:pointer;white-space:nowrap}
.tabs [aria-selected=true]{background:var(--surface);color:var(--ink);box-shadow:0 1px 3px oklch(0% 0 0 / .14)}
.shop{list-style:none;margin:0 0 12px;padding:0;display:grid;gap:8px}
.shop li{display:grid;grid-template-columns:minmax(0,1fr) auto 40px;gap:12px;align-items:center;padding:10px 12px 10px 16px;border:1px solid var(--line);border-radius:var(--r-s)}
.shop .n{font-weight:700}.shop .t{display:block;font-size:14px;font-weight:400;color:var(--muted)}.shop .p{font-weight:700;white-space:nowrap}
.shop button{width:40px;height:40px;border:1.5px solid var(--ink);border-radius:var(--r-s);background:none;font-size:22px;line-height:1;color:var(--ink);cursor:pointer}
.shop button:hover{background:var(--ink);color:var(--surface)}
.calc fieldset{border:0;margin:0 0 12px;padding:0;min-width:0}
.calc legend{font-size:14px;font-weight:700;color:var(--muted);margin:0 0 8px;padding:0}
.seg{display:flex;gap:8px}
.seg label{position:relative;flex:1;display:flex;align-items:center;justify-content:center;min-height:40px;padding:0 8px;border:1.5px solid var(--line-strong);border-radius:var(--r-s);font-size:15px;font-weight:700;cursor:pointer}
.seg input{position:absolute;opacity:0;inset:0;margin:0;cursor:pointer}
.seg label:has(input:checked){border:2px solid var(--accent);background:var(--soft)}
.seg label:has(input:focus-visible),.extra:has(input:focus-visible){outline:3px solid var(--accent);outline-offset:2px}
.extra{display:flex;align-items:center;gap:10px;min-height:40px;font-size:15px;font-weight:700;cursor:pointer}
.extra input{width:18px;height:18px;margin:0;accent-color:var(--accent)}
.total{display:flex;justify-content:space-between;align-items:baseline;margin:4px 0 16px;padding-top:12px;border-top:1px solid var(--line);font-size:16px;color:var(--muted)}
.total output{font-family:'Bricolage Grotesque',sans-serif;font-weight:800;font-size:24px;color:var(--ink)}
.demo figcaption{margin-top:12px;font-size:14px;color:var(--muted);text-align:center}

.sec-head{margin-bottom:64px}
.sec-head h2{margin:0 0 16px}
.sec-head p{margin:0;color:var(--muted);max-width:60ch}
.check{list-style:none;margin:0;padding:0}
.check li{position:relative;padding:4px 0 4px 32px}
.check li::before{content:"";position:absolute;left:4px;top:12px;width:12px;height:7px;border-left:2px solid var(--accent);
border-bottom:2px solid var(--accent);transform:rotate(-45deg)}

.services{background:var(--surface);border-top:1px solid var(--line);padding:64px 0}
.offer{border-top:1px solid var(--line)}
.offer-row{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:32px;padding:48px 0;border-bottom:1px solid var(--line)}
.offer-row>div{grid-column:1/span 5}
.offer-row>div p{margin:0;color:var(--muted)}
.offer-row .check{grid-column:6/span 5}
.offer-row .price{grid-column:11/span 2;margin:0;text-align:right;font-weight:700;white-space:nowrap}
.more-title{font-size:24px;margin:96px 0 24px}
.more{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));column-gap:64px}
.more>div{padding:24px 0;border-top:1px solid var(--line)}
.more h4{font-size:18px;margin:0 0 4px}
.more p{margin:0;font-size:16px;color:var(--muted)}
.bottom{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:32px;margin-top:96px;align-items:center}
.start{grid-column:1/span 6;background:var(--soft);border-radius:var(--r-l);padding:32px}
.start-title{font-family:'Bricolage Grotesque',sans-serif;font-weight:600;font-size:24px;line-height:1.2;margin:0 0 8px}
.start p:last-child{margin:0}
.price-note{grid-column:8/span 5}
.price-note p{margin:0 0 24px;color:var(--muted)}
.price-note strong{color:var(--ink)}

.work{padding:64px 0}
.work .wrap>h2{margin-bottom:64px}
.case{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:32px;align-items:center;margin:0 0 96px}
.case-text{grid-column:1/span 5;grid-row:1}
.case .shot{grid-column:7/span 6;grid-row:1}
.flip .case-text{grid-column:8/span 5}
.flip .shot{grid-column:1/span 6}
.status{font-size:16px;font-weight:700;color:var(--accent);margin:0 0 12px}
.case-text p:not(.status){margin:0 0 16px}
.shot,.slot{margin:0;display:flex;align-items:center;justify-content:center;padding:32px;text-align:center;font-size:16px;
color:var(--muted);border:1.5px dashed var(--line-strong);border-radius:var(--r-l)}
.shot{aspect-ratio:4/3}
.slot{min-height:192px}

.how{background:var(--surface);border-top:1px solid var(--line);padding:64px 0}
.how-intro{color:var(--muted);margin:0 0 64px;max-width:52ch}
.path{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:32px}
.path li{position:relative;padding-top:32px;border-top:2px solid var(--line)}
.path li::before{content:"";position:absolute;top:-7px;left:0;width:12px;height:12px;border-radius:50%;background:var(--accent)}
.when{font-family:'Bricolage Grotesque',sans-serif;font-weight:600;font-size:18px;color:var(--accent);margin:0 0 12px}
.path h3{font-family:'Manrope',sans-serif;font-size:20px;font-weight:700;line-height:1.3;letter-spacing:0;margin:0 0 8px}
.path p{margin:0;font-size:16px;color:var(--muted)}

.ask{background:var(--soft);padding:64px 0}
.ask-grid{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:32px;align-items:start}
.ask-main{grid-column:1/span 6}
.ask-lead{margin:0 0 24px}
.ask .check{margin:0 0 32px}
.promo{margin:32px 0 8px;font-size:16px}
.ref{margin:0;font-size:16px;color:var(--muted)}
.callback{grid-column:8/span 5;padding:32px}
.callback h3{font-size:24px;margin:0 0 8px}
.callback>p{margin:0 0 24px;font-size:16px;color:var(--muted)}
.callback label,.callback legend{display:block;font-weight:700;font-size:16px;margin:0 0 8px;padding:0}
.callback input:not([type=radio]){display:block;width:100%;min-height:48px;padding:0 16px;margin:0 0 24px;
border:1.5px solid var(--line-strong);border-radius:var(--r-s);background:var(--surface);color:var(--ink);font:inherit}
.callback fieldset{border:0;margin:0 0 24px;padding:0;min-width:0}
.chips{display:flex;flex-wrap:wrap;gap:8px}
.callback .chip{display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:0 16px;margin:0;
border:1.5px solid var(--line-strong);border-radius:var(--r-s);cursor:pointer}
.callback .chip:has(input:checked){border-color:var(--accent);background:var(--soft)}
.chip input{margin:0;accent-color:var(--accent)}
.fine{font-size:14px;color:var(--muted);margin:0 0 24px}
.fine a{color:var(--ink)}
.callback .btn{width:100%}

.faq{padding:64px 0}
.faq-grid{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:32px;align-items:start}
.faq-side{grid-column:1/span 4;position:sticky;top:32px}
.faq-side p{margin:0;color:var(--muted)}
.faq-side a{color:var(--ink);font-weight:700}
.faq-list{grid-column:6/span 7}
.faq-list h3{font-size:24px;margin:48px 0 8px}
.faq-list h3:first-child{margin-top:0}
.faq details{border-bottom:1px solid var(--line)}
.faq summary{display:flex;justify-content:space-between;align-items:center;gap:24px;min-height:64px;padding:12px 0;
font-weight:700;cursor:pointer;list-style:none}
.faq summary::-webkit-details-marker{display:none}
.faq summary::after{content:"";flex:none;width:10px;height:10px;margin-right:8px;border-right:2px solid var(--ink);
border-bottom:2px solid var(--ink);transform:translateY(-3px) rotate(45deg);transition:transform .2s}
.faq details[open] summary::after{transform:translateY(3px) rotate(-135deg)}
.faq details p{margin:0 0 24px;color:var(--muted);max-width:60ch}

.foot{background:var(--surface);border-top:1px solid var(--line);padding:64px 0 48px}
.foot-grid{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:32px;align-items:start}
.foot .logo{grid-column:1/span 4}
.foot-col{grid-column:span 3}
.foot-grid>.foot-col:first-of-type{grid-column:7/span 3}
.foot-h{margin:0 0 12px;font-size:14px;font-weight:700;color:var(--muted)}
.foot ul{list-style:none;margin:0;padding:0;font-size:16px}
.foot-bottom{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px 24px;margin-top:48px;padding-top:24px;border-top:1px solid var(--line);font-size:14px;color:var(--muted)}
.foot-bottom .copy{margin:0}
.foot-bottom a{color:var(--ink)}
.foot li+li{margin-top:8px}
.copy{margin:48px 0 0;font-size:14px;color:var(--muted)}

@media (max-width:1200px){h1{font-size:42.6px}}
@media (max-width:860px){
.nav-desk{display:none}.menu{display:block;order:2}
.top .wrap{gap:8px}
.top .btn{order:1;margin-left:auto;padding:0 16px}
.top .btn .lg{display:none}
.wrap{padding:0 24px}
.top .wrap{min-height:72px}
h2{font-size:31.25px}
h3{font-size:25px}
.lead{font-size:20px}
.hero{padding:32px 0 96px}
.services,.work,.how,.ask,.faq{padding:48px 0}
/* egy hasáb: flex, így a DOM-sorrend számít, a rácsbeli helyek nem */
.hero .wrap,.sec-head,.offer-row,.bottom,.case,.ask-grid,.faq-grid,.foot-grid{display:flex;flex-direction:column;align-items:stretch}
.offer-row .price{text-align:left}
.hero .demo{margin:0 0 32px}
/* mobilon a gomb a demó alá jön, hogy az első képernyőn legyen; a bevezető mondat (nincs benne link) utána */
.hero .lead{order:1;margin:24px 0 0}
.hero .meta{order:2;margin-top:32px}
.sec-head{gap:0;margin-bottom:48px}
.offer-row{gap:16px;padding:32px 0}
.more{grid-template-columns:minmax(0,1fr)}
.more-title{margin:64px 0 16px}
.bottom{gap:32px;margin-top:64px}
.case{gap:24px;margin-bottom:64px}
.how-intro{margin-bottom:48px}
.path{grid-template-columns:minmax(0,1fr);gap:0}
.path li{border-top:0;border-left:2px solid var(--line);padding:0 0 32px 24px}
.path li::before{top:4px;left:-7px}
.ask-grid{gap:48px}
.callback{padding:24px}
.faq-side{position:static}
.foot-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:32px 16px}.foot-grid>.foot-col,.foot-grid>.foot-col:first-of-type{grid-column:auto}.foot .logo{grid-column:1/-1}
}
@media (max-width:600px){
h1{font-size:39px}
.card{padding:16px}
}
"""

# ===== Kiegészítések a v0 után: minták, kérdőív-ablak, bemutatkozás, aloldalak =====
CSS += """
.demo-note{margin:0 0 16px;padding:12px 16px;background:var(--soft);border-radius:var(--r-s);font-size:15px}
.demo-note a{font-weight:700}
.sub{grid-column:1/span 6;font-size:24px;line-height:1.4;margin:-8px 0 24px;max-width:30ch}
.hero .sub+.demo+.lead{font-size:20px}
[hidden]{display:none!important}
.hero .wrap{grid-template-rows:auto auto auto auto 1fr}
.hero .demo{grid-row:1/6}
input,textarea,select{font:inherit}

.case-incl{grid-column:7/span 6;grid-row:1;margin:0;padding:32px}
.incl-title{font-family:'Bricolage Grotesque',sans-serif;font-weight:600;font-size:20px;margin:0 0 12px}
.case-incl .check{margin:0}
.case-incl .fine{margin:0}
.svc-link{display:inline-flex;align-items:center;min-height:44px;margin-top:8px;font-weight:700;font-size:16px;text-underline-offset:5px}

.about{padding:64px 0}
.about-grid{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:32px;align-items:start}
.about h2{grid-column:1/span 4;margin:0}
.about-text{grid-column:6/span 7}
.about-text p{margin:0 0 24px;max-width:60ch}
.about-sign{font-family:'Bricolage Grotesque',sans-serif;font-weight:600;font-size:22px;margin:32px 0 0}
.about-sign span{display:block;font-family:'Manrope',sans-serif;font-weight:400;font-size:16px;color:var(--muted)}

.page-hero{padding:96px 0 64px}
.crumb{margin:0 0 24px;font-size:16px;font-weight:700;color:var(--muted)}
.crumb a{color:var(--muted);text-underline-offset:4px}
.page-hero h1{max-width:17ch}
.page-hero .lead{max-width:46ch}
.area{margin:0 0 32px;font-size:16px;color:var(--muted);max-width:60ch}
.facts{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:32px;margin:64px 0 0}
.facts div{border-top:2px solid var(--line);padding-top:16px}
.facts dt{font-size:14px;font-weight:700;color:var(--muted)}
.facts dd{margin:4px 0 0;font-family:'Bricolage Grotesque',sans-serif;font-weight:600;font-size:24px}
.facts small{display:block;font-family:'Manrope',sans-serif;font-weight:400;font-size:15px;color:var(--muted);margin-top:4px}
.sub-sec{padding:64px 0;border-top:1px solid var(--line)}
.sub-sec.alt{background:var(--surface)}
.sub-grid{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:32px;align-items:start}
.sub-grid h2{grid-column:1/span 4;margin:0}
.sub-body{grid-column:6/span 7}
.sub-body>p{margin:0 0 24px;max-width:60ch}
.demo-sub{margin:0 0 32px;max-width:560px}
.sub-body .check li{padding-top:8px;padding-bottom:8px}
.sub-body .check li::before{top:16px}
.related{list-style:none;margin:0;padding:0;display:grid;gap:8px}
.related a{display:inline-flex;align-items:center;min-height:44px;font-weight:700;text-underline-offset:5px}
.nf{padding:64px 0}
.nf p{color:var(--muted);max-width:50ch}

html.q-lock{overflow:hidden}
.qdlg{width:min(640px,calc(100% - 32px));max-height:calc(100dvh - 32px);padding:0;border:0;border-radius:var(--r-l);background:var(--surface);color:var(--ink);
box-shadow:0 32px 64px -24px oklch(0% 0 0 / .35);overflow:hidden}
.qdlg::backdrop{background:oklch(21.61% .0379 257.18 / .55)}
.qdlg[open]{animation:q-in .25s cubic-bezier(.2,.7,.2,1)}
.qdlg.closing{animation:q-out .2s ease forwards}
@keyframes q-in{from{opacity:0;transform:translateY(12px)}}
@keyframes q-out{to{opacity:0;transform:translateY(12px)}}
.quote{display:flex;flex-direction:column;max-height:calc(100dvh - 32px)}
.qtop{display:flex;align-items:center;gap:16px;padding:12px 12px 12px 24px;border-bottom:1px solid var(--line)}
.qbar{flex:1;height:6px;background:var(--soft);border-radius:999px;overflow:hidden}
.qbar i{display:block;height:100%;width:0;background:var(--accent);transition:width .3s}
.qcount{font-size:14px;font-weight:700;color:var(--muted);font-variant-numeric:tabular-nums}
.qclose{flex:none;width:44px;height:44px;display:grid;place-items:center;border:0;background:none;border-radius:var(--r-s);cursor:pointer;color:var(--ink)}
.qclose:hover{background:var(--soft)}
.qclose svg{width:22px;height:22px;stroke:currentColor;stroke-width:2;fill:none}
.qbody{flex:1;overflow:auto;padding:24px}
.qbody h3{font-size:25px;margin:0 0 8px}
.qbody h3:focus{outline:none}
.qhint{margin:0 0 16px;font-size:16px;color:var(--muted)}
.qhint a{color:var(--ink)}
.qopts{display:grid;gap:8px}
.opt{display:flex;align-items:center;min-height:48px;padding:10px 16px;border:1.5px solid var(--line-strong);border-radius:var(--r-s);background:var(--surface);
color:var(--ink);font:700 16px/1.3 'Manrope',sans-serif;text-align:left;cursor:pointer}
.opt:hover{border-color:var(--ink)}
.opt[aria-pressed=true]{border:2px solid var(--accent);background:var(--soft);padding:9px 15px}
.fields{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;margin:16px 0}
.fields.one{grid-template-columns:minmax(0,1fr)}
.fields label{display:grid;gap:6px;font-size:15px;font-weight:700}
.fields .wide{grid-column:1/-1}
.fields input,.qbody textarea{width:100%;min-height:48px;padding:10px 14px;border:1.5px solid var(--line-strong);border-radius:var(--r-s);background:var(--surface);color:var(--ink);font:400 16px/1.4 'Manrope',sans-serif}
.qbody textarea{resize:vertical}
.hp{position:absolute!important;left:-9999px;width:1px;height:1px;overflow:hidden}
.qerr{margin:0;padding:0 24px;color:oklch(48% .19 27);font-weight:700;font-size:15px}
.qerr:not(:empty){padding-bottom:12px}
.callback .qerr{padding:0;margin:0 0 16px}
.shake{animation:shake .35s}
@keyframes shake{25%{transform:translateX(-4px)}75%{transform:translateX(4px)}}
.qfoot{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:16px 24px;border-top:1px solid var(--line)}
.btn-ghost{background:none;color:var(--ink);text-decoration:underline;text-underline-offset:4px;padding:0 8px}
.qsum{white-space:pre-wrap;font-size:15px;background:var(--bg);border:1px solid var(--line);border-radius:var(--r-s);padding:16px;margin:16px 0}
.qsend{display:flex;flex-wrap:wrap;gap:12px}
.fwd{animation:q-fwd .25s}.back{animation:q-back .25s}
@keyframes q-fwd{from{opacity:0;transform:translateX(16px)}}
@keyframes q-back{from{opacity:0;transform:translateX(-16px)}}
.qs-hint{margin:12px 0 0;font-size:16px;color:var(--muted)}
.qs-hint:empty{display:none}
@media (prefers-reduced-motion:reduce){.qdlg[open],.qdlg.closing,.fwd,.back,.shake{animation:none}}
@media (max-width:860px){
.about,.page-hero,.sub-sec,.nf{padding:48px 0}
.about-grid,.sub-grid{display:flex;flex-direction:column;align-items:stretch;gap:24px}
.case-incl{padding:24px}
.facts{grid-template-columns:minmax(0,1fr);gap:16px;margin-top:48px}
.sub{margin:-16px 0 24px;font-size:19px}
}
@media (max-width:600px){
/* az első képernyőn maradjon a gomb: a lépéssor és a térközök mobilon szűkebbek */
.hero{padding-top:24px}
.tabs,.card-head{margin-bottom:12px}
.demo figcaption{margin-top:8px}
.qdlg{width:100%;max-width:100%;margin:auto 0 0;border-radius:var(--r-l) var(--r-l) 0 0}
.quote{max-height:92dvh}
.fields{grid-template-columns:minmax(0,1fr)}
.qbody{padding:20px}
}
.booking { overflow-anchor: none; }
.booking-body { padding: 0; display: grid; grid-template-columns: minmax(0, 1fr); gap: 22px; }
.bstep, .bstep-body > *, .bstep-inner, .dayline { min-width: 0; }
.bstep-body { grid-template-columns: minmax(0, 1fr); }
.bopts { display: flex; flex-wrap: wrap; gap: 8px; }
.bopt { border: 1.5px solid var(--line-strong); background: var(--surface); border-radius: 10px; padding: 9px 13px; font: 500 0.92rem 'Manrope',sans-serif; color: var(--ink); cursor: pointer; text-align: left; font-variant-numeric: tabular-nums; }
.bopt small { display: block; color: var(--muted); font-size: 0.78rem; }
.bopt:hover:not(:disabled) { border-color: var(--accent); }
.bopt[aria-pressed="true"] { border-color: var(--accent); background: var(--soft); }
.bopt:disabled { color: #A3ADBD; text-decoration: line-through; cursor: not-allowed; background: var(--bg); }
.bfields { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 12px; }
.bfields label { display: grid; gap: 4px; font-size: 0.85rem; font-weight: 700; }
.bfields input { width: 100%; min-width: 0; font: 400 1rem 'Manrope',sans-serif; padding: 10px 12px; border: 1.5px solid var(--line-strong); border-radius: 10px; background: var(--surface); color: var(--ink); }
.bfields input:focus { border-color: var(--accent); outline: none; }
.booking-foot { display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap; border-top: 1px solid var(--line); padding-top: 18px; }
.bk-summary { font-size: 0.92rem; color: var(--muted); }
.bk-summary b { color: var(--ink); }
.btn:disabled { opacity: .4; cursor: not-allowed; transform: none; }
.bk-err { color: #B42318; font-size: 0.88rem; }
.bdone { padding: 34px 22px; display: grid; gap: 14px; text-align: left; }
.bdone .bcheck { width: 48px; height: 48px; border-radius: 50%; background: var(--accent); color: #fff; display: grid; place-items: center; font-size: 1.5rem; font-weight: 800; }
.bticket { background: var(--bg); border-radius: 12px; padding: 16px; display: grid; gap: 4px; font-variant-numeric: tabular-nums; }
@media (max-width: 480px) { .bfields { grid-template-columns: minmax(0, 1fr); } }
.dayline { margin: 0 0 18px; }
.dl-read { display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 6px 12px; margin-bottom: 14px; }
.dl-read strong { white-space: nowrap; font-family: 'Bricolage Grotesque',sans-serif; font-weight: 800; font-size: 1.7rem; line-height: 1; letter-spacing: -.01em; font-variant-numeric: tabular-nums; color: var(--ink); }
.dl-read strong.empty { color: #A3ADBD; font-size: 1.15rem; }
.dl-read small { color: var(--muted); font-size: .76rem; line-height: 1.3; text-align: right; max-width: 48%; }
.dl-track { position: relative; height: 10px; border-radius: 99px; background: #D3D9E2; cursor: pointer; touch-action: pan-y; -webkit-user-select: none; user-select: none; }
.dl-track.dragging { cursor: grabbing; }
.dl-track.dragging .dl-pick { transition: none; transform: scaleY(1.25); }
.dl-track::before { content: ""; position: absolute; inset: -16px 0; }
.dl-busy { position: absolute; top: 2px; bottom: 2px; border-radius: 99px; background: var(--signal); pointer-events: none; }
.dl-pick { position: absolute; top: -4px; bottom: -4px; cursor: grab; border-radius: 99px; background: var(--accent); box-shadow: 0 0 0 4px var(--soft), 0 6px 14px -4px oklch(0% 0 0 / .3); transition: left .35s cubic-bezier(.2,.8,.2,1), width .35s cubic-bezier(.2,.8,.2,1); pointer-events: none; }
.dl-hours { position: relative; height: 14px; margin-top: 10px; font-size: .68rem; color: #8B97AC; font-variant-numeric: tabular-nums; }
.dl-hours span { position: absolute; top: 0; transform: translateX(-50%); }
.dl-hours span::before { content: ""; position: absolute; left: 50%; top: -6px; width: 1px; height: 3px; background: #C6CFDB; }
.dl-hours span:first-child { transform: none; }
.dl-hours span:first-child::before { left: 0; }
.dl-hours span:last-child { transform: translateX(-100%); }
.dl-hours span:last-child::before { left: auto; right: 0; }
.dl-legend { display: flex; flex-wrap: wrap; gap: 4px 14px; margin-top: 8px; font-size: .72rem; color: var(--muted); }
.dl-legend i { display: inline-block; width: 8px; height: 8px; border-radius: 99px; margin-right: 5px; vertical-align: 1px; }
.booking-body { gap: 10px; }
.booking-foot { margin-top: 8px; }
.bstep { border: 1px solid var(--line); border-radius: 14px; background: var(--surface); transition: border-color .3s, box-shadow .3s, background .3s; }
.bstep.open { border-color: color-mix(in srgb, var(--accent) 45%, var(--line)); box-shadow: 0 10px 26px -18px oklch(0% 0 0 / .3); }
.bstep.locked { background: var(--bg); }
.bstep-head { width: 100%; display: flex; align-items: center; gap: 12px; padding: 13px 16px; border: 0; background: none; font: inherit; color: var(--ink); text-align: left; cursor: pointer; border-radius: 14px; }
.bstep.locked .bstep-head { cursor: not-allowed; color: #A3ADBD; }
.bstep-num { flex: none; position: relative; width: 28px; height: 28px; border-radius: 50%; display: grid; place-items: center; font: 800 .85rem 'Bricolage Grotesque',sans-serif; background: var(--bg); color: var(--muted); border: 1.5px solid var(--line); transition: background .3s, color .3s, border-color .3s, transform .35s cubic-bezier(.34,1.56,.64,1); }
.bstep-num svg { position: absolute; width: 16px; height: 16px; fill: none; stroke: #fff; stroke-width: 3; stroke-linecap: round; stroke-linejoin: round; stroke-dasharray: 24; stroke-dashoffset: 24; transition: stroke-dashoffset .35s .1s ease-out; }
.bstep.open .bstep-num { background: var(--accent); border-color: var(--accent); color: #fff; transform: scale(1.06); }
.bstep.is-done:not(.open) .bstep-num { background: var(--accent); border-color: var(--accent); }
.bstep.is-done:not(.open) .bstep-num span { opacity: 0; }
.bstep.is-done:not(.open) .bstep-num svg { stroke-dashoffset: 0; }
.bstep-title { font-weight: 700; font-size: .95rem; white-space: nowrap; }
.bstep-sum { flex: 1; min-width: 0; text-align: right; color: var(--muted); font-size: .85rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; font-variant-numeric: tabular-nums; opacity: 0; transform: translateX(8px); transition: opacity .3s, transform .3s; }
.bstep.is-done:not(.open) .bstep-sum { opacity: 1; transform: none; }
.bstep-chev { flex: none; width: 9px; height: 9px; border-right: 2px solid currentColor; border-bottom: 2px solid currentColor; transform: rotate(45deg) translate(-2px, -2px); opacity: .5; transition: transform .35s cubic-bezier(.2,.8,.2,1); margin-left: auto; }
.bstep-sum + .bstep-chev { margin-left: 0; }
.bstep.open .bstep-chev { transform: rotate(-135deg) translate(-2px, -2px); }
.bstep-body { display: grid; grid-template-rows: 0fr; transition: grid-template-rows .45s cubic-bezier(.2,.8,.2,1); }
.bstep.open .bstep-body { grid-template-rows: 1fr; }
.bstep-inner { min-height: 0; overflow: hidden; padding: 0 16px; opacity: 0; transform: translateY(-6px); transition: opacity .3s, transform .35s, padding .45s; }
.bstep.open .bstep-inner { padding: 4px 16px 16px; opacity: 1; transform: none; transition-delay: .08s; }
.bstep-next { margin-top: 14px; }
@media (max-width: 480px) { .bstep-head { padding: 12px 12px; gap: 10px; } .bstep-inner, .bstep.open .bstep-inner { padding-left: 12px; padding-right: 12px; } }
.bopt { transition: border-color .2s, background .2s, transform .2s cubic-bezier(.34,1.56,.64,1); }
.bopt:hover:not(:disabled) { transform: translateY(-2px); }
.bopt:active:not(:disabled) { transform: scale(.95); }
.bopt.just { animation: pop .35s cubic-bezier(.34,1.56,.64,1); }
.bopt.enter { animation: rise .35s cubic-bezier(.2,.8,.2,1) backwards; animation-delay: calc(var(--i) * 22ms); }
.bfields input { transition: border-color .2s, box-shadow .2s; }
.bfields input:focus { box-shadow: 0 0 0 4px var(--soft); }
.bk-err.shake { animation: shake .4s; }
.bdone > * { animation: rise .5s cubic-bezier(.2,.8,.2,1) backwards; }
.bdone > :nth-child(2) { animation-delay: .15s; } .bdone > :nth-child(3) { animation-delay: .25s; } .bdone > :nth-child(4) { animation-delay: .35s; } .bdone > :nth-child(5) { animation-delay: .45s; }
.bdone .bcheck { animation: pop-in .55s cubic-bezier(.34,1.56,.64,1) backwards; }
.bdone .bcheck path { stroke-dasharray: 1; stroke-dashoffset: 1; animation: draw .4s .35s ease-out forwards; }
#p-book .btn:disabled { opacity: .4; cursor: not-allowed; }
@keyframes pop { 0% { transform: scale(.9); } 60% { transform: scale(1.06); } 100% { transform: scale(1); } }
@keyframes pop-in { from { opacity: 0; transform: scale(.3); } }
@keyframes draw { to { stroke-dashoffset: 0; } }
@media (prefers-reduced-motion: reduce) { #p-book *, #p-book *::before, #p-book *::after { animation: none !important; } .bdone .bcheck path { stroke-dashoffset: 0; } }
.bdone-t{font-family:'Bricolage Grotesque',sans-serif;font-weight:800;font-size:24px;margin:0}
.bk-note{color:var(--muted);font-size:15px;margin:0}
.tag{color:var(--ink);background:var(--signal)}
.btn{transition:transform .25s cubic-bezier(.34,1.56,.64,1),box-shadow .25s,background .25s,color .25s}
.btn:hover:not(:disabled){transform:translateY(-2px);box-shadow:0 12px 22px -12px oklch(21.61% .0379 257.18 / .6)}
.btn:active:not(:disabled){transform:scale(.97);box-shadow:none}
.shop li{grid-template-columns:48px minmax(0,1fr) auto 40px;padding:8px}
.pimg{display:block;width:48px;height:48px}
.cart-l{list-style:none;margin:0;padding:0;display:grid;gap:8px}
.cart-l:not(:empty){margin:0 0 8px;padding-top:12px;border-top:1px solid var(--line)}
.cart-l li{display:grid;grid-template-columns:auto minmax(0,1fr) 32px;gap:4px 12px;align-items:center;font-size:15px}
.cart-l .cn{grid-column:1/3;font-weight:700;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.cart-l .del{grid-column:3;grid-row:1}
.cart-l .qty{grid-column:1;grid-row:2}
.cart-l .cp{grid-column:2/4;grid-row:2;text-align:right;font-weight:700;white-space:nowrap;font-variant-numeric:tabular-nums}
.qty{display:inline-flex;align-items:center;gap:2px;padding:2px;border:1.5px solid var(--line-strong);border-radius:var(--r-xs)}
.extras{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:4px 16px}
.extra small{display:block;font-size:14px;font-weight:400;color:var(--muted)}
.qty button{width:30px;height:30px;border:0;border-radius:calc(var(--r-xs) - 2px);background:none;font-size:18px;line-height:1;color:var(--ink);cursor:pointer}
.qty span{min-width:20px;text-align:center;font-weight:700;font-variant-numeric:tabular-nums}
.del{width:32px;height:32px;border:0;border-radius:var(--r-xs);background:none;color:var(--muted);font-size:22px;line-height:1;cursor:pointer}
.qty button:hover,.del:hover{background:var(--bg);color:var(--ink)}
.cart-sum{display:flex;justify-content:space-between;gap:12px;margin:0 0 12px;padding-top:8px;border-top:1px solid var(--line);font-size:16px;color:var(--muted)}
.cart-sum strong{color:var(--ink)}
.try:disabled{opacity:.4;cursor:not-allowed}
@media (max-width:420px){.shop li{grid-template-columns:48px minmax(0,1fr) 40px;row-gap:0}.shop .pimg{grid-row:1/3}.shop .p{grid-column:2;grid-row:2}.shop li>button{grid-column:3;grid-row:1/3}}
.status::before{content:"";display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:8px;background:oklch(62% .15 150)}
.status.wip::before{background:var(--signal)}
.case+.case{padding-top:96px;border-top:1px solid var(--line)}
@media (max-width:860px){.case+.case{padding-top:64px}}
.how{background:var(--ink);color:var(--surface);border-top:0}
.how h2,.path h3{color:var(--surface)}
.how-intro,.path p{color:oklch(81% .03 262)}
.how .when{color:var(--signal)}
.path{gap:76px;--step:.4s}
.path li{padding:24px 0 0;border:0;--dl:calc(var(--i) * var(--step))}
.path li::before{content:none}
.fl-line{position:absolute;left:0;right:0;top:0;height:3px;border-radius:3px;background:var(--signal);transform-origin:left}
.fa{position:absolute;overflow:visible;fill:none;stroke:var(--signal);stroke-width:2.6;stroke-linecap:round;stroke-linejoin:round}
.fa-h{left:calc(100% + 9px);top:-32px;width:58px;height:44px}
.fa-v{display:none}
@media (max-width:999px){.path{grid-template-columns:minmax(0,1fr);gap:0}.path li{width:78%;padding:24px 0 0;border:0;--dl:0s}.path li:nth-child(even){margin-left:auto}.path li:not(:last-child){margin-bottom:92px}.fa-h{display:none}.fa-v{display:block;top:calc(100% + 12px);left:38%;width:130px;height:70px}.path li:nth-child(even) .fa-v{left:auto;right:38%;transform:scaleX(-1)}}
.anim .rv{opacity:0;transform:translateY(26px);transition:opacity .7s cubic-bezier(.2,.7,.2,1),transform .7s cubic-bezier(.2,.7,.2,1)}
.anim .rv.in{opacity:1;transform:none}
.anim .path li>:not(.fl-line):not(.fa){opacity:0;transform:translateY(14px);transition:opacity .5s ease var(--dl),transform .5s cubic-bezier(.2,.7,.2,1) var(--dl)}
.anim .path li.in>:not(.fl-line):not(.fa){opacity:1;transform:none}
.anim .fl-line{transform:scaleX(0);transition:transform .5s cubic-bezier(.6,0,.2,1) var(--dl)}
.anim .path li.in .fl-line{transform:scaleX(1)}
.anim .fa path{stroke-dasharray:1;stroke-dashoffset:1}
.anim .fa-s{transition:stroke-dashoffset .45s cubic-bezier(.5,0,.3,1) calc(var(--dl) + .3s)}
.anim .fa-t{transition:stroke-dashoffset .2s ease-out calc(var(--dl) + .72s)}
.anim .path li.in .fa path{stroke-dashoffset:0}
.contact{position:relative;margin-top:96px;background:var(--ink);color:var(--surface);border-radius:var(--r-l);padding:48px;display:grid;grid-template-columns:1.2fr .8fr;gap:40px;align-items:center}
.contact h3{font-family:'Bricolage Grotesque',sans-serif;font-weight:800;font-size:42.6px;line-height:1.08;letter-spacing:-.02em;color:var(--surface);margin:0}
.contact-head p{color:oklch(81% .03 262);margin:12px 0 0}
.contact-list{display:grid;gap:14px}
.contact-list a,.contact-list .c-area{position:relative;display:grid;color:var(--surface);text-decoration:none;background:rgba(255,255,255,.07);border-radius:12px;padding:14px 18px}
.contact-list small{color:var(--muted);font-size:14px}
.contact-list b{font-size:18px}
.contact-list a{padding-right:44px;isolation:isolate;transition:transform .3s cubic-bezier(.2,.8,.2,1),border-radius .3s,color .3s}
.contact-list a,.contact-list a::before{corner-shape:round}
.contact-list a::after{content:"→";position:absolute;right:18px;top:50%;transform:translateY(-50%);color:var(--muted);transition:transform .2s,color .2s}
.contact-list a:hover{color:#fff;border-radius:12px 22px 12px 22px;transform:translateX(6px)}
.contact-list a:hover::after{transform:translate(4px,-50%);color:#fff}
.contact-list a:focus-visible{outline:3px solid var(--accent);outline-offset:3px}
.contact-list .c-mail{--g:linear-gradient(100deg,#1B37C9 0%,#2346E8 45%,#6C8BFF 100%);--fx1:#6C8BFF;--fx2:#FFC531}
.contact-list .c-ig{--g:linear-gradient(100deg,#FEDA75 0%,#FA7E1E 25%,#D62976 55%,#962FBF 80%,#4F5BD5 100%);--fx1:#D62976;--fx2:#FEDA75}
.contact-list .c-tel{--g:linear-gradient(100deg,#0F9D58 0%,#22C55E 50%,#0EA5A4 100%);--fx1:#22C55E;--fx2:#B7F7CF}
.contact-list a::before{content:"";position:absolute;inset:0;z-index:-1;border-radius:inherit;background:var(--g);opacity:0;transition:opacity .3s ease}
.contact-list a:hover::before{opacity:1}
.contact-list small{transition:color .3s}
.contact-list a:hover small{color:rgba(255,255,255,.9)}
.contact-list a:hover b,.contact-list a:hover small{text-shadow:0 1px 3px rgba(0,0,0,.35)}
.contact-list .fx{position:absolute;inset:0;pointer-events:none}
.contact-list .fx i{position:absolute;display:block;opacity:0;transition:opacity .25s,transform .4s cubic-bezier(.34,1.56,.64,1)}
.contact-list .fx i:nth-child(1){left:-12px;top:12px;width:22px;height:5px;border-radius:2px;background:var(--fx1);transform:translateX(10px) skewX(-25deg)}
.contact-list .fx i:nth-child(2){left:-6px;top:20px;width:14px;height:5px;border-radius:2px;background:var(--fx2);transform:translateX(10px) skewX(-25deg)}
.contact-list .fx i:nth-child(3){right:-7px;bottom:-6px;width:0;height:0;border-left:8px solid transparent;border-right:8px solid transparent;border-bottom:13px solid var(--fx1);transform:translateY(-8px) rotate(20deg)}
.contact-list .fx i:nth-child(4){right:22px;top:-9px;width:46px;height:2px;background:linear-gradient(90deg,transparent,var(--fx2));transform:scaleX(0);transform-origin:right}
.contact-list a:hover .fx i{opacity:1}
.contact-list a:hover .fx i:nth-child(1),.contact-list a:hover .fx i:nth-child(2){transform:translateX(0) skewX(-25deg)}
.contact-list a:hover .fx i:nth-child(2){transition-delay:.06s}
.contact-list a:hover .fx i:nth-child(3){transform:translateY(0) rotate(20deg);transition-delay:.1s}
.contact-list a:hover .fx i:nth-child(4){transform:scaleX(1);transition-delay:.12s}
@media (max-width:860px){.contact{grid-template-columns:minmax(0,1fr);padding:32px 24px;margin-top:64px;gap:24px}.contact h3{font-size:31.25px}}
.faq-box{border:1px solid var(--line);border-radius:var(--r-l);background:var(--surface);transition:box-shadow .4s,border-color .4s}
.faq-box.open{border-color:color-mix(in srgb,var(--accent) 35%,var(--line));box-shadow:var(--shadow)}
.faq-h{margin:0}
.faq-toggle{width:100%;display:flex;align-items:center;justify-content:space-between;gap:24px;padding:32px;background:none;border:0;border-radius:var(--r-l);cursor:pointer;text-align:left;color:var(--ink);font:inherit}
.faq-toggle:focus-visible{outline:3px solid var(--accent);outline-offset:-3px}
.faq-tt{display:grid;gap:8px}
.faq-tt small{font-family:'Manrope',sans-serif;font-size:18px;font-weight:400;letter-spacing:0;line-height:1.4;color:var(--muted)}
.faq-toggle>i{flex:none;position:relative;width:48px;height:48px;border-radius:50%;background:var(--ink);transition:transform .5s cubic-bezier(.34,1.56,.64,1),background .3s}
.faq-toggle>i::before,.faq-toggle>i::after{content:"";position:absolute;left:50%;top:50%;width:40%;height:2px;border-radius:2px;background:var(--surface);transform:translate(-50%,-50%);transition:transform .4s}
.faq-toggle>i::after{transform:translate(-50%,-50%) rotate(90deg)}
.faq-box.open .faq-toggle>i{transform:rotate(180deg);background:var(--accent)}
.faq-box.open .faq-toggle>i::after{transform:translate(-50%,-50%) rotate(0deg)}
@media (hover:hover){.faq-toggle:hover>i{transform:scale(1.08)}.faq-box.open .faq-toggle:hover>i{transform:rotate(180deg) scale(1.08)}}
.faq-panel{display:grid;grid-template-rows:0fr;transition:grid-template-rows .7s cubic-bezier(.2,.8,.2,1)}
.faq-box.open .faq-panel{grid-template-rows:1fr}
.faq-in{min-height:0;overflow:hidden;padding:0 32px}
.faq-box.open .faq-in{padding-bottom:32px}
.faq-in .faq-list{max-width:820px}
.ask-actions{display:flex;flex-wrap:wrap;gap:12px}
.ask-grid .contact{grid-column:8/span 5;margin:0;grid-template-columns:minmax(0,1fr);gap:24px;padding:32px}
.ask-grid .contact h3{font-size:31.25px}
.qtop-t{flex:1;font-size:24px;margin:0}
.qtop-t:focus{outline:none}
@media (min-width:601px){.cbdlg{width:min(480px,calc(100% - 32px))}}
.cbdlg .callback{padding:0}
@media (max-width:600px){.ask-actions .btn{flex:1 1 100%}.ask-grid .contact{padding:24px}}
.contact{background:none;color:var(--ink);padding:0}
.contact h3{color:var(--ink)}
.contact-head p{color:var(--muted)}
.contact-list a,.contact-list .c-area{background:var(--surface);color:var(--ink)}
.ask-grid .contact{padding:0}
.contact-list .c-area{--g:linear-gradient(100deg,#4285F4 0%,#4285F4 58%,#EA4335 66%,#EA4335 76%,#FBBC05 82%,#FBBC05 89%,#34A853 95%);--fx1:#EA4335;--fx2:#FBBC05}
html{scroll-padding-top:88px}
.top{position:sticky;top:0;z-index:10;transition:box-shadow .3s;animation:drop .6s cubic-bezier(.2,.8,.2,1) backwards}
.top.scrolled{box-shadow:0 10px 24px -20px oklch(21.61% .0379 257.18 / .6)}
@keyframes drop{from{transform:translateY(-100%)}}
.progress{position:fixed;inset:0 0 auto 0;height:3px;background:var(--accent);transform:scaleX(0);transform-origin:0 50%;z-index:20;pointer-events:none}
.nav-desk a{position:relative;transition:color .2s}
.nav-desk a::after{content:"";position:absolute;left:12px;right:12px;bottom:6px;height:2px;border-radius:2px;background:var(--accent);transform:scaleX(0);transform-origin:100% 50%;transition:transform .35s cubic-bezier(.2,.8,.2,1)}
.nav-desk a:hover::after,.nav-desk a.active::after{transform:scaleX(1);transform-origin:0 50%}
.nav-desk a.active{color:var(--accent)}
.logo span{display:inline-block;transition:transform .35s cubic-bezier(.34,1.56,.64,1)}
.logo:hover span{transform:rotate(-8deg) scale(1.15)}
@media (prefers-reduced-motion:reduce){.top{animation:none}.progress{display:none}}
.top .btn .sm{display:none}
@media (max-width:860px){.top .btn .sm{display:inline}}
@media (max-width:380px){.foot-grid{grid-template-columns:minmax(0,1fr)}}
.vh{position:absolute;width:1px;height:1px;margin:-1px;padding:0;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap;border:0}
#hero-title .it{color:var(--accent)}
.shop li{position:relative;transition:border-color .2s,box-shadow .25s,transform .25s cubic-bezier(.2,.8,.2,1)}
.shop li:hover{border-color:var(--line-strong);transform:translateY(-2px);box-shadow:0 10px 20px -16px oklch(0% 0 0 / .35)}
.shop .pimg{transition:transform .35s cubic-bezier(.34,1.56,.64,1)}
.shop li:hover .pimg{transform:rotate(-6deg) scale(1.06)}
.shop li>button{transition:background .2s,color .2s,border-color .2s}
.shop li>button.added{animation:pop .4s cubic-bezier(.34,1.56,.64,1);background:var(--accent);border-color:var(--accent);color:var(--surface)}
.plus1{position:absolute;right:18px;top:2px;font-weight:800;font-size:15px;color:var(--accent);pointer-events:none;animation:plus1 .7s ease-out forwards}
@keyframes plus1{from{opacity:1;transform:translateY(0)}to{opacity:0;transform:translateY(-22px)}}
.cart-l li.new{animation:rise .35s cubic-bezier(.2,.8,.2,1)}
.cart-l li.out{opacity:0;transform:translateX(12px);transition:opacity .18s,transform .18s}
.qn.bump{display:inline-block;animation:pop .3s cubic-bezier(.34,1.56,.64,1)}
.ship{margin:0 0 12px}
.ship-bar{height:6px;border-radius:3px;background:var(--bg);border:1px solid var(--line);overflow:hidden}
.ship-bar i{display:block;height:100%;background:var(--accent);transform-origin:0 50%;transform:scaleX(0);transition:transform .5s cubic-bezier(.2,.8,.2,1),background .3s}
.ship.ok .ship-bar i{background:oklch(62% .15 150)}
.ship p{margin:6px 0 0;font-size:14px;color:var(--muted)}
.ship.ok p{color:var(--ink);font-weight:700}
@media (prefers-reduced-motion:reduce){.shop li,.shop .pimg,.ship-bar i{transition:none}.shop li:hover,.shop li:hover .pimg{transform:none}.cart-l li.new,.qn.bump,.shop li>button.added{animation:none}}
#cbOpen{background:var(--surface)}
#cbOpen:hover{background:var(--ink)}
.sizes{display:flex;flex-wrap:wrap;gap:4px;margin-top:6px}
.sizes label{position:relative;display:inline-flex;align-items:center;min-height:28px;padding:0 7px;border:1.5px solid var(--line-strong);border-radius:var(--r-xs);font-size:13px;font-weight:700;color:var(--ink);cursor:pointer;transition:border-color .2s,background .2s,color .2s}
.sizes input{position:absolute;inset:0;margin:0;opacity:0;cursor:pointer}
.sizes label:has(input:checked){border-color:var(--accent);background:var(--soft);color:var(--accent)}
.sizes label:has(input:focus-visible){outline:3px solid var(--accent);outline-offset:2px}
@media (max-width:420px){.sizes{gap:3px}.sizes label{padding:0 5px}}
.case:last-child{margin-bottom:0}
@media (max-width:600px){.hero{padding-bottom:48px}}
.faq-more{margin:32px 0 0;color:var(--muted)}
.bstep-num,.faq-toggle>i,.bdone .bcheck{corner-shape:round}
.faq-more a{color:var(--ink);font-weight:700}
@media (max-width:600px){.faq-toggle{padding:24px}.faq-in{padding:0 24px}.faq-toggle>i{width:40px;height:40px}.faq-tt small{font-size:16px}}
"""

CSP = ("default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: https://ezegyfiok.goatcounter.com; "
       "font-src 'self'; connect-src 'self' https://api.web3forms.com; base-uri 'none'; form-action 'self'; object-src 'none'; upgrade-insecure-requests")
SITE = "https://beallit.hu"
AREA = ["Siófok", "Veszprém", "Székesfehérvár"]
AREA_TEXT = ("Siófokon, Veszprémben, Székesfehérváron és a Balaton-parton személyesen is egyeztetünk, ha kell, kimegyünk hozzád. "
             "Online bárhonnan dolgozunk veled.")


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def head(title, desc, path, ld):
    url = SITE + path
    return f"""<!doctype html>
<html lang="hu">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#f8f9fb">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="96x96" href="/favicon-96.png">
<link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:locale" content="hu_HU">
<meta property="og:site_name" content="BeállIT">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/og-image.jpg?v=2">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<style>
{FONTS}
{CSS}
</style>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<script src="/stat.js" defer></script>
<script src="/app.js" defer></script>
</head>
<body>
"""


NAV = [("/#szolgaltatasok", "Szolgáltatások"), ("/#munkaink", "Munkáink"), ("/#folyamat", "Folyamat"), ("/#rolunk", "Rólunk"), ("/#gyik", "GYIK")]


def header():
    items = "".join(f'<li><a href="{h}">{t}</a></li>' for h, t in NAV)
    return f"""<div class="progress" id="progress" aria-hidden="true"></div>
<header class="top"><div class="wrap">
  <a class="logo" href="/">Beáll<span>IT</span></a>
  <nav class="nav-desk" aria-label="Fő menü"><ul>{items}</ul></nav>
  <details class="menu"><summary>Menü</summary><nav aria-label="Fő menü"><ul>{items}</ul></nav></details>
  <a class="btn btn-primary btn-small" href="#ajanlat"><span class="lg">Kérj ajánlatot</span><span class="sm">Ajánlat</span></a>
</div></header>
"""


SERVICES = [("/weboldal-keszites/", "Weboldal-készítés"), ("/online-idopontfoglalo/", "Online időpontfoglaló"), ("/webaruhaz-keszites/", "Webáruház-készítés")]

FOOTER = """<footer class="foot"><div class="wrap">
  <div class="foot-grid">
    <a class="logo" href="/">Beáll<span>IT</span></a>
    <div class="foot-col"><p class="foot-h">Szolgáltatások</p><ul>
""" + "".join(f'      <li><a href="{h}">{t}</a></li>\n' for h, t in SERVICES) + """    </ul></div>
    <div class="foot-col"><p class="foot-h">Elérhetőség</p><ul>
      <li><a href="mailto:info@beallit.hu">info@beallit.hu</a></li>
      <li><a href="tel:+36301909700">+36&nbsp;30&nbsp;190&nbsp;9700</a></li>
      <li><a href="https://www.instagram.com/beall.it/">Instagram</a></li>
      <li><a href="https://maps.app.goo.gl/H25tNBMitGoKFzJa8">Google Cégprofil</a></li>
    </ul></div>
  </div>
  <div class="foot-bottom"><p class="copy">© 2026 BeállIT</p><a href="/adatkezeles.html">Impresszum és adatkezelés</a></div>
</div></footer>
"""

CB_DLG = """<dialog class="qdlg cbdlg" id="cbDlg" aria-labelledby="cb-title">
  <div class="quote">
    <div class="qtop"><h3 class="qtop-t" id="cb-title" tabindex="-1">Hívjunk vissza?</h3><button class="qclose" id="cbClose" type="button" aria-label="Bezárás"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div>
    <div class="qbody">
    <form class="callback" id="visszahivas" aria-labelledby="cb-title" novalidate>
      <p>Add meg a számod, és egy munkanapon belül hívunk. Pár perc beszélgetés, kötelezettség nélkül.</p>
      <label for="cb-name">Neved</label>
      <input id="cb-name" name="name" autocomplete="name" maxlength="80">
      <label for="cb-tel">Telefonszám</label>
      <input id="cb-tel" name="tel" type="tel" inputmode="tel" autocomplete="tel" maxlength="30" placeholder="+36 30 123 4567">
      <label class="hp" aria-hidden="true">Ezt hagyd üresen<input id="cb-hp" tabindex="-1" autocomplete="off"></label>
      <fieldset><legend>Mikor hívhatunk?</legend><div class="chips">
        <label class="chip"><input type="radio" name="when" value="Délelőtt">Délelőtt</label>
        <label class="chip"><input type="radio" name="when" value="Délután">Délután</label>
        <label class="chip"><input type="radio" name="when" value="Mindegy" checked>Mindegy</label>
      </div></fieldset>
      <p class="fine">A számodat csak a visszahíváshoz használjuk. Részletek az <a href="/adatkezeles.html">adatkezelési tájékoztatóban</a>.</p>
      <p class="qerr" id="cb-err" role="alert"></p>
      <button class="btn btn-line" type="submit">Kérem a visszahívást</button>
    </form>
    </div>
  </div>
</dialog>
"""

DIALOG = """<dialog class="qdlg" id="qDlg" aria-labelledby="qTitle">
  <div class="quote">
    <div class="qtop"><div class="qbar"><i id="qFill"></i></div><span class="qcount" id="qCount"></span><button class="qclose" id="qClose" type="button" aria-label="Bezárás"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div>
    <div class="qbody" id="qBody"><h3 id="qTitle" tabindex="-1">Kérdőív</h3></div>
    <p class="qerr" id="qErr" role="alert"></p>
    <div class="qfoot">
      <button class="btn btn-ghost btn-small" id="qBack" type="button">Vissza</button>
      <button class="btn btn-primary" id="qNext" type="button">Tovább</button>
    </div>
  </div>
</dialog>
"""

ASK = """<section class="ask" id="ajanlat" aria-labelledby="ask-title"><div class="wrap">
  <div class="ask-grid">
    <div class="ask-main">
      <h2 id="ask-title">Kérj ajánlatot két perc alatt.</h2>
      <p class="ask-lead">Válaszolj kilenc rövid kérdésre arról, hogyan dolgozol most. Ebből személyre szabott, kötelezettség nélküli ajánlatot adunk.</p>
      <ul class="check">
        <li>Ingyenes, és nem kötelez semmire</li>
        <li>Weboldalhoz, webáruházhoz és foglalóhoz látványtervet is küldünk</li>
        <li>Egy munkanapon belül válaszolunk</li>
      </ul>
      <div class="ask-actions">
        <button class="btn btn-primary" id="qOpen" type="button">Kezdjük a kérdőívet</button>
        <button class="btn btn-line" id="cbOpen" type="button">Kérj visszahívást</button>
      </div>
      <p class="qs-hint" id="qsHint" aria-live="polite"></p>
      <p class="promo"><mark>Még 3 hely szabad</mark> a bevezető ajánlatból: az első 5 ügyfél 35% kedvezményt kap.</p>
      <p class="ref">Ismerős ajánlott minket? Írd be a nevét a kérdőív végén: neked 10% kedvezmény, neki egy ingyenes hónap jár.</p>
    </div>
    <div class="contact">
      <div class="contact-head"><h3>Inkább írnál közvetlenül?</h3><p>Ha kérdésed van, vagy nem szeretnél űrlapot kitölteni, itt is elérsz minket. Egy munkanapon belül válaszolunk.</p></div>
      <div class="contact-list">
        <a class="c-mail" href="mailto:info@beallit.hu"><small>E-mail</small><b>info@beallit.hu</b></a>
        <a class="c-ig" href="https://www.instagram.com/beall.it/" target="_blank" rel="noopener noreferrer"><small>Instagram</small><b>@beall.it</b></a>
        <a class="c-tel" href="tel:+36301909700"><small>Telefon</small><b>+36&nbsp;30&nbsp;190&nbsp;9700</b></a>
        <a class="c-area" href="https://maps.app.goo.gl/H25tNBMitGoKFzJa8" target="_blank" rel="noopener noreferrer"><small>Terület · Google Cégprofil</small><b>Siófok, Veszprém, Székesfehérvár és a Balaton-part; online bárhonnan</b></a>
      </div>
    </div>
  </div>
</div></section>
"""

FAQ = [
    ("Ár és fizetés", [
        ("Mennyibe kerül egy weboldal vagy egy online foglaló?", "Minden vállalkozás igénye más, ezért a pontos árat az ajánlatban küldjük el. Egy egyszerű weboldal saját domainnel 49&nbsp;990&nbsp;Ft-tól indul."),
        ("Van havidíj? Mit tartalmaz?", "Igen, 3&nbsp;990&nbsp;Ft-tól. Ebben benne van minden, ami az oldal működéséhez kell, például a domain és a tárhely, valamint a kisebb módosítások. A pontos tartalmát az ajánlat írja le."),
        ("Hogyan lehet fizetni?", "A fizetés módjában közösen állapodunk meg. Mindenről számlát adunk."),
    ]),
    ("Folyamat és idő", [
        ("Mennyi idő alatt készül el?", "A projekt nagyságától és összetettségétől függ. Egy egyszerűbb weboldal akár néhány nap alatt elkészül, egy közepesen összetett rendszer pedig általában 1–2 hét után már használható."),
        ("Mit kell adnom hozzá?", "Ha a szöveg, a fotók vagy a logó még nincs meg, ezekben is segítünk. Az árlistát viszont mindig te határozod meg."),
        ("Mi van, ha nem tetszik az első változat?", "Átbeszéljük, mit szeretnél másképp, és néhány napon belül díjmentesen átdolgozzuk."),
    ]),
    ("Tulajdon és utána", [
        ("Kié lesz a weboldal? Elvihetem, ha később váltanék?", "A weboldal a tiéd. Az üzemeltetéshez mi is megtartjuk a hozzáférést, de ha később máshoz vinnéd, ennek semmi akadálya: a domaint is átregisztráljuk a nevedre."),
        ("Mi van, ha később változtatni szeretnék rajta?", "A kisebb módosítások, például új ár, nyitvatartás vagy szöveg, benne vannak a havidíjban. Egy nagyobb, több órás átdolgozásért egyszeri díjat kérünk, amit mindig előre egyeztetünk."),
        ("Mi történik, ha valami nem működik?", "Legfeljebb 2 munkanapon belül válaszolunk. Ha ünnep vagy szabadság miatt nem vagyunk elérhetők, erről előre <span class=\"nw\">e-mailben</span> szólunk."),
    ]),
    ("Együttműködés", [
        ("Lehet személyesen is találkozni?", "Igen, ezt előre egyeztetjük. Siófoktól nagyjából 60 km-en belül szívesen kimegyünk, például Veszprémbe, Székesfehérvárra vagy a Balaton-part bármelyik településére. Távolabbról online is meg tudjuk beszélni."),
        ("Most induló vállalkozással is foglalkoztok?", "Igen. Az induló vállalkozásoknak is szívesen segítünk, akár az első weboldallal, a Google Cégprofillal és a céges <span class=\"nw\">e-maillel</span> együtt."),
        ("Mennyire kell értenem a technikához?", "Egyáltalán nem. Mindent úgy tervezünk, hogy a lehető legegyszerűbb legyen használni, és megtanítjuk, hogyan kezeld."),
    ]),
]
FAQ_BY_Q = {q: a for _, items in FAQ for q, a in items}


def faq_html(groups, title="Gyakori kérdések", side="Ár, határidő, üzemeltetés és minden, ami még eszedbe juthat.", fold=False):
    body = ""
    for g, items in groups:
        if g:
            body += f"    <h3>{g}</h3>\n"
        for q, a in items:
            body += f"    <details><summary>{q}</summary><p>{a}</p></details>\n"
    if fold:
        return f"""<section class="faq" id="gyik" aria-labelledby="faq-title"><div class="wrap">
  <div class="faq-box open" id="faq-box">
    <h2 class="faq-h" id="faq-title"><button class="faq-toggle" type="button" aria-expanded="true" aria-controls="faq-panel"><span class="faq-tt"><span class="faq-title">{title}</span><small>{side}</small></span><i aria-hidden="true"></i></button></h2>
    <div class="faq-panel" id="faq-panel"><div class="faq-in">
      <div class="faq-list">
{body}      </div>
      <p class="faq-more">Ha a kérdésed nincs itt, tedd fel a <a href="#ajanlat">kérdőív végén</a>, vagy <a href="mailto:info@beallit.hu">írj nekünk</a>.</p>
    </div></div>
  </div>
</div></section>
"""
    return f"""<section class="faq" id="gyik" aria-labelledby="faq-title"><div class="wrap faq-grid">
  <div class="faq-side">
    <h2 id="faq-title">{title}</h2>
    <p>{side} Ha a kérdésed nincs itt, tedd fel a <a href="#ajanlat">kérdőív végén</a>, vagy <a href="mailto:info@beallit.hu">írj nekünk</a>.</p>
  </div>
  <div class="faq-list">
{body}  </div>
</div></section>
"""


LD_ORG = {
    "@context": "https://schema.org", "@type": "ProfessionalService", "name": "BeállIT", "url": SITE + "/",
    "logo": SITE + "/icon-192.png", "image": SITE + "/og-image.jpg",
    "description": "Weboldal, webáruház, online időpontfoglaló, egyedi céges rendszerek és IT-beállítások vállalkozásoknak Siófoktól Veszprémig és Székesfehérvárig.",
    "telephone": "+36301909700", "email": "info@beallit.hu", "founder": {"@type": "Person", "name": "Varga Lajos"},
    "areaServed": [{"@type": "City", "name": c} for c in AREA] + [{"@type": "Place", "name": "Balaton-part"}],
    "knowsLanguage": "hu", "sameAs": ["https://www.instagram.com/beall.it/"],
    "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Szolgáltatások", "itemListElement": [
        {"@type": "Offer", "itemOffered": {"@type": "Service", "name": n, "url": SITE + h}} for h, n in SERVICES]},
}


def ld_service(name, path, desc):
    return {"@context": "https://schema.org", "@type": "Service", "name": name, "serviceType": name, "url": SITE + path, "description": desc,
            "provider": {"@type": "ProfessionalService", "name": "BeállIT", "url": SITE + "/", "telephone": "+36301909700"},
            "areaServed": LD_ORG["areaServed"]}


def page(title, desc, path, ld, main):
    return head(title, desc, path, ld) + header() + '<main id="top">\n' + main + ASK + "</main>\n" + FOOTER + DIALOG + CB_DLG + "</body>\n</html>\n"


# ---------- Főoldal ----------
HERO = """<section class="hero" aria-labelledby="hero-title"><div class="wrap">
  <h1 id="hero-title" class="rise"><span class="vh">Beállítjuk a vállalkozásod digitális oldalát.</span><span aria-hidden="true">Beáll<span class="it">IT</span>juk a vállalkozásod digitális oldalát.</span></h1>
  <p class="sub rise d1"><strong>Már van oldalad, de nem dolgozik helyetted?</strong> Azt is rendbe tesszük.</p>
  <figure class="demo rise d1">
    <div class="card">
      <div class="tabs" role="tablist" aria-label="Minták">
        <button type="button" role="tab" id="t-book" aria-selected="true" aria-controls="p-book">Foglaló</button>
        <button type="button" role="tab" id="t-shop" aria-selected="false" aria-controls="p-shop" tabindex="-1">Webáruház</button>
        <button type="button" role="tab" id="t-calc" aria-selected="false" aria-controls="p-calc" tabindex="-1">Kalkulátor</button>
      </div>
      <div role="tabpanel" id="p-book" aria-labelledby="t-book">
        <div class="card-head"><span class="salon">Minta Szalon</span><span class="tag">Demó</span></div>
        <div class="booking" id="booking">
        <div class="booking-body" id="bookingForm">
        <div class="bstep" data-step="service">
        <button type="button" class="bstep-head" aria-expanded="false" aria-controls="bs-service">
        <span class="bstep-num"><span>1</span><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg></span>
        <span class="bstep-title">Szolgáltatás</span>
        <span class="bstep-sum"></span>
        <span class="bstep-chev" aria-hidden="true"></span>
        </button>
        <div class="bstep-body" id="bs-service"><div class="bstep-inner">
        <div class="bopts" id="services" role="group" aria-label="Szolgáltatás"></div>
        </div></div>
        </div>
        <div class="bstep" data-step="day">
        <button type="button" class="bstep-head" aria-expanded="false" aria-controls="bs-day">
        <span class="bstep-num"><span>2</span><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg></span>
        <span class="bstep-title">Nap</span>
        <span class="bstep-sum"></span>
        <span class="bstep-chev" aria-hidden="true"></span>
        </button>
        <div class="bstep-body" id="bs-day"><div class="bstep-inner">
        <div class="bopts" id="days" role="group" aria-label="Nap"></div>
        </div></div>
        </div>
        <div class="bstep" data-step="slot">
        <button type="button" class="bstep-head" aria-expanded="false" aria-controls="bs-slot">
        <span class="bstep-num"><span>3</span><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg></span>
        <span class="bstep-title">Időpont</span>
        <span class="bstep-sum"></span>
        <span class="bstep-chev" aria-hidden="true"></span>
        </button>
        <div class="bstep-body" id="bs-slot"><div class="bstep-inner">
        <div class="dayline" id="dayline" hidden></div>
        <div class="bopts" id="slots" role="group" aria-label="Időpont"></div>
        <button type="button" class="btn btn-primary btn-small bstep-next" id="slotNext" hidden>Tovább az adatokhoz</button>
        </div></div>
        </div>
        <div class="bstep" data-step="data">
        <button type="button" class="bstep-head" aria-expanded="false" aria-controls="bs-data">
        <span class="bstep-num"><span>4</span><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg></span>
        <span class="bstep-title">Adataid</span>
        <span class="bstep-sum"></span>
        <span class="bstep-chev" aria-hidden="true"></span>
        </button>
        <div class="bstep-body" id="bs-data"><div class="bstep-inner">
        <div class="bfields">
        <label for="bName">Név<input id="bName" type="text" maxlength="80" autocomplete="name" placeholder="Kiss Anna"></label>
        <label for="bEmail">E-mail<input id="bEmail" type="email" maxlength="120" autocomplete="email" placeholder="anna@pelda.hu"></label>
        </div>
        </div></div>
        </div>
        <div class="booking-foot">
        <div class="bk-summary" id="summary">Válassz szolgáltatást.</div>
        <button type="button" class="btn btn-primary" id="bookBtn" disabled>Foglalás</button>
        </div>
        <div class="bk-err" id="bErr" role="alert"></div>
        </div>
        <div class="bdone" id="bookingDone" hidden>
        <div class="bcheck" aria-hidden="true"><svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5" pathLength="1"/></svg></div>
        <p class="bdone-t">Időpont lefoglalva</p>
        <div class="bticket" id="ticket"></div>
        <p class="bk-note">Élesben most visszaigazoló e-mail menne ki, és egy nappal előtte emlékeztető. Ez demó: semmit nem küldtünk el, és a beírt adatokat sem tároljuk.</p>
        <button type="button" class="btn btn-line btn-small" id="resetBtn" style="justify-self:start">Új foglalás</button>
        </div>
        </div>
      </div>
      <div role="tabpanel" id="p-shop" aria-labelledby="t-shop" hidden>
        <div class="card-head"><span class="salon">Minta Kávépörkölő</span><span class="tag">Demó</span></div>
        <ul class="shop" aria-label="Termékek">
          <li data-name="Etióp Yirgacheffe" data-price="4490"><svg class="pimg" viewBox="0 0 48 48" aria-hidden="true" focusable="false"><rect width="48" height="48" rx="10" fill="#F6E7DD"/><path d="M16 15h16l2.5 24a2 2 0 0 1-2 2.2h-17a2 2 0 0 1-2-2.2z" fill="#B4552D"/><path d="M16 15l2-5h12l2 5z" fill="#B4552D" opacity=".7"/><rect x="18.5" y="22" width="11" height="10" rx="1.5" fill="#fff" opacity=".92"/><g transform="rotate(25 24 27)"><ellipse cx="24" cy="27" rx="2.6" ry="3.4" fill="#B4552D"/><path d="M24 24c-.6 2-.6 4 0 6" stroke="#fff" stroke-width=".9" fill="none"/></g></svg><span class="n">Etióp Yirgacheffe<span class="t">250 g, szemes</span></span><span class="p">4&nbsp;490&nbsp;Ft</span><button type="button" data-id="0" aria-label="Kosárba: Etióp Yirgacheffe">+</button></li>
          <li data-name="Brazil Santos" data-price="3490"><svg class="pimg" viewBox="0 0 48 48" aria-hidden="true" focusable="false"><rect width="48" height="48" rx="10" fill="#E4F0E6"/><path d="M16 15h16l2.5 24a2 2 0 0 1-2 2.2h-17a2 2 0 0 1-2-2.2z" fill="#3E7A4F"/><path d="M16 15l2-5h12l2 5z" fill="#3E7A4F" opacity=".7"/><rect x="18.5" y="22" width="11" height="10" rx="1.5" fill="#fff" opacity=".92"/><g transform="rotate(25 24 27)"><ellipse cx="24" cy="27" rx="2.6" ry="3.4" fill="#3E7A4F"/><path d="M24 24c-.6 2-.6 4 0 6" stroke="#fff" stroke-width=".9" fill="none"/></g></svg><span class="n">Brazil Santos<span class="t">250 g, őrölt</span></span><span class="p">3&nbsp;490&nbsp;Ft</span><button type="button" data-id="1" aria-label="Kosárba: Brazil Santos">+</button></li>
          <li data-name="Házi keverék" data-price="11990"><svg class="pimg" viewBox="0 0 48 48" aria-hidden="true" focusable="false"><rect width="48" height="48" rx="10" fill="#E3E8FD"/><path d="M16 15h16l2.5 24a2 2 0 0 1-2 2.2h-17a2 2 0 0 1-2-2.2z" fill="#0E1A2B"/><path d="M16 15l2-5h12l2 5z" fill="#0E1A2B" opacity=".7"/><rect x="18.5" y="22" width="11" height="10" rx="1.5" fill="#fff" opacity=".92"/><g transform="rotate(25 24 27)"><ellipse cx="24" cy="27" rx="2.6" ry="3.4" fill="#0E1A2B"/><path d="M24 24c-.6 2-.6 4 0 6" stroke="#fff" stroke-width=".9" fill="none"/></g></svg><span class="n">Házi keverék<span class="t">szemes</span><span class="sizes" role="radiogroup" aria-label="Kiszerelés: Házi keverék"><label><input type="radio" name="sz-2" value="3290" data-l="250 g">250 g</label><label><input type="radio" name="sz-2" value="6290" data-l="500 g">500 g</label><label><input type="radio" name="sz-2" value="11990" data-l="1 kg" checked>1 kg</label></span></span><span class="p">11&nbsp;990&nbsp;Ft</span><button type="button" data-id="2" aria-label="Kosárba: Házi keverék">+</button></li>
        </ul>
        <ul class="cart-l" id="cart-l" aria-label="Kosár tartalma"></ul>
        <p class="cart-sum"><span id="cart-n">A kosár üres</span><strong id="cart-sum"></strong></p>
        <div class="ship" id="ship"><div class="ship-bar"><i id="ship-f"></i></div><p id="ship-t"></p></div>
        <span class="vh" id="cart-live" aria-live="polite"></span>
        <p class="demo-note" id="shop-note" hidden>Itt jönne a bankkártyás fizetés és a szállítás kiválasztása. Ez csak minta, nem rendeltél semmit. <a href="#ajanlat">Ilyen boltot szeretnék</a></p>
        <button class="try" id="shop-go" type="button" disabled>Tovább a fizetéshez</button>
      </div>
      <div role="tabpanel" id="p-calc" aria-labelledby="t-calc" hidden><form class="calc" id="calc-f">
        <div class="card-head"><span class="salon">Minta Autókozmetika</span><span class="tag">Demó</span></div>
        <fieldset><legend>Autó mérete</legend><div class="seg">
          <label><input type="radio" name="size" value="1" checked>Kisautó</label>
          <label><input type="radio" name="size" value="1.2">Közepes</label>
          <label><input type="radio" name="size" value="1.4">SUV</label></div></fieldset>
        <fieldset><legend>Csomag</legend><div class="seg">
          <label><input type="radio" name="pack" value="6000">Külső</label>
          <label><input type="radio" name="pack" value="9000">Belső</label>
          <label><input type="radio" name="pack" value="14000" checked>Teljes</label></div></fieldset>
        <fieldset><legend>Extrák</legend><div class="extras">
          <label class="extra"><input type="checkbox" name="extra" value="8000"><span>Kárpittisztítás<small>+8&nbsp;000&nbsp;Ft</small></span></label>
          <label class="extra"><input type="checkbox" name="extra" value="5000"><span>Viaszolás<small>+5&nbsp;000&nbsp;Ft</small></span></label></div></fieldset>
        <p class="total">Becsült ár <output id="calc-sum" aria-live="polite">14&nbsp;000&nbsp;Ft</output></p>
        <p class="demo-note" id="calc-note" hidden>Itt kérné a vendég az időpontot a kiszámolt áron. Ez csak minta. <a href="#ajanlat">Ilyen kalkulátort szeretnék</a></p>
        <button class="try" id="calc-go" type="button">Időpontot kérek</button>
      </form></div>
    </div>
    <figcaption>Kitalált vállalkozások mintái.</figcaption>
  </figure>
  <p class="lead rise d2">Weboldal, online foglaló, webáruház és céges rendszer vállalkozásoknak Siófoktól Veszprémig és Székesfehérvárig.</p>
  <div class="actions rise d3">
    <a class="btn btn-primary" href="#ajanlat">Kérj ingyenes ajánlatot</a>
    <a class="textlink" href="#visszahivas">Szóban könnyebb? Kérj visszahívást</a>
  </div>
  <ul class="meta rise d4">
    <li>Weboldal <strong>49&nbsp;990&nbsp;Ft-tól</strong>, az ajánlat mellé ingyenes látványtervvel</li>
    <li><mark>Még 3 hely szabad</mark> a bevezető ajánlatból: az első 5 ügyfél 35% kedvezményt kap</li>
  </ul>
</div></section>
"""

SERVICES_SEC = """<section class="services" id="szolgaltatasok" aria-labelledby="svc-title"><div class="wrap">
  <div class="sec-head">
    <h2 id="svc-title">Mit tudunk beállítani?</h2>
    <p>Mielőtt bármit javasolnánk, megismerjük a vállalkozásodat és azt, hol akad el a munka. Ha pontosan tudod, mit szeretnél, aszerint készítjük el. Ha még nem, segítünk kitalálni.</p>
  </div>
  <div class="offer">
    <article class="offer-row">
      <div><h3>Weboldal</h3><p>Bármilyen vállalkozásnak, a bemutatkozó oldaltól a foglalós, űrlapos oldalig.</p><a class="svc-link" href="/weboldal-keszites/">A weboldal-készítésről részletesen</a></div>
      <ul class="check"><li>Saját domainnel</li><li>Telefonon is jól néz ki</li><li>A saját arculatodra szabva</li></ul>
      <p class="price">49&nbsp;990&nbsp;Ft-tól</p>
    </article>
    <article class="offer-row">
      <div><h3>Online időpontfoglaló</h3><p>Fodrászoknak, kozmetikusoknak, masszőröknek és mindenkinek, aki időpontra dolgozik.</p><a class="svc-link" href="/online-idopontfoglalo/">Az időpontfoglalóról részletesen</a></div>
      <ul class="check"><li>Foglalás telefonról, regisztráció nélkül</li><li>E-mailes visszaigazolás és emlékeztető</li><li>A saját nevedre és arculatodra szabva</li></ul>
    </article>
    <article class="offer-row">
      <div><h3>Webáruház</h3><p>Online bolt, ahol a vevőid éjjel-nappal rendelhetnek, te pedig egy helyen látod a rendeléseket.</p><a class="svc-link" href="/webaruhaz-keszites/">A webáruház-készítésről részletesen</a></div>
      <ul class="check"><li>Termékek, készlet és rendelések egy felületen</li><li>Bankkártyás fizetés és szállítás beállítása</li><li>Összekötés a számlázóprogramoddal</li></ul>
    </article>
  </div>
  <h3 class="more-title">Ezeket is beállítjuk</h3>
  <div class="more">
    <div><h4>Google Cégprofil</h4><p>Megjelensz a Google Térképen és a keresőben nyitvatartással, képekkel és értékelésekkel.</p></div>
    <div><h4>Keresőoptimalizálás (SEO)</h4><p>Hogy megtaláljanak, amikor valaki arra keres: „fodrász Siófok”. Hetek, hónapok alatt hoz eredményt; első helyet nem ígérünk.</p></div>
    <div><h4>Céges rendszerek</h4><p>Belső rendszer a szétszórt Excel-táblák és füzetek helyett: ügyfelek, munkalapok, készlet, beosztás.</p></div>
    <div><h4>Egyedi megoldások</h4><p>Ha nincs rá kész program, megírjuk: árajánlat-kalkulátor, ügyfélportál, meglévő programok összekötése.</p></div>
    <div><h4>Automatizálás</h4><p>Az ismétlődő adminisztrációt rábízzuk a gépre: űrlapok, táblázatok, értesítések, emlékeztetők.</p></div>
    <div><h4>IT-beállítások</h4><p>Céges e-mail, nyomtató, új gép beüzemelése. Ami nálad nem működik, azt rendbe tesszük.</p></div>
  </div>
  <div class="bottom">
    <div class="start">
      <p class="start-title">Most indítod a vállalkozásodat?</p>
      <p>Az online részét a kezdetektől beállítjuk: weboldal, foglaló, Google Cégprofil és céges <span class="nw">e-mail</span> egyben, hogy az első ügyfeleid már rendesen megtaláljanak.</p>
    </div>
    <div class="price-note">
      <p>A pontos árat az ajánlatban küldjük el; weboldalhoz, webáruházhoz és foglalóhoz ingyenes látványtervet is adunk. A havidíj <strong>3&nbsp;990&nbsp;Ft-tól</strong> indul, ebben benne van a domain, a tárhely és a kisebb módosítások.</p>
      <a class="btn btn-primary" href="#ajanlat">Kérj ajánlatot</a>
    </div>
  </div>
</div></section>
"""

WORK = """<section class="work" id="munkaink" aria-labelledby="work-title"><div class="wrap">
  <h2 id="work-title">Munkáink</h2>
  <article class="case">
    <div class="case-text">
      <p class="status ok">Elkészült · fodrász</p>
      <h3>Weboldal online időpontfoglalóval és webshoppal</h3>
      <p>Egy fodrásznak készült: a vendégei a weboldalon tájékozódnak, telefonról foglalhatnak időpontot, és a webshopban vásárolhatnak is.</p>
      <p>Az oldal elkészült, a használata még előtte áll, ezért eredményt még nem tudunk mutatni. Ha lesz, ide írjuk.</p>
    </div>
    <div class="card case-incl">
      <ul class="check"><li>Bemutatkozó weboldal</li><li>Online időpontfoglaló</li><li>Webshop</li></ul>
    </div>
  </article>
  <article class="case">
    <div class="case-text">
      <p class="status wip">Most készül · mobil autókozmetika</p>
      <h3>Weboldal és foglalási rendszer mobil szolgáltatásnak</h3>
      <p>Az ügyfelek kiválasztják a csomagot, és foglalás előtt látják a pontos árat. A rendszer minden este kiszámolja a másnapi munkák legkevesebb utazással járó sorrendjét, a munkás pedig a telefonján kapja meg a napi listát címmel, navigációval és az elkérendő összeggel.</p>
      <p>A fejlesztés most zajlik. Ha elkészül, ide írjuk, mi lett belőle.</p>
    </div>
    <div class="card case-incl">
      <ul class="check"><li>Weboldal csomagokkal és pontos árakkal</li><li>Online foglalás</li><li>Napi útvonal és munkalista a munkásnak</li><li>Kezelőfelület a naptárhoz, az árakhoz és a tartalomhoz</li></ul>
    </div>
  </article>
</div></section>
"""

HOW = """<section class="how" id="folyamat" aria-labelledby="how-title"><div class="wrap">
  <h2 id="how-title">Hogyan dolgozunk?</h2>
  <p class="how-intro">Négy lépés az első üzenettől addig, hogy önállóan használod.</p>
  <ol class="path">
    <li style="--i:0"><span class="fl-line" aria-hidden="true"></span><p class="when">kb. 2 perc</p><h3>Kérdőív</h3><p>Elmondod, hogyan dolgozol most, és mi zavar benne. Ingyenes, és nem kötelez semmire.</p><svg class="fa fa-h" viewBox="0 0 60 40" aria-hidden="true"><path class="fa-s" pathLength="1" d="M4 31 C 14 9, 38 2, 54 21"/><path class="fa-t" pathLength="1" d="M44 18 L55 22 L52 10"/></svg><svg class="fa fa-v" viewBox="0 0 130 72" aria-hidden="true"><path class="fa-s" pathLength="1" d="M10 4 C 4 46, 72 28, 116 62"/><path class="fa-t" pathLength="1" d="M103 63 L117 63 L113 50"/></svg></li>
    <li style="--i:1"><span class="fl-line" aria-hidden="true"></span><p class="when">válasz 1 munkanapon belül</p><h3>Ajánlat és látványterv</h3><p>Pontosan leírjuk, mit állítunk be, mennyiért és mikorra, és megmutatjuk, hogyan nézne ki.</p><svg class="fa fa-h" viewBox="0 0 60 40" aria-hidden="true"><path class="fa-s" pathLength="1" d="M4 31 C 14 9, 38 2, 54 21"/><path class="fa-t" pathLength="1" d="M44 18 L55 22 L52 10"/></svg><svg class="fa fa-v" viewBox="0 0 130 72" aria-hidden="true"><path class="fa-s" pathLength="1" d="M10 4 C 4 46, 72 28, 116 62"/><path class="fa-t" pathLength="1" d="M103 63 L117 63 L113 50"/></svg></li>
    <li style="--i:2"><span class="fl-line" aria-hidden="true"></span><p class="when">néhány naptól 1–2 hétig</p><h3>Elkészítés</h3><p>Elkészítjük, és közösen kipróbáljuk, mielőtt élesbe megy.</p><svg class="fa fa-h" viewBox="0 0 60 40" aria-hidden="true"><path class="fa-s" pathLength="1" d="M4 31 C 14 9, 38 2, 54 21"/><path class="fa-t" pathLength="1" d="M44 18 L55 22 L52 10"/></svg><svg class="fa fa-v" viewBox="0 0 130 72" aria-hidden="true"><path class="fa-s" pathLength="1" d="M10 4 C 4 46, 72 28, 116 62"/><path class="fa-t" pathLength="1" d="M103 63 L117 63 L113 50"/></svg></li>
    <li style="--i:3"><span class="fl-line" aria-hidden="true"></span><p class="when">max. 2 munkanap</p><h3>Betanítás és támogatás</h3><p>Megmutatjuk a használatát, és később is segítünk, ha elakadsz.</p></li>
  </ol>
</div></section>
"""

ABOUT = """<section class="about" id="rolunk" aria-labelledby="about-title"><div class="wrap about-grid">
  <h2 id="about-title">Ki van a BeállIT mögött?</h2>
  <div class="about-text">
    <p>Varga Lajos vagyok, egyelőre egyedül viszem a BeállIT-ot, de a csapat hamarosan bővül. Gazdaságinformatikát tanulok, és mindkét oldal érdekel: mit hoz egy rendszer a vállalkozásnak, és hogyan működik mögötte a technika.</p>
    <p>Ezért kérdésekkel kezdem: mivel foglalkozol, kik az ügyfeleid, és hol megy el a legtöbb időd. Csak ezután javaslok weboldalt, foglalót vagy webáruházat, és akkorát, amekkora a munkádhoz tényleg kell.</p>
    <p>Az oldalt én építem, és átadás után is én tartom karban. Ha kérdésed van, vagy valami nem működik, közvetlenül nekem szólsz. Ismerem az oldaladat, így semmit nem kell elölről elmagyaráznod.</p>
    <p class="about-sign">Varga Lajos<span>BeállIT</span></p>
  </div>
</div></section>
"""

INDEX = page("BeállIT – Weboldal, online foglaló és webáruház vállalkozásoknak | Siófok",
             "Weboldal, webáruház, online foglaló és IT vállalkozásoknak Siófoktól Veszprémig és Székesfehérvárig, online bárhonnan. Kérj ingyenes ajánlatot két perc alatt.",
             "/", [LD_ORG, {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                 {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a).replace("&nbsp;", " ")}}
                 for _, items in FAQ for q, a in items]}],
             HERO + SERVICES_SEC + WORK + HOW + ABOUT + "").replace(ASK + "</main>", ASK + faq_html(FAQ, fold=True) + "</main>")


# ---------- Aloldalak ----------
# A főoldali foglaló demó, fülek nélkül, a foglaló aloldalra (ugyanaz a markup, így az app.js ugyanúgy kezeli)
_a = HERO.index('<div role="tabpanel" id="p-book" aria-labelledby="t-book">')
BOOK_DEMO = ('<figure class="demo demo-sub"><div class="card">'
             + HERO[_a:HERO.index('<div role="tabpanel" id="p-shop"')].replace('<div role="tabpanel" id="p-book" aria-labelledby="t-book">', '<div id="p-book">', 1).rstrip()
             + '</div></figure>')


def sub_page(path, name, title, desc, h1, lead, facts, incl_title, incl, extra_title, extra, faq_qs, demo_first=False):
    facts_html = "".join(f"<div><dt>{k}</dt><dd>{v}{f'<small>{s}</small>' if s else ''}</dd></div>" for k, v, s in facts)
    others = "".join(f'<li><a href="{h}">{t}</a></li>' for h, t in SERVICES if h != path)
    related = f'<p class="incl-title">További szolgáltatásaink</p>\n    <ul class="related">{others}</ul>'
    # demo_first: a hirdetésből érkezők a demót keresik, ezért az közvetlenül a hero alatt van, a hero gombja oda visz
    cta = ('<a class="btn btn-primary" href="#probald">Próbáld ki: foglalj egy időpontot</a>\n    <a class="textlink" href="#ajanlat">Kérj ingyenes ajánlatot</a>' if demo_first else
           '<a class="btn btn-primary" href="#ajanlat">Kérj ingyenes ajánlatot</a>\n    <a class="textlink" href="#visszahivas">Szóban könnyebb? Kérj visszahívást</a>')
    area = f'<p class="area rise d2">{AREA_TEXT}</p>'
    # demo_first: a gomb a terület-szöveg előtt, hogy kis (alkalmazáson belüli) telefonos nézetben is az első képernyőn legyen
    hero = f"""<section class="page-hero hero-sub" aria-labelledby="ph-title"><div class="wrap">
  <p class="crumb"><a href="/">Főoldal</a> / {name}</p>
  <h1 id="ph-title" class="rise">{h1}</h1>
  <p class="lead rise d1">{lead}</p>
  {'' if demo_first else area}
  <div class="actions rise d3">
    {cta}
  </div>
  {area if demo_first else ''}
  <dl class="facts">{facts_html}</dl>
</div></section>
"""
    incl_sec = f"""<section class="sub-sec alt" id="tartalom" aria-labelledby="incl-title"><div class="wrap sub-grid">
  <h2 id="incl-title">{incl_title}</h2>
  <div class="sub-body"><ul class="check">{''.join(f'<li>{x}</li>' for x in incl)}</ul>{related if demo_first else ''}</div>
</div></section>
"""
    extra_sec = f"""<section class="sub-sec" id="probald" aria-labelledby="extra-title"><div class="wrap sub-grid">
  <h2 id="extra-title">{extra_title}</h2>
  <div class="sub-body">{extra}
    {'' if demo_first else related}
  </div>
</div></section>
""" if demo_first else f"""<section class="sub-sec" aria-labelledby="extra-title"><div class="wrap sub-grid">
  <h2 id="extra-title">{extra_title}</h2>
  <div class="sub-body">{extra}
    {related}
  </div>
</div></section>
"""
    main = hero + (extra_sec + incl_sec if demo_first else incl_sec + extra_sec)
    faq = faq_html([("", [(q, FAQ_BY_Q[q]) for q in faq_qs])], "Kérdések", "A leggyakoribb kérdések erről a szolgáltatásról.")
    return page(title, desc, path, ld_service(name, path, desc), main).replace(ASK + "</main>", ASK + faq + "</main>")


SUBS = {
    "weboldal-keszites": sub_page(
        "/weboldal-keszites/", "Weboldal-készítés",
        "Weboldal-készítés vállalkozásoknak – Siófok, Veszprém, Székesfehérvár | BeállIT",
        "Weboldal saját domainnel, telefonra tervezve, 49 990 Ft-tól. Siófokon, Veszprémben, Székesfehérváron és a Balaton-parton személyesen is, online bárhonnan.",
        "Weboldal-készítés vállal&shy;kozásoknak",
        "Bemutatkozó oldal saját domainnel és céges <span class=\"nw\">e-maillel</span>, telefonra tervezve. Az ajánlat mellé ingyenes látványtervet adunk.",
        [("Ár", "49&nbsp;990&nbsp;Ft-tól", "egyszeri díj"), ("Havidíj", "3&nbsp;990&nbsp;Ft-tól", "domain, tárhely, kisebb módosítások"), ("Elkészülés", "néhány naptól", "a mérettől függően 1–2 hétig")],
        "Mit kapsz?",
        ["Saját domain és céges <span class=\"nw\">e-mail-cím</span>, beállítva",
         "Telefonon, tableten és gépen is jól használható elrendezés",
         "Segítség a szövegben, a fotókban és a logóban, ha még nincs meg",
         "Telefonszám, <span class=\"nw\">e-mail</span> és útvonaltervezés egy koppintásra, rövid ajánlatkérő űrlap",
         "Gyors betöltés és keresőbarát alapok: jó oldalcímek, oldaltérkép, összekötés a Google Cégprofiloddal",
         "Látogatottságmérés sütik nélkül, így nem kell sütisáv"],
        "Már van oldalad?",
        "<p>Megnézzük, mi tartja vissza: lassú-e telefonon, megtalálják-e a Google-ben, és egyértelmű-e, hogyan lehet ajánlatot vagy időpontot kérni. Ha átdolgozzuk, a régi címeket átirányítjuk az újakra, hogy a Google-helyezésed ne vesszen el.</p>",
        ["Mennyi idő alatt készül el?", "Mit kell adnom hozzá?", "Kié lesz a weboldal? Elvihetem, ha később váltanék?"]),
    "online-idopontfoglalo": sub_page(
        "/online-idopontfoglalo/", "Online időpontfoglaló",
        "Online időpontfoglaló fodrásznak, kozmetikusnak, masszőrnek – Siófok, Veszprém | BeállIT",
        "Saját online időpontfoglaló a vállalkozásod nevével: foglalás telefonról, regisztráció nélkül, e-mailes visszaigazolással és emlékeztetővel.",
        "Online időpont&shy;foglaló a saját neveddel",
        "Fodrászoknak, kozmetikusoknak, masszőröknek és mindenkinek, aki időpontra dolgozik. A vendég telefonról foglal, neked pedig nem kell munka közben üzenetekre válaszolnod.",
        [("Ár", "ajánlat alapján", "ingyenes látványtervvel"), ("Havidíj", "3&nbsp;990&nbsp;Ft-tól", "foglalásonkénti jutalék nincs"), ("Elkészülés", "1–2 hét", "az igényektől függően")],
        "Mit kapsz?",
        ["Foglalás telefonról, regisztráció nélkül",
         "<span class=\"nw\">E-mailes</span> visszaigazolás és emlékeztető a vendégnek",
         "Szolgáltatások, időtartamok és árak a saját árlistád szerint",
         "Nyitvatartás és szabadnapok beállítása",
         "A weboldaladba építve vagy külön linken, például az Instagram-profilodban és a Google Cégprofilodban",
         "Egyszeri díj és havidíj, a foglalások után nem fizetsz jutalékot"],
        "Próbáld ki",
        "<p>Foglalj egy időpontot egy kitalált szalonnál: szolgáltatás, nap, időpont, név. Egy perc, és semmit nem küld el.</p>" + BOOK_DEMO,
        ["Mennyibe kerül egy weboldal vagy egy online foglaló?", "Mennyire kell értenem a technikához?", "Mi történik, ha valami nem működik?"], demo_first=True),
    "webaruhaz-keszites": sub_page(
        "/webaruhaz-keszites/", "Webáruház-készítés",
        "Webáruház-készítés vállalkozásoknak – Siófok, Veszprém, Székesfehérvár | BeállIT",
        "Webáruház bankkártyás fizetéssel, szállítással és a számlázóprogramoddal összekötve. A platformot a termékeid és az igényeid alapján javasoljuk.",
        "Webáruház-készítés vállal&shy;kozásoknak",
        "Online bolt, ahol a vevőid éjjel-nappal rendelhetnek, te pedig egy helyen látod a rendeléseket.",
        [("Ár", "ajánlat alapján", "ingyenes látványtervvel"), ("Havidíj", "3&nbsp;990&nbsp;Ft-tól", "plusz a platform díja, ha van"), ("Elkészülés", "1–2 héttől", "a termékek számától függően")],
        "Mit kapsz?",
        ["Termékek, készlet és rendelések egy felületen",
         "Bankkártyás fizetés (például Barion vagy SimplePay) és a szállítás beállítása",
         "Összekötés a számlázóprogramoddal (például Számlázz.hu vagy Billingo)",
         "A kötelező tartalmak a helyükön: ÁSZF, elállási tájékoztató és elállási gomb, akcióknál a 30 napos legalacsonyabb ár",
         "Telefonon is kényelmes vásárlás, gyors betöltéssel"],
        "Melyik platformon?",
        "<p>A termékek száma és a napi teendőid alapján javasoljuk: Shopify, Unas, Shoprenter vagy egyedi megoldás. A platform havidíját és a bankkártyás fizetés díját az ajánlatban előre leírjuk, hogy ne az első számlán derüljön ki.</p><p>A jogi szövegek vázlatát elkészítjük, de érdemes jogásszal is ellenőriztetni.</p>",
        ["Hogyan lehet fizetni?", "Kié lesz a weboldal? Elvihetem, ha később váltanék?", "Mi van, ha később változtatni szeretnék rajta?"]),
}

NOT_FOUND = (head("Ez az oldal nem létezik | BeállIT", "A keresett oldal nem található a beallit.hu-n.", "/404", LD_ORG)
             .replace('<link rel="canonical" href="https://beallit.hu/404">', '<meta name="robots" content="noindex">')
             + header() + """<main id="top"><section class="nf"><div class="wrap">
  <h1>Ez az oldal nem létezik.</h1>
  <p>Lehet, hogy elírás van a címben, vagy az oldal közben megszűnt. Innen biztosan tovább tudsz menni:</p>
  <ul class="related"><li><a href="/">Főoldal</a></li>""" + "".join(f'<li><a href="{h}">{t}</a></li>' for h, t in SERVICES) + """</ul>
</div></section>
""" + ASK + "</main>\n" + FOOTER + DIALOG + CB_DLG + "</body>\n</html>\n")

# ---------- Impresszum és adatkezelés: a szöveg az élő oldalról jön, a tárhely Cloudflare-re cserélve ----------
HATALYOS = "2026. december 7-től"  # élesítéskor az élesítés napjára állítsd
CSS += """
.legal{padding:64px 0 128px}
.legal-text{max-width:820px}
.legal-text h1{font-size:42.6px;margin:0 0 16px}
.legal-text h2{font-size:31.25px;margin:64px 0 16px}
.legal-text p,.legal-text li{max-width:65ch}
.legal-text table{width:100%;border-collapse:collapse;margin:0 0 32px;font-size:16px}
.legal-text th,.legal-text td{padding:12px 16px 12px 0;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
.legal-text th{width:34%;font-weight:700}
@media (max-width:600px){.legal-text h1{font-size:39px}.legal-text th,.legal-text td{display:block;width:auto;padding:4px 0}.legal-text th{border:0;padding-top:16px}}
"""
_cf = "Cloudflare, Inc. (Cloudflare Pages), 101 Townsend St., San Francisco, CA 94107, USA; legal@cloudflare.com"
_art = re.search(r"<article>(.*?)</article>", (Path(__file__).parent / "assets" / "adatkezeles-forras.html").read_text(encoding="utf-8"), re.S).group(1)
for _a, _b in [("Hatályos: 2026. november 15-től", "Hatályos: " + HATALYOS),
               ("GitHub, Inc. (GitHub Pages), 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, USA", _cf),
               ("GitHub, Inc. (88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, USA) – GitHub Pages", "Cloudflare, Inc. (101 Townsend St., San Francisco, CA 94107, USA) – Cloudflare Pages"),
               ('href="index.html"', 'href="/"')]:
    assert _a in _art or _a.startswith('href'), _a
    _art = _art.replace(_a, _b)
assert "GitHub" not in _art
LEGAL = (head("Impresszum és adatkezelési tájékoztató | BeállIT", "A BeállIT (Varga Lajos e.v.) impresszuma és adatkezelési tájékoztatója.", "/adatkezeles.html", LD_ORG)
         + header() + '<main id="top"><section class="legal"><div class="wrap"><article class="legal-text">' + _art
         + "</article></div></section></main>\n" + FOOTER + DIALOG + CB_DLG + "</body>\n</html>\n")

HEADERS = f"""/*
  Content-Security-Policy: {CSP}; frame-ancestors 'none'
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=()
  Strict-Transport-Security: max-age=31536000

/fonts/*
  Cache-Control: public, max-age=31536000, immutable

https://:project.pages.dev/*
  X-Robots-Tag: noindex
"""

ROBOTS = "User-agent: *\nAllow: /\n\nSitemap: https://beallit.hu/sitemap.xml\n"
SITEMAP = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
           + "".join(f"  <url><loc>{SITE}{p}</loc><lastmod>2026-12-07</lastmod></url>\n" for p in ["/"] + [h for h, _ in SERVICES] + ["/adatkezeles.html"])
           + "</urlset>\n")

if __name__ == "__main__":
    out = Path(__file__).parent / "out"
    assets = Path(__file__).parent / "assets"
    (out / "index.html").write_text(INDEX, encoding="utf-8")
    for slug, html_ in SUBS.items():
        (out / slug).mkdir(exist_ok=True)
        (out / slug / "index.html").write_text(html_, encoding="utf-8")
    (out / "404.html").write_text(NOT_FOUND, encoding="utf-8")
    (out / "_headers").write_text(HEADERS, encoding="utf-8")
    (out / "robots.txt").write_text(ROBOTS, encoding="utf-8")
    (out / "sitemap.xml").write_text(SITEMAP, encoding="utf-8")
    for f in ["app.js", "stat.js"]:
        shutil.copy2(Path(__file__).parent / f, out / f)
    (out / "adatkezeles.html").write_text(LEGAL, encoding="utf-8")
    for f in ["favicon.ico", "favicon-96.png", "icon-192.png", "apple-touch-icon.png", "og-image.jpg"]:
        shutil.copy2(assets / f, out / f)
    shutil.copytree(assets / "fonts", out / "fonts", dirs_exist_ok=True)
    print("ok")
