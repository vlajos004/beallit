"""Képernyőképek az új oldalról: első képernyő, teljes oldal, kérdőív, foglaló-minta."""
from playwright.sync_api import sync_playwright
B = 'http://localhost:8767/'; O = 'shots2/'
with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h in ((375, 812), (390, 844), (360, 740)):
        pg = b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=2)
        pg.goto(B); pg.wait_for_timeout(1200)
        cta = pg.evaluate("document.querySelector('.hero .btn-primary').getBoundingClientRect().bottom")
        print(f'{w}x{h} CTA alja: {cta:.0f}')
        if w == 375: pg.screenshot(path=O + 'mobil_elso.png')
        pg.close()
    pg = b.new_page(viewport={'width': 1440, 'height': 900})
    for path, name in (('', 'fooldal'), ('weboldal-keszites/', 'weboldal'), ('online-idopontfoglalo/', 'foglalo'), ('webaruhaz-keszites/', 'webaruhaz')):
        pg.goto(B + path); pg.wait_for_timeout(1200)
        pg.screenshot(path=O + f'asztali_{name}.jpg', full_page=True, quality=70, type='jpeg')
    pg.goto(B); pg.wait_for_timeout(1000)
    pg.screenshot(path=O + 'asztali_elso.png')
    # foglaló-minta végig
    card = pg.locator('.demo .card')
    pg.click('#bk-go'); pg.wait_for_timeout(300); card.screenshot(path=O + 'minta_nap.png')
    pg.click('.slot-b >> nth=1'); pg.wait_for_timeout(400); card.screenshot(path=O + 'minta_ido.png')
    pg.click('.slot-b >> nth=2'); pg.wait_for_timeout(400)
    pg.fill('#bk-name', 'Kiss Anna'); pg.click('#bk-go'); pg.wait_for_timeout(300); card.screenshot(path=O + 'minta_kesz.png')
    # kérdőív asztalon és mobilon
    pg.click('header .btn-primary'); pg.wait_for_timeout(500); pg.screenshot(path=O + 'kerdoiv_asztali.png')
    m = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
    m.goto(B + 'online-idopontfoglalo/'); m.wait_for_timeout(1000)
    m.screenshot(path=O + 'mobil_foglalo_elso.png')
    m.click('.page-hero .btn-primary'); m.wait_for_timeout(500)
    m.click('.opt >> nth=0'); m.wait_for_timeout(800); m.screenshot(path=O + 'kerdoiv_mobil.png')
    b.close()
