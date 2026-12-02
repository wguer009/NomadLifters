/* Nomad Lifters — static app. No frameworks, no innerHTML with data:
   every value from JSON goes through textContent / setAttribute. */
(function () {
  'use strict';

  var CITIES = ['Miami', 'Orlando', 'Daytona Beach'];
  var DEFAULT_AMENITIES = ['showers', 'lockers', 'squat racks', 'free weights', 'sauna', 'pool', 'towels', 'classes'];

  var state = {
    gyms: [],
    cities: null,
    usingSample: false,
    city: 'Miami',
    user: null,            // {lat, lon}
    onlyPrice: false,
    only24h: false,
    amenities: new Set(),
    sort: 'distance'
  };

  // ---------- tiny DOM helper (text only, never HTML) ----------
  function h(tag, attrs) {
    var el = document.createElement(tag);
    if (attrs) {
      Object.keys(attrs).forEach(function (k) {
        var v = attrs[k];
        if (v === null || v === undefined || v === false) return;
        if (k === 'class') el.className = v;
        else if (k === 'text') el.textContent = String(v);
        else el.setAttribute(k, String(v));
      });
    }
    for (var i = 2; i < arguments.length; i++) {
      var c = arguments[i];
      if (c === null || c === undefined || c === false) continue;
      if (Array.isArray(c)) c.forEach(function (x) { if (x) el.appendChild(typeof x === 'string' ? document.createTextNode(x) : x); });
      else el.appendChild(typeof c === 'string' ? document.createTextNode(c) : c);
    }
    return el;
  }

  var BADGE = {
    spacy: ['badge badge-spacy', 'spaCy'],
    nltk: ['badge badge-nltk', 'NLTK'],
    both: ['badge badge-both', 'NLTK + spaCy'],
    osm: ['badge badge-osm', 'OpenStreetMap'],
    js: ['badge badge-js', 'JavaScript']
  };
  function badge(kind) {
    var b = BADGE[kind];
    return h('span', { class: b[0], title: 'Produced by ' + b[1] }, b[1]);
  }

  // ---------- safe accessors ----------
  function arr(x) { return Array.isArray(x) ? x : []; }
  function obj(x) { return x && typeof x === 'object' && !Array.isArray(x) ? x : {}; }
  function num(x) { var n = typeof x === 'number' ? x : parseFloat(x); return isFinite(n) ? n : null; }
  function str(x) { return x === null || x === undefined ? '' : String(x); }

  function safeUrl(u) {
    u = str(u).trim();
    if (!u) return '';
    if (!/^https?:\/\//i.test(u)) u = 'https://' + u.replace(/^\/+/, '');
    try {
      var p = new URL(u);
      return (p.protocol === 'http:' || p.protocol === 'https:') ? p.href : '';
    } catch (e) { return ''; }
  }
  function telHref(p) {
    var digits = str(p).replace(/[^\d+]/g, '');
    return digits.length >= 7 ? 'tel:' + digits : '';
  }
  function money(amount, currency) {
    var n = num(amount);
    if (n === null) return '';
    var c = str(currency || 'USD').toUpperCase();
    var s = n % 1 === 0 ? String(n) : n.toFixed(2);
    return c === 'USD' ? '$' + s : s + ' ' + c;
  }
  function capFirst(s) { s = str(s); return s.charAt(0).toUpperCase() + s.slice(1); }
  function titleCase(s) { return str(s).replace(/\b\w/g, function (m) { return m.toUpperCase(); }); }

  function dayPassPrice(g) {
    var dp = obj(g.spacy).day_pass;
    return dp && num(dp.price) !== null ? num(dp.price) : null;
  }

  // ---------- distance ----------
  function haversineKm(a, b) {
    var R = 6371, toRad = Math.PI / 180;
    var dLat = (b.lat - a.lat) * toRad, dLon = (b.lon - a.lon) * toRad;
    var s = Math.sin(dLat / 2) * Math.sin(dLat / 2) +
      Math.cos(a.lat * toRad) * Math.cos(b.lat * toRad) * Math.sin(dLon / 2) * Math.sin(dLon / 2);
    return 2 * R * Math.asin(Math.sqrt(s));
  }
  function distanceOf(g) {
    if (!state.user) return null;
    var lat = num(g.lat), lon = num(g.lon);
    if (lat === null || lon === null) return null;
    return haversineKm(state.user, { lat: lat, lon: lon });
  }
  function fmtDistance(km) {
    var mi = km * 0.621371;
    var f = function (x) { return x < 10 ? x.toFixed(1) : Math.round(x).toString(); };
    return f(km) + ' km · ' + f(mi) + ' mi';
  }

  // ---------- data loading ----------
  function getJSON(url) {
    return fetch(url, { cache: 'no-cache' }).then(function (r) {
      if (!r.ok) throw new Error(url + ' ' + r.status);
      return r.json();
    });
  }

  function load() {
    return getJSON('data/gyms.json')
      .then(function (gyms) {
        if (!Array.isArray(gyms) || !gyms.length) throw new Error('empty');
        state.gyms = gyms;
        return getJSON('data/cities.json').catch(function () { return null; });
      })
      .catch(function () {
        state.usingSample = true;
        return getJSON('sample/gyms.json').then(function (gyms) {
          state.gyms = Array.isArray(gyms) ? gyms : [];
          return getJSON('sample/cities.json').catch(function () { return null; });
        });
      })
      .then(function (cities) {
        state.cities = cities && cities.cities ? cities : null;
      });
  }

  // City summary: prefer cities.json; compute from gyms if it is missing.
  function citySummary(city) {
    if (state.cities && state.cities.cities[city]) return obj(state.cities.cities[city]);
    var list = state.gyms.filter(function (g) { return g.city === city; });
    var prices = list.map(dayPassPrice).filter(function (p) { return p !== null; }).sort(function (a, b) { return a - b; });
    var median = null;
    if (prices.length) {
      var m = Math.floor(prices.length / 2);
      median = prices.length % 2 ? prices[m] : (prices[m - 1] + prices[m]) / 2;
    }
    var am = {}, vw = {};
    list.forEach(function (g) {
      arr(obj(g.spacy).amenities).forEach(function (a) { am[a] = (am[a] || 0) + 1; });
      arr(obj(g.nltk).vibe_words).forEach(function (p) { if (Array.isArray(p)) vw[p[0]] = (vw[p[0]] || 0) + (num(p[1]) || 0); });
    });
    var top = function (o, n) { return Object.keys(o).map(function (k) { return [k, o[k]]; }).sort(function (a, b) { return b[1] - a[1]; }).slice(0, n); };
    return {
      gyms: list.length,
      with_text: list.filter(function (g) { return (num(g.text_chars) || 0) > 0; }).length,
      with_day_pass_price: prices.length,
      median_day_pass: median,
      top_amenities: top(am, 8),
      vibe_words: top(vw, 15),
      key_phrases: []
    };
  }

  // ---------- rendering: summary ----------
  function renderSummary() {
    var s = citySummary(state.city);
    var body = document.getElementById('summary-body');
    body.textContent = '';
    document.getElementById('summary-title').textContent = state.city + ' at a glance';

    var gymsN = num(s.gyms) || 0;
    var withPrice = num(s.with_day_pass_price) || 0;
    var median = num(s.median_day_pass);

    body.appendChild(h('ul', { class: 'stats' },
      h('li', { class: 'stat' },
        h('span', { class: 'stat-value', text: gymsN }),
        h('span', { class: 'stat-label', text: 'gyms mapped' }), badge('osm')),
      h('li', { class: 'stat' },
        h('span', { class: 'stat-value', text: withPrice }),
        h('span', { class: 'stat-label', text: 'list a day-pass price' }), badge('spacy')),
      h('li', { class: 'stat' },
        h('span', { class: 'stat-value', text: median !== null ? money(median, 'USD') : '—' }),
        h('span', { class: 'stat-label', text: median !== null ? 'median day pass' : 'median day pass (not enough prices)' }), badge('spacy'))
    ));

    var amen = arr(s.top_amenities).filter(Array.isArray).slice(0, 8);
    body.appendChild(h('h3', { class: 'sub-head' }, 'Top amenities mentioned', badge('spacy')));
    if (amen.length) {
      var max = Math.max.apply(null, amen.map(function (a) { return num(a[1]) || 0; })) || 1;
      var ul = h('ul', { class: 'bars', 'aria-label': 'Number of gyms whose website mentions each amenity' });
      amen.forEach(function (a) {
        var n = num(a[1]) || 0;
        var fill = h('div', { class: 'bar-fill' });
        fill.style.width = Math.max(4, Math.round((n / max) * 100)) + '%';
        ul.appendChild(h('li', { class: 'bar-row' },
          h('span', { class: 'bar-label', text: titleCase(a[0]) }),
          h('div', { class: 'bar-track', 'aria-hidden': 'true' }, fill),
          h('span', { class: 'bar-count', text: n, 'aria-label': n + ' of ' + gymsN + ' gyms' })));
      });
      body.appendChild(ul);
    } else {
      body.appendChild(h('p', { class: 'muted', text: 'No amenities found in website text yet.' }));
    }

    var vibe = arr(s.vibe_words).filter(Array.isArray).slice(0, 15);
    body.appendChild(h('h3', { class: 'sub-head' }, 'City vibe words', badge('nltk')));
    if (vibe.length) {
      var vmax = Math.max.apply(null, vibe.map(function (v) { return num(v[1]) || 0; })) || 1;
      var cloud = h('ul', { class: 'word-cloud', 'aria-label': 'Most frequent words across gym websites, with counts' });
      vibe.forEach(function (v) {
        var n = num(v[1]) || 0;
        var li = h('li', null, str(v[0]), h('span', { class: 'n', text: '×' + n }));
        li.style.fontSize = (0.9 + 0.6 * (n / vmax)).toFixed(2) + 'rem';
        cloud.appendChild(li);
      });
      body.appendChild(cloud);
    } else {
      body.appendChild(h('p', { class: 'muted', text: 'Not enough website text for vibe words.' }));
    }

    var kp = arr(s.key_phrases).slice(0, 8);
    if (kp.length) {
      body.appendChild(h('h3', { class: 'sub-head' }, 'Key phrases', badge('nltk')));
      body.appendChild(h('ul', { class: 'tags' }, kp.map(function (p) { return h('li', { class: 'tag', text: p }); })));
    }
  }

  // ---------- rendering: amenity filter chips ----------
  function renderAmenityChips() {
    var found = {};
    state.gyms.forEach(function (g) {
      if (g.city !== state.city) return;
      arr(obj(g.spacy).amenities).forEach(function (a) { found[str(a).toLowerCase()] = true; });
    });
    var names = DEFAULT_AMENITIES.filter(function (a) { return found[a]; });
    Object.keys(found).sort().forEach(function (a) { if (names.indexOf(a) < 0) names.push(a); });
    names = names.slice(0, 12);
    // drop selections that no longer exist in this city
    state.amenities.forEach(function (a) { if (names.indexOf(a) < 0) state.amenities.delete(a); });

    var box = document.getElementById('amenity-chips');
    box.textContent = '';
    if (!names.length) {
      box.appendChild(h('p', { class: 'muted', text: 'No amenities found for this city yet.' }));
      return;
    }
    names.forEach(function (a) {
      var b = h('button', { type: 'button', class: 'chip-toggle', 'aria-pressed': state.amenities.has(a) ? 'true' : 'false', text: titleCase(a) });
      b.addEventListener('click', function () {
        if (state.amenities.has(a)) state.amenities.delete(a); else state.amenities.add(a);
        b.setAttribute('aria-pressed', state.amenities.has(a) ? 'true' : 'false');
        renderList();
      });
      box.appendChild(b);
    });
  }

  // ---------- rendering: gym cards ----------
  function hoursOf(g) {
    var sp = obj(g.spacy);
    if (str(g.osm_hours)) return { text: str(g.osm_hours), src: 'osm' };
    if (sp.is_24h) return { text: 'Open 24/7', src: 'spacy' };
    var ht = arr(sp.hours_text).map(str).filter(Boolean);
    if (ht.length) return { text: ht.slice(0, 2).join(' · '), src: 'spacy' };
    return { text: 'Hours not listed — call ahead', src: null };
  }
  function is24h(g) {
    return !!obj(g.spacy).is_24h || /24\s*\/\s*7/.test(str(g.osm_hours));
  }

  function priceChip(g) {
    var sp = obj(g.spacy);
    var dp = sp.day_pass;
    if (dp && num(dp.price) !== null) {
      var kind = str(dp.pass_type) || 'day pass';
      return h('div', { class: 'price-line' },
        h('span', { class: 'price-chip price-yes' }, capFirst(kind) + ' ' + money(dp.price, dp.currency)),
        badge('spacy'));
    }
    if (sp.no_day_pass) {
      return h('div', { class: 'price-line' },
        h('span', { class: 'price-chip price-no', text: 'No day passes' }), badge('spacy'));
    }
    return h('div', { class: 'price-line' },
      h('span', { class: 'price-chip price-unknown', text: 'Price not listed — call ahead' }), badge('spacy'));
  }

  function labeledRow(label, kind, content) {
    return h('div', null, h('p', { class: 'row-label' }, label, badge(kind)), content);
  }
  function tagList(items, cls) {
    return h('ul', { class: 'tags' }, items.map(function (t) { return h('li', { class: 'tag ' + (cls || ''), text: t }); }));
  }

  function toneView(t) {
    var c = num(t.compound);
    if (c === null) return null;
    var label = str(t.label) || (c >= 0.05 ? 'positive' : c <= -0.05 ? 'negative' : 'neutral');
    var dot = h('span', { class: 'tone-dot' });
    dot.style.left = Math.round(((c + 1) / 2) * 100) + '%';
    return h('div', { class: 'tone' },
      h('span', { class: 'tone-track', 'aria-hidden': 'true' }, dot),
      h('span', { text: titleCase(label) + ' (' + (c >= 0 ? '+' : '') + c.toFixed(2) + ')' }));
  }

  function card(g) {
    var sp = obj(g.spacy), nl = obj(g.nltk);
    var d = distanceOf(g);
    var hrs = hoursOf(g);
    var lat = num(g.lat), lon = num(g.lon);

    var head = h('div', { class: 'card-head' },
      h('h3', { text: str(g.name) || 'Unnamed gym' }),
      d !== null ? h('span', { class: 'distance', text: fmtDistance(d) }) : null);

    var meta = h('div', null,
      str(g.address) ? h('p', { class: 'meta' }, h('strong', null, 'Address: '), str(g.address), ' ', badge('osm')) : null,
      h('p', { class: 'meta' }, h('strong', null, 'Hours: '), hrs.text, hrs.src ? ' ' : '', hrs.src ? badge(hrs.src) : null));

    var parts = [head, meta, priceChip(g)];

    var types = arr(sp.pass_types).map(str).filter(Boolean);
    if (types.length) parts.push(labeledRow('Passes mentioned', 'spacy', tagList(types.map(titleCase))));

    var amen = arr(sp.amenities).map(str).filter(Boolean);
    parts.push(labeledRow('Amenities', 'spacy', amen.length ? tagList(amen.map(titleCase)) : h('p', { class: 'meta', text: 'Not listed on their website' })));

    var styles = arr(nl.style_tags).map(str).filter(Boolean);
    var vibe = arr(nl.vibe_words).map(function (v) { return Array.isArray(v) ? str(v[0]) : str(v); }).filter(Boolean).slice(0, 8);
    var phrases = arr(nl.key_phrases).map(str).filter(Boolean).slice(0, 5);
    if (styles.length) parts.push(labeledRow('Style', 'nltk', tagList(styles.map(titleCase), 'tag-style')));
    if (vibe.length) parts.push(labeledRow('Vibe words', 'nltk', tagList(vibe)));
    if (phrases.length) parts.push(labeledRow('Key phrases', 'nltk', tagList(phrases)));

    var tone = toneView(obj(nl.tone));
    if (tone) parts.push(labeledRow('Website tone (not a quality rating)', 'nltk', tone));

    var nps = arr(sp.noun_phrases).map(str).filter(Boolean).slice(0, 6);
    if (nps.length) parts.push(labeledRow('Noun phrases', 'spacy', tagList(nps)));

    if (!(num(g.text_chars) > 0)) {
      parts.push(h('p', { class: 'meta', text: 'We could not read text from this gym\'s website, so price and amenities are unknown.' }));
    }

    var dp = sp.day_pass;
    var evidence = dp && str(dp.evidence);
    if (evidence) {
      parts.push(h('details', { class: 'why' },
        h('summary', null, 'Why we think so', badge('spacy')),
        h('p', { class: 'meta', text: 'The sentence on their website that spaCy linked to the price:' }),
        h('blockquote', { text: evidence })));
    } else if (arr(sp.prices).length) {
      parts.push(h('details', { class: 'why' },
        h('summary', null, 'Prices mentioned', badge('spacy')),
        h('ul', { class: 'meta' }, arr(sp.prices).slice(0, 5).map(function (p) {
          p = obj(p);
          return h('li', { text: money(p.amount, 'USD') + (str(p.kind) ? ' (' + str(p.kind) + ')' : '') + (str(p.context) ? ' — “' + str(p.context) + '”' : '') });
        }))));
    }

    var actions = h('div', { class: 'actions' });
    var site = safeUrl(g.website);
    if (site) actions.appendChild(h('a', { class: 'btn', href: site, target: '_blank', rel: 'noopener noreferrer', text: 'Website' }));
    if (lat !== null && lon !== null) {
      actions.appendChild(h('a', {
        class: 'btn btn-primary', target: '_blank', rel: 'noopener noreferrer',
        href: 'https://www.google.com/maps/dir/?api=1&destination=' + encodeURIComponent(lat + ',' + lon),
        text: 'Directions'
      }));
    }
    var tel = telHref(g.phone);
    if (tel) actions.appendChild(h('a', { class: 'btn', href: tel, text: 'Call', 'aria-label': 'Call ' + str(g.name) }));
    parts.push(actions);

    return h('li', null, h('article', { class: 'card', 'aria-label': str(g.name) }, parts));
  }

  function filteredGyms() {
    var list = state.gyms.filter(function (g) {
      if (g.city !== state.city) return false;
      if (state.onlyPrice && dayPassPrice(g) === null) return false;
      if (state.only24h && !is24h(g)) return false;
      if (state.amenities.size) {
        var have = arr(obj(g.spacy).amenities).map(function (a) { return str(a).toLowerCase(); });
        var ok = true;
        state.amenities.forEach(function (a) { if (have.indexOf(a) < 0) ok = false; });
        if (!ok) return false;
      }
      return true;
    });
    var byName = function (a, b) { return str(a.name).localeCompare(str(b.name)); };
    var nullsLast = function (x, y) {
      if (x === null && y === null) return 0;
      if (x === null) return 1;
      if (y === null) return -1;
      return x - y;
    };
    list.sort(function (a, b) {
      var r = 0;
      if (state.sort === 'price') r = nullsLast(dayPassPrice(a), dayPassPrice(b));
      else if (state.sort === 'distance') r = nullsLast(distanceOf(a), distanceOf(b));
      return r || byName(a, b);
    });
    return list;
  }

  function renderList() {
    var list = filteredGyms();
    var ol = document.getElementById('gym-list');
    ol.textContent = '';
    var total = state.gyms.filter(function (g) { return g.city === state.city; }).length;
    document.getElementById('result-count').textContent =
      'Showing ' + list.length + ' of ' + total + ' gyms in ' + state.city +
      (state.sort === 'distance' && !state.user ? ' (tap “Near me” to sort by distance)' : '');
    if (!list.length) {
      ol.appendChild(h('li', { class: 'empty' }, 'No gyms match these filters. Try removing an amenity or the price filter.'));
      return;
    }
    var frag = document.createDocumentFragment();
    list.forEach(function (g) { frag.appendChild(card(g)); });
    ol.appendChild(frag);
  }

  function renderAll() {
    document.querySelectorAll('.city-btn').forEach(function (b) {
      b.setAttribute('aria-pressed', b.getAttribute('data-city') === state.city ? 'true' : 'false');
    });
    renderSummary();
    renderAmenityChips();
    renderList();
  }

  // ---------- geolocation ----------
  function nearestCity(pos) {
    var best = null, bestD = Infinity;
    state.gyms.forEach(function (g) {
      var lat = num(g.lat), lon = num(g.lon);
      if (lat === null || lon === null || CITIES.indexOf(g.city) < 0) return;
      var d = haversineKm(pos, { lat: lat, lon: lon });
      if (d < bestD) { bestD = d; best = g.city; }
    });
    return { city: best, km: bestD };
  }

  function nearMe() {
    var status = document.getElementById('geo-status');
    var btn = document.getElementById('near-me');
    if (!('geolocation' in navigator)) {
      status.textContent = 'Your browser can\'t share location. Pick a city instead.';
      return;
    }
    btn.disabled = true;
    status.textContent = 'Finding your location…';
    navigator.geolocation.getCurrentPosition(function (p) {
      btn.disabled = false;
      state.user = { lat: p.coords.latitude, lon: p.coords.longitude };
      state.sort = 'distance';
      document.getElementById('sort').value = 'distance';
      var near = nearestCity(state.user);
      if (near.city && near.km < 80) {
        state.city = near.city;
        status.textContent = 'Sorted by distance from you in ' + near.city + '. Your location stays on this device.';
      } else {
        status.textContent = 'You seem to be outside our three cities — distances are shown from where you are.';
      }
      renderAll();
    }, function (err) {
      btn.disabled = false;
      status.textContent = err && err.code === 1
        ? 'Location permission was denied. No problem — pick a city above.'
        : 'Couldn\'t get your location right now. Pick a city above.';
    }, { enableHighAccuracy: false, timeout: 10000, maximumAge: 300000 });
  }

  // ---------- wiring ----------
  function wire() {
    document.querySelectorAll('.city-btn').forEach(function (b) {
      b.addEventListener('click', function () {
        state.city = b.getAttribute('data-city');
        renderAll();
      });
    });
    document.getElementById('near-me').addEventListener('click', nearMe);
    document.getElementById('f-price').addEventListener('change', function (e) { state.onlyPrice = e.target.checked; renderList(); });
    document.getElementById('f-24h').addEventListener('change', function (e) { state.only24h = e.target.checked; renderList(); });
    document.getElementById('sort').addEventListener('change', function (e) { state.sort = e.target.value; renderList(); });
  }

  function init() {
    if (!document.getElementById('gym-list')) return; // not the main page
    wire();
    load().then(function () {
      if (state.usingSample) {
        var b = document.getElementById('data-banner');
        b.textContent = 'Showing sample data (made-up gyms for layout testing). Real results appear after the Netlify build creates data/gyms.json.';
        b.hidden = false;
      }
      renderAll();
    }).catch(function () {
      document.getElementById('summary-body').textContent = 'Could not load gym data. Check your connection and reload.';
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
