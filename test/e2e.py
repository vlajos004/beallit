# Konzol/CSP-hibák, belső linkek, demók és kvíz végig (a Web3Forms-hívást elfogjuk, semmi nem megy ki).
import re, sys, urllib.request
from playwright.sync_api import sync_playwright
B = 'http://localhost:8769'
PAGES = ['/', '/weboldal-keszites/', '/online-idopontfoglalo/', '/webaruhaz-keszites/', '/adatkezeles.html', '/nincs-ilyen']
bad = []
with sync_playwright() as p:
    br = p.chromium.launch()
    pg = br.new_page(viewport={'width': 390, 'height': 844})
    sent = []
    pg.route('https://api.web3forms.com/**', lambda r: (sent.append(r.request.post_data), r.fulfill(status=200, content_type='application/json', body='{"success":true}')))
    pg.route('https://ezegyfiok.goatcounter.com/**', lambda r: r.fulfill(status=200, body=''))
    logs = []
    pg.on('console', lambda m: m.type in ('error', 'warning') and logs.append(m.text))
    pg.on('pageerror', lambda e: logs.append('JS: ' + str(e)))
    links = set()
    for u in PAGES:
        pg.goto(B + u + '#nostat'); pg.wait_for_timeout(300)
        for h in pg.eval_on_selector_all('a[href]', 'as => as.map(a => a.getAttribute("href"))'):
            if h.startswith('/') or h.startswith('#') is False and not re.match(r'^(https?:|mailto:|tel:)', h):
                links.add(re.sub(r'#.*', '', h) or '/')
            if h.startswith('#') and len(h) > 1 and h != '#ajanlat' and h != '#nostat' and not pg.query_selector(h):
                bad.append(f'{u}: hiányzó horgony {h}')
    for l in sorted(links):
        try: code = urllib.request.urlopen(B + l).status
        except Exception as e: code = getattr(e, 'code', str(e))
        if code != 200: bad.append(f'link {l}: {code}')
    # Demók a főoldalon
    pg.goto(B + '/#nostat')
    pg.click('#t-calc')
    def calc(size, pack, extra=False):
        pg.click(f'#calc-f label:has-text("{size}")'); pg.click(f'#calc-f label:has-text("{pack}")')
        if pg.is_checked('#calc-f input[value="8000"]') != extra: pg.click('#calc-f .extra >> nth=0')
        return pg.text_content('#calc-sum').replace('\u00a0', ' ')
    for args, want in [(("Kisautó", "Teljes"), "14 000 Ft"), (("Közepes", "Külső"), "7 200 Ft"), (("SUV", "Belső", True), "20 600 Ft")]:
        got = calc(*args); assert got == want, (args, got)
    # Webáruház: hozzáadás, csökkentés, törlés
    pg.click('#t-shop')
    assert pg.text_content('#cart-n') == 'A kosár üres' and pg.is_disabled('#shop-go'), 'nem üres a kosár'
    pg.click('.shop [data-id="1"]'); pg.click('.shop [data-id="1"]')
    pg.click('.shop label:has-text("500 g")'); assert pg.text_content('.shop li >> nth=2 >> .p').replace('\u00a0', ' ') == '6 290 Ft'
    pg.click('.shop [data-id="2"]'); pg.click('.shop label:has-text("1 kg")'); pg.click('.shop [data-id="2"]')
    assert '4 termék' in pg.text_content('#cart-n'), pg.text_content('#cart-n')
    names = pg.eval_on_selector_all('#cart-l .cn', 'els => els.map(e => e.textContent)'); assert names == ['Brazil Santos', 'Házi keverék, 500 g', 'Házi keverék, 1 kg'], names
    pg.wait_for_timeout(500); assert pg.text_content('#cart-sum').replace('\u00a0', ' ') in ('25 260 Ft',), pg.text_content('#cart-sum')
    pg.click('#cart-l [data-id="1-0"][data-d="-1"]'); pg.wait_for_timeout(100)
    assert '3 termék' in pg.text_content('#cart-n')
    for k in ('1-0', '2-1', '2-2'): pg.click(f'#cart-l [data-id="{k}"][data-d="0"]'); pg.wait_for_timeout(300)
    assert pg.text_content('#cart-n') == 'A kosár üres' and pg.is_disabled('#shop-go')
    # Foglaló (élő oldalról átemelve)
    pg.click('#t-book')
    pg.click('#services .bopt >> nth=1'); pg.wait_for_timeout(300)
    pg.click('#days .bopt >> nth=0'); pg.wait_for_timeout(300)
    pg.click('#slots .bopt:not(:disabled) >> nth=0'); pg.wait_for_timeout(200)
    pg.click('#slotNext'); pg.wait_for_timeout(400)
    pg.fill('#bName', 'Teszt Elek'); pg.fill('#bEmail', 'teszt@pelda.hu'); pg.click('#bookBtn'); pg.wait_for_timeout(300)
    done = pg.text_content('#bookingDone'); assert 'lefoglalva' in done and 'Teszt Elek' in done, done
    # Fülváltáskor a demó elölről indul
    pg.click('#resetBtn'); pg.click('#services .bopt >> nth=0'); pg.wait_for_timeout(200)
    pg.click('#t-shop'); pg.click('.shop [data-id="2"]'); pg.click('#t-calc'); pg.click('#calc-f label:has-text("SUV")')
    pg.click('#t-book'); pg.wait_for_timeout(200)
    assert pg.evaluate("document.querySelectorAll('#services [aria-pressed=true]').length") == 0, 'foglaló nem állt vissza'
    pg.click('#t-shop'); assert pg.text_content('#cart-n') == 'A kosár üres', pg.text_content('#cart-n')
    pg.click('#t-calc'); assert pg.text_content('#calc-sum').replace('\u00a0', ' ') == '14 000 Ft', pg.text_content('#calc-sum')
    pg.click('#t-shop')
    for i in (2, 1): pg.click(f'.shop [data-id="{i}"]')
    pg.wait_for_timeout(600); assert pg.text_content('#ship-t') == 'Ingyenes a szállítás', pg.text_content('#ship-t')
    pg.click('#t-book')
    # Foglaló az aloldalon is (fülek nélkül, ide visz a hirdetés)
    pg.goto(B + '/online-idopontfoglalo/#nostat'); pg.wait_for_timeout(300)
    pg.click('#services .bopt >> nth=0'); pg.wait_for_timeout(300)
    pg.click('#days .bopt >> nth=0'); pg.wait_for_timeout(300)
    pg.click('#slots .bopt:not(:disabled) >> nth=0'); pg.wait_for_timeout(200)
    pg.click('#slotNext'); pg.wait_for_timeout(400)
    pg.fill('#bName', 'Teszt Elek'); pg.fill('#bEmail', 'teszt@pelda.hu'); pg.click('#bookBtn'); pg.wait_for_timeout(300)
    done = pg.text_content('#bookingDone'); assert 'lefoglalva' in done and 'Teszt Elek' in done, done
    pg.click('#resetBtn'); pg.wait_for_timeout(200); assert pg.is_visible('#bookingForm')
    print('aloldali foglaló: rendben')
    pg.goto(B + '/#nostat'); pg.wait_for_timeout(300)
    # GYIK blokk
    assert pg.get_attribute('#faq-box .faq-toggle', 'aria-expanded') == 'false'
    pg.click('#faq-box .faq-toggle'); assert pg.get_attribute('#faq-box .faq-toggle', 'aria-expanded') == 'true'
    # Kvíz végig
    pg.click('#qOpen'); pg.wait_for_selector('dialog[open]')
    for i in range(20):
        pg.wait_for_timeout(350)
        if not pg.is_visible('#qNext'): break
        label = pg.text_content('#qNext')
        fields = [f for f in pg.query_selector_all('#qBody input:visible, #qBody textarea:visible') if not f.evaluate('e => !!e.closest(".hp")')]
        for f in fields:
            t = f.get_attribute('type') or ''
            if t in ('checkbox', 'radio'): continue
            f.fill('teszt@pelda.hu' if t == 'email' else '+36 30 123 4567' if t == 'tel' else 'Teszt')
        opts = pg.query_selector_all('#qBody .opt')
        if opts and not fields: opts[0].click(); pg.wait_for_timeout(400)
        if pg.is_visible('#qNext') and pg.text_content('#qNext') == label:
            if label == 'Elküldés': pg.wait_for_timeout(8200)
            pg.click('#qNext')
    pg.wait_for_timeout(800)
    print('kvíz:', (pg.text_content('#qBody') or '')[:100].strip(), '| elfogott beküldés:', len(sent), (sent[-1] or '')[:120] if sent else '')
    pg.keyboard.press('Escape')
    # Visszahívás
    pg.evaluate('localStorage.clear()')
    pg.goto(B + '/weboldal-keszites/#nostat'); pg.click('#cbOpen'); pg.wait_for_selector('#cbDlg[open]'); pg.click('#cb-name'); pg.fill('#cb-name', 'Teszt'); pg.fill('#cb-tel', '+36301234567')
    pg.wait_for_timeout(8200); pg.click('#visszahivas button[type=submit]'); pg.wait_for_timeout(800)
    print('cb-err:', pg.text_content('#cb-err') if pg.query_selector('#cb-err') else '-'); print('visszahívás:', pg.text_content('#visszahivas')[:120] if pg.query_selector('#visszahivas') else 'űrlap lecserélve', '| beküldések:', len(sent))
    br.close()
print('konzol:', logs or 'tiszta')
print('hibák:', bad or 'nincs')
