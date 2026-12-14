/* Golok Vani search: loads the small JSON index(es) and searches in the browser. No server needed. */
(function () {
  var BOOKS = window.SEARCH_BOOKS || ['brs'];   // filled in by the builder from the published courses
  var q = document.getElementById('q'), out = document.getElementById('results'), st = document.getElementById('status');
  var data = [], site = [];
  var LN = { te: 'తెలుగు', en: 'English', hi: 'हिन्दी' };
  function lang() { return document.documentElement.getAttribute('data-lang') || 'te'; }
  // fold IAST so that "krishna", "krsna" and "kṛṣṇa" all match
  function fold(s) {
    return (s || '').toLowerCase().replace(/[ṛṝ]/g, 'ri').replace(/[ṣś]/g, 'sh').normalize('NFD').replace(/[̀-ͯ]/g, '')
      .replace(/[-‐–—_]/g, ' ').replace(/sh/g, 's').replace(/ri/g, 'r').replace(/aa/g, 'a').replace(/ii/g, 'i').replace(/uu/g, 'u').replace(/w/g, 'v');
  }
  function tel(s) { return (s || '').normalize('NFC'); }
  function esc(s) { return s.replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function snippet(text, idx, len) {
    var a = Math.max(0, idx - 60), b = Math.min(text.length, idx + len + 90);
    return (a ? '…' : '') + esc(text.slice(a, idx)) + '<mark>' + esc(text.slice(idx, idx + len)) + '</mark>' + esc(text.slice(idx + len, b)) + (b < text.length ? '…' : '');
  }
  // find term in text; for roman text compare folded strings (positions may shift slightly, so fall back gracefully)
  // every word of the query must appear somewhere in the text; returns the position of the first word
  function find(text, term, roman) {
    if (!text) return -1;
    var hay = roman ? fold(text) : tel(text).replace(/[-–—]/g, ' ');
    var words = (roman ? fold(term) : term.replace(/[-–—]/g, ' ')).split(/\s+/).filter(Boolean);
    var first = -1;
    for (var w = 0; w < words.length; w++) {
      var i = hay.indexOf(words[w]); if (i < 0) return -1; if (w === 0) first = i;
    }
    var phrase = hay.indexOf(words.join(' '));          // prefer the exact phrase position when present
    if (phrase >= 0) first = phrase;
    if (!roman) return first;
    var ratio = text.length / Math.max(1, hay.length);
    return Math.min(text.length - 1, Math.floor(first * ratio));
  }
  var L = {
    verse: { te: 'శ్లోకం', en: 'Text', hi: 'श्लोक' }, day: { te: 'వ రోజు', en: 'Day ', hi: 'दिन ' },
    notes: { te: 'తరగతి నోట్స్', en: 'Class notes', hi: 'कक्षा नोट्स' },
    fields: { vt: { te: 'శ్లోకం', en: 'Verse', hi: 'श्लोक' }, vi: { te: 'శ్లోకం (IAST)', en: 'Verse', hi: 'श्लोक' },
      mt: { te: 'భావార్థం', en: 'Translation (Telugu)', hi: 'अनुवाद' }, me: { te: 'అనువాదం (ఇంగ్లీష్)', en: 'Translation', hi: 'अनुवाद' },
      ct: { te: 'వ్యాఖ్య', en: 'Commentary (Telugu)', hi: 'टीका' }, ce: { te: 'వ్యాఖ్య (ఇంగ్లీష్)', en: 'Commentary', hi: 'टीका' },
      tt: { te: 'శీర్షిక', en: 'Title', hi: 'शीर्षक' }, te: { te: 'శీర్షిక', en: 'Title', hi: 'शीर्षक' },
      gt: { te: 'సారాంశం', en: 'Summary', hi: 'सारांश' }, ge: { te: 'సారాంశం', en: 'Summary', hi: 'सारांश' } },
    none: { te: 'ఏమీ దొరకలేదు. వేరే పదం ప్రయత్నించండి.', en: 'Nothing found. Try another word.', hi: 'कुछ नहीं मिला। कोई दूसरा शब्द आज़माएँ।' },
    count: { te: ' ఫలితాలు', en: ' results', hi: ' परिणाम' }, loading: { te: 'లోడ్ అవుతోంది…', en: 'Loading…', hi: 'लोड हो रहा है…' }
  };
  function t(o) { var l = lang(); return o[l] || o.en; }
  function order() { // look in the reader's language first
    return lang() === 'te' ? { v: ['vt', 'vi', 'mt', 'ct', 'me', 'ce'], d: ['tt', 'gt', 'te', 'ge'] }
                           : { v: ['vi', 'me', 'ce', 'vt', 'mt', 'ct'], d: ['te', 'ge', 'tt', 'gt'] };
  }
  function run() {
    var term = q.value.trim();
    try { history.replaceState(null, '', term ? '?q=' + encodeURIComponent(term) : location.pathname); } catch (e) {}
    if (term.length < 2) { out.innerHTML = ''; st.textContent = ''; return; }
    var roman = !/[ఀ-౿ऀ-ॿ]/.test(term), tterm = tel(term), o = order(), res = [];
    data.forEach(function (bk) {
      // a verse number like 1.2.8 jumps straight to it
      bk.verses.forEach(function (v) {
        if (v.i === term) { res.unshift({ score: 100, html: row(bk.slug + '/' + v.i + '.html', t(L.verse) + ' ' + v.i, bk.book, '', '') }); return; }
        for (var k = 0; k < o.v.length; k++) {
          var f = o.v[k], isRoman = (f === 'vi' || f === 'me' || f === 'ce'), txt = v[f];
          if (roman !== isRoman) continue;
          var i = find(txt, roman ? term : tterm, roman);
          if (i >= 0) { res.push({ score: 10 - k, html: row(bk.slug + '/' + v.i + '.html', t(L.verse) + ' ' + v.i, bk.book, t(L.fields[f]), snippet(txt, i, term.split(/\s+/)[0].length)) }); break; }
        }
      });
      bk.days.forEach(function (d) {
        for (var k = 0; k < o.d.length; k++) {
          var f = o.d[k], isRoman = (f === 'te' || f === 'ge'), txt = d[f];
          if (roman !== isRoman) continue;
          var i = find(txt, roman ? term : tterm, roman);
          if (i >= 0) {
            var title = lang() === 'te' ? d.n + t(L.day) + ' – ' + d.tt : 'Day ' + d.n + ' – ' + d.te;
            res.push({ score: 20 - k, html: row(bk.slug + '/notes/day-' + d.n + '.html', title, t(L.notes) + ' · ' + d.date, t(L.fields[f]), snippet(txt, i, term.split(/\s+/)[0].length), true) }); break;
          }
        }
      });
    });
    // courses on the Videos page and books on the Study material page (titles in Roman, Telugu or Hindi)
    site.forEach(function (x) {
      var hay = roman ? (x.t.en || '') + ' ' + (x.s || '') : (x.t.te || '') + ' ' + (x.t.hi || '');
      if (find(hay, roman ? term : tterm, roman) < 0) return;
      var own = x.t[lang()], title = x.k === 'article' ? (own || x.t.en) : (own && own !== x.t.en ? own + ' · ' + x.t.en : x.t.en);
      var kind = x.k === 'video' ? { te: 'తరగతి వీడియోలు', en: 'Class videos', hi: 'कक्षा वीडियो' } : x.k === 'article' ? { te: 'వ్యాసాలు', en: 'Articles', hi: 'लेख' } : { te: 'Study material', en: 'Study material', hi: 'Study material' };
      var meta = t(kind) + (x.l && x.l.length ? ' · ' + x.l.map(function (l) { return LN[l]; }).join(', ') : '') + (x.m ? ' · ' + x.m : '');
      res.push({ score: 30, html: row(x.u, title, meta, '', x.s ? esc(x.s) : '') });
    });
    res.sort(function (a, b) { return b.score - a.score; });
    st.textContent = res.length ? res.length + t(L.count) : t(L.none);
    out.innerHTML = res.slice(0, 80).map(function (r) { return r.html; }).join('');
  }
  function row(href, title, meta, field, snip, isDay) {
    return '<a class="sres' + (isDay ? ' day' : '') + '" href="' + href + '"><span class="stitle">' + esc(title) + '</span>' +
      '<span class="smeta">' + esc(meta) + (field ? ' · ' + esc(field) : '') + '</span>' + (snip ? '<span class="ssnip">' + snip + '</span>' : '') + '</a>';
  }
  st.textContent = t(L.loading);
  fetch('assets/search-site.json').then(function (r) { return r.json(); }).then(function (j) { site = j; if (q.value.trim()) run(); }).catch(function () {});
  Promise.all(BOOKS.map(function (b) { return fetch('assets/search-' + b + '.json').then(function (r) { return r.json(); }); }))
    .then(function (all) {
      data = all; st.textContent = '';
      var p = new URLSearchParams(location.search).get('q'); if (p) q.value = p;
      run();
    }).catch(function () { st.textContent = 'Search could not load. Please refresh.'; });
  var timer; q.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(run, 180); });
  document.addEventListener('click', function (e) { if (e.target.closest('[data-set-lang]')) setTimeout(run, 50); });
  q.focus();
})();
