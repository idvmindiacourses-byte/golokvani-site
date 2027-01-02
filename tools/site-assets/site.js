// Golok Vani · language and theme switches (remembered on this device)
(function () {
  var root = document.documentElement;
  // The address follows the language (?lang=te), so a shared link opens in the same language.
  function setUrl(l) {
    try {
      var u = new URL(location.href);
      if (u.searchParams.get('lang') !== l) { u.searchParams.set('lang', l); history.replaceState(history.state, '', u.toString()); }
    } catch (e) {}
  }
  function setLang(l, save) {
    root.setAttribute('data-lang', l);
    document.querySelectorAll('[data-set-lang]').forEach(function (b) {
      if (b.tagName === 'BUTTON') b.setAttribute('aria-pressed', b.getAttribute('data-set-lang') === l ? 'true' : 'false');
    });
    if (save) {
      try { localStorage.setItem('lang', l); } catch (e) {}
      root.removeAttribute('data-first');            // the first-visit question is answered
    }
    if (!root.hasAttribute('data-first')) setUrl(l);
  }
  document.querySelectorAll('[data-set-lang]').forEach(function (b) {
    b.addEventListener('click', function (ev) { ev.preventDefault(); setLang(b.getAttribute('data-set-lang'), true); });
  });
  setLang(root.getAttribute('data-lang') || 'te', false);
  function setView(w) {
    root.setAttribute('data-view', w);
    document.querySelectorAll('[data-set-view]').forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-set-view') === w ? 'true' : 'false'); });
    try { localStorage.setItem('view2', w); } catch (e) {}
  }
  document.querySelectorAll('[data-set-view]').forEach(function (b) {
    b.addEventListener('click', function () { setView(b.getAttribute('data-set-view')); });
  });
  setView(root.getAttribute('data-view') || 'advanced');
  var hidden = [];
  try { hidden = JSON.parse(localStorage.getItem('hide') || '[]'); } catch (e) {}
  function applyHidden() {
    ['verse','mula','meaning','comm'].forEach(function (k) { root.classList.toggle('hide-' + k, hidden.indexOf(k) >= 0); });
    document.querySelectorAll('[data-show]').forEach(function (c) { c.checked = hidden.indexOf(c.getAttribute('data-show')) < 0; });
  }
  document.querySelectorAll('[data-show]').forEach(function (c) {
    c.addEventListener('change', function () {
      var k = c.getAttribute('data-show');
      hidden = hidden.filter(function (x) { return x !== k; });
      if (!c.checked) hidden.push(k);
      try { localStorage.setItem('hide', JSON.stringify(hidden)); } catch (e) {}
      applyHidden();
    });
  });
  applyHidden();
  var t = document.getElementById('theme');
  if (t) {
    var sync = function () { t.setAttribute('aria-pressed', root.getAttribute('data-theme') === 'dark' ? 'true' : 'false'); };
    sync();
    t.addEventListener('click', function () {
      var dark = root.getAttribute('data-theme') === 'dark';
      if (dark) root.removeAttribute('data-theme'); else root.setAttribute('data-theme', 'dark');
      try { localStorage.setItem('theme', dark ? 'light' : 'dark'); } catch (e) {}
      sync();
    });
  }
})();
// tappable verse references in class notes
(function () {
  var panel = document.getElementById('vpanel'), dataEl = document.getElementById('vdata');
  if (!panel || !dataEl) return;
  var data = {}; try { data = JSON.parse(dataEl.textContent); } catch (e) {}
  function esc(t) { return String(t).replace(/[&<>"']/g, function (c) { return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]; }).replace(/\n/g, '<br>'); }
  function open(id) {
    var v = data[id]; if (!v) return false;
    panel.querySelector('.vp-id').textContent = 'ŚLOKA ' + id;
    panel.querySelector('.vp-body').innerHTML =
      '<p lang="te" class="te-verse te">' + esc(v.te) + '</p><p class="iast en">' + esc(v.iast) + '</p>' +
      '<div lang="te" class="te">' + v.mte.map(function (p) { return '<p>' + esc(p) + '</p>'; }).join('') + '</div>' +
      '<div lang="en" class="en">' + v.men.map(function (p) { return '<p>' + esc(p) + '</p>'; }).join('') + '</div>';
    panel.querySelector('.vp-open').setAttribute('href', '../' + id + '.html');
    panel.hidden = false; panel.scrollTop = 0;
    return true;
  }
  document.addEventListener('click', function (ev) {
    var a = ev.target.closest && ev.target.closest('a.vref');
    if (a && open(a.getAttribute('data-v'))) { ev.preventDefault(); return; }
    if (!panel.hidden && !panel.contains(ev.target)) panel.hidden = true;
  });
  panel.querySelector('.vp-close').addEventListener('click', function () { panel.hidden = true; });
  document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape') panel.hidden = true; });
})();


/* ☰ menu on phones */
(function () {
  var b = document.getElementById('menubtn'), root = document.documentElement;
  if (!b) return;
  function set(open) { root.classList.toggle('menu-open', open); b.setAttribute('aria-expanded', open ? 'true' : 'false'); }
  b.addEventListener('click', function (e) { e.stopPropagation(); set(!root.classList.contains('menu-open')); });
  document.addEventListener('click', function (e) {
    if (root.classList.contains('menu-open') && !e.target.closest('#menu')) set(false);
  });
  document.querySelectorAll('#menu a').forEach(function (a) { a.addEventListener('click', function () { set(false); }); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') set(false); });
})();
// "Read" buttons: open the PDF in the site's own reader (view.html), which works on every phone.
// Without JavaScript the button simply opens the PDF file.
(function () {
  var s = document.querySelector('script[src$="assets/site.js"]'); if (!s) return;
  var root = new URL('../', s.src), rp = decodeURIComponent(root.pathname);
  document.querySelectorAll('a[data-reader]').forEach(function (a) {
    var u = new URL(a.getAttribute('href'), location.href), path = decodeURIComponent(u.pathname);
    if (u.origin !== root.origin || path.indexOf(rp) !== 0) return;
    var t = a.getAttribute('data-title');
    a.href = root.href + 'view.html?f=' + encodeURIComponent(path.slice(rp.length)) + (t ? '&t=' + encodeURIComponent(t) : '') + u.hash;
    a.removeAttribute('target');
  });
})();
// "Keep on my phone": Chrome's own install box, shown only where the phone supports it
// and only if Golok Vani is not already installed on this phone.
(function () {
  var ev = null, wraps = document.querySelectorAll('[data-install-wrap]');
  if (!wraps.length) return;
  if (window.matchMedia && matchMedia('(display-mode: standalone)').matches) return;
  var done = false;
  try { done = localStorage.getItem('installed') === '1'; } catch (e) {}
  if (done) return;
  function mark() { try { localStorage.setItem('installed', '1'); } catch (e) {} }
  function show(on) { wraps.forEach(function (w) { w.hidden = !on; }); }
  var check = navigator.getInstalledRelatedApps ? navigator.getInstalledRelatedApps().then(function (a) { return a && a.length > 0; }, function () { return false; }) : Promise.resolve(false);
  window.addEventListener('beforeinstallprompt', function (e) {
    e.preventDefault(); ev = e;
    check.then(function (installed) { if (installed) { mark(); show(false); } else show(true); });
  });
  window.addEventListener('appinstalled', function () { ev = null; mark(); show(false); });
  document.querySelectorAll('[data-install]').forEach(function (b) {
    b.addEventListener('click', function () {
      if (!ev) return;
      ev.prompt();
      ev.userChoice.then(function (r) { if (r.outcome === 'accepted') { mark(); show(false); } ev = null; });
    });
  });
})();
// "New" labels and the homepage news strip: shown for 30 days after their date, then hidden by themselves.
(function () {
  var now = Date.now(), DAYS = 30;
  document.querySelectorAll('[data-new]').forEach(function (el) {
    var t = Date.parse(el.getAttribute('data-new') + 'T00:00:00+05:30');
    if (!isNaN(t) && now - t < DAYS * 864e5) el.hidden = false;
  });
  document.querySelectorAll('.newsstrip').forEach(function (ul) {
    var lang = document.documentElement.getAttribute('data-lang');
    if (ul.querySelector('li:not([hidden])')) ul.hidden = false;
  });
})();

// Library: batches stay closed; a #link (from search, news or an old Study material link) opens and shows its batch
(function () {
  if (!document.querySelector('.ltopic')) return;
  function fromHash() {
    var id = decodeURIComponent((location.hash || '').slice(1));
    if (!id) return;
    var el = document.getElementById(id) || document.getElementById('t-' + id);   // old Study material links (#card-id)
    if (!el) return;
    if (el.tagName === 'DETAILS') el.open = true;
    setTimeout(function () { el.scrollIntoView({ block: 'start' }); }, 60);
  }
  window.addEventListener('hashchange', fromHash);
  fromHash();
})();
