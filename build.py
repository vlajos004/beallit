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

h1{font-family:'Bricolage Grotesque',sans-serif;font-weight:800;font-size:75.8px;line-height:1;letter-spacing:-.03em;margin:0 0 32px}
h2{font-family:'Bricolage Grotesque',sans-serif;font-weight:800;font-size:42.6px;line-height:1.08;letter-spacing:-.02em;margin:0 0 16px}
h3{font-family:'Bricolage Grotesque',sans-serif;font-weight:600;font-size:32px;line-height:1.15;letter-spacing:-.01em;margin:0 0 12px}

.hero{padding:96px 0 128px}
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
.steps{display:flex;flex-wrap:wrap;column-gap:16px;list-style:none;margin:0 0 16px;padding:0;border-bottom:1px solid var(--line);
font-size:14px;font-weight:700;color:var(--muted)}
.steps li{padding:8px 0 12px}
.steps li[aria-current]{color:var(--accent);box-shadow:inset 0 -2px 0 var(--accent)}
.svc{list-style:none;margin:0 0 16px;padding:0;display:grid;gap:8px}
.svc li{display:grid;grid-template-columns:20px minmax(0,1fr) auto;gap:12px;align-items:center;padding:12px 16px;
border:1px solid var(--line);border-radius:var(--r-s)}
.svc li::before{content:"";width:16px;height:16px;border-radius:50%;border:2px solid var(--line-strong)}
.svc li.on{border:2px solid var(--accent);background:var(--soft);padding:11px 15px}
.svc li.on::before{border-color:var(--accent);background:var(--accent);box-shadow:inset 0 0 0 3px var(--surface)}
.svc .n{font-weight:700}
.svc .t{display:block;font-size:14px;font-weight:400;color:var(--muted)}
.svc .p{font-variant-numeric:tabular-nums;font-weight:700;white-space:nowrap}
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
.cart{display:flex;justify-content:space-between;gap:12px;margin:0 0 12px;font-size:16px;color:var(--muted)}.cart strong{color:var(--ink)}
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

.sec-head{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:32px;align-items:end;margin-bottom:64px}
.sec-head h2{grid-column:1/span 6;margin:0}
.sec-head p{grid-column:7/span 6;margin:0;color:var(--muted)}
.check{list-style:none;margin:0;padding:0}
.check li{position:relative;padding:4px 0 4px 32px}
.check li::before{content:"";position:absolute;left:4px;top:12px;width:12px;height:7px;border-left:2px solid var(--accent);
border-bottom:2px solid var(--accent);transform:rotate(-45deg)}

.services{background:var(--surface);border-top:1px solid var(--line);padding:128px 0}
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

.work{padding:128px 0}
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

.how{background:var(--surface);border-top:1px solid var(--line);padding:128px 0}
.how-intro{color:var(--muted);margin:0 0 64px;max-width:52ch}
.path{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:32px}
.path li{position:relative;padding-top:32px;border-top:2px solid var(--line)}
.path li::before{content:"";position:absolute;top:-7px;left:0;width:12px;height:12px;border-radius:50%;background:var(--accent)}
.when{font-family:'Bricolage Grotesque',sans-serif;font-weight:600;font-size:18px;color:var(--accent);margin:0 0 12px}
.path h3{font-family:'Manrope',sans-serif;font-size:20px;font-weight:700;line-height:1.3;letter-spacing:0;margin:0 0 8px}
.path p{margin:0;font-size:16px;color:var(--muted)}

.ask{background:var(--soft);padding:128px 0}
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
.direct{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:32px;margin-top:96px;align-items:start}
.direct-head{grid-column:1/span 4}
.direct-head h3{font-size:24px;margin:0 0 8px}
.direct-head p{margin:0;font-size:16px;color:var(--muted)}
.direct dl{grid-column:6/span 7;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px 32px;margin:0}
.direct dt{font-size:14px;font-weight:700;color:var(--muted);margin:0 0 4px}
.direct dd{margin:0;font-weight:700}
.direct a{text-underline-offset:4px;white-space:nowrap}

