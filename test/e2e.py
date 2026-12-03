# Konzol/CSP-hibák, belső linkek, demók és kvíz végig (a Web3Forms-hívást elfogjuk, semmi nem megy ki).
import re, sys, urllib.request
from playwright.sync_api import sync_playwright
B = 'http://localhost:8767'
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
    pg.click('#t-calc'); pg.click('#calc-f label:has-text("Közepes")')
    s1 = pg.text_content('#calc-sum'); assert 'Ft' in s1, s1
    pg.click('#t-book')
    pg.click('#bk-go'); pg.click('#bk-body .slot-b >> nth=0'); pg.wait_for_timeout(300)
    pg.click('#bk-body .slot-b >> nth=1'); pg.wait_for_timeout(300)
    pg.fill('#bk-name', 'Teszt Elek'); pg.click('#bk-go')
    done = pg.text_content('#bk-body'); assert 'várunk' in done, done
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
    pg.goto(B + '/weboldal-keszites/#nostat'); pg.focus('#cb-name'); pg.fill('#cb-name', 'Teszt'); pg.fill('#cb-tel', '+36301234567')
    pg.wait_for_timeout(8200); pg.click('#visszahivas button[type=submit]'); pg.wait_for_timeout(800)
    print('cb-err:', pg.text_content('#cb-err') if pg.query_selector('#cb-err') else '-'); print('visszahívás:', pg.text_content('#visszahivas')[:120] if pg.query_selector('#visszahivas') else 'űrlap lecserélve', '| beküldések:', len(sent))
    br.close()
print('konzol:', logs or 'tiszta')
print('hibák:', bad or 'nincs')
