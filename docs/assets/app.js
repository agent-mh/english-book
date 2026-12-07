(() => {
  'use strict';

  const BOOK = window.BOOK;
  const chapters = BOOK.chapters;
  const main = document.getElementById('main');
  const nav = document.getElementById('nav');
  const bar = document.getElementById('bar');
  const input = document.getElementById('q');

  // each chapter has its own page (data/pages.js); a chapter without one is shown at ./#/cN
  const PAGES = window.PAGES || {};
  const pageCh = document.body.dataset.ch || 'c1';
  const baseTitle = document.title;
  const urlOf = (id, anchor) => PAGES[id]
    ? PAGES[id] + (anchor ? '#' + anchor : '')
    : './#/' + id + (anchor ? '/' + anchor : '');
  const anchorHref = (id, anchor) => (id === pageCh && PAGES[id]) ? '#' + anchor : urlOf(id, anchor);

  const ICON = '<span class="ico-wrap"><svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9.5v5h3.5L12 18.5v-13L7.5 9.5H4z" fill="currentColor"/><path d="M15.5 9a4 4 0 0 1 0 6M18 6.5a8 8 0 0 1 0 11" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg></span>';
  const CHECK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>';

  const el = (tag, cls, text) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  };
  const HANGUL = /[가-힣]/;
  const LATIN = /[A-Za-z]/;

  /* ---------- saved settings ---------- */
  const store = {
    get(k, d) { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (_) { return d; } },
    set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (_) { /* private mode */ } }
  };
  const settings = Object.assign({ sound: true, hover: false, cover: false, hideKnown: false, rate: 0.9, voice: '' }, store.get('eng.settings', {}));
  const known = store.get('eng.known', {});
  const saveSettings = () => store.set('eng.settings', settings);
  const saveKnown = () => store.set('eng.known', known);

  /* ---------- notice ---------- */
  const noticeEl = document.getElementById('notice');
  let noticeTimer = 0;
  function notice(msg, ms) {
    noticeEl.textContent = msg;
    noticeEl.hidden = false;
    clearTimeout(noticeTimer);
    if (ms !== 0) noticeTimer = setTimeout(() => { noticeEl.hidden = true; }, ms || 7000);
  }
  noticeEl.addEventListener('click', () => { noticeEl.hidden = true; });

  /* ---------- speech ---------- */
  const synth = 'speechSynthesis' in window ? window.speechSynthesis : null;
  let voices = [];
  const voiceSel = document.getElementById('voice');
  const voiceWrap = document.getElementById('voiceWrap');

  function voiceRank(v) {
    let s = 0;
    if (/en[-_]US/i.test(v.lang)) s += 4;
    if (/natural|neural|online/i.test(v.name)) s += 3;
    if (/google us english|samantha|aria|jenny|guy|zira|allison/i.test(v.name)) s += 2;
    return s;
  }
  function pickVoice() {
    if (!voices.length) return null;
    return voices.find(v => v.name === settings.voice) ||
      voices.slice().sort((a, b) => voiceRank(b) - voiceRank(a))[0];
  }
  function refreshVoices() {
    if (!synth) return;
    voices = synth.getVoices().filter(v => /^en([-_]|$)/i.test(v.lang));
    voiceSel.replaceChildren();
    voices.slice().sort((a, b) => voiceRank(b) - voiceRank(a)).forEach(v => {
      const o = el('option', '', v.name.replace(/^Microsoft /, '') + ' (' + v.lang.replace('_', '-') + ')');
      o.value = v.name;
      voiceSel.append(o);
    });
    const cur = pickVoice();
    if (cur) voiceSel.value = cur.name;
    voiceWrap.hidden = voices.length < 2;
  }
  if (synth) {
    refreshVoices();
    synth.addEventListener('voiceschanged', refreshVoices);
    setTimeout(() => {
      if (!voices.length && settings.sound) notice('이 브라우저에는 영어 목소리가 없어서 소리가 나지 않을 수 있어요. Chrome이나 Edge로 열면 소리가 나요.', 10000);
    }, 2500);
  }

  const ACRONYMS = { UNICEF: 'Unicef', UNESCO: 'Unesco', NASA: 'Nasa', TOEIC: 'toe ick' };
  // turn a printed entry into text a speech engine reads naturally
  function prep(text) {
    return text
      .replace(/D\.C\./g, 'D C')
      .replace(/\(([^()\s]+)\)/g, ', $1')          // man(men) -> "man, men"
      .replace(/\([^)]*\)/g, '')                    // usage hints such as (has read) are not spoken
      .replace(/\s[-–—]\s/g, ', ')        // "good - bad" -> "good, bad"
      .replace(/[·/]/g, ', ')
      .replace(/~/g, '')
      .replace(/\b[A-Z]{2,6}\b/g, m => ACRONYMS[m] || m.split('').join(' '))
      .replace(/\s+/g, ' ')
      .trim();
  }

  let current = null;
  let hoverTimer = 0;
  function speak(text, node) {
    if (!settings.sound) return;
    if (!synth) { notice('이 브라우저는 음성 읽기를 지원하지 않아요. Chrome이나 Edge로 열어 보세요.'); return; }
    clearTimeout(hoverTimer);
    synth.cancel();
    if (current) current.classList.remove('playing');
    const u = new SpeechSynthesisUtterance(prep(text));
    const v = pickVoice();
    u.lang = 'en-US';
    if (v) { u.voice = v; u.lang = v.lang.replace('_', '-'); }
    u.rate = settings.rate;
    current = node || null;
    if (node) node.classList.add('playing');
    const done = () => {
      if (node) node.classList.remove('playing');
      if (current === node) current = null;
    };
    u.onend = done;
    u.onerror = e => {
      done();
      if (e && e.error === 'not-allowed') notice('브라우저가 소리를 막고 있어요. 페이지에서 아무 곳이나 한 번 누르면 마우스 올리기가 작동해요.');
    };
    setTimeout(() => synth.speak(u), 30);
  }

  /* ---------- building blocks ---------- */
  const idOf = (n, i) => n + '-' + i;

  function sayButton(text) {
    const b = el('button', 'say');
    b.type = 'button';
    b.dataset.say = text;
    b.setAttribute('aria-label', text + ' 발음 듣기');
    b.insertAdjacentHTML('beforeend', ICON);
    b.append(el('span', 'en', text));
    return b;
  }

  function markButton(id, word) {
    const m = el('button', 'mark');
    m.type = 'button';
    m.dataset.mark = id;
    m.setAttribute('aria-pressed', known[id] ? 'true' : 'false');
    m.setAttribute('aria-label', word + ' 아는 단어로 표시');
    m.title = '아는 단어로 표시';
    m.innerHTML = CHECK;
    return m;
  }

  function tile(item, id, kind) {
    const t = el('div', 'tile' + (kind ? ' ' + kind : '') + (known[id] ? ' known' : ''));
    t.id = 'w-' + id;
    t.append(sayButton(item.en));
    if (item.ko) t.append(el('span', 'ko', item.ko));
    t.append(markButton(id, item.en));
    return t;
  }

  function sentence(item, kind) {
    const row = el('div', 'sent' + (kind ? ' ' + kind : ''));
    row.append(sayButton(item.en));
    if (item.ko) row.append(el('span', 'ko', item.ko));
    return row;
  }

  function prose(text) {
    const p = el('p', 'prose');
    text.split(/\*\*(.+?)\*\*/g).forEach((part, i) => {
      if (!part) return;
      if (i % 2) p.append(el('strong', '', part));
      else p.append(document.createTextNode(part));
    });
    return p;
  }

  function table(rows) {
    const wrap = el('div', 'tbl');
    const tb = el('table');
    rows.forEach((r, ri) => {
      const tr = el('tr');
      r.forEach(cell => {
        const c = el(ri === 0 ? 'th' : 'td');
        const speakable = cell.split(' — ')[0].trim();
        if (ri > 0 && LATIN.test(speakable) && !HANGUL.test(speakable)) {
          c.append(sayButton(speakable));
          c.classList.add('en-cell');
          c.querySelector('.say').classList.add('mini');
        } else {
          c.textContent = cell;
        }
        // keep the Korean part of mixed cells ("English. — 한국어")
        if (c.classList.contains('en-cell') && speakable !== cell.trim()) {
          c.append(document.createTextNode(' ' + cell.slice(cell.indexOf(' — ')).trim()));
        }
        tr.append(c);
      });
      tb.append(tr);
    });
    wrap.append(tb);
    return wrap;
  }

  // a list of outside links, shown by name (only https addresses become links)
  function linkList(items) {
    const ul = el('ul', 'booklinks');
    items.forEach(it => {
      const li = el('li');
      if (/^https:\/\//.test(it.url || '')) {
        const a = el('a', '', it.text);
        a.href = it.url;
        a.target = '_blank';
        a.rel = 'noopener';
        li.append(a);
      } else {
        li.append(el('span', '', it.text));
      }
      if (it.note) li.append(el('span', 'booklinks-note', it.note));
      ul.append(li);
    });
    return ul;
  }

  /* ---------- chapter rendering ---------- */
  let currentId = '';
  const countOf = ch => {
    let total = 0, got = 0;
    ch.blocks.forEach(b => {
      if (b.t !== 'words') return;
      b.items.forEach((it, i) => { if (it.ko) { total++; if (known[idOf(b.n, i)]) got++; } });
    });
    return { total, got };
  };

  function renderChapter(ch) {
    currentId = ch.id;
    const frag = document.createDocumentFragment();
    const h1 = el('h1', '', ch.title);
    frag.append(h1);
    if (ch.part) frag.append(el('p', 'lede', ch.part));
    const c = countOf(ch);
    if (c.total) {
      const p = el('p', 'lede');
      p.id = 'progress';
      p.textContent = '단어 ' + c.total.toLocaleString('ko-KR') + '개 중 ' + c.got.toLocaleString('ko-KR') + '개를 알아요';
      frag.append(p);
    }
    const heads = ch.blocks.filter(b => b.t === 'h' && b.lv <= 3);
    if (heads.length >= 4) {
      const d = el('details', 'outline');
      d.append(el('summary', '', '이 장의 차례 (' + heads.length + ')'));
      const ul = el('ul');
      heads.forEach(h => {
        const li = el('li');
        const a = el('a', '', h.text);
        a.href = anchorHref(ch.id, 'h-' + h.n);
        li.append(a);
        ul.append(li);
      });
      d.append(ul);
      frag.append(d);
    }

    let lastHead = '';
    ch.blocks.forEach(b => {
      if (b.t === 'h') {
        if (b.text === ch.title) return;
        const lv = Math.min(4, Math.max(2, b.lv));
        const h = el('h' + lv, '', b.text);
        h.id = 'h-' + b.n;
        frag.append(h);
        lastHead = b.text;
      } else if (b.t === 'p') {
        frag.append(prose(b.text));
      } else if (b.t === 'words') {
        const kind = /^잘못된/.test(lastHead) ? 'wrong' : /^바른/.test(lastHead) ? 'right' : '';
        if (b.note) frag.append(el('p', 'note', '표시 방법: ' + b.note));
        const grid = el('div', 'tiles');
        b.items.forEach((it, i) => grid.append(tile(it, idOf(b.n, i), kind)));
        frag.append(grid);
      } else if (b.t === 'sent') {
        const kind = /^잘못된/.test(lastHead) ? 'wrong' : /^바른/.test(lastHead) ? 'right' : '';
        const list = el('div', 'sents');
        b.items.forEach(it => list.append(sentence(it, kind)));
        frag.append(list);
        if (b.ko_all) frag.append(el('p', 'sents-ko ko', b.ko_all));
      } else if (b.t === 'table') {
        frag.append(table(b.rows));
      } else if (b.t === 'links') {
        frag.append(linkList(b.items));
      }
    });

    const idx = chapters.indexOf(ch);
    const pager = el('div', 'pager');
    const prev = chapters[idx - 1], next = chapters[idx + 1];
    if (prev) { const a = el('a', '', '이전: ' + prev.title); a.href = urlOf(prev.id); pager.append(a); } else pager.append(el('span'));
    if (next) { const a = el('a', '', '다음: ' + next.title); a.href = urlOf(next.id); pager.append(a); }
    frag.append(pager);

    main.replaceChildren(frag);
    applyCover();
    document.title = ch.id === pageCh ? baseTitle : ch.title + ' - ' + BOOK.title;
    nav.querySelectorAll('a').forEach(a => {
      if (a.dataset.id === ch.id) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
    });
  }

  function buildNav() {
    nav.replaceChildren();
    let lastPart = null;
    chapters.forEach(ch => {
      if (ch.part !== lastPart && ch.part) nav.append(el('p', 'part', ch.part));
      lastPart = ch.part;
      const a = el('a', '', ch.title);
      a.href = urlOf(ch.id);
      a.dataset.id = ch.id;
      nav.append(a);
    });
  }

  /* ---------- cover tape (meaning hiding) ---------- */
  function applyCover() {
    document.body.classList.toggle('mute', !settings.sound);
    document.body.classList.toggle('cover', settings.cover);
    document.body.classList.toggle('hide-known', settings.hideKnown);
    if (!settings.cover) main.querySelectorAll('.ko.shown').forEach(k => k.classList.remove('shown'));
  }
  // the meaning that belongs to a word tile or sentence row (a group translation follows the whole sentence list)
  function meaningOf(row) {
    const own = row.querySelector('.ko');
    if (own) return own;
    const list = row.closest('.sents');
    const next = list && list.nextElementSibling;
    return next && next.classList.contains('sents-ko') ? next : null;
  }
  function toggleMeaning(row) {
    const k = row && settings.cover ? meaningOf(row) : null;
    if (k) k.classList.toggle('shown');
  }

  /* ---------- search ---------- */
  let index = null;
  function buildIndex() {
    index = [];
    chapters.forEach(ch => ch.blocks.forEach(b => {
      if (b.t !== 'words') return;
      b.items.forEach((it, i) => {
        if (!it.ko) return;
        index.push({ en: it.en, ko: it.ko, id: idOf(b.n, i), ch, enL: it.en.toLowerCase(), koL: it.ko });
      });
    }));
  }
  function search(q) {
    if (!index) buildIndex();
    const ql = q.trim().toLowerCase();
    const out = [];
    index.forEach(e => {
      let r = -1;
      if (e.enL === ql) r = 0;
      else if (e.enL.startsWith(ql)) r = 1;
      else if (e.enL.includes(ql)) r = 2;
      else if (e.koL.includes(ql)) r = 3;
      if (r >= 0) out.push([r, e]);
    });
    out.sort((a, b) => a[0] - b[0]);
    return out.map(x => x[1]);
  }
  function renderSearch(q) {
    const res = search(q);
    const frag = document.createDocumentFragment();
    frag.append(el('h1', '', '찾은 단어 ' + res.length.toLocaleString('ko-KR') + '개'));
    if (!res.length) {
      frag.append(el('p', 'empty', '‘' + q + '’에 맞는 단어가 없어요. 영어 철자의 앞부분이나 뜻의 일부로 다시 찾아 보세요.'));
    } else {
      const grid = el('div', 'tiles');
      res.slice(0, 120).forEach(e => {
        const t = tile({ en: e.en, ko: e.ko }, e.id, '');
        t.id = 'hit-' + e.id;
        const from = el('span', 'hit-from');
        const a = el('a', '', e.ch.title + '에서 보기');
        a.href = anchorHref(e.ch.id, 'w-' + e.id);
        from.append(a);
        t.insertBefore(from, t.querySelector('.mark'));
        grid.append(t);
      });
      frag.append(grid);
      if (res.length > 120) frag.append(el('p', 'empty', '처음 120개만 보여 드려요. 검색어를 더 길게 쓰면 줄어들어요.'));
    }
    main.replaceChildren(frag);
    applyCover();
    currentId = '';
  }

  /* ---------- routing ---------- */
  function route() {
    // old links look like #/c3 or #/c3/w-12-0; chapter pages use #h-… and #w-…
    const m = location.hash.match(/^#\/(c\d+)(?:\/([\w-]+))?$/);
    let ch = m && chapters.find(c => c.id === m[1]);
    let anchor = m ? m[2] : decodeURIComponent(location.hash.slice(1));
    if (ch && PAGES[ch.id]) {
      if (ch.id !== pageCh) { location.replace(urlOf(ch.id, anchor)); return; }
      history.replaceState(null, '', urlOf(ch.id, anchor));
    }
    if (!ch) ch = chapters.find(c => c.id === pageCh) || chapters[0];
    if (input.value) input.value = '';
    if (currentId !== ch.id) { renderChapter(ch); if (!anchor) window.scrollTo(0, 0); }
    document.body.classList.remove('nav-open');
    menuBtn.setAttribute('aria-expanded', 'false');
    const target = anchor && document.getElementById(anchor);
    if (target) {
      target.scrollIntoView({ block: anchor.startsWith('w-') ? 'center' : 'start' });
      if (anchor.startsWith('w-')) { target.classList.remove('flash'); void target.offsetWidth; target.classList.add('flash'); }
    } else {
      main.focus({ preventScroll: true });
    }
  }

  /* ---------- events ---------- */
  main.addEventListener('click', e => {
    const say = e.target.closest('[data-say]');
    if (say) { speak(say.dataset.say, say.closest('.tile, .sent, td') || say); return; }
    const mk = e.target.closest('[data-mark]');
    if (mk) {
      const id = mk.dataset.mark;
      if (known[id]) delete known[id]; else known[id] = 1;
      saveKnown();
      document.querySelectorAll('[data-mark="' + id + '"]').forEach(b => {
        b.setAttribute('aria-pressed', known[id] ? 'true' : 'false');
        b.closest('.tile').classList.toggle('known', !!known[id]);
      });
      const ch = chapters.find(c => c.id === currentId);
      const prog = document.getElementById('progress');
      if (ch && prog) {
        const c = countOf(ch);
        prog.textContent = '단어 ' + c.total.toLocaleString('ko-KR') + '개 중 ' + c.got.toLocaleString('ko-KR') + '개를 알아요';
      }
      return;
    }
    const ko = e.target.closest('.ko');
    if (ko && settings.cover) ko.classList.toggle('shown');
  });
  // with the cover on, nothing marks where a meaning was: double-click a word (or press V on it) to see it
  main.addEventListener('dblclick', e => {
    const row = e.target.closest('.tile, .sent');
    if (!row || !settings.cover || e.target.closest('[data-mark]')) return;
    toggleMeaning(row);
    const sel = window.getSelection();
    if (sel) sel.removeAllRanges();
  });
  main.addEventListener('keydown', e => {
    if ((e.key === 'v' || e.key === 'V') && settings.cover && !e.ctrlKey && !e.metaKey && !e.altKey) {
      const row = e.target.closest && e.target.closest('.tile, .sent');
      if (row) { e.preventDefault(); toggleMeaning(row); }
    }
  });
  main.addEventListener('mouseover', e => {
    if (!settings.hover || !settings.sound) return;
    const say = e.target.closest('[data-say]');
    if (!say || say.contains(e.relatedTarget)) return;
    clearTimeout(hoverTimer);
    hoverTimer = setTimeout(() => speak(say.dataset.say, say.closest('.tile, .sent, td') || say), 160);
  });
  main.addEventListener('mouseout', e => {
    const say = e.target.closest('[data-say]');
    if (say && !say.contains(e.relatedTarget)) clearTimeout(hoverTimer);
  });

  const tSound = document.getElementById('t-sound');
  const tHover = document.getElementById('t-hover');
  const tCover = document.getElementById('t-cover');
  const tKnown = document.getElementById('t-known');
  const rate = document.getElementById('rate');
  function syncTools() {
    tSound.setAttribute('aria-pressed', settings.sound);
    tHover.setAttribute('aria-pressed', settings.hover);
    tCover.setAttribute('aria-pressed', settings.cover);
    tKnown.setAttribute('aria-pressed', settings.hideKnown);
    rate.value = String(settings.rate);
    if (rate.value !== String(settings.rate)) rate.value = '0.9';
  }
  if (window.matchMedia('(hover: none)').matches) tHover.hidden = true;
  tSound.addEventListener('click', () => {
    settings.sound = !settings.sound; saveSettings(); syncTools(); applyCover();
    if (!settings.sound) {
      clearTimeout(hoverTimer);
      if (synth) synth.cancel();
      if (current) { current.classList.remove('playing'); current = null; }
      notice('소리를 껐어요. 단어를 눌러도 읽지 않아요. 다시 들으려면 "소리"를 켜세요.', 4000);
    }
  });
  tHover.addEventListener('click', () => {
    settings.hover = !settings.hover; saveSettings(); syncTools();
    if (settings.hover) notice('단어 위에 마우스를 올리면 바로 읽어 줘요.', 4000);
  });
  tCover.addEventListener('click', () => {
    settings.cover = !settings.cover; saveSettings(); syncTools(); applyCover();
    if (settings.cover) notice('뜻이 모두 사라졌어요. 단어나 문장을 두 번 누르면(키보드는 V) 그 뜻이 나타나요.', 6000);
  });
  tKnown.addEventListener('click', () => { settings.hideKnown = !settings.hideKnown; saveSettings(); syncTools(); applyCover(); });
  rate.addEventListener('change', () => { settings.rate = parseFloat(rate.value); saveSettings(); });
  voiceSel.addEventListener('change', () => { settings.voice = voiceSel.value; saveSettings(); });

  let searchTimer = 0;
  input.addEventListener('input', () => {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => {
      const q = input.value.trim();
      if (!q) { currentId = ''; route(); return; }
      renderSearch(q);
      document.title = '‘' + q + '’ 찾기 - ' + BOOK.title;
    }, 180);
  });
  input.addEventListener('keydown', e => {
    if (e.key === 'Escape') { input.value = ''; currentId = ''; route(); }
  });
  document.getElementById('searchForm').addEventListener('submit', e => e.preventDefault());
  document.addEventListener('keydown', e => {
    if (e.key === '/' && !/^(INPUT|SELECT|TEXTAREA)$/.test(document.activeElement.tagName)) { e.preventDefault(); input.focus(); }
  });

  const menuBtn = document.getElementById('menu');
  menuBtn.addEventListener('click', () => {
    const open = document.body.classList.toggle('nav-open');
    menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
  });
  document.getElementById('scrim').addEventListener('click', () => {
    document.body.classList.remove('nav-open');
    menuBtn.setAttribute('aria-expanded', 'false');
  });

  // keep sticky offsets in step with the real height of the top bar
  const setBarHeight = () => document.documentElement.style.setProperty('--bar-h', bar.offsetHeight + 'px');
  if ('ResizeObserver' in window) new ResizeObserver(setBarHeight).observe(bar);
  window.addEventListener('resize', setBarHeight);

  buildNav();
  syncTools();
  setBarHeight();
  window.addEventListener('hashchange', route);
  route();
})();