.faq{padding:128px 0}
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
.foot .logo{grid-column:1/span 3}
.foot-text{grid-column:4/span 5;margin:0;font-size:16px;color:var(--muted)}
.foot ul{grid-column:10/span 3;list-style:none;margin:0;padding:0;font-size:16px}
.foot li+li{margin-top:8px}
.copy{margin:48px 0 0;font-size:14px;color:var(--muted)}

@media (max-width:1200px){h1{font-size:56.8px}}
@media (max-width:860px){
.nav-desk,.top .btn{display:none}.menu{display:block}
.wrap{padding:0 24px}
.top .wrap{min-height:72px}
h2{font-size:31.25px}
h3{font-size:25px}
.lead{font-size:20px}
.hero{padding:32px 0 96px}
.services,.work,.how,.ask,.faq{padding:96px 0}
/* egy hasáb: flex, így a DOM-sorrend számít, a rácsbeli helyek nem */
.hero .wrap,.sec-head,.offer-row,.bottom,.case,.ask-grid,.direct,.faq-grid,.foot-grid{display:flex;flex-direction:column;align-items:stretch}
.offer-row .price{text-align:left}
.hero .demo{margin:0 0 32px}
/* mobilon a gomb a demó alá jön, hogy az első képernyőn legyen; a bevezető mondat (nincs benne link) utána */
.hero .lead{order:1;margin:24px 0 0}
.hero .meta{order:2;margin-top:32px}
.sec-head{gap:16px;margin-bottom:48px}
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
.direct{gap:24px;margin-top:64px}
.direct dl{grid-template-columns:minmax(0,1fr)}
.faq-side{position:static}
.foot-grid{gap:16px}
}
@media (max-width:600px){
h1{font-size:39px}
.svc li:nth-child(n+3),.shop li:nth-child(n+3){display:none}
.card{padding:16px}
}
"""

# ===== Kiegészítések a v0 után: minták, kérdőív-ablak, bemutatkozás, aloldalak =====
CSS += """
.svc li{display:block;padding:0;border:0}
.svc li::before{content:none}
.svc button{display:grid;grid-template-columns:20px minmax(0,1fr) auto;gap:12px;align-items:center;width:100%;padding:12px 16px;
border:1px solid var(--line);border-radius:var(--r-s);background:var(--surface);color:var(--ink);text-align:left;cursor:pointer}
.svc button::before{content:"";width:16px;height:16px;border-radius:50%;border:2px solid var(--line-strong)}
.svc button[aria-pressed=true]{border:2px solid var(--accent);background:var(--soft);padding:11px 15px}
.svc button[aria-pressed=true]::before{border-color:var(--accent);background:var(--accent);box-shadow:inset 0 0 0 3px var(--surface)}
.chips-d{display:grid;grid-template-columns:repeat(auto-fill,minmax(128px,1fr));gap:8px;margin:0 0 16px}
.slot-b{min-height:48px;padding:0 8px;border:1.5px solid var(--line-strong);border-radius:var(--r-s);background:var(--surface);color:var(--ink);font:700 15px/1.2 'Manrope',sans-serif;cursor:pointer}
.slot-b:hover{border-color:var(--ink)}
.slot-b[aria-pressed=true]{border:2px solid var(--accent);background:var(--soft)}
.bk-l{display:block;font-weight:700;font-size:16px;margin:0 0 8px}
#bk-name{display:block;width:100%;min-height:48px;padding:0 16px;margin:0 0 16px;border:1.5px solid var(--line-strong);border-radius:var(--r-s);background:var(--surface);color:var(--ink)}
.demo-note{margin:0 0 16px;padding:12px 16px;background:var(--soft);border-radius:var(--r-s);font-size:15px}
.demo-note a{font-weight:700}
.demo-done{margin:0 0 12px;font-size:16px}
.sub{grid-column:1/span 6;font-size:24px;line-height:1.4;margin:-8px 0 24px;max-width:30ch}
.hero .sub+.demo+.lead{font-size:20px}
[hidden]{display:none!important}
.hero .wrap{grid-template-rows:auto auto auto auto 1fr}
.hero .demo{grid-row:1/6}
input,textarea,select{font:inherit}

