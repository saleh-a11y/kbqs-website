(function () {
  var D = window.BA_DATA || { towns: {}, cats: [], projects: [] };
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  function esc(s) { return String(s).replace(/[&<>"]/g, function (m) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[m]; }); }

  $$('[data-year]').forEach(function (el) { el.textContent = new Date().getFullYear(); });

  // Header: see-through over the home video, solid everywhere else
  var bar = $('#top-bar');
  var isHome = document.body.classList.contains('home');
  function onScroll() {
    bar.classList.toggle('compact', window.scrollY > 80);
    if (isHome) bar.classList.toggle('solid', window.scrollY > window.innerHeight * 0.55);
  }
  window.addEventListener('scroll', onScroll, { passive: true }); onScroll();

  // Menu and services dropdown
  var menuBtn = $('#menu-btn'), nav = $('#nav');
  if (menuBtn) menuBtn.addEventListener('click', function () {
    var open = nav.classList.toggle('open');
    menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    menuBtn.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    if (open) bar.classList.add('solid'); else onScroll();
  });
  var dd = $('.dd'), ddBtn = $('.dd-btn');
  if (dd) {
    ddBtn.addEventListener('click', function (e) {
      e.stopPropagation();
      var open = dd.classList.toggle('open');
      ddBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    document.addEventListener('click', function (e) { if (!dd.contains(e.target)) { dd.classList.remove('open'); ddBtn.setAttribute('aria-expanded', 'false'); } });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') { dd.classList.remove('open'); ddBtn.setAttribute('aria-expanded', 'false'); } });
  }

  // Home video
  var vid = $('#hero-video');
  if (vid && !reduce) vid.play().catch(function () {});

  // Counters
  var nums = { years: new Date().getFullYear() - 1965, projects: D.projects.length, qs: 1995 };
  $$('[data-count]').forEach(function (el) {
    var key = el.getAttribute('data-count'), target = nums[key], start = key === 'qs' ? 1965 : 0;
    el.textContent = target;
    if (reduce) return;
    setTimeout(function () {
      var t0 = null;
      function step(ts) { if (!t0) t0 = ts; var k = Math.min(1, (ts - t0) / 1600); el.textContent = Math.round(start + (target - start) * (1 - Math.pow(1 - k, 3))); if (k < 1) requestAnimationFrame(step); }
      requestAnimationFrame(step);
    }, 500);
  });

  // Story stages
  var stages = $$('.stage'), railLinks = $$('.rail a');
  if (stages.length) {
    if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          if (en.isIntersecting) {
            en.target.classList.add('in');
            railLinks.forEach(function (a) { a.classList.toggle('on', a.getAttribute('data-stage') === en.target.id); });
          }
        });
      }, { threshold: 0.45 });
      stages.forEach(function (s) { io.observe(s); });
    } else { stages.forEach(function (s) { s.classList.add('in'); }); }
  }

  // Before / after
  $$('.compare').forEach(function (cmp) {
    var rng = $('input', cmp);
    rng.addEventListener('input', function () { cmp.style.setProperty('--pos', rng.value + '%'); });
  });

  // Quote forms open WhatsApp with the details filled in
  $$('.quote-form').forEach(function (f) {
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var v = function (n) { var el = f.elements[n]; return el ? el.value.trim() : ''; };
      var lines = ['Hi Nawaaz, I would like a quote.', 'Name: ' + v('name'), 'Phone: ' + v('phone')];
      if (v('suburb')) lines.push('Suburb: ' + v('suburb'));
      if (v('job')) lines.push('Job: ' + v('job'));
      if (v('message')) lines.push('', v('message'));
      window.open('https://wa.me/27823213329?text=' + encodeURIComponent(lines.join('\n')), '_blank', 'noopener');
    });
  });

  // Plans upload: sent by email through the form service, with a plain POST as fallback
  $$('.upload-form').forEach(function (f) {
    var status = $('#u-status'), btn = $('button[type=submit]', f), files = f.elements['attachment'];
    var LIMIT = 5 * 1024 * 1024;
    var mail = f.getAttribute('data-email') || (function () { var a = $('a[href^="mailto:"]', f.parentNode); return a ? a.textContent : 'our office'; })();
    function say(msg, bad) { status.textContent = msg; status.style.color = bad ? '#B3261E' : ''; }
    f.addEventListener('submit', function (e) {
      var total = 0; Array.prototype.forEach.call(files.files, function (x) { total += x.size; });
      if (total > LIMIT) { e.preventDefault(); say('Your files total ' + (total / 1048576).toFixed(1) + ' MB. The limit is 5 MB. Please email larger sets to ' + mail + ' or send them on WhatsApp.', true); return; }
      if (!window.fetch || !window.FormData) return; // plain form post
      e.preventDefault();
      btn.disabled = true; say('Uploading your documents...');
      fetch(f.getAttribute('data-endpoint'), { method: 'POST', body: new FormData(f), headers: { 'Accept': 'application/json' } })
        .then(function (r) { return r.json().then(function (d) { if (!r.ok || d.success === 'false' || d.success === false) throw new Error(d.message || 'failed'); return d; }); })
        .then(function () { f.reset(); say('Thank you. Your plans have been received. We will review them and contact you within one working day.'); btn.disabled = false; })
        .catch(function () { btn.disabled = false; say('We could not send your documents. Please email them to ' + mail + ' or send them on WhatsApp on 082 321 3329.', true); });
    });
  });

  // Project filters, schedule table and map
  // site progress video: play while on screen (muted), pause when scrolled away
  ['#wh-video', '#el-video'].forEach(function (sel) {
    var whv = $(sel);
    if (whv && !reduce && 'IntersectionObserver' in window) {
      new IntersectionObserver(function (es) {
        es.forEach(function (en) { if (en.isIntersecting) whv.play().catch(function () {}); else whv.pause(); });
      }, { threshold: 0.4 }).observe(whv);
    }
  });

  // certificate viewer
  var lb = $('#lightbox');
  if (lb && typeof lb.showModal === 'function') {
    var lbImg = $('img', lb), lbCap = $('p', lb);
    $$('a[data-lightbox]').forEach(function (a) {
      a.addEventListener('click', function (ev) {
        ev.preventDefault();
        var thumb = $('img', a);
        lbImg.src = a.getAttribute('href');
        lbImg.alt = thumb ? thumb.alt : '';
        lbCap.textContent = a.getAttribute('data-caption') || '';
        lb.showModal();
      });
    });
    lb.addEventListener('click', function (ev) { if (ev.target === lb) lb.close(); });
    $('.lb-close', lb).addEventListener('click', function () { lb.close(); });
  }

  var chips = $('#chips');
  if (!chips) return;
  var allowed = (chips.getAttribute('data-cats') || '').split(' ').filter(Boolean);
  var cats = D.cats.filter(function (c) { return !allowed.length || allowed.indexOf(c[0]) > -1; });
  var current = cats[0][0], expanded = false, map = null, layer = null, markers = {};
  cats.forEach(function (c) {
    var b = document.createElement('button');
    b.className = 'chip'; b.type = 'button'; b.textContent = c[1];
    b.setAttribute('aria-pressed', c[0] === current ? 'true' : 'false');
    b.addEventListener('click', function () {
      current = c[0]; expanded = false;
      $$('.chip', chips).forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      render();
    });
    chips.appendChild(b);
  });
  var more = $('#more-btn');
  if (more) more.addEventListener('click', function () { expanded = true; render(); });
  function inCat(p) {
    if (current === 'all') return true;
    if (current === 'tk') return !!p.tk;
    if (current === 'qs') return !p.tk || p.qs;
    return p.c === current;
  }
  function catName(k) { for (var i = 0; i < D.cats.length; i++) if (D.cats[i][0] === k) return D.cats[i][1]; return ''; }

  var mapEl = $('#map');
  if (mapEl && window.L) {
    map = L.map('map', { scrollWheelZoom: false }).setView([-26.2, 28.25], 10);
    L.tileLayer('https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png', {
      maxZoom: 18, subdomains: 'abcd',
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>'
    }).addTo(map);
    layer = L.layerGroup().addTo(map);
  } else if (mapEl) {
    mapEl.innerHTML = '<p style="padding:24px;color:#fff">The map could not load. The full project list is below.</p>';
  }

  function render() {
    var list = D.projects.filter(inCat), byTown = {};
    list.forEach(function (p) { if (p.t) (byTown[p.t] = byTown[p.t] || []).push(p); });
    var towns = Object.keys(byTown).sort(function (a, b) { return byTown[b].length - byTown[a].length; });
    var title = catName(current) || 'All projects';
    var lt = $('#list-title'); if (lt) lt.textContent = title + ' (' + list.length + ')';
    var pt = $('#places-title'); if (pt) pt.textContent = title;
    var ps = $('#places-sum'); if (ps) ps.textContent = list.length + (list.length === 1 ? ' project, ' : ' projects, ') + towns.length + (towns.length === 1 ? ' area on the map' : ' areas on the map');

    var ul = $('#places-list');
    if (ul) {
      ul.innerHTML = '';
      towns.forEach(function (k) {
        var li = document.createElement('li'), b = document.createElement('button');
        b.type = 'button'; b.innerHTML = '<span>' + esc(D.towns[k][0]) + '</span><b>' + byTown[k].length + '</b>';
        b.addEventListener('click', function () {
          if (!map) return;
          map.flyTo([D.towns[k][1], D.towns[k][2]], 12, { duration: reduce ? 0 : 0.8 });
          if (markers[k]) markers[k].openPopup();
          mapEl.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'center' });
        });
        li.appendChild(b); ul.appendChild(li);
      });
    }

    if (map) {
      layer.clearLayers(); markers = {};
      var bounds = [];
      towns.forEach(function (k) {
        var n = byTown[k].length, size = Math.min(52, 30 + n * 3);
        var icon = L.divIcon({ className: '', html: '<div class="pin">' + n + '</div>', iconSize: [size, size], iconAnchor: [size / 2, size / 2] });
        var html = '<h4>' + esc(D.towns[k][0]) + '</h4><ul>' + byTown[k].map(function (p) { return '<li>' + esc(p.n) + (p.y ? ' <span class="y">' + esc(p.y) + '</span>' : '') + '</li>'; }).join('') + '</ul>';
        markers[k] = L.marker([D.towns[k][1], D.towns[k][2]], { icon: icon, title: D.towns[k][0] }).bindPopup(html, { maxWidth: 300 }).addTo(layer);
        if (!(towns.length > 3 && (k === 'rustenburg' || k === 'leslie' || k === 'tubatse'))) bounds.push([D.towns[k][1], D.towns[k][2]]);
      });
      if (bounds.length > 1) map.fitBounds(bounds, { padding: [40, 40], maxZoom: 11 });
      else if (bounds.length === 1) map.setView(bounds[0], 11);
    }

    var body = $('#list-body');
    if (body) {
      body.innerHTML = '';
      var LIMIT = 12, shown = expanded || list.length <= LIMIT + 3 ? list : list.slice(0, LIMIT);
      if (more) { more.hidden = shown.length === list.length; more.textContent = 'Show all ' + list.length + ' projects'; }
      shown.forEach(function (p) {
        var tr = document.createElement('tr');
        tr.innerHTML = '<td>' + esc(p.n) + (p.tk ? '<span class="tk-badge">Turnkey</span>' : '') + '</td><td class="t">' + (p.t ? esc(D.towns[p.t][0]) : '') + '</td><td class="y">' + esc(p.y) + '</td>';
        body.appendChild(tr);
      });
    }
  }
  render();
})();

/* Projects page: filter the cover cards by type of work */
(function () {
  var box = document.getElementById('pchips');
  if (!box) return;
  var btns = Array.prototype.slice.call(box.querySelectorAll('button'));
  var items = Array.prototype.slice.call(document.querySelectorAll('.pfeat[data-cat], .pcard[data-cat]'));
  btns.forEach(function (b) {
    b.addEventListener('click', function () {
      var f = b.getAttribute('data-f');
      btns.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      items.forEach(function (it) { it.hidden = !!f && it.getAttribute('data-cat') !== f; });
    });
  });
})();
