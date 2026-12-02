/* Whiskify — small progressive enhancements. Pages work without JS. */
(function () {
  'use strict';

  // Mobile menu
  var menuBtn = document.querySelector('.menu-btn');
  var nav = document.getElementById('nav');
  if (menuBtn && nav) {
    menuBtn.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }

  function store(key, val) {
    try { if (val === undefined) return localStorage.getItem(key); localStorage.setItem(key, val); } catch (e) { return null; }
  }

  /* ---------- Recipes hub: "what's left in my kit" + flavour filter ---------- */
  var hub = document.getElementById('recipe-hub');
  if (hub) {
    var cards = Array.prototype.slice.call(hub.querySelectorAll('.card[data-ing]'));
    var ingChips = Array.prototype.slice.call(document.querySelectorAll('[data-have]'));
    var flavChips = Array.prototype.slice.call(document.querySelectorAll('[data-flavor]'));
    var timeChips = Array.prototype.slice.call(document.querySelectorAll('[data-time]'));
    var count = document.getElementById('result-count');
    var empty = document.getElementById('no-results');
    var reset = document.getElementById('reset-filters');

    function pressed(list, attr) {
      return list.filter(function (c) { return c.getAttribute('aria-pressed') === 'true'; })
                 .map(function (c) { return c.getAttribute(attr); });
    }
    function apply() {
      var have = pressed(ingChips, 'data-have');
      var flav = pressed(flavChips, 'data-flavor');
      var time = pressed(timeChips, 'data-time');
      var shown = 0;
      cards.forEach(function (card) {
        var ing = card.getAttribute('data-ing').split(' ');
        var fl = card.getAttribute('data-flavors').split(' ');
        var maxd = +card.getAttribute('data-max');
        var ok = true;
        if (have.length) ok = ing.every(function (i) { return have.indexOf(i) > -1; });
        if (ok && flav.length) ok = flav.some(function (f) { return fl.indexOf(f) > -1; });
        if (ok && time.length) ok = time.some(function (t) { return t === 'quick' ? maxd <= 5 : maxd > 5; });
        card.hidden = !ok;
        if (ok) shown++;
      });
      count.textContent = shown === cards.length ? 'All ' + shown + ' recipes'
        : shown + (shown === 1 ? ' recipe matches' : ' recipes match');
      empty.hidden = shown !== 0;
      reset.hidden = !(have.length || flav.length || time.length);
      store('wf-have', have.join(' '));
    }
    function toggle(e) {
      var b = e.currentTarget;
      b.setAttribute('aria-pressed', b.getAttribute('aria-pressed') === 'true' ? 'false' : 'true');
      apply();
    }
    ingChips.concat(flavChips, timeChips).forEach(function (c) { c.addEventListener('click', toggle); });
    reset.addEventListener('click', function () {
      ingChips.concat(flavChips, timeChips).forEach(function (c) { c.setAttribute('aria-pressed', 'false'); });
      apply();
    });
    var saved = store('wf-have');
    if (saved) ingChips.forEach(function (c) { if (saved.split(' ').indexOf(c.getAttribute('data-have')) > -1) c.setAttribute('aria-pressed', 'true'); });
    apply();
  }

  /* ---------- Recipe page: bottle size, planner, calendar, tag ---------- */
  var recipe = document.getElementById('recipe');
  if (recipe) {
    var data = JSON.parse(document.getElementById('recipe-data').textContent);

    // Bottle size
    var segs = Array.prototype.slice.call(recipe.querySelectorAll('[data-scale]'));
    segs.forEach(function (b) {
      b.addEventListener('click', function () {
        var f = +b.getAttribute('data-scale');
        segs.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
        recipe.querySelectorAll('[data-g]').forEach(function (el) {
          var g = +el.getAttribute('data-g') * f;
          el.textContent = (Math.round(g * 2) / 2).toString().replace('.5', '½').replace(/^0½/, '½') + ' g';
        });
        var w = recipe.querySelector('[data-whiskey]');
        if (w) w.textContent = Math.round(700 * f) + ' ml';
      });
    });

    // Planner
    var input = document.getElementById('start-date');
    var firstEl = document.getElementById('first-taste');
    var readyEl = document.getElementById('ready-by');
    var tagDate = document.getElementById('tag-date');
    var fmt = new Intl.DateTimeFormat(undefined, { weekday: 'short', month: 'short', day: 'numeric' });
    function addDays(d, n) { var x = new Date(d.getTime()); x.setDate(x.getDate() + n); return x; }
    function parse(v) { var p = v.split('-'); return new Date(+p[0], +p[1] - 1, +p[2], 19, 0, 0); }
    function iso(d) { return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
    function update() {
      var start = parse(input.value || iso(new Date()));
      firstEl.textContent = fmt.format(addDays(start, data.days[0]));
      readyEl.textContent = fmt.format(addDays(start, data.days[1]));
      if (tagDate) tagDate.textContent = start.toLocaleDateString();
    }
    if (input) {
      input.value = iso(new Date());
      input.addEventListener('change', update);
      update();
    }

    // Calendar reminder (.ics, one event on the first tasting day + one on the last)
    var cal = document.getElementById('add-calendar');
    if (cal) cal.addEventListener('click', function () {
      var start = parse(input.value || iso(new Date()));
      function stamp(d) { return d.toISOString().replace(/[-:]/g, '').replace(/\.\d{3}/, ''); }
      function ev(d, title, desc, n) {
        var end = new Date(d.getTime() + 15 * 60000);
        return ['BEGIN:VEVENT', 'UID:' + data.slug + '-' + n + '-' + Date.now() + '@thewhiskify.com',
          'DTSTAMP:' + stamp(new Date()), 'DTSTART:' + stamp(d), 'DTEND:' + stamp(end),
          'SUMMARY:' + title, 'DESCRIPTION:' + desc + ' ' + data.url,
          'BEGIN:VALARM', 'TRIGGER:-PT0M', 'ACTION:DISPLAY', 'DESCRIPTION:' + title, 'END:VALARM', 'END:VEVENT'].join('\r\n');
      }
      var ics = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Whiskify//Recipes//EN', 'CALSCALE:GREGORIAN',
        ev(addDays(start, data.days[0]), 'Taste your ' + data.name, 'First tasting day. Taste a little each day until you like it, then remove the infuser.', 1),
        ev(addDays(start, data.days[1]), data.name + ': last day', 'Longest suggested infusion. Remove the infuser today.', 2),
        'END:VCALENDAR'].join('\r\n');
      var a = document.createElement('a');
      a.href = URL.createObjectURL(new Blob([ics], { type: 'text/calendar' }));
      a.download = data.slug + '.ics';
      document.body.appendChild(a); a.click(); a.remove();
    });

    var printBtn = document.getElementById('print-recipe');
    if (printBtn) printBtn.addEventListener('click', function () { window.print(); });

    var shareBtn = document.getElementById('share-recipe');
    if (shareBtn) shareBtn.addEventListener('click', function () {
      if (navigator.share) { navigator.share({ title: data.name, url: data.url }).catch(function () {}); }
      else if (navigator.clipboard) { navigator.clipboard.writeText(data.url).then(function () { shareBtn.textContent = 'Link copied'; }); }
    });
  }
})();