.case-incl{grid-column:7/span 6;grid-row:1;margin:0;padding:32px}
.incl-title{font-family:'Bricolage Grotesque',sans-serif;font-weight:600;font-size:20px;margin:0 0 12px}
.case-incl .check{margin:0 0 16px}
.case-incl .fine{margin:0}
.svc-link{display:inline-flex;align-items:center;min-height:44px;margin-top:8px;font-weight:700;font-size:16px;text-underline-offset:5px}

.about{padding:128px 0}
.about-grid{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:32px;align-items:start}
.about h2{grid-column:1/span 4;margin:0}
.about-text{grid-column:6/span 7}
.about-text p{margin:0 0 24px;max-width:60ch}
.about-sign{font-family:'Bricolage Grotesque',sans-serif;font-weight:600;font-size:22px;margin:32px 0 0}
.about-sign span{display:block;font-family:'Manrope',sans-serif;font-weight:400;font-size:16px;color:var(--muted)}

.page-hero{padding:96px 0}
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
.sub-sec{padding:128px 0;border-top:1px solid var(--line)}
.sub-sec.alt{background:var(--surface)}
.sub-grid{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:32px;align-items:start}
.sub-grid h2{grid-column:1/span 4;margin:0}
.sub-body{grid-column:6/span 7}
.sub-body>p{margin:0 0 24px;max-width:60ch}
.sub-body .check li{padding-top:8px;padding-bottom:8px}
.sub-body .check li::before{top:16px}
.related{list-style:none;margin:0;padding:0;display:grid;gap:8px}
.related a{display:inline-flex;align-items:center;min-height:44px;font-weight:700;text-underline-offset:5px}
.nf{padding:128px 0}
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
.about,.page-hero,.sub-sec,.nf{padding:64px 0}
.about-grid,.sub-grid{display:flex;flex-direction:column;align-items:stretch;gap:24px}
.case-incl{padding:24px}
.facts{grid-template-columns:minmax(0,1fr);gap:16px;margin-top:48px}
.sub{margin:-16px 0 24px;font-size:19px}
}
@media (max-width:600px){
/* az első képernyőn maradjon a gomb: a lépéssor és a térközök mobilon szűkebbek */
.hero{padding-top:24px}
#p-book .steps{display:none}
.tabs,.card-head{margin-bottom:12px}
.demo figcaption{margin-top:8px}
.qdlg{width:100%;max-width:100%;margin:auto 0 0;border-radius:var(--r-l) var(--r-l) 0 0}
.quote{max-height:92dvh}
.fields{grid-template-columns:minmax(0,1fr)}
.qbody{padding:20px}
}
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
    return f"""<header class="top"><div class="wrap">
  <a class="logo" href="/">Beáll<span>IT</span></a>
  <nav class="nav-desk" aria-label="Fő menü"><ul>{items}</ul></nav>
  <details class="menu"><summary>Menü</summary><nav aria-label="Fő menü"><ul>{items}<li><a href="#ajanlat">Kérj ajánlatot</a></li></ul></nav></details>
  <a class="btn btn-primary btn-small" href="#ajanlat">Kérj ajánlatot</a>
</div></header>
"""


SERVICES = [("/weboldal-keszites/", "Weboldal-készítés"), ("/online-idopontfoglalo/", "Online időpontfoglaló"), ("/webaruhaz-keszites/", "Webáruház-készítés")]

