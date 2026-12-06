# Átnézés kiadás előtt: minden demó-állapotot végigkattint 5 szélességen, és jelzi, ha valami kilóg a dobozából vagy az oldalból.
from playwright.sync_api import sync_playwright
B = 'http://localhost:8769/'
CHECK = """(sel) => {
  const out = [];
  document.querySelectorAll(sel).forEach(box => {
    const r = box.getBoundingClientRect(); if (!r.width) return;
    box.querySelectorAll('*').forEach(e => {
      if (e.closest('.fx,.fa,.hp,[hidden]') || !e.getClientRects().length) return;
      const q = e.getBoundingClientRect(); if (!q.width || !q.height) return;
      if (q.right > r.right + 0.5 || q.left < r.left - 0.5) out.push(sel + ' > ' + e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + '.' + [...e.classList].join('.') + ` (${Math.round(q.left - r.left)}..${Math.round(q.right - r.left)} / ${Math.round(r.width)})`);
    });
  });
  if (document.documentElement.scrollWidth > innerWidth) out.push('oldal szélesebb, mint a képernyő: ' + document.documentElement.scrollWidth);
  return out;
}"""
bad = []
def check(pg, label, w):
    pg.wait_for_timeout(700)
    for sel in ['.demo .card', '.faq-box', '.contact', '.case-incl', '.ask-grid', '.page-hero', '.callback']:
        for x in pg.evaluate(CHECK, sel): bad.append(f'{w}px {label}: {x}')
with sync_playwright() as p:
    b = p.chromium.launch()
    for w in (360, 390, 768, 1024, 1440):
        pg = b.new_page(viewport={'width': w, 'height': 900})
        pg.route('https://ezegyfiok.goatcounter.com/**', lambda r: r.fulfill(status=200, body=''))
        pg.goto(B); pg.wait_for_timeout(900)
        shot = lambda n: pg.locator('.demo').screenshot(path=f'shots4/{w}_{n}.png') if w in (360, 1440) else None
        check(pg, 'foglaló 1', w); shot('1')
        pg.click('#services .bopt >> nth=0'); check(pg, 'foglaló 2', w); shot('2')
        pg.click('#days .bopt >> nth=1'); check(pg, 'foglaló 3', w); shot('3')
        pg.click('#slots .bopt:not(:disabled) >> nth=0'); pg.click('#slotNext'); check(pg, 'foglaló 4', w); shot('4')
        pg.fill('#bName', 'Kiss Anna'); pg.fill('#bEmail', 'anna@pelda.hu'); pg.click('#bookBtn'); check(pg, 'foglaló kész', w); shot('5')
        pg.click('#t-shop')
        for i in (0, 1, 2, 2): pg.click(f'.shop [data-id="{i}"]')
        check(pg, 'webáruház tele', w); shot('6')
        pg.click('#shop-go'); check(pg, 'webáruház fizetés', w)
        pg.click('#t-calc'); pg.click('#calc-f label:has-text("SUV")'); pg.click('#calc-f .extra >> nth=0'); pg.click('#calc-go'); pg.click('#calc-f .extra >> nth=1'); check(pg, 'kalkulátor', w); shot('7')
        if w == 1440:
            pg.click('#t-shop'); pg.click('.shop [data-id="0"]'); pg.wait_for_timeout(300); pg.hover('#cart-l [data-d="-1"] >> nth=0'); pg.wait_for_timeout(300); pg.locator('#cart-l li >> nth=0').screenshot(path='shots4/qty_hover.png'); pg.click('#t-calc')
        pg.click('#faq-box .faq-toggle'); pg.click('#faq-box summary >> nth=2'); check(pg, 'GYIK nyitva', w)
        if w in (360, 1440): pg.locator('#faq-box').screenshot(path=f'shots4/{w}_gyik.png'); pg.locator('.contact').screenshot(path=f'shots4/{w}_kapcsolat.png'); pg.locator('#munkaink').screenshot(path=f'shots4/{w}_munkaink.png')
        pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        pg.click('#cbOpen'); pg.wait_for_selector('#cbDlg[open]'); check(pg, 'visszahívás ablak', w)
        for x in pg.evaluate(CHECK, '#cbDlg .quote'): bad.append(f'{w}px visszahívás ablak: {x}')
        pg.locator('#cbDlg .quote').screenshot(path=f'shots4/{w}_visszahivas.png')
        lr = pg.evaluate("(()=>{const q=document.getElementById('cbDlg').getBoundingClientRect();return [Math.round(q.left),Math.round(q.right)]})()")
        if w <= 600 and lr != [0, w]: bad.append(f'{w}px visszahívás-lap nem teljes szélességű: {lr}')
        pg.click('#cbClose'); pg.wait_for_timeout(400)
        assert not pg.evaluate("document.getElementById('cbDlg').open"), 'nem zárt be'
        if w in (360, 1440): pg.evaluate("document.getElementById('ajanlat').scrollIntoView()"); pg.wait_for_timeout(900); pg.locator('#ajanlat').screenshot(path=f'shots4/{w}_ajanlat.png')
        for sub in ('weboldal-keszites/', 'online-idopontfoglalo/', 'webaruhaz-keszites/', 'adatkezeles.html'):
            pg.goto(B + sub); check(pg, sub, w)
        pg.close()
    b.close()
print('\n'.join(bad) or 'semmi nem lóg ki')