/* ---------- Contact form → n8n webhook ---------- */
(function () {
  'use strict';
  var form = document.getElementById('contact-form');
  if (!form) return;
  var status = document.getElementById('form-status');
  document.getElementById('c-t').value = String(Date.now());
  var topic = document.getElementById('c-topic'), orderField = document.getElementById('order-field');
  var consentField = document.getElementById('consent-field');
  if (/[?&]topic=review/.test(location.search)) topic.value = 'Share a review';
  function syncOrder() { orderField.hidden = !/order|missing/i.test(topic.value); consentField.hidden = topic.value !== 'Share a review'; }
  topic.addEventListener('change', syncOrder); syncOrder();
  function setErr(id, text) {
    var f = document.getElementById(id).closest('.field'); f.classList.add('err');
    var m = document.createElement('span'); m.className = 'msg'; m.textContent = text; f.appendChild(m);
  }
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    form.querySelectorAll('.field.err').forEach(function (f) { f.classList.remove('err'); var m = f.querySelector('.msg'); if (m) m.remove(); });
    var d = {};
    new FormData(form).forEach(function (v, k) { d[k] = String(v); });
    d.consent = d.consent === 'yes' ? 'yes' : 'no';
    var bad = false;
    if (d.name.trim().length < 2) { setErr('c-name', 'Please enter your name.'); bad = true; }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(d.email.trim())) { setErr('c-email', 'Please enter a valid email address.'); bad = true; }
    if (d.message.trim().length < 10) { setErr('c-msg', 'Please tell us a little more (at least 10 characters).'); bad = true; }
    if (bad) { status.className = 'form-status bad'; status.textContent = 'Please check the highlighted fields.'; return; }
    d.page = location.pathname;
    var btn = form.querySelector('button[type=submit]');
    btn.disabled = true; status.className = 'form-status'; status.textContent = 'Sending…';
    fetch(form.action, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(d) })
      .then(function (r) { return r.json().then(function (j) { return { ok: r.ok && j.ok, j: j }; }); })
      .then(function (res) {
        if (!res.ok) throw new Error('rejected');
        form.classList.add('sent');
        status.className = 'form-status ok';
        status.textContent = 'Thank you! Your message is on its way. We’ll reply to ' + d.email + ' soon.';
      })
      .catch(function () {
        btn.disabled = false;
        status.className = 'form-status bad';
        status.textContent = 'Sorry, the message could not be sent. Please try again in a minute, or contact us through your Amazon order page.';
      });
  });
})();

/* Respect reduced motion for looping videos */
(function () {
  if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    document.querySelectorAll('video[autoplay]').forEach(function (v) { v.removeAttribute('autoplay'); v.pause(); v.setAttribute('controls', ''); });
  }
})();