FOOTER = """<footer class="foot"><div class="wrap">
  <div class="foot-grid">
    <a class="logo" href="/">Beáll<span>IT</span></a>
    <p class="foot-text">Weboldal, online foglaló, webáruház, céges rendszerek és IT kisvállalkozásoknak Siófoktól Veszprémig és Székesfehérvárig, online pedig bárhonnan.</p>
    <ul>
""" + "".join(f'      <li><a href="{h}">{t}</a></li>\n' for h, t in SERVICES) + """      <li><a href="mailto:info@beallit.hu">info@beallit.hu</a></li>
      <li><a href="tel:+36301909700">+36&nbsp;30&nbsp;190&nbsp;9700</a></li>
      <li><a href="https://www.instagram.com/beall.it/">Instagram</a></li>
      <li><a href="/adatkezeles.html">Impresszum és adatkezelés</a></li>
    </ul>
  </div>
  <p class="copy">© 2026 BeállIT</p>
</div></footer>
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
      <button class="btn btn-primary" id="qOpen" type="button">Kezdjük a kérdőívet</button>
      <p class="qs-hint" id="qsHint" aria-live="polite"></p>
      <p class="promo"><mark>Még 3 hely szabad</mark> a bevezető ajánlatból: az első 5 ügyfél 35% kedvezményt kap.</p>
      <p class="ref">Ismerős ajánlott minket? Írd be a nevét a kérdőív végén: neked 10% kedvezmény, neki egy ingyenes hónap jár.</p>
    </div>
    <form class="card callback" id="visszahivas" aria-labelledby="cb-title" novalidate>
      <h3 id="cb-title">Hívjunk vissza?</h3>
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
  <div class="direct">
    <div class="direct-head"><h3>Inkább írnál közvetlenül?</h3><p>Egy munkanapon belül válaszolunk.</p></div>
    <dl>
      <div><dt>E-mail</dt><dd><a href="mailto:info@beallit.hu">info@beallit.hu</a></dd></div>
      <div><dt>Telefon</dt><dd><a href="tel:+36301909700">+36&nbsp;30&nbsp;190&nbsp;9700</a></dd></div>
      <div><dt>Instagram</dt><dd><a href="https://www.instagram.com/beall.it/">@beall.it</a></dd></div>
      <div><dt>Terület</dt><dd>Siófok, Veszprém, Székesfehérvár és a Balaton-part; online bárhonnan</dd></div>
    </dl>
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


def faq_html(groups, title="Gyakori kérdések", side="Ár, határidő, üzemeltetés és minden, ami még eszedbe juthat."):
    body = ""
    first = True
    for g, items in groups:
        if g:
            body += f"    <h3>{g}</h3>\n"
        for q, a in items:
            body += f"    <details{' open' if first else ''}><summary>{q}</summary><p>{a}</p></details>\n"
            first = False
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
    "description": "Weboldal, webáruház, online időpontfoglaló, egyedi céges rendszerek és IT-beállítások kisvállalkozásoknak Siófoktól Veszprémig és Székesfehérvárig.",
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
    return head(title, desc, path, ld) + header() + '<main id="top">\n' + main + ASK + "</main>\n" + FOOTER + DIALOG + "</body>\n</html>\n"


# ---------- Főoldal ----------
HERO = """<section class="hero" aria-labelledby="hero-title"><div class="wrap">
  <h1 id="hero-title" class="rise">Beállítjuk a vállalkozásod digitális oldalát.</h1>
  <p class="sub rise d1"><strong>Már van oldalad, de nem dolgozik helyetted?</strong> Azt is rendbe tesszük.</p>
  <figure class="demo rise d1">
    <div class="card">
      <div class="tabs" role="tablist" aria-label="Minták">
        <button type="button" role="tab" id="t-book" aria-selected="true" aria-controls="p-book">Foglaló</button>
        <button type="button" role="tab" id="t-shop" aria-selected="false" aria-controls="p-shop" tabindex="-1">Webáruház</button>
        <button type="button" role="tab" id="t-calc" aria-selected="false" aria-controls="p-calc" tabindex="-1">Kalkulátor</button>
      </div>
      <div role="tabpanel" id="p-book" aria-labelledby="t-book">
        <div class="card-head"><span class="salon">Minta Szalon</span><span class="tag">minta</span></div>
        <ol class="steps" aria-label="Foglalás lépései"><li aria-current="step">Szolgáltatás</li><li>Nap</li><li>Időpont</li><li>Adataid</li></ol>
        <div id="bk-body" aria-live="polite">
          <ul class="svc" aria-label="Szolgáltatások">
            <li><button type="button" aria-pressed="true"><span class="n">Női hajvágás<span class="t">60 perc</span></span><span class="p">9&nbsp;500&nbsp;Ft</span></button></li>
            <li><button type="button" aria-pressed="false"><span class="n">Férfi hajvágás<span class="t">30 perc</span></span><span class="p">5&nbsp;500&nbsp;Ft</span></button></li>
            <li><button type="button" aria-pressed="false"><span class="n">Festés<span class="t">120 perc</span></span><span class="p">18&nbsp;000&nbsp;Ft</span></button></li>
            <li><button type="button" aria-pressed="false"><span class="n">Szakálligazítás<span class="t">30 perc</span></span><span class="p">3&nbsp;500&nbsp;Ft</span></button></li>
          </ul>
        </div>
        <button class="try" id="bk-go" type="button">Próbáld ki a foglalót</button>
      </div>
      <div role="tabpanel" id="p-shop" aria-labelledby="t-shop" hidden>
        <div class="card-head"><span class="salon">Minta Kávépörkölő</span><span class="tag">minta</span></div>
        <ul class="shop" aria-label="Termékek">
          <li><span class="n">Etióp Yirgacheffe<span class="t">250 g, szemes</span></span><span class="p">4&nbsp;490&nbsp;Ft</span><button type="button" data-price="4490" aria-label="Kosárba: Etióp Yirgacheffe">+</button></li>
          <li><span class="n">Brazil Santos<span class="t">250 g, őrölt</span></span><span class="p">3&nbsp;490&nbsp;Ft</span><button type="button" data-price="3490" aria-label="Kosárba: Brazil Santos">+</button></li>
          <li><span class="n">Házi keverék<span class="t">1 kg, szemes</span></span><span class="p">11&nbsp;990&nbsp;Ft</span><button type="button" data-price="11990" aria-label="Kosárba: Házi keverék">+</button></li>
        </ul>
        <p class="cart" aria-live="polite"><span>Kosár: <span id="cart-n">1 termék</span></span><strong id="cart-sum">4&nbsp;490&nbsp;Ft</strong></p>
        <p class="demo-note" id="shop-note" hidden>Itt jönne a bankkártyás fizetés és a szállítás kiválasztása. Ez csak minta, nem rendeltél semmit. <a href="#ajanlat">Ilyen boltot szeretnék</a></p>
        <button class="try" id="shop-go" type="button">Tovább a fizetéshez</button>
      </div>
      <div role="tabpanel" id="p-calc" aria-labelledby="t-calc" hidden><form class="calc" id="calc-f">
        <div class="card-head"><span class="salon">Minta Autókozmetika</span><span class="tag">minta</span></div>
        <fieldset><legend>Autó mérete</legend><div class="seg">
          <label><input type="radio" name="size" value="1" checked>Kisautó</label>
          <label><input type="radio" name="size" value="1.2">Közepes</label>
          <label><input type="radio" name="size" value="1.4">SUV</label></div></fieldset>
        <fieldset><legend>Csomag</legend><div class="seg">
          <label><input type="radio" name="pack" value="6000">Külső</label>
          <label><input type="radio" name="pack" value="9000">Belső</label>
          <label><input type="radio" name="pack" value="14000" checked>Teljes</label></div></fieldset>
        <label class="extra"><input type="checkbox" name="extra" value="8000">Kárpittisztítás (+8&nbsp;000&nbsp;Ft)</label>
        <p class="total">Becsült ár <output id="calc-sum" aria-live="polite">14&nbsp;000&nbsp;Ft</output></p>
        <p class="demo-note" id="calc-note" hidden>Itt kérné a vendég az időpontot a kiszámolt áron. Ez csak minta. <a href="#ajanlat">Ilyen kalkulátort szeretnék</a></p>
        <button class="try" id="calc-go" type="button">Időpontot kérek</button>
      </form></div>
    </div>
    <figcaption>Kitalált vállalkozások mintái.</figcaption>
  </figure>
  <p class="lead rise d2">Weboldal, online foglaló, webáruház és céges rendszer kisvállalkozásoknak Siófoktól Veszprémig és Székesfehérvárig.</p>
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
      <p class="status">Elkészült · fodrász</p>
      <h3>Weboldal online időpontfoglalóval és webshoppal</h3>
      <p>Egy fodrásznak készült: a vendégei a weboldalon tájékozódnak, telefonról foglalhatnak időpontot, és a webshopban vásárolhatnak is.</p>
      <p>Az oldal elkészült, a használata még előtte áll, ezért eredményt még nem tudunk mutatni. Ha lesz, ide írjuk.</p>
    </div>
    <div class="card case-incl">
      <p class="incl-title">Ami elkészült</p>
      <ul class="check"><li>Bemutatkozó weboldal</li><li>Online időpontfoglaló</li><li>Webshop</li></ul>
      <p class="fine">Az ügyfél nevét nem írjuk ki.</p>
    </div>
  </article>
