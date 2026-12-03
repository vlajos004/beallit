/* BeállIT – az oldalak közös szkriptje: minták a nyitóképen, ajánlatkérő kérdőív, visszahívás.
   A kérdőív és a visszahívás logikája az élő oldalról jött át változatlan szabályokkal (Web3Forms, spamvédelem, mérés). */
(function () {
  'use strict';
  function el(id) { return document.getElementById(id); }
  function st(n, t, o) { if (window.bStat) window.bStat(n, t, o); }
  function escH(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;'); }
  // a hu-HU formátum a négyjegyű számot nem csoportosítja (7980), az oldal többi ára viszont „7 980”
  function ft(n) { return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, ' ') + ' Ft'; }

  // ===== Minták a nyitóképen (csak a főoldalon) =====
  var tabs = [].slice.call(document.querySelectorAll('.demo [role=tab]'));
  function pick(t, focus) {
    tabs.forEach(function (b) {
      var on = b === t;
      b.setAttribute('aria-selected', on); b.tabIndex = on ? 0 : -1;
      el(b.getAttribute('aria-controls')).hidden = !on;
    });
    if (focus) t.focus();
    st('demo-ful-' + t.id.slice(2), 'Minta fül: ' + t.textContent, true);
  }
  tabs.forEach(function (b, i) {
    b.addEventListener('click', function () { pick(b, true); });
    b.addEventListener('keydown', function (e) {
      var d = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
      if (d) { e.preventDefault(); pick(tabs[(i + d + tabs.length) % tabs.length], true); }
    });
  });
  function note(id) { var n = el(id); if (n) { n.hidden = false; st('demo-vege-' + id, 'Minta végigpróbálva: ' + id, true); } }

  // Webáruház
  var cartN = 1, cartSum = 4490;
  document.querySelectorAll('.shop button').forEach(function (b) {
    b.addEventListener('click', function () {
      cartN++; cartSum += +b.getAttribute('data-price');
      el('cart-n').textContent = cartN + ' termék'; el('cart-sum').textContent = ft(cartSum);
    });
  });
  if (el('shop-go')) el('shop-go').addEventListener('click', function () { note('shop-note'); });

  // Kalkulátor
  var calc = el('calc-f');
  if (calc) {
    calc.addEventListener('input', function () {
      var f = new FormData(calc);
      el('calc-sum').textContent = ft(Math.round(f.get('pack') * f.get('size') / 100) * 100 + (f.get('extra') ? 8000 : 0));
    });
    el('calc-go').addEventListener('click', function () { note('calc-note'); });
  }

  // Foglaló: szolgáltatás → nap → időpont → név → kész. Kitalált adatokkal, semmit nem küld el.
  var bk = el('bk-body');
  if (bk) {
    var steps = [].slice.call(document.querySelectorAll('#p-book .steps li'));
    var DAYS = ['vasárnap', 'hétfő', 'kedd', 'szerda', 'csütörtök', 'péntek', 'szombat'];
    var MON = ['jan.', 'febr.', 'márc.', 'ápr.', 'máj.', 'jún.', 'júl.', 'aug.', 'szept.', 'okt.', 'nov.', 'dec.'];
    var TIMES = ['9:00', '10:00', '11:30', '13:00', '14:30', '16:00'];
    var pickSvc = bk.querySelector('[aria-pressed=true] .n').firstChild.textContent, pickDay = '', pickTime = '';
    var go = el('bk-go'), startHTML = bk.innerHTML;
    function step(k) { steps.forEach(function (s, i) { if (i === k) s.setAttribute('aria-current', 'step'); else s.removeAttribute('aria-current'); }); }
    function chips(list, cb) {
      bk.innerHTML = '<div class="chips-d">' + list.map(function (x) { return '<button type="button" class="slot-b" aria-pressed="false">' + escH(x) + '</button>'; }).join('') + '</div>';
      bk.querySelectorAll('.slot-b').forEach(function (b) { b.addEventListener('click', function () { b.setAttribute('aria-pressed', 'true'); setTimeout(function () { cb(b.textContent); }, 180); }); });
      bk.querySelector('.slot-b').focus({ preventScroll: true });
    }
    function days() {
      var out = [], d = new Date();
      while (out.length < 6) { d.setDate(d.getDate() + 1); if (d.getDay() !== 0) out.push(DAYS[d.getDay()] + ', ' + MON[d.getMonth()] + '\u00a0' + d.getDate() + '.'); }
      return out;
    }
    function toDay() { step(1); go.hidden = true; chips(days(), function (v) { pickDay = v; toTime(); }); }
    function toTime() { step(2); chips(TIMES, function (v) { pickTime = v; toName(); }); }
    function toName() {
      step(3);
      bk.innerHTML = '<label class="bk-l" for="bk-name">Neved</label><input id="bk-name" autocomplete="off" maxlength="60" placeholder="Pl. Kiss Anna">';
      go.textContent = 'Foglalás'; go.hidden = false; el('bk-name').focus({ preventScroll: true });
    }
    function done() {
      var n = el('bk-name').value.trim();
      bk.innerHTML = '<p class="demo-done"><strong>' + (n ? escH(n.split(/\s+/).pop()) + ', várunk!' : 'Várunk!') + '</strong><br>' + escH(pickSvc) + ': ' + escH(pickDay) + ', ' + escH(pickTime) + '</p>' +
        '<p class="demo-note">Ez csak minta: időpontot nem foglaltál, és adatot sem küldtünk el. <a href="#ajanlat">Ilyen foglalót szeretnék</a></p>';
      go.textContent = 'Újrakezdem'; go.dataset.reset = '1';
      st('demo-vege-foglalo', 'Minta végigpróbálva: foglaló', true);
    }
    bk.addEventListener('click', function (e) {
      var b = e.target.closest('.svc button');
      if (!b) return;
      bk.querySelectorAll('.svc button').forEach(function (x) { x.setAttribute('aria-pressed', x === b); });
      pickSvc = b.querySelector('.n').firstChild.textContent;
    });
    go.addEventListener('click', function () {
      if (go.dataset.reset) { delete go.dataset.reset; bk.innerHTML = startHTML; go.textContent = 'Próbáld ki a foglalót'; step(0); return; }
      if (el('bk-name')) done(); else toDay();
    });
    bk.addEventListener('keydown', function (e) { if (e.key === 'Enter' && e.target.id === 'bk-name') { e.preventDefault(); done(); } });
  }

  // ===== Ajánlatkérő =====
  // Web3Forms hozzáférési kulcs: a web3forms.com oldalon kapod meg az e-mail-címedre. Erre a címre érkeznek az ajánlatkérések.
  var WEB3FORMS_KEY = 'f83b705c-36c1-4d7e-9c27-ea9597c60523';
  var FORM_ENDPOINT = WEB3FORMS_KEY ? 'https://api.web3forms.com/submit' : '';
  var QUOTE_EMAIL = 'info@beallit.hu';
  var Q = [
    { id: 'tev', label: 'Tevékenység', q: 'Mivel foglalkozik a vállalkozásod?', type: 'one', other: true,
      opts: ['Fodrászat, barber', 'Kozmetika, szépségápolás', 'Masszázs, egészség', 'Edzés, oktatás', 'Vendéglátás', 'Szerviz, szerelés'] },
    { id: 'kor', label: 'A vállalkozás kora', q: 'Mióta működik a vállalkozásod?', type: 'one',
      opts: ['Most indul, vagy még csak tervezem', 'Kevesebb mint egy éve', '1–5 éve', 'Több mint 5 éve'] },
    { id: 'meret', label: 'Létszám', q: 'Hányan dolgoztok?', type: 'one', opts: ['Egyedül dolgozom', '2–5 fő', '6–15 fő', '15 főnél többen'] },
    { id: 'most', label: 'Így érik el most', q: 'Hogyan érnek el most az ügyfeleid?', hint: 'Több is jelölhető.', type: 'multi',
      opts: ['Telefonon', 'Messengeren vagy Instagramon', 'Személyesen', 'E-mailben', 'Online foglalón keresztül'] },
    { id: 'megvan', label: 'Már megvan', q: 'Mi van már meg ezek közül?', hint: 'Több is jelölhető.', type: 'multi', none: 'Még egyik sincs',
      opts: ['Weboldal', 'Google Cégprofil', 'Facebook- vagy Instagram-oldal', 'Saját domain és céges e-mail', 'Online időpontfoglaló'] },
    { id: 'kell', label: 'Ebben kér segítséget', q: 'Miben segítsünk?', hint: 'Több is jelölhető.', type: 'multi', none: 'Nem tudom, tanácsot kérek',
      opts: ['Online időpontfoglaló', 'Weboldal', 'Webáruház', 'Egyedi megoldás vagy céges rendszer', 'Google Cégprofil', 'Keresőoptimalizálás (SEO)', 'Automatizálás', 'Céges e-mail és eszközök beállítása'] },
    { id: 'gond', label: 'Ami most zavarja', q: 'Mi zavar most a legjobban?', hint: 'Pár mondat elég. Ki is hagyhatod.', type: 'text',
      ph: 'Pl. munka közben kell válaszolnom az üzenetekre, és gyakran nem jönnek el a vendégek.' },
    { id: 'mikor', label: 'Határidő', q: 'Mikorra lenne rá szükséged?', type: 'one', opts: ['Minél előbb', 'Egy hónapon belül', 'Ráér', 'Egyelőre csak érdeklődöm'] },
    { id: 'adat', q: 'Hova küldjük az ajánlatot?', type: 'contact' }
  ];
  var dlg = el('qDlg');
  if (!dlg) return;
  var ans = {}, qi = 0, qDone = false, qSent = false, qStartT = 0, qTimer = null, QN = Q.length;
  function qAnim(dir) { var b = el('qBody'); b.classList.remove('fwd', 'back'); if (dir) { void b.offsetWidth; b.classList.add(dir); } }
  function slug(v) { return String(v).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 40); }
  function qErrShow(msg) { st('kerdoiv-hiba-' + Q[qi].id, 'Hibaüzenet a kérdőívben: ' + msg, true); var e = el('qErr'); e.textContent = msg; e.classList.remove('shake'); void e.offsetWidth; e.classList.add('shake'); }

  function qRender(dir) {
    var q = Q[qi], html = '<h3 id="qTitle" tabindex="-1">' + q.q + '</h3>' + (q.hint ? '<p class="qhint">' + q.hint + '</p>' : '');
    if (q.type === 'one' || q.type === 'multi') {
      var all = q.opts.concat(q.none ? [q.none] : []).concat(q.other ? ['Egyéb'] : []);
      html += '<div class="qopts" role="group" aria-labelledby="qTitle">';
      all.forEach(function (o) {
        var on = q.type === 'one' ? ans[q.id] === o : (ans[q.id] || []).indexOf(o) >= 0;
        html += '<button type="button" class="opt" aria-pressed="' + on + '" data-v="' + escH(o) + '">' + escH(o) + '</button>';
      });
      html += '</div>';
      if (q.other && ans[q.id] === 'Egyéb') html += '<div class="fields one"><label for="qOther">Mivel foglalkozol?<input id="qOther" type="text" maxlength="120" value="' + escH(ans[q.id + '_egyeb']) + '"></label></div>';
    } else if (q.type === 'text') {
      html += '<textarea id="qText" rows="4" maxlength="2000" aria-labelledby="qTitle" placeholder="' + escH(q.ph) + '">' + escH(ans[q.id]) + '</textarea>';
    } else {
      html += '<div class="fields">' +
        '<label for="qName">Neved<input id="qName" type="text" maxlength="80" autocomplete="name" value="' + escH(ans.nev) + '"></label>' +
        '<label for="qBiz">Vállalkozás neve (nem kötelező)<input id="qBiz" type="text" maxlength="120" autocomplete="organization" value="' + escH(ans.ceg) + '"></label>' +
        '<label for="qEmail">E-mail<input id="qEmail" type="email" maxlength="120" autocomplete="email" value="' + escH(ans.email) + '"></label>' +
        '<label for="qPhone">Telefon (nem kötelező)<input id="qPhone" type="tel" maxlength="30" autocomplete="tel" value="' + escH(ans.tel) + '"></label>' +
        '<label for="qRef" class="wide">Ki ajánlott minket? (nem kötelező)<input id="qRef" type="text" maxlength="120" placeholder="Az ismerősöd neve vagy vállalkozása" value="' + escH(ans.ajanlo) + '"></label>' +
        '<label class="hp" aria-hidden="true">Ezt hagyd üresen<input id="qHp" type="text" tabindex="-1" autocomplete="off"></label>' +
        '</div><p class="qhint">Az adataidat csak az ajánlat elkészítéséhez használjuk. Részletek az <a href="/adatkezeles.html" target="_blank" rel="noopener">adatkezelési tájékoztatóban</a>.</p>';
    }
    el('qBody').innerHTML = html;
    qAnim(dir);
    el('qFill').style.width = ((qi + 1) / QN * 100) + '%';
    el('qCount').textContent = (qi + 1) + ' / ' + QN;
    el('qBack').textContent = 'Vissza';
    el('qBack').style.visibility = qi === 0 ? 'hidden' : 'visible';
    el('qNext').hidden = false;
    el('qNext').textContent = qi === Q.length - 1 ? 'Elküldés' : 'Tovább';
    el('qErr').textContent = '';
    if (dir) el('qBody').scrollTop = 0;
    if (dir === 'fwd') st('kerdoiv-' + (qi + 1) + '-' + q.id, 'Kérdőív: eljutott a ' + (qi + 1) + '. kérdésig (' + (q.label || 'elérhetőségek') + ')', true);
    qStartUpd();
  }
  function qSave() {
    var q = Q[qi];
    if (q.type === 'text' && el('qText')) ans[q.id] = el('qText').value.trim();
    if (q.other && el('qOther')) ans[q.id + '_egyeb'] = el('qOther').value.trim();
    if (q.type === 'contact' && el('qName')) {
      ans.nev = el('qName').value.trim(); ans.ceg = el('qBiz').value.trim();
      ans.email = el('qEmail').value.trim(); ans.tel = el('qPhone').value.trim(); ans.ajanlo = el('qRef').value.trim(); ans._hp = el('qHp') ? el('qHp').value : '';
    }
  }
  function qValid() {
    var q = Q[qi];
    if (q.type === 'one') {
      if (!ans[q.id]) return 'Válassz egyet a folytatáshoz.';
      if (ans[q.id] === 'Egyéb' && !ans[q.id + '_egyeb']) return 'Írd be röviden, mivel foglalkozol.';
    }
    if (q.type === 'multi' && !(ans[q.id] || []).length) return 'Jelölj be legalább egyet.';
    if (q.type === 'contact') {
      if (!ans.nev) return 'Add meg a neved, hogy tudjuk, kinek írunk.';
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(ans.email || '')) return 'Az e-mail cím nem tűnik helyesnek. Ide küldjük az ajánlatot.';
    }
    return '';
  }
  function qGo(d) {
    clearTimeout(qTimer);
    if (qDone && qSent) { ans = {}; qi = 0; qDone = false; qSent = false; qStartT = Date.now(); qRender('back'); el('qTitle').focus({ preventScroll: true }); return; } // „Új ajánlatkérés”
    if (qDone) { qDone = false; qRender('back'); return; }
    qSave();
    if (d > 0) {
      var err = qValid();
      if (err) { qErrShow(err); return; }
      if (qi === Q.length - 1) { qFinish(); return; }
    }
    qi = Math.max(0, qi + d);
    qRender(d > 0 ? 'fwd' : 'back');
    el('qTitle').focus({ preventScroll: true });
  }
  function qSummary() {
    var L = ['Ajánlatkérés a beallit.hu oldalról', ''];
    Q.forEach(function (q) {
      if (q.type === 'contact') return;
      var v = ans[q.id];
      if (q.other && v === 'Egyéb') v = ans[q.id + '_egyeb'];
      if (Array.isArray(v)) v = v.join(', ');
      if (v) L.push(q.label + ': ' + v);
    });
    L.push('', 'Név: ' + ans.nev);
    if (ans.ceg) L.push('Vállalkozás: ' + ans.ceg);
    L.push('E-mail: ' + ans.email);
    if (ans.tel) L.push('Telefon: ' + ans.tel);
    if (ans.ajanlo) L.push('Ajánlotta: ' + ans.ajanlo);
    L.push('Oldal: ' + location.pathname);
    return L.join('\n');
  }
  function qEndState() {
    qDone = true;
    el('qFill').style.width = '100%';
    el('qCount').textContent = 'Kész';
    el('qNext').hidden = true;
    el('qBack').textContent = 'Módosítom a válaszaimat';
    el('qBack').style.visibility = 'visible';
    el('qErr').textContent = '';
    qAnim('fwd');
    el('qBody').scrollTop = 0;
  }
  function qManual(text, failed) {
    el('qBody').innerHTML = '<h3 id="qTitle" tabindex="-1">Már csak el kell küldened.</h3>' +
      '<p class="qhint">' + (failed ? 'Az automatikus küldés most nem sikerült. ' : '') + 'Összeállítottuk az ajánlatkérésed. Küldd el a <b>' + QUOTE_EMAIL + '</b> címre: nyisd meg a leveleződben, vagy másold ki a szöveget.</p>' +
      '<div class="qsum" id="qSum"></div>' +
      '<div class="qsend"><a class="btn btn-primary" href="mailto:' + QUOTE_EMAIL + '?subject=' + encodeURIComponent('Ajánlatkérés: ' + (ans.ceg || ans.nev)) + '&body=' + encodeURIComponent(text) + '">Megnyitás e-mailben</a>' +
      '<button class="btn btn-line" id="qCopy" type="button">Szöveg másolása</button></div>';
    el('qSum').textContent = text;
    el('qCopy').addEventListener('click', function () {
      var btn = el('qCopy');
      function manual() {
        var r = document.createRange(); r.selectNodeContents(el('qSum'));
        var s = window.getSelection(); s.removeAllRanges(); s.addRange(r);
        btn.textContent = 'Kijelöltük, másold ki (Ctrl+C)';
      }
      try { navigator.clipboard.writeText(text).then(function () { btn.textContent = 'Kimásolva'; }, manual); } catch (e) { manual(); }
    });
    qEndState();
    el('qTitle').focus({ preventScroll: true });
  }
  function qSuccess(text) {
    el('qBody').innerHTML = '<h3 id="qTitle" tabindex="-1">Megkaptuk, köszönjük!</h3><p class="qhint">Egy munkanapon belül válaszolunk erre a címre: <b>' + escH(ans.email) + '</b></p><div class="qsum" id="qSum"></div>';
    el('qSum').textContent = text;
    qEndState();
    qSent = true;
    el('qBack').textContent = 'Új ajánlatkérés';
    qStartUpd();
  }
  function qFinish() {
    var text = qSummary();
    // Spam elleni védelem: rejtett mező (csak a robotok töltik ki), túl gyors kitöltés, és ugyanarról a gépről sűrű küldés
    if (ans._hp || Date.now() - qStartT < 8000) { qSuccess(text); return; }
    var last = 0; try { last = +localStorage.getItem('beallit_q_sent') || 0; } catch (e) {}
    if (Date.now() - last < 2 * 60 * 1000) { qErrShow('Az előző ajánlatkérésed épp most ment el. Ha újat küldenél, próbáld pár perc múlva.'); return; }
    if (!FORM_ENDPOINT) { qManual(text, false); return; }
    el('qNext').disabled = true; el('qNext').textContent = 'Küldés…';
    fetch(FORM_ENDPOINT, { method: 'POST', headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
      body: JSON.stringify({ access_key: WEB3FORMS_KEY, from_name: 'BeállIT ajánlatkérő', subject: 'Ajánlatkérés: ' + (ans.ceg || ans.nev), name: ans.nev, email: ans.email, message: text, botcheck: ans._hp ? 'on' : '' }) })
      .then(function (r) { return r.json().then(function (j) { if (!r.ok || !j.success) throw new Error(j.message || r.status); }); })
      .then(function () {
        el('qNext').disabled = false;
        st('kerdoiv-elkuldve', 'Ajánlatkérés elküldve');
        ['tev', 'kor', 'meret', 'mikor', 'kell', 'most', 'megvan'].forEach(function (k) {
          var q = Q.filter(function (x) { return x.id === k; })[0], v = ans[k];
          [].concat(v || []).forEach(function (x) { st('valasz-' + k + '-' + slug(x), 'Válasz (' + q.label + '): ' + x); });
        });
        try { localStorage.setItem('beallit_q_sent', String(Date.now())); } catch (e) {}
        qSuccess(text);
      })
      .catch(function () { el('qNext').disabled = false; st('kerdoiv-kuldesi-hiba', 'Nem sikerült elküldeni, kézi küldés jelent meg'); qManual(text, true); });
  }

  el('qBody').addEventListener('click', function (e) {
    var b = e.target.closest ? e.target.closest('.opt') : null;
    if (!b || qDone) return;
    var q = Q[qi], v = b.getAttribute('data-v');
    qSave();
    if (q.type === 'one') {
      ans[q.id] = v;
    } else {
      var a = (ans[q.id] || []).slice();
      if (v === q.none) a = a.indexOf(v) >= 0 ? [] : [v];
      else {
        a = a.filter(function (x) { return x !== q.none; });
        var i = a.indexOf(v);
        if (i >= 0) a.splice(i, 1); else a.push(v);
      }
      ans[q.id] = a;
    }
    qRender();
    var again = null;
    el('qBody').querySelectorAll('.opt').forEach(function (o) { if (o.getAttribute('data-v') === v) again = o; });
    if (again) again.focus({ preventScroll: true });
    if (q.type === 'one') {
      if (q.other && v === 'Egyéb') el('qOther').focus({ preventScroll: true });
      else { clearTimeout(qTimer); qTimer = setTimeout(function () { qGo(1); }, 320); }
    }
  });
  el('qBody').addEventListener('keydown', function (e) {
    if (e.key === 'Enter' && e.target.tagName === 'INPUT') { e.preventDefault(); qGo(1); }
  });
  el('qNext').addEventListener('click', function () { qGo(1); });
  el('qBack').addEventListener('click', function () { qGo(-1); });

  // Felugró ablak: megnyitás, bezárás (X, Esc, háttérre koppintás, a böngésző „vissza” gombja)
  var qPushed = false, qY = 0, qFrom = null;
  function qStartUpd() {
    var b = el('qOpen'), h = el('qsHint');
    if (!b) return;
    if (qSent) { h.textContent = 'Megkaptuk, egy munkanapon belül válaszolunk e-mailben.'; b.textContent = 'Új ajánlatkérés'; }
    else if (qi > 0 || qDone) { h.textContent = 'Ott folytathatod, ahol abbahagytad.'; b.textContent = 'Folytatom (' + Math.min(qi + 1, QN) + ' / ' + QN + ')'; }
    else b.textContent = 'Kezdjük a kérdőívet';
  }
  function qOpenDlg(src, from) {
    if (dlg.open) return;
    qFrom = from || el('qOpen');
    st('kerdoiv-megnyitas', 'Megnyitotta a kérdőívet');
    src = typeof src === 'string' ? src : 'kartya';
    st('kerdoiv-forras-' + src, 'Kérdőív megnyitva innen: ' + ({ kartya: 'ajánlatkérő kártya', fejlec: 'fejléc gomb', hero: 'nyitókép', gyik: 'GYIK', minta: 'minta', aloldal: 'szolgáltatás-aloldal' }[src] || 'egyéb link'));
    if (qi === 0 && !qDone) st('kerdoiv-1-' + Q[0].id, 'Kérdőív: eljutott az 1. kérdésig (' + Q[0].label + ')', true);
    if (qSent) { ans = {}; qi = 0; qDone = false; qSent = false; qRender(); }
    if (!qStartT) qStartT = Date.now();
    qY = window.scrollY;
    document.documentElement.classList.add('q-lock');
    dlg.classList.remove('closing');
    dlg.showModal();
    el('qBody').scrollTop = 0;
    el('qTitle').focus({ preventScroll: true });
    try { history.pushState({ qdlg: 1 }, ''); qPushed = true; } catch (e) {}
  }
  function qShut() {
    if (!dlg.open) return;
    clearTimeout(qTimer);
    if (!qSent) st('kerdoiv-bezarva-' + (qDone ? 'vegen' : (qi + 1)), 'Bezárta a kérdőívet ' + (qDone ? 'a legvégén, elküldés nélkül' : 'a ' + (qi + 1) + '. kérdésnél'));
    var done = function () {
      dlg.classList.remove('closing'); dlg.close(); document.documentElement.classList.remove('q-lock');
      window.scrollTo({ top: qY, behavior: 'instant' });
      if (qFrom) qFrom.focus({ preventScroll: true });
    };
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) { done(); return; }
    dlg.classList.add('closing'); setTimeout(done, 200);
  }
  function qCloseDlg() { if (qPushed) { qPushed = false; history.back(); } else qShut(); } // a „vissza” lépés a popstate-en keresztül zár
  window.addEventListener('popstate', function () { qPushed = false; qShut(); });
  if (el('qOpen')) el('qOpen').addEventListener('click', function () { qOpenDlg('kartya', el('qOpen')); });
  el('qClose').addEventListener('click', qCloseDlg);
  dlg.addEventListener('cancel', function (e) { e.preventDefault(); qCloseDlg(); });
  dlg.addEventListener('click', function (e) { if (e.target === dlg) qCloseDlg(); });
  // Minden „Kérj ajánlatot” link egyből a kérdőívet nyitja
  document.addEventListener('click', function (e) {
    var a = e.target.closest ? e.target.closest('a[href="#ajanlat"]') : null;
    if (!a || dlg.contains(a)) return;
    e.preventDefault();
    qOpenDlg(a.closest('header') ? 'fejlec' : a.closest('.demo') ? 'minta' : a.closest('.hero') ? 'hero' : a.closest('#gyik') ? 'gyik' : a.closest('.page-hero') ? 'aloldal' : 'egyeb-link', a);
  });
  qRender();

  // ===== Visszahívás: név + telefonszám + időpont, ugyanazzal a spamvédelemmel, mint a kérdőív =====
  var cb = el('visszahivas');
  if (cb) {
    var cbT0 = 0;
    cb.addEventListener('focusin', function () { if (!cbT0) { cbT0 = Date.now(); st('visszahivas-kitoltes', 'Elkezdte a visszahívás-kérést', true); } });
    document.querySelectorAll('a[href="#visszahivas"]').forEach(function (a) {
      a.addEventListener('click', function () { st('visszahivas-forras-' + (a.closest('.hero') ? 'hero' : 'egyeb'), 'Visszahívás link', true); setTimeout(function () { el('cb-name').focus({ preventScroll: true }); }, 400); });
    });
    function cbErr(m) { el('cb-err').textContent = m; }
    cb.addEventListener('submit', function (e) {
      e.preventDefault();
      var name = el('cb-name').value.trim(), phone = el('cb-tel').value.trim(), hp = el('cb-hp').value;
      var when = (cb.querySelector('input[name=when]:checked') || {}).value || 'Mindegy';
      if (name.length < 2) { cbErr('Írd be a neved, hogy tudjuk, kit keresünk.'); el('cb-name').focus(); return; }
      if (phone.replace(/\D/g, '').length < 8) { cbErr('Ellenőrizd a telefonszámot.'); el('cb-tel').focus(); return; }
      cbErr('');
      var ok = function () {
        cb.innerHTML = '<h3 tabindex="-1" id="cb-done">Köszönjük' + (name ? ', ' + escH(name.split(/\s+/).pop()) : '') + '!</h3><p>Egy munkanapon belül hívunk' + (when !== 'Mindegy' ? ', lehetőleg ' + when.toLowerCase() : '') + '.</p>';
        el('cb-done').focus();
      };
      if (hp || Date.now() - cbT0 < 1000) { ok(); return; }
      var last = 0; try { last = +localStorage.getItem('beallit_cb_sent') || 0; } catch (e2) {}
      if (Date.now() - last < 2 * 60 * 1000) { cbErr('Az előző kérésed épp most ment el, hamarosan hívunk.'); return; }
      var text = 'Visszahívást kér\n\nNév: ' + name + '\nTelefon: ' + phone + '\nMikor: ' + when + '\nOldal: ' + location.pathname;
      var btn = cb.querySelector('button[type=submit]');
      btn.disabled = true; btn.textContent = 'Küldés…';
      fetch(FORM_ENDPOINT, { method: 'POST', headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
        body: JSON.stringify({ access_key: WEB3FORMS_KEY, from_name: 'BeállIT visszahívás', subject: 'Visszahívást kér: ' + name + ' (' + when.toLowerCase() + ')', name: name, phone: phone, message: text, botcheck: '' }) })
        .then(function (r) { return r.json().then(function (j) { if (!r.ok || !j.success) throw new Error(j.message || r.status); }); })
        .then(function () {
          st('visszahivas-elkuldve', 'Visszahívást kért');
          try { localStorage.setItem('beallit_cb_sent', String(Date.now())); } catch (e3) {}
          ok();
        })
        .catch(function () {
          st('visszahivas-kuldesi-hiba', 'Nem sikerült elküldeni a visszahívás-kérést');
          btn.disabled = false; btn.textContent = 'Kérem a visszahívást';
          cbErr('Nem sikerült elküldeni. Hívj minket közvetlenül: +36 30 190 9700');
        });
    });
  }
})();
