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
    var was = t.getAttribute('aria-selected') === 'true';
    tabs.forEach(function (b) {
      var on = b === t;
      b.setAttribute('aria-selected', on); b.tabIndex = on ? 0 : -1;
      el(b.getAttribute('aria-controls')).hidden = !on;
    });
    if (focus) t.focus();
    if (!was) el(t.getAttribute('aria-controls')).dispatchEvent(new Event('demo-reset'));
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

  // Webáruház: kosár darabszámmal, csökkentéssel, törléssel, ingyenes szállítás sávval és apró animációkkal
  var shop = el('p-shop');
  if (shop) {
    var items = [].map.call(shop.querySelectorAll('.shop li'), function (li, i) { return { id: i, li: li, name: li.getAttribute('data-name'), price: +li.getAttribute('data-price'), sizes: li.querySelectorAll('.sizes input') }; });
    // minden termék és kiszerelés külön kosársor („2-1” = 3. termék, 2. kiszerelés)
    var lines = [];
    items.forEach(function (p) {
      if (!p.sizes.length) lines.push({ key: p.id + '-0', name: p.name, price: p.price });
      [].forEach.call(p.sizes, function (r, k) { lines.push({ key: p.id + '-' + k, name: p.name + ', ' + r.getAttribute('data-l'), price: +r.value }); });
    });
    var keyOf = function (id) { var p = items[id], r = p.li.querySelector('.sizes input:checked'); return id + '-' + (r ? [].indexOf.call(p.sizes, r) : 0); };
    var showPrice = function (li, v) { li.querySelector('.p').textContent = ft(v).replace(/ /g, '\u00a0'); };
    shop.addEventListener('change', function (e) { if (e.target.closest('.sizes')) showPrice(e.target.closest('li'), +e.target.value); });
    var FREE = 15000, cart = {}, prev = {}, shown = 0, raf = 0;
    var still = matchMedia('(prefers-reduced-motion: reduce)').matches;
    var tween = function (to) { // a végösszeg felpörög az új értékre
      cancelAnimationFrame(raf);
      var from = shown, t0 = performance.now(), out = el('cart-sum');
      if (still || from === to) { shown = to; out.textContent = to ? ft(to) : ''; return; }
      var step = function (t) {
        var k = Math.min(1, (t - t0) / 350); k = 1 - Math.pow(1 - k, 3);
        shown = Math.round(from + (to - from) * k); out.textContent = shown ? ft(shown) : '';
        if (k < 1) raf = requestAnimationFrame(step); else shown = to;
      };
      raf = requestAnimationFrame(step);
    };
    var drawCart = function (changed) {
      var n = 0, sum = 0, html = '';
      lines.forEach(function (p) {
        var q = cart[p.key] || 0; if (!q) return;
        n += q; sum += q * p.price;
        html += '<li' + (prev[p.key] ? '' : ' class="new"') + '><span class="cn">' + escH(p.name) + '</span>' +
          '<span class="qty"><button type="button" data-id="' + p.key + '" data-d="-1" aria-label="Eggyel kevesebb: ' + escH(p.name) + '">−</button>' +
          '<span class="qn' + (changed === p.key ? ' bump' : '') + '">' + q + '</span><button type="button" data-id="' + p.key + '" data-d="1" aria-label="Eggyel több: ' + escH(p.name) + '">+</button></span>' +
          '<span class="cp">' + ft(q * p.price) + '</span>' +
          '<button type="button" class="del" data-id="' + p.key + '" data-d="0" aria-label="Törlés a kosárból: ' + escH(p.name) + '">×</button></li>';
      });
      el('cart-l').innerHTML = html;
      prev = JSON.parse(JSON.stringify(cart));
      el('cart-n').textContent = n ? 'Kosár: ' + n + ' termék' : 'A kosár üres';
      tween(sum);
      var left = FREE - sum;
      el('ship-t').textContent = !n ? 'Ingyenes szállítás ' + ft(FREE) + ' felett' : left > 0 ? 'Még ' + ft(left) + ' az ingyenes szállításig' : 'Ingyenes a szállítás';
      el('ship-f').style.transform = 'scaleX(' + Math.min(1, sum / FREE) + ')';
      el('ship').classList.toggle('ok', !!n && left <= 0);
      el('cart-live').textContent = n ? n + ' termék a kosárban, összesen ' + ft(sum) : 'A kosár üres';
      el('shop-go').disabled = !n;
    };
    shop.addEventListener('click', function (e) {
      var b = e.target.closest('button[data-id]'); if (!b) return;
      var d = b.getAttribute('data-d'), id = d === null ? keyOf(+b.getAttribute('data-id')) : b.getAttribute('data-id');
      var go = function () {
        cart[id] = d === null ? (cart[id] || 0) + 1 : d === '0' ? 0 : Math.max(0, (cart[id] || 0) + +d);
        drawCart(id);
        // a kosár újrarajzolásakor a megnyomott gomb eltűnik: a fókusz ugyanarra a gombra, vagy a termék gombjára kerül
        if (!b.isConnected) (shop.querySelector('#cart-l [data-id="' + id + '"][data-d="' + d + '"]') || shop.querySelector('.shop [data-id="' + id.split('-')[0] + '"]')).focus();
      };
      if (d === null && !still) {
        b.classList.remove('added'); void b.offsetWidth; b.classList.add('added');
        setTimeout(function () { b.classList.remove('added'); }, 700);
        var p1 = document.createElement('span'); p1.className = 'plus1'; p1.setAttribute('aria-hidden', 'true'); p1.textContent = '+1';
        b.parentNode.appendChild(p1); p1.addEventListener('animationend', function () { p1.remove(); });
      }
      var leaving = d === '0' || (d === '-1' && cart[id] === 1);
      if (leaving && !still) { b.closest('li').classList.add('out'); setTimeout(go, 180); } else go();
    });
    shop.addEventListener('demo-reset', function () {
      cart = {}; prev = {};
      items.forEach(function (p) { [].forEach.call(p.sizes, function (r) { r.checked = r.defaultChecked; if (r.checked) showPrice(p.li, +r.value); }); });
      drawCart(); el('shop-note').hidden = true;
    });
    drawCart();
    el('shop-go').addEventListener('click', function () { note('shop-note'); });
  }

  // Kalkulátor
  var calc = el('calc-f');
  if (calc) {
    calc.addEventListener('input', function () {
      var f = new FormData(calc);
      el('calc-sum').textContent = ft(Math.round(f.get('pack') * f.get('size') / 100) * 100 + f.getAll('extra').reduce(function (t, v) { return t + +v; }, 0));
    });
    el('calc-go').addEventListener('click', function () { note('calc-note'); });
    el('p-calc').addEventListener('demo-reset', function () { calc.reset(); calc.dispatchEvent(new Event('input')); el('calc-note').hidden = true; });
  }

  // Foglaló (az élő oldalról átemelve): szolgáltatás → nap → időpont → adatok. Kitalált adatokkal, semmit nem küld el.
  if (el('booking')) (function () {
  var SERVICES = [
    { id: 'noi', name: 'Női hajvágás', min: 60, price: 9500 },
    { id: 'ferfi', name: 'Férfi hajvágás', min: 30, price: 5500 },
    { id: 'festes', name: 'Festés', min: 120, price: 18000 },
    { id: 'szakall', name: 'Szakálligazítás', min: 30, price: 3500 }
  ];
  var DAY_NAMES = ['vas', 'hét', 'kedd', 'sze', 'csüt', 'pén', 'szo'];
  var MONTHS = ['jan.', 'febr.', 'márc.', 'ápr.', 'máj.', 'jún.', 'júl.', 'aug.', 'szept.', 'okt.', 'nov.', 'dec.'];
  var state = { service: null, day: null, slot: null };
  var fmt = { format: function (n) { return ft(n).slice(0, -3); } }; // ezres tagolás, mint az oldal többi áránál


  function nextDays() {
    var out = [], d = new Date();
    d.setHours(0, 0, 0, 0);
    while (out.length < 6) {
      d.setDate(d.getDate() + 1);
      if (d.getDay() !== 0) out.push(new Date(d));
    }
    return out;
  }
  var DAYS = nextDays();

  // Álvéletlen "foglalt" időpontok, naponta mindig ugyanazok
  // Kitalált foglalások: naponta mindig ugyanazok; többnyire 30 percesek, néhány 1 órás, ritkán 2 órás
  function busyFor(day, n) {
    var s = (day.getFullYear() * 372 + day.getMonth() * 31 + day.getDate()) % 233280;
    function rnd() { s = (s * 9301 + 49297) % 233280; return s / 233280; }
    rnd(); rnd(); rnd();
    var busy = [], i = 0;
    for (var j = 0; j < n; j++) busy.push(false);
    while (i < n) {
      if (rnd() < 0.22) {
        var r = rnd(), len = r < 0.55 ? 1 : (r < 0.87 ? 2 : 4);
        for (var k = i; k < Math.min(n, i + len); k++) busy[k] = true;
        i += len;
      } else i++;
    }
    return busy;
  }
  // Egy kezdési időpont csak akkor választható, ha a szolgáltatás TELJES ideje alatt minden félórás sáv szabad
  function slotsFor(day) {
    var out = [], start = 9 * 60, end = (day.getDay() === 6 ? 14 : 18) * 60;
    var len = Math.ceil((state.service ? state.service.min : 30) / 30);
    var n = (end - start) / 30, busy = busyFor(day, n);
    for (var i = 0; i + len <= n; i++) {
      var m = start + i * 30, hh = Math.floor(m / 60), mm = m % 60, free = true;
      for (var k = i; k < i + len; k++) if (busy[k]) free = false;
      out.push({ label: hh + ':' + (mm === 0 ? '00' : '30'), taken: !free });
    }
    return out;
  }

  function optButton(html, pressed, onClick, disabled) {
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'bopt';
    b.innerHTML = html;
    b.setAttribute('aria-pressed', pressed ? 'true' : 'false');
    if (disabled) b.disabled = true;
    b.addEventListener('click', onClick);
    return b;
  }

  function dayLabel(d) { return DAY_NAMES[d.getDay()] + ', ' + MONTHS[d.getMonth()] + ' ' + d.getDate() + '.'; }

  function render(animSlots) {
    var s = el('services'); s.innerHTML = '';
    SERVICES.forEach(function (sv) {
      s.appendChild(optButton(sv.name + '<small>' + sv.min + ' perc · ' + fmt.format(sv.price) + ' Ft</small>',
        state.service === sv, function () { state.service = sv; state.slot = null; state.last = 'service'; state.pinFrom = 'service'; state.open = state.day ? 'slot' : 'day'; render(true); }));
    });
    var d = el('days'); d.innerHTML = '';
    DAYS.forEach(function (day) {
      d.appendChild(optButton(DAY_NAMES[day.getDay()] + '<small>' + MONTHS[day.getMonth()] + ' ' + day.getDate() + '.</small>',
        state.day && state.day.getTime() === day.getTime(), function () { state.day = day; state.slot = null; state.last = 'day'; state.pinFrom = 'day'; state.open = 'slot'; render(true); }));
    });
    var sl = el('slots'); sl.innerHTML = '';
    if (!state.day) {
      sl.innerHTML = '<span class="bk-summary">Előbb válassz napot.</span>';
    } else {
      slotsFor(state.day).forEach(function (t) {
        sl.appendChild(optButton(t.label, state.slot === t.label, function () { state.slot = t.label; state.last = 'slot'; render(); }, t.taken));
      });
      if (!sl.querySelector('.bopt:not(:disabled)')) sl.insertAdjacentHTML('beforeend', '<span class="bk-summary" style="flex-basis:100%">Ezen a napon nincs elég hosszú szabad idősáv ehhez a szolgáltatáshoz. Válassz másik napot.</span>');
    }
    var group = { service: s, day: d, slot: sl }[state.last];
    if (group) {
      var p = group.querySelector('[aria-pressed="true"]');
      if (p) { p.classList.add('just'); p.focus({ preventScroll: true }); }
    }
    if (animSlots) Array.prototype.forEach.call(sl.querySelectorAll('.bopt'), function (btn, i) { btn.classList.add('enter'); btn.style.setProperty('--i', i); });
    state.last = null;
    var sum = el('summary');
    if (state.service) {
      sum.innerHTML = '<b>' + state.service.name + '</b>' + (state.day ? ' · ' + dayLabel(state.day) : '') + (state.slot ? ' ' + state.slot : '');
    } else {
      sum.textContent = 'Válassz szolgáltatást.';
    }
    el('bookBtn').disabled = !(state.service && state.day && state.slot);
    renderDayline();
    renderSteps();
  }

  // Lépésváltáskor az oldal mindig ugyanoda áll be: a demó kártya teteje közvetlenül a menüsor alá.
  // A kártya teteje a lépések nyílásától/csukódásától nem mozdul, így nincs össze-vissza ugrálás.
  function toCard() {
    var head = document.querySelector('header.top').offsetHeight + 12, top = el('booking').getBoundingClientRect().top;
    var bottom = el('booking').getBoundingClientRect().bottom;
    if (top >= head - 3 && bottom <= window.innerHeight) return; // a nyitóképen: csak akkor görgetünk, ha a kártya kilóg
    var smooth = !window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    window.scrollTo({ top: window.scrollY + top - head, behavior: smooth ? 'smooth' : 'auto' });
  }
  // Lépések nyitása/zárása: mindig csak egy van nyitva; a későbbi lépés addig zárolt, amíg az előzőt nem választottad ki
  var STEP_ORDER = ['service', 'day', 'slot', 'data'], prevOpen = null;
  function stepState(k) {
    var locked = k === 'day' ? !state.service : k === 'slot' ? !(state.service && state.day) : k === 'data' ? !state.slot : false;
    var done = k === 'service' ? !!state.service : k === 'day' ? !!state.day : k === 'slot' ? !!state.slot : false;
    return { locked: locked, done: done };
  }
  function renderSteps() {
    var ends = state.slot && state.service ? (function () { var p = state.slot.split(':'), m = +p[0] * 60 + +p[1] + Math.ceil(state.service.min / 30) * 30; return state.slot + '–' + Math.floor(m / 60) + ':' + (m % 60 ? '30' : '00'); })() : '';
    var sums = { service: state.service ? state.service.name + ' · ' + fmt.format(state.service.price) + ' Ft' : '', day: state.day ? dayLabel(state.day) : '', slot: ends, data: '' };
    var moving = state.open !== prevOpen && prevOpen !== null;
    state.pinFrom = null;
    document.querySelectorAll('#bookingForm .bstep').forEach(function (st) {
      var k = st.getAttribute('data-step'), ss = stepState(k), open = (state.open === k || (k === 'day' && state.open === 'slot')) && !ss.locked; // időpontválasztás közben a nap is nyitva marad
      st.classList.toggle('open', open); st.classList.toggle('locked', ss.locked); st.classList.toggle('is-done', ss.done);
      var head = st.querySelector('.bstep-head'); head.setAttribute('aria-expanded', open ? 'true' : 'false'); head.disabled = ss.locked;
      st.querySelector('.bstep-body').inert = !open;
      st.querySelector('.bstep-sum').textContent = sums[k];
    });
    if (moving) toCard();
    el('slotNext').hidden = !state.slot;
    prevOpen = state.open;
  }
  document.querySelectorAll('#bookingForm .bstep-head').forEach(function (h) {
    h.addEventListener('click', function () {
      var k = h.parentNode.getAttribute('data-step');
      if (stepState(k).locked) return;
      var isOpen = state.open === k || (k === 'day' && state.open === 'slot');
      state.open = isOpen ? null : k;
      state.pinFrom = k; // a megnyomott fejléc marad egy helyben
      renderSteps();
    });
  });
  el('slotNext').addEventListener('click', function () { state.pinFrom = 'day'; state.open = 'data'; renderSteps(); });

  // Napi idővonal + csúszka: a foglalt sávok és a választott időpont egy csíkban, órákra bontva.
  // A csíkot csak nap- vagy szolgáltatásváltáskor építjük újra, húzás közben csak a kék blokk mozog.
  function hm(m) { return Math.floor(m / 60) + ':' + (m % 60 ? '30' : '00'); }
  var DL = { key: '', n: 0, start: 9 * 60 }, dragging = false;
  function renderDayline() {
    var dl = el('dayline');
    if (!state.day) { dl.hidden = true; DL.key = ''; return; }
    dl.hidden = false;
    var start = 9 * 60, end = (state.day.getDay() === 6 ? 14 : 18) * 60, n = (end - start) / 30;
    var key = state.day.getTime() + '|' + (state.service ? state.service.id : '');
    if (key !== DL.key) {
      DL.key = key; DL.n = n;
      var busy = busyFor(state.day, n), parts = [], blocks = '';
      for (var i = 0; i < n;) {
        if (!busy[i]) { i++; continue; }
        var j = i; while (j < n && busy[j]) j++;
        var span = hm(start + i * 30) + '–' + hm(start + j * 30);
        parts.push(span);
        blocks += '<i class="dl-busy" style="left:' + (i / n * 100) + '%;width:' + ((j - i) / n * 100) + '%"></i>';
        i = j;
      }
      var hours = '';
      for (var h = 0; h <= n; h += 2) hours += '<span style="left:' + (h / n * 100) + '%">' + (9 + h / 2) + '</span>';
      dl.innerHTML = '<div class="dl-read" aria-live="polite"><strong id="dlTime"></strong><small id="dlHint"></small></div>' +
        '<div class="dl-track" id="dlTrack" title="Húzd a kék csúszkát, vagy koppints egy szabad helyre" aria-label="Napi beosztás ' + (end / 60) + ' óráig. Foglalt: ' + (parts.length ? parts.join(', ') : 'semmi') + '.">' + blocks +
        '<span class="dl-pick" id="dlPick" hidden></span></div>' +
        '<div class="dl-hours" aria-hidden="true">' + hours + '</div>' +
        '<div class="dl-legend" aria-hidden="true"><span><i style="background:var(--signal)"></i>Foglalt</span><span><i style="background:#D3D9E2"></i>Szabad</span><span><i style="background:var(--accent)"></i>A te időpontod</span></div>';
    }
    updatePick();
  }
  function updatePick() {
    var pick = el('dlPick'), t = el('dlTime'), hint = el('dlHint');
    if (!pick) return;
    var n = DL.n, start = DL.start;
    if (state.slot && state.service) {
      var p = state.slot.split(':'), si = (+p[0] * 60 + +p[1] - start) / 30, len = Math.ceil(state.service.min / 30);
      pick.hidden = false;
      pick.style.left = (si / n * 100) + '%';
      pick.style.width = (len / n * 100) + '%';
      t.className = ''; t.textContent = state.slot + '–' + hm(start + (si + len) * 30);
      hint.textContent = dragging ? 'Engedd el a foglaláshoz' : 'Húzd a csúszkát, vagy válassz lent';
    } else {
      pick.hidden = true;
      t.className = 'empty'; t.textContent = state.service ? 'Válassz időpontot' : 'Válassz szolgáltatást';
      hint.textContent = state.service ? 'Koppints a csíkra, vagy válassz lent' : '';
    }
  }
  // A ujj/egér helyéhez legközelebbi olyan kezdés, ahol a teljes szolgáltatás elfér
  function slotAt(clientX) {
    var tr = el('dlTrack'); if (!tr || !state.day || !state.service) return null;
    var r = tr.getBoundingClientRect(), len = Math.ceil(state.service.min / 30);
    var want = (clientX - r.left) / r.width * DL.n - len / 2;
    var best = null, bd = Infinity;
    slotsFor(state.day).forEach(function (s, i) {
      if (s.taken) return;
      var d = Math.abs(i - want);
      if (d < bd) { bd = d; best = s; }
    });
    return best;
  }
  function moveTo(clientX) {
    var s = slotAt(clientX);
    if (s && s.label !== state.slot) {
      state.slot = s.label;
      updatePick();
      var sum = el('summary');
      sum.innerHTML = '<b>' + state.service.name + '</b> · ' + dayLabel(state.day) + ' ' + state.slot;
      el('bookBtn').disabled = false;
      if (navigator.vibrate) { try { navigator.vibrate(6); } catch (e) {} }
    }
  }
  var dlEl = el('dayline');
  dlEl.addEventListener('pointerdown', function (e) {
    var tr = e.target.closest ? e.target.closest('.dl-track') : null;
    if (!tr || !state.service) return;
    dragging = true;
    tr.classList.add('dragging');
    try { tr.setPointerCapture(e.pointerId); } catch (err) {}
    moveTo(e.clientX);
  });
  dlEl.addEventListener('pointermove', function (e) { if (dragging) moveTo(e.clientX); });
  function endDrag() {
    if (!dragging) return;
    dragging = false;
    var tr = el('dlTrack'); if (tr) tr.classList.remove('dragging');
    render();
  }
  dlEl.addEventListener('pointerup', endDrag);
  dlEl.addEventListener('pointercancel', endDrag);
  dlEl.addEventListener('lostpointercapture', endDrag);

  function shake() { var e = el('bErr'); e.classList.remove('shake'); void e.offsetWidth; e.classList.add('shake'); }

  el('bookBtn').addEventListener('click', function () {
    var name = el('bName').value.trim(), email = el('bEmail').value.trim();
    if (!name) { el('bErr').textContent = 'Add meg a neved, hogy tudjuk, kit várunk.'; el('bName').focus(); shake(); return; }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) { el('bErr').textContent = 'Az e-mail cím nem tűnik helyesnek. Ide küldenénk a visszaigazolást.'; el('bEmail').focus(); shake(); return; }
    el('bErr').textContent = '';
    el('ticket').innerHTML = '<b>' + state.service.name + '</b>' +
      '<span>' + dayLabel(state.day) + ' ' + state.slot + ' · ' + state.service.min + ' perc</span>' +
      '<span>' + fmt.format(state.service.price) + ' Ft, fizetés a helyszínen</span>' +
      '<span style="color:var(--muted)">' + escH(name) + ', ' + escH(email) + '</span>';
    el('bookingForm').hidden = true;
    el('bookingDone').hidden = false;
    st('demo-vege-foglalo', 'Minta végigpróbálva: foglaló', true);
    showBooking();
  });

  // A visszaigazolás sokkal rövidebb, mint az űrlap: ha a kártya teteje kicsúszott a képből,
  // visszagörgetünk rá, hogy ne a lenti rész (Munkáink) legyen előttünk
  function showBooking() { toCard(); }

  el('p-book').addEventListener('demo-reset', function () {
    state = { service: null, day: null, slot: null, open: 'service' };
    prevOpen = null;
    el('bName').value = ''; el('bEmail').value = ''; el('bErr').textContent = '';
    el('bookingDone').hidden = true;
    el('bookingForm').hidden = false;
    render();
  });
  el('resetBtn').addEventListener('click', function () {
    state = { service: null, day: null, slot: null, open: 'service' };
    prevOpen = null;
    el('bName').value = ''; el('bEmail').value = '';
    el('bookingDone').hidden = true;
    el('bookingForm').hidden = false;
    render();
    showBooking();
  });

  // Kiinduló állapot: csak az első lépés (szolgáltatás) van nyitva
  state.open = 'service';
  render();
  })();

  // ===== Görgetésre induló animációk (az élő oldalról): szakaszok, folyamat vonallal és nyilakkal =====
  if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    document.documentElement.classList.add('anim');
    var rv = document.querySelectorAll('.offer-row, .case, .about-grid, .contact');
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        e.target.classList.add('in');
        io.unobserve(e.target);
      });
    }, { threshold: 0.25, rootMargin: '0px 0px -8% 0px' });
    rv.forEach(function (n) { n.classList.add('rv'); io.observe(n); });
    // gépen a négy lépés egy sorban van: együtt indulnak, sorban késleltetve (különben alulról görgetve a magasabb lépés indulna előbb); mobilon lépésenként
    var path = document.querySelector('.path');
    if (path && matchMedia('(min-width: 1000px)').matches) {
      // csak akkor induljon, ha a sor nagy része már látszik, hogy a látogató a teljes rajzolást lássa
      var pio = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { path.querySelectorAll('li').forEach(function (n) { n.classList.add('in'); }); pio.disconnect(); } }, { threshold: 0.6 });
      pio.observe(path);
    } else if (path) path.querySelectorAll('li').forEach(function (n) { io.observe(n); });
  }

  // Görgetésjelző csík, fejléc-árnyék és az aktív menüpont (az élő oldalról)
  (function () {
    var bar = el('progress'), top = document.querySelector('header.top'), tick = false;
    var links = [].filter.call(document.querySelectorAll('.nav-desk a'), function (a) { var h = a.getAttribute('href').split('#')[1]; return h && el(h); });
    var secs = links.map(function (a) { return el(a.getAttribute('href').split('#')[1]); });
    function upd() {
      tick = false;
      var max = document.documentElement.scrollHeight - window.innerHeight;
      if (bar) bar.style.transform = 'scaleX(' + (max > 0 ? Math.min(1, window.scrollY / max) : 0) + ')';
      if (top) top.classList.toggle('scrolled', window.scrollY > 8);
      // az a rész aktív, amelyiknek a teteje már a képernyő felső 40%-a fölé ért; az oldal alján az utolsó
      var cur = -1, line = window.innerHeight * 0.4;
      secs.forEach(function (s, i) { if (s.getBoundingClientRect().top <= line) cur = i; });
      if (secs.length && window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 2) cur = secs.length - 1;
      links.forEach(function (a, i) { a.classList.toggle('active', i === cur); });
    }
    window.addEventListener('scroll', function () { if (!tick) { tick = true; requestAnimationFrame(upd); } }, { passive: true });
    window.addEventListener('resize', upd);
    upd();
  })();

  // díszítő elemek a kapcsolat-dobozok hover-effektjéhez
  document.querySelectorAll('.contact-list a').forEach(function (a) { var fx = document.createElement('span'); fx.className = 'fx'; fx.setAttribute('aria-hidden', 'true'); fx.innerHTML = '<i></i><i></i><i></i><i></i>'; a.appendChild(fx); });

  // GYIK: a blokk lenyitható; menüből vagy linkről érkezve rögtön kinyílik
  var faqBox = el('faq-box');
  if (faqBox) {
    var faqTog = faqBox.querySelector('.faq-toggle'), faqPanel = el('faq-panel');
    var faqSet = function (open) { faqBox.classList.toggle('open', open); faqTog.setAttribute('aria-expanded', open); faqPanel.inert = !open; };
    faqTog.addEventListener('click', function () { var o = !faqBox.classList.contains('open'); faqSet(o); st('gyik-blokk', 'GYIK ' + (o ? 'kinyitva' : 'becsukva'), true); });
    document.querySelectorAll('a[href$="#gyik"]').forEach(function (a) { a.addEventListener('click', function () { faqSet(true); }); });
    // szkript nélkül nyitva marad, így is olvasható; #gyik címmel érkezve kinyílik, de oldalfrissítéskor nem
    var navT = performance.getEntriesByType ? (performance.getEntriesByType('navigation')[0] || {}).type : '';
    faqSet(location.hash === '#gyik' && navT !== 'reload');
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
    // a visszahívás saját ablakban nyílik (mobilon alsó lap), ugyanúgy zár, mint a kérdőív: X, Esc, háttér, „vissza”
    var cbDlg = el('cbDlg'), cbFrom = null, cbPushed = false, cbY = 0;
    var cbShut = function () {
      if (!cbDlg.open) return;
      var done = function () {
        cbDlg.classList.remove('closing'); cbDlg.close(); document.documentElement.classList.remove('q-lock');
        window.scrollTo({ top: cbY, behavior: 'instant' });
        if (cbFrom) cbFrom.focus({ preventScroll: true });
      };
      if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) { done(); return; }
      cbDlg.classList.add('closing'); setTimeout(done, 200);
    };
    var cbClose = function () { if (cbPushed) { cbPushed = false; history.back(); } else cbShut(); };
    var cbOpen = function (from, src) {
      if (cbDlg.open) return;
      cbFrom = from; cbY = window.scrollY;
      st('visszahivas-forras-' + src, 'Visszahívás megnyitva innen: ' + src, true);
      document.documentElement.classList.add('q-lock');
      cbDlg.classList.remove('closing'); cbDlg.showModal();
      el('cb-title').focus({ preventScroll: true });
      try { history.pushState({ cbdlg: 1 }, ''); cbPushed = true; } catch (e) {}
    };
    window.addEventListener('popstate', function () { cbPushed = false; cbShut(); });
    el('cbClose').addEventListener('click', cbClose);
    cbDlg.addEventListener('cancel', function (e) { e.preventDefault(); cbClose(); });
    cbDlg.addEventListener('click', function (e) { if (e.target === cbDlg) cbClose(); });
    if (el('cbOpen')) el('cbOpen').addEventListener('click', function () { cbOpen(el('cbOpen'), 'kartya'); });
    document.querySelectorAll('a[href="#visszahivas"]').forEach(function (a) {
      a.addEventListener('click', function (e) { e.preventDefault(); cbOpen(a, a.closest('.hero') ? 'hero' : a.closest('.page-hero') ? 'aloldal' : 'egyeb'); });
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