</div></section>
"""

HOW = """<section class="how" id="folyamat" aria-labelledby="how-title"><div class="wrap">
  <h2 id="how-title">Hogyan dolgozunk?</h2>
  <p class="how-intro">Négy lépés az első üzenettől addig, hogy önállóan használod.</p>
  <ol class="path">
    <li><p class="when">kb. 2 perc</p><h3>Kérdőív</h3><p>Elmondod, hogyan dolgozol most, és mi zavar benne. Ingyenes, és nem kötelez semmire.</p></li>
    <li><p class="when">válasz 1 munkanapon belül</p><h3>Ajánlat és látványterv</h3><p>Pontosan leírjuk, mit állítunk be, mennyiért és mikorra, és megmutatjuk, hogyan nézne ki.</p></li>
    <li><p class="when">néhány naptól 1–2 hétig</p><h3>Elkészítés</h3><p>Elkészítjük, és közösen kipróbáljuk, mielőtt élesbe megy.</p></li>
    <li><p class="when">hibánál max. 2 munkanap</p><h3>Betanítás és támogatás</h3><p>Megmutatjuk a használatát, és később is segítünk, ha elakadsz.</p></li>
  </ol>
</div></section>
"""

ABOUT = """<section class="about" id="rolunk" aria-labelledby="about-title"><div class="wrap about-grid">
  <h2 id="about-title">Ki van a BeállIT mögött?</h2>
  <div class="about-text">
    <p>Varga Lajos vagyok, a BeállIT-ot egyedül viszem. Gazdaságinformatikát tanulok, és mindig az érdekelt jobban, mit hoz egy rendszer a vállalkozásnak, mint az, hogy milyen technika van mögötte.</p>
    <p>Ezért kérdésekkel kezdem: mivel foglalkozol, kik az ügyfeleid, és hol megy el a legtöbb időd. Csak ezután javaslok weboldalt, foglalót vagy webáruházat, és akkorát, amekkora a munkádhoz tényleg kell.</p>
    <p>Az oldalt én építem, és átadás után is én tartom karban. Ha kérdésed van, vagy valami nem működik, közvetlenül nekem szólsz. Ismerem az oldaladat, így semmit nem kell elölről elmagyaráznod.</p>
    <p class="about-sign">Varga Lajos<span>BeállIT</span></p>
  </div>
