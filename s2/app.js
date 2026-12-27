/* Rihla Saeeda — player, word cards, offline download. No frameworks, no network calls except its own files. */
(function () {
  'use strict';
  var D = window.RIHLA, CH = D.chapters, LEX = D.lex;
  var $ = function (id) { return document.getElementById(id); };
  var au = $('au');
  var LS = 'rihla2.v1', AUDIO_CACHE = 'rihla2-audio-v1';
  var S = { ch: 0, t: 0, pos: {}, done: {}, rate: 1, auto: true, theme: 'dark' };
  try { var saved = JSON.parse(localStorage.getItem(LS) || '{}'); for (var k in saved) S[k] = saved[k]; } catch (e) {}
  function save() { try { localStorage.setItem(LS, JSON.stringify(S)); } catch (e) {} }

  var cur = { ci: -1, mode: 'story', cues: [], idx: -2, track: null };
  var pendingSeek = null, wordStop = null, loopAll = false, sleepMode = 0, sleepAt = 0, lastSave = 0, userPaused = true;
  var RATES = [1, 0.9, 1.1, 1.2], SLEEPS = [0, 15, 30, 45, -1];

  function fmt(t) { t = Math.max(0, Math.floor(t || 0)); return Math.floor(t / 60) + ':' + ('0' + (t % 60)).slice(-2); }
  function mins(t) { return Math.round(t / 60) + ' 分钟'; }
  function trackOf(ci, mode) { return mode === 'words' ? CH[ci].words : CH[ci].story; }
  function urlOf(tr) { return tr.src + '?v=' + tr.v; }
  function absUrl(tr) { return new URL(urlOf(tr), location.href).href; }
  function toast(msg, ms) { var e = $('toast'); e.textContent = msg; e.classList.add('on'); clearTimeout(toast.t); toast.t = setTimeout(function () { e.classList.remove('on'); }, ms || 3200); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  /* ------------------------------------------------------------ letters: each word taken apart, right to left */
  var SOUND = { 'ا': 'a', 'أ': 'a', 'إ': 'i', 'آ': 'aa', 'ب': 'b', 'ت': 't', 'ث': 'th', 'ج': 'j', 'ح': 'ḥ', 'خ': 'kh', 'د': 'd', 'ذ': 'th', 'ر': 'r', 'ز': 'z', 'س': 's', 'ش': 'sh', 'ص': 'ṣ', 'ض': 'ḍ', 'ط': 'ṭ', 'ظ': 'ẓ', 'ع': 'ʿ', 'غ': 'gh', 'ف': 'f', 'ق': 'g', 'ك': 'k', 'ل': 'l', 'م': 'm', 'ن': 'n', 'ه': 'h', 'و': 'w', 'ي': 'y', 'ى': 'a', 'ة': 'a', 'ء': 'ʾ', 'ؤ': 'ʾ', 'ئ': 'ʾ' };
  function lettersHtml(ar) {
    var words = String(ar).replace(/[^\u0621-\u064A\s]/g, '').split(/\s+/).filter(Boolean), n = words.join('').length;
    if (!n || n > 26) return '';
    return words.map(function (w) {
      return '<span class="lw">' + w.split('').map(function (c) { return '<span class="lt"><b>' + c + '</b><i>' + (SOUND[c] || '') + '</i></span>'; }).join('') + '</span>';
    }).join('');
  }

  /* ------------------------------------------------------------ theme */
  function applyTheme() { document.documentElement.setAttribute('data-theme', S.theme); $('themeBtn').textContent = S.theme === 'dark' ? '☀︎' : '☾';
    var m = document.querySelector('meta[name=theme-color]'); if (m) m.content = S.theme === 'dark' ? '#15110d' : '#f6efe3'; }
  $('themeBtn').onclick = function () { S.theme = S.theme === 'dark' ? 'light' : 'dark'; save(); applyTheme(); };

  /* ------------------------------------------------------------ home */
  function chapterDone(ci) { return !!S.done[CH[ci].id]; }
  function renderHome() {
    var total = CH.reduce(function (a, c) { return a + c.story.dur; }, 0);
    $('totalDur').textContent = '共 ' + Math.floor(total / 3600) + ' 小时 ' + Math.round((total % 3600) / 60) + ' 分钟';
    var beads = '';
    CH.forEach(function (c, i) { beads += '<i class="' + (chapterDone(i) ? 'done' : '') + (i === S.ch ? ' now' : '') + '"></i>'; });
    var all = CH.every(function (c, i) { return chapterDone(i); });
    $('beads').innerHTML = beads + '<b class="' + (all ? 'done' : '') + '"></b>';
    var html = '';
    CH.forEach(function (c, i) {
      var p = S.pos[c.id] || 0, pct = chapterDone(i) ? 100 : Math.min(100, p / c.story.dur * 100);
      html += '<li><button class="ch' + (chapterDone(i) ? ' done' : '') + '" data-ci="' + i + '"><span class="n">' + (chapterDone(i) ? '✓' : c.n) + '</span>' +
        '<span class="t"><b>' + esc(c.title) + '</b><small>' + esc(c.zh) + '</small></span>' +
        '<span class="m">' + mins(c.story.dur) + '<br><span class="dl" data-dl="' + i + '"></span></span><i class="prog" style="width:' + pct + '%"></i></button></li>';
    });
    $('chapters').innerHTML = html;
    Array.prototype.forEach.call(document.querySelectorAll('.ch'), function (b) { b.onclick = function () { openChapter(+b.dataset.ci); }; });
    var c = CH[S.ch] || CH[0], p = S.pos[c.id] || 0, fresh = !p && !Object.keys(S.done).length;
    $('resumeT').textContent = fresh ? '开始听' : (all && !p ? '从头再听一遍' : '继续听');
    $('resumeS').textContent = '第 ' + c.n + ' 章 · ' + c.title + (p > 5 ? ' · ' + fmt(p) : '');
    refreshOffline();
  }
  $('resumeBtn').onclick = function () { openChapter(S.ch); };
  function openChapter(ci) {
    var c = CH[ci], p = S.pos[c.id] || 0;
    if (p > c.story.dur - 8) p = 0;
    loopAll = false; wordStop = null;
    if (cur.ci === ci && cur.mode === 'story' && au.src) { showPlayer(true); if (au.paused) play(); return; }
    load(ci, 'story', p, true); showPlayer(true);
  }

  /* ------------------------------------------------------------ audio core */
  function load(ci, mode, t, autoplay) {
    var tr = trackOf(ci, mode);
    cur = { ci: ci, mode: mode, cues: mode === 'words' ? CH[ci].wcues : CH[ci].cues, idx: -2, track: tr };
    if (mode === 'story') { S.ch = ci; save(); }
    pendingSeek = t > 0.3 ? t : null;
    au.src = urlOf(tr);
    au.playbackRate = S.rate; au.defaultPlaybackRate = S.rate;
    try { au.load(); } catch (e) {}
    paintStatic(); onTime(true);
    if (autoplay) play();
  }
  function play() { userPaused = false; var p = au.play(); if (p && p.catch) p.catch(function () { userPaused = true; paintPlay(); }); }
  function pause() { userPaused = true; au.pause(); }
  au.addEventListener('loadedmetadata', function () { if (pendingSeek != null) { try { au.currentTime = pendingSeek; } catch (e) {} pendingSeek = null; } au.playbackRate = S.rate; });
  au.addEventListener('play', paintPlay); au.addEventListener('pause', function () { paintPlay(); persistPos(true); });
  au.addEventListener('timeupdate', function () { onTime(false); });
  au.addEventListener('ended', onEnded);
  au.addEventListener('error', function () { if (cur.track && !navigator.onLine) toast('这一章还没下载，现在没有网络'); });

  function findCue(t) {
    var a = cur.cues, lo = 0, hi = a.length - 1, r = -1;
    while (lo <= hi) { var m = (lo + hi) >> 1; if (a[m].a <= t + 0.02) { r = m; lo = m + 1; } else hi = m - 1; }
    return r;
  }
  function onTime(force) {
    var t = pendingSeek != null ? pendingSeek : (au.currentTime || 0), dur = cur.track ? cur.track.dur : 0;
    if (wordStop != null && t >= wordStop) { wordStop = null; pause(); markWord(null); }
    if (sleepAt && Date.now() >= sleepAt) { sleepAt = 0; sleepMode = 0; paintOpts(); pause(); toast('定时到了，晚安'); }
    var i = findCue(t);
    if (i !== cur.idx || force) { cur.idx = i; paintCue(); }
    if (!seeking) { $('seek').value = dur ? Math.round(t / dur * 1000) : 0; }
    $('tCur').textContent = fmt(t); $('tDur').textContent = fmt(dur);
    $('miniFill').style.width = (dur ? t / dur * 100 : 0) + '%';
    persistPos(false);
  }
  function persistPos(now) {
    if (cur.ci < 0 || cur.mode !== 'story') return;
    var n = Date.now(); if (!now && n - lastSave < 3000) return; lastSave = n;
    var t = au.currentTime || 0; if (t < 1 && !now) return;
    S.pos[CH[cur.ci].id] = Math.round(t * 10) / 10; S.ch = cur.ci; save();
  }
  function onEnded() {
    if (cur.mode === 'story') {
      S.done[CH[cur.ci].id] = 1; S.pos[CH[cur.ci].id] = 0; save(); renderHome();
      if (sleepMode === -1) { sleepMode = 0; paintOpts(); paintPlay(); toast('这一章结束了，晚安'); return; }
      if (S.auto && cur.ci + 1 < CH.length) { load(cur.ci + 1, 'story', 0, true); return; }
      if (cur.ci + 1 >= CH.length) toast('مبروك · 这一季全部听完了', 5000);
      paintPlay();
    } else {
      if (loopAll) { load((cur.ci + 1) % CH.length, 'words', 0, true); return; }
      paintPlay(); markWord(null);
    }
  }

  /* ------------------------------------------------------------ painting */
  function paintStatic() {
    var c = CH[cur.ci];
    $('pKicker').textContent = (cur.mode === 'words' ? '词卡 · ' : '') + '第 ' + c.n + ' 章 · ' + c.zh;
    $('pTitle').textContent = c.title;
    $('miniT').textContent = c.title; $('sheetBody').innerHTML = ''; sheetBuilt = false;
    paintOpts(); paintPlay();
  }
  function paintPlay() {
    var on = !au.paused && !au.ended;
    $('playBtn').textContent = on ? '❚❚' : '▶'; $('playBtn').classList.toggle('playing', on);
    $('miniIc').textContent = on ? '❚❚' : '▶';
    if ('mediaSession' in navigator) navigator.mediaSession.playbackState = on ? 'playing' : 'paused';
  }
  function paintOpts() {
    $('rateBtn').textContent = '语速 ' + S.rate.toFixed(S.rate === 1 ? 1 : 2).replace(/0$/, '') + '×'; $('rateBtn').classList.toggle('on', S.rate !== 1);
    $('autoBtn').textContent = '连播 ' + (S.auto ? '开' : '关'); $('autoBtn').classList.toggle('on', S.auto);
    $('sleepBtn').textContent = '定时 ' + (sleepMode === 0 ? '关' : sleepMode === -1 ? '本章末' : sleepMode + ' 分'); $('sleepBtn').classList.toggle('on', sleepMode !== 0);
  }
  function paintCue() {
    var st = $('stage'), q = cur.cues[cur.idx], c = CH[cur.ci];
    st.className = 'stage';
    var who = '', ar = '', tl = '', zh = '', en = '';
    if (!q) { who = 'Hala'; en = c.blurb; zh = c.zhblurb; st.classList.add('h'); }
    else if (q.k === 'h') { who = 'Hala'; en = q.x; st.classList.add('h'); }
    else if (q.k === 'a') {
      var v = D.voices[q.v] || {}; who = v.name || '';
      ar = q.ar; tl = q.tl; st.classList.add('a');
      if (q.r) { zh = '🔒 ' + q.zh; en = ''; } else { zh = q.zh; en = q.en; }
    } else if (q.k === 'y') {
      st.classList.add('y');
      if (q.key && LEX[q.key]) { zh = LEX[q.key][3]; en = LEX[q.key][2]; }
    }
    $('who').textContent = who;
    var la = $('lineAr'); la.textContent = ar; la.classList.toggle('long', ar.length > 22); la.style.display = ar ? '' : 'none';
    $('lineTl').textContent = tl; $('lineTl').style.display = tl ? '' : 'none';
    var lh = (q && q.k === 'a' && !q.r) ? lettersHtml(q.ar) : ''; $('lineLt').innerHTML = lh; $('lineLt').style.display = lh ? '' : 'none';
    $('lineZh').textContent = zh; $('lineZh').style.display = zh ? '' : 'none';
    $('lineEn').textContent = en; $('lineEn').style.display = en ? '' : 'none';
    $('miniS').textContent = q && q.k === 'a' ? q.ar + '  ' + q.zh : (q && q.k === 'y' ? '轮到你' : '第 ' + c.n + ' 章 · ' + c.zh);
    if (sheetBuilt) { var old = document.querySelector('.tr.cur'); if (old) old.classList.remove('cur'); var el = document.querySelector('.tr[data-i="' + cur.idx + '"]'); if (el) { el.classList.add('cur'); if ($('sheet').classList.contains('on')) el.scrollIntoView({ block: 'center' }); } }
    mediaMeta(q);
  }
  function mediaMeta(q) {
    if (!('mediaSession' in navigator) || cur.ci < 0) return;
    var c = CH[cur.ci], title = c.n + '. ' + c.title, artist = 'Hala · Rihla Saeeda';
    if (q && q.k === 'a') { title = q.ar + ' · ' + (q.r ? '…' : q.zh); artist = q.tl; }
    else if (q && q.k === 'y') { title = '轮到你 · Your turn'; artist = q.key && LEX[q.key] ? LEX[q.key][3] : c.title; }
    try { navigator.mediaSession.metadata = new MediaMetadata({ title: title, artist: artist, album: 'Rihla Saeeda 2 · ' + c.title, artwork: [{ src: 'icons/icon-512.png', sizes: '512x512', type: 'image/png' }] }); } catch (e) {}
  }

  /* ------------------------------------------------------------ controls */
  function seekTo(t) { t = Math.max(0, Math.min(t, (cur.track ? cur.track.dur : 0) - 0.2)); if (au.readyState > 0) { try { au.currentTime = t; } catch (e) {} } else pendingSeek = t; onTime(true); }
  function jumpCue(d) {
    if (cur.ci < 0) return; var a = cur.cues, i = cur.idx, t = au.currentTime || 0;
    if (d < 0) { if (i >= 0 && t - a[i].a > 1.6) return seekTo(a[i].a); i = Math.max(0, i - 1); }
    else i = Math.min(a.length - 1, i + 1);
    wordStop = null; seekTo(a[Math.max(0, i)].a);
  }
  $('playBtn').onclick = function () { if (cur.ci < 0) return openChapter(S.ch); au.paused ? play() : pause(); };
  $('prevCue').onclick = function () { jumpCue(-1); }; $('nextCue').onclick = function () { jumpCue(1); };
  $('repBtn').onclick = function () { var q = cur.cues[cur.idx]; if (q) { seekTo(q.a); if (au.paused) play(); } };
  $('rateBtn').onclick = function () { S.rate = RATES[(RATES.indexOf(S.rate) + 1) % RATES.length] || 1; au.playbackRate = S.rate; save(); paintOpts(); };
  $('autoBtn').onclick = function () { S.auto = !S.auto; save(); paintOpts(); };
  $('sleepBtn').onclick = function () { sleepMode = SLEEPS[(SLEEPS.indexOf(sleepMode) + 1) % SLEEPS.length]; sleepAt = sleepMode > 0 ? Date.now() + sleepMode * 60000 : 0; paintOpts(); };
  var seeking = false, sk = $('seek');
  sk.addEventListener('input', function () { seeking = true; $('tCur').textContent = fmt(sk.value / 1000 * (cur.track ? cur.track.dur : 0)); });
  sk.addEventListener('change', function () { seeking = false; wordStop = null; seekTo(sk.value / 1000 * (cur.track ? cur.track.dur : 0)); });
  if ('mediaSession' in navigator) {
    var ms = navigator.mediaSession, h = function (n, f) { try { ms.setActionHandler(n, f); } catch (e) {} };
    h('play', play); h('pause', pause); h('previoustrack', function () { jumpCue(-1); }); h('nexttrack', function () { jumpCue(1); });
    h('seekbackward', function () { seekTo((au.currentTime || 0) - 10); }); h('seekforward', function () { seekTo((au.currentTime || 0) + 10); });
    h('seekto', function (e) { if (e && e.seekTime != null) seekTo(e.seekTime); });
  }

  /* ------------------------------------------------------------ player sheet / views */
  function showPlayer(on) { $('player').classList.toggle('on', on); $('player').setAttribute('aria-hidden', on ? 'false' : 'true'); $('mini').classList.toggle('on', !on && cur.ci >= 0); if (!on) $('sheet').classList.remove('on'); }
  $('pClose').onclick = function () { showPlayer(false); renderHome(); };
  $('mini').onclick = function (e) { showPlayer(true); };
  $('miniIc').onclick = function (e) { e.stopPropagation(); au.paused ? play() : pause(); };
  var sheetBuilt = false;
  function buildSheet() {
    var h = '';
    cur.cues.forEach(function (q, i) {
      if (q.k === 'h') h += '<button class="tr" data-i="' + i + '">' + esc(q.x) + '</button>';
      else if (q.k === 'a') h += '<button class="tr a" data-i="' + i + '"><span class="ar" lang="ar" dir="rtl">' + esc(q.ar) + '</span><span class="tl">' + esc(q.tl) + '</span><span>' + esc(q.r ? '🔒 ' + q.zh : q.zh) + '</span></button>';
      else h += '<button class="tr y" data-i="' + i + '">· 轮到你 ·</button>';
    });
    $('sheetBody').innerHTML = h; sheetBuilt = true;
    Array.prototype.forEach.call(document.querySelectorAll('.tr'), function (b) { b.onclick = function () { wordStop = null; seekTo(cur.cues[+b.dataset.i].a); if (au.paused) play(); }; });
  }
  $('pList').onclick = function () { if (!sheetBuilt) buildSheet(); $('sheet').classList.add('on'); var el = document.querySelector('.tr[data-i="' + cur.idx + '"]'); if (el) { el.classList.add('cur'); el.scrollIntoView({ block: 'center' }); } };
  $('sheetClose').onclick = function () { $('sheet').classList.remove('on'); };
  Array.prototype.forEach.call(document.querySelectorAll('.tabs button'), function (b) {
    b.onclick = function () {
      Array.prototype.forEach.call(document.querySelectorAll('.tabs button'), function (x) { x.classList.toggle('on', x === b); });
      Array.prototype.forEach.call(document.querySelectorAll('.view'), function (v) { v.classList.toggle('on', v.id === 'v-' + b.dataset.v); });
      window.scrollTo(0, 0);
      if (b.dataset.v === 'home') renderHome(); if (b.dataset.v === 'about') storeInfo();
    };
  });

  /* ------------------------------------------------------------ words */
  function renderWords() {
    var h = '';
    CH.forEach(function (c, ci) {
      if (!c.new.length) return;
      h += '<div class="wgroup"><h3><span>' + c.n + '. ' + esc(c.title) + '</span><small>' + mins(c.words.dur).replace(' 分钟', ' 分') + '</small></h3><p class="sub">' + esc(c.zh) + '</p>';
      c.new.forEach(function (k) {
        var x = LEX[k]; if (!x) return;
        h += '<button class="w" data-ci="' + ci + '" data-k="' + k + '"><span class="zh">' + esc(x[3]) + (D.ear.indexOf(k) >= 0 ? '<span class="ear">只听</span>' : '') + '</span><span class="ar" lang="ar" dir="rtl">' + esc(x[0]) + '</span><span class="tl">' + esc(x[1]) + '</span><span class="en">' + esc(x[2]) + '</span><span class="wl" lang="ar" dir="rtl">' + lettersHtml(x[0]) + '</span></button>';
      });
      h += '</div>';
    });
    $('wordsList').innerHTML = h;
    Array.prototype.forEach.call(document.querySelectorAll('.w'), function (b) {
      b.onclick = function () {
        var ci = +b.dataset.ci, sp = CH[ci].wspans[b.dataset.k]; if (!sp) return;
        loopAll = false; persistPos(true);
        if (cur.ci === ci && cur.mode === 'words' && au.src) seekTo(sp[0]); else load(ci, 'words', sp[0], false);
        wordStop = sp[1]; markWord(b); play(); $('mini').classList.add('on');
      };
    });
  }
  function markWord(b) { var o = document.querySelector('.w.playing'); if (o) o.classList.remove('playing'); if (b) b.classList.add('playing'); }
  $('loopAllBtn').onclick = function () { loopAll = true; wordStop = null; persistPos(true); load(cur.mode === 'words' && cur.ci >= 0 ? cur.ci : 0, 'words', 0, true); showPlayer(true); toast('全部词汇循环播放中'); };

  /* ------------------------------------------------------------ offline */
  var canCache = 'caches' in window && (location.protocol === 'https:' || location.hostname === 'localhost' || location.hostname === '127.0.0.1');
  function allTracks() { var a = []; CH.forEach(function (c) { a.push(c.story); a.push(c.words); }); return a; }
  function cachedUrls() { if (!canCache) return Promise.resolve({}); return caches.open(AUDIO_CACHE).then(function (c) { return c.keys(); }).then(function (ks) { var m = {}; ks.forEach(function (r) { m[r.url] = 1; }); return m; }); }
  var busy = false;
  function refreshOffline() {
    if (!canCache) { $('dlCard').style.display = 'none'; $('offchip').textContent = '在线版'; return Promise.resolve(); }
    return cachedUrls().then(function (m) {
      var tr = allTracks(), have = 0, bytes = 0, total = 0;
      tr.forEach(function (t) { total += t.bytes; if (m[absUrl(t)]) { have++; bytes += t.bytes; } });
      CH.forEach(function (c, i) { var el = document.querySelector('[data-dl="' + i + '"]'); if (el) el.textContent = m[absUrl(c.story)] ? '已下载' : ''; });
      var all = have === tr.length, chip = $('offchip');
      chip.textContent = all ? '✓ 已离线可用' : (have ? '已下载 ' + Math.round(bytes / total * 100) + '%' : '尚未下载'); chip.classList.toggle('ok', all);
      if (!busy) {
        $('dlTitle').textContent = all ? '全部内容已在这台设备上' : '下载到手机，飞机上也能听';
        $('dlSub').textContent = all ? '共 ' + (total / 1048576).toFixed(0) + ' MB · 没有网络也能用' : '共 ' + (total / 1048576).toFixed(0) + ' MB，建议连 Wi-Fi' + (have ? ' · 已有 ' + (bytes / 1048576).toFixed(0) + ' MB' : '');
        $('dlBtn').style.display = all ? 'none' : ''; $('dlBtn').textContent = have ? '继续下载' : '全部下载';
      }
      return { all: all, have: have, total: total, bytes: bytes };
    }).catch(function () {});
  }
  function fetchWithProgress(url, onBytes) {
    return fetch(url, { cache: 'no-store' }).then(function (res) {
      if (!res.ok) throw new Error('HTTP ' + res.status);
      var type = res.headers.get('Content-Type') || 'audio/mp4';
      if (!res.body || !res.body.getReader) return res.blob().then(function (b) { onBytes(b.size); return { blob: b, type: type }; });
      var reader = res.body.getReader(), chunks = [];
      function pump() { return reader.read().then(function (r) { if (r.done) return; chunks.push(r.value); onBytes(r.value.length); return pump(); }); }
      return pump().then(function () { return { blob: new Blob(chunks, { type: type }), type: type }; });
    });
  }
  function downloadAll() {
    if (busy || !canCache) return; busy = true;
    var card = $('dlCard'), btn = $('dlBtn'); card.classList.add('busy'); btn.disabled = true;
    if (navigator.storage && navigator.storage.persist) { try { navigator.storage.persist(); } catch (e) {} }
    var tr = allTracks(), total = tr.reduce(function (a, t) { return a + t.bytes; }, 0), got = 0, failed = 0;
    caches.open(AUDIO_CACHE).then(function (cache) {
      return cachedUrls().then(function (m) {
        var valid = {}; tr.forEach(function (t) { valid[absUrl(t)] = 1; });
        var chain = Promise.all(Object.keys(m).filter(function (u) { return !valid[u]; }).map(function (u) { return cache.delete(u); }));
        tr.forEach(function (t, i) {
          chain = chain.then(function () {
            var u = absUrl(t);
            if (m[u]) { got += t.bytes; return; }
            var before = got;
            $('dlTitle').textContent = '正在下载 ' + (i + 1) + ' / ' + tr.length;
            return fetchWithProgress(u, function (n) { got += n; $('dlFill').style.width = Math.min(100, got / total * 100) + '%'; $('dlSub').textContent = (got / 1048576).toFixed(1) + ' / ' + (total / 1048576).toFixed(0) + ' MB'; })
              .then(function (r) { return cache.put(u, new Response(r.blob, { headers: { 'Content-Type': r.type, 'Content-Length': String(r.blob.size) } })); })
              .catch(function () { failed++; got = before; });
          });
        });
        return chain;
      });
    }).then(function () {
      busy = false; card.classList.remove('busy'); btn.disabled = false; $('dlFill').style.width = '0';
      refreshOffline().then(function (st) { if (st && st.all) toast('✓ 全部下载完成。现在可以开飞行模式了', 5000); else toast(failed ? '有 ' + failed + ' 个文件没下完，联网后再点一次' : '下载未完成'); });
    }).catch(function () { busy = false; card.classList.remove('busy'); btn.disabled = false; toast('下载出错，请重试'); });
  }
  $('dlBtn').onclick = downloadAll;
  $('clearBtn').onclick = function () { if (!canCache) return; if (!confirm('清除已下载的音频？之后需要联网重新下载。')) return; caches.delete(AUDIO_CACHE).then(function () { toast('已清除'); refreshOffline(); storeInfo(); }); };
  $('resetBtn').onclick = function () { if (!confirm('把十二章的进度清零，从第 1 章重新开始？')) return; S.pos = {}; S.done = {}; S.ch = 0; save(); renderHome(); toast('进度已重置'); };
  function storeInfo() {
    if (navigator.storage && navigator.storage.estimate) navigator.storage.estimate().then(function (e) { $('storeInfo').textContent = '已用 ' + ((e.usage || 0) / 1048576).toFixed(0) + ' MB'; }).catch(function () {});
    else $('storeInfo').textContent = canCache ? '音频保存在浏览器缓存里' : '当前是在线版';
  }
  if ('serviceWorker' in navigator && canCache) {
    navigator.serviceWorker.register('sw.js').catch(function () {});
  }
  window.addEventListener('online', refreshOffline); window.addEventListener('offline', refreshOffline);
  document.addEventListener('visibilitychange', function () { if (document.hidden) persistPos(true); });
  window.addEventListener('pagehide', function () { persistPos(true); });

  /* ------------------------------------------------------------ boot */
  applyTheme(); renderHome(); renderWords();
  $('ver').textContent = 'Rihla Saeeda · 第二季 ' + D.version + ' · ' + D.built;
  if (S.ch >= CH.length) S.ch = 0;
  window.RihlaDebug = { state: function () { return { cur: cur, S: S, t: au.currentTime, paused: au.paused }; }, load: load, seekTo: seekTo };
})();