</div></section>
"""

INDEX = page("BeállIT – Weboldal, online foglaló és webáruház kisvállalkozásoknak | Siófok",
             "Weboldal, webáruház, online foglaló és IT kisvállalkozásoknak Siófoktól Veszprémig és Székesfehérvárig, online bárhonnan. Kérj ingyenes ajánlatot két perc alatt.",
             "/", [LD_ORG, {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                 {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a).replace("&nbsp;", " ")}}
                 for _, items in FAQ for q, a in items]}],
             HERO + SERVICES_SEC + WORK + HOW + ABOUT + "").replace(ASK + "</main>", ASK + faq_html(FAQ) + "</main>")


# ---------- Aloldalak ----------
def sub_page(path, name, title, desc, h1, lead, facts, incl_title, incl, extra_title, extra, faq_qs):
    facts_html = "".join(f"<div><dt>{k}</dt><dd>{v}{f'<small>{s}</small>' if s else ''}</dd></div>" for k, v, s in facts)
    others = "".join(f'<li><a href="{h}">{t}</a></li>' for h, t in SERVICES if h != path)
    main = f"""<section class="page-hero hero-sub" aria-labelledby="ph-title"><div class="wrap">
  <p class="crumb"><a href="/">Főoldal</a> / {name}</p>
  <h1 id="ph-title" class="rise">{h1}</h1>
  <p class="lead rise d1">{lead}</p>
  <p class="area rise d2">{AREA_TEXT}</p>
  <div class="actions rise d3">
    <a class="btn btn-primary" href="#ajanlat">Kérj ingyenes ajánlatot</a>
    <a class="textlink" href="#visszahivas">Szóban könnyebb? Kérj visszahívást</a>
  </div>
  <dl class="facts">{facts_html}</dl>
</div></section>
<section class="sub-sec alt" id="tartalom" aria-labelledby="incl-title"><div class="wrap sub-grid">
  <h2 id="incl-title">{incl_title}</h2>
  <div class="sub-body"><ul class="check">{''.join(f'<li>{x}</li>' for x in incl)}</ul></div>
</div></section>
<section class="sub-sec" aria-labelledby="extra-title"><div class="wrap sub-grid">
  <h2 id="extra-title">{extra_title}</h2>
  <div class="sub-body">{extra}
    <p class="incl-title">További szolgáltatásaink</p>
    <ul class="related">{others}</ul>
  </div>
</div></section>
"""
    faq = faq_html([("", [(q, FAQ_BY_Q[q]) for q in faq_qs])], "Kérdések", "A leggyakoribb kérdések erről a szolgáltatásról.")
    return page(title, desc, path, ld_service(name, path, desc), main).replace(ASK + "</main>", ASK + faq + "</main>")


SUBS = {
    "weboldal-keszites": sub_page(
        "/weboldal-keszites/", "Weboldal-készítés",
        "Weboldal-készítés kisvállalkozásoknak – Siófok, Veszprém, Székesfehérvár | BeállIT",
        "Weboldal saját domainnel, telefonra tervezve, 49 990 Ft-tól. Siófokon, Veszprémben, Székesfehérváron és a Balaton-parton személyesen is, online bárhonnan.",
        "Weboldal-készítés kisvállal&shy;kozásoknak",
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
        "<p>A főoldalon kipróbálhatsz egy mintafoglalót egy kitalált szalonnal: szolgáltatás, nap, időpont, név. Egy perc, és semmit nem küld el.</p><p><a class=\"btn btn-line\" href=\"/\">Mintafoglaló a főoldalon</a></p>",
        ["Mennyibe kerül egy weboldal vagy egy online foglaló?", "Mennyire kell értenem a technikához?", "Mi történik, ha valami nem működik?"]),
    "webaruhaz-keszites": sub_page(
        "/webaruhaz-keszites/", "Webáruház-készítés",
        "Webáruház-készítés kisvállalkozásoknak – Siófok, Veszprém, Székesfehérvár | BeállIT",
        "Webáruház bankkártyás fizetéssel, szállítással és a számlázóprogramoddal összekötve. A platformot a termékeid és az igényeid alapján javasoljuk.",
        "Webáruház-készítés kisvállal&shy;kozásoknak",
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
""" + ASK + "</main>\n" + FOOTER + DIALOG + "</body>\n</html>\n")

# ---------- Impresszum és adatkezelés: a szöveg az élő oldalról jön, a tárhely Cloudflare-re cserélve ----------
HATALYOS = "2026. december 4-től"  # élesítéskor az élesítés napjára állítsd
CSS += """
.legal{padding:64px 0 128px}
.legal-text{max-width:820px}
.legal-text h1{font-size:56.8px;margin:0 0 16px}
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
         + "</article></div></section></main>\n" + FOOTER + DIALOG + "</body>\n</html>\n")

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
           + "".join(f"  <url><loc>{SITE}{p}</loc><lastmod>2026-12-03</lastmod></url>\n" for p in ["/"] + [h for h, _ in SERVICES] + ["/adatkezeles.html"])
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
