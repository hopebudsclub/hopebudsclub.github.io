/* Hope Buds Club — script des pages d'événements (evenements/<nom>/index.html).
   1. Langue FR/EN et thème clair/sombre (mêmes choix que la page d'accueil, gardés dans le navigateur).
   2. Barre de navigation qui se fond dans la page au défilement.
   3. Apparition douce des blocs au défilement.
   4. Visionneuse plein écran : flèches, clavier (← → Échap), glisser du doigt sur téléphone.
   Aucune donnée n'est envoyée : ce script ne contacte aucun service. */
(() => {
  'use strict';
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const root = document.documentElement;
  const store = (k, v) => { try { localStorage.setItem(k, v); } catch (e) { /* navigation privée */ } };
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- 1. Langue ---------- */
  const T = {
    fr: { theme: ['Passer en mode sombre', 'Passer en mode clair'], lang: 'Switch to English', prev: 'Photo précédente', next: 'Photo suivante', close: 'Fermer', of: 'sur' },
    en: { theme: ['Switch to dark mode', 'Switch to light mode'], lang: 'Passer en français', prev: 'Previous photo', next: 'Next photo', close: 'Close', of: 'of' }
  };
  let lang = root.lang === 'fr' ? 'fr' : 'en';
  function applyLang(l) {
    lang = l === 'fr' ? 'fr' : 'en';
    root.lang = lang;
    $$('[data-alt-fr]').forEach(el => { el.alt = lang === 'fr' ? el.dataset.altFr : el.dataset.altEn; });
    $$('[data-aria-fr]').forEach(el => el.setAttribute('aria-label', lang === 'fr' ? el.dataset.ariaFr : el.dataset.ariaEn));
    $$('[data-lang-toggle]').forEach(b => {
      b.setAttribute('aria-label', T[lang].lang); b.title = T[lang].lang;
      $$('span', b).forEach(s => s.classList.toggle('on', s.dataset.l === lang));
    });
    syncTheme();
    if (lb && lb.open) show(cur, true);
  }

  /* ---------- Thème ---------- */
  const themeBtn = $('#themeBtn');
  function syncTheme() {
    const dark = root.getAttribute('data-theme') === 'dark';
    if (!themeBtn) return;
    themeBtn.dataset.mode = dark ? 'dark' : 'light';
    themeBtn.setAttribute('aria-label', T[lang].theme[dark ? 1 : 0]); themeBtn.title = T[lang].theme[dark ? 1 : 0];
  }
  if (themeBtn) themeBtn.addEventListener('click', () => {
    const next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    root.setAttribute('data-theme', next); store('hbc-theme', next); syncTheme();
  });
  $$('[data-lang-toggle]').forEach(b => b.addEventListener('click', () => { const l = lang === 'fr' ? 'en' : 'fr'; applyLang(l); store('hbc-lang', l); }));

  /* ---------- 2. Barre de navigation ---------- */
  const nav = $('.nav');
  const onScroll = () => nav && nav.classList.toggle('scrolled', scrollY > 40);
  addEventListener('scroll', onScroll, { passive: true }); onScroll();

  /* ---------- 3. Apparition au défilement ---------- */
  const rv = $$('.rv');
  $$('.gallery').forEach(g => $$('.ph', g).forEach((p, i) => p.style.setProperty('--i', String(i % 6))));
  if (reduce || !('IntersectionObserver' in window)) rv.forEach(el => el.classList.add('in'));
  else {
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px' });
    rv.forEach(el => io.observe(el));
  }

  /* ---------- 4. Visionneuse ---------- */
  const lb = $('#lb'), lbImg = $('#lbImg'), lbCap = $('#lbCap'), lbCount = $('#lbCount');
  const items = $$('a.ph');
  let cur = 0, opener = null;
  const capOf = a => { const img = $('img', a); return img ? img.alt : ''; };
  function show(i, instant) {
    cur = (i + items.length) % items.length;
    const a = items[cur];
    const set = () => {
      lbImg.src = a.getAttribute('href');
      lbImg.alt = capOf(a);
      lbImg.width = +a.dataset.w || 0; lbImg.height = +a.dataset.h || 0;
      lbCap.textContent = capOf(a);
      lbCount.textContent = (cur + 1) + ' ' + T[lang].of + ' ' + items.length;
      lbImg.classList.remove('out');
    };
    if (instant || reduce) set();
    else { lbImg.classList.add('out'); setTimeout(set, 160); }
    [cur - 1, cur + 1].forEach(j => { const n = items[(j + items.length) % items.length]; if (n) { const im = new Image(); im.src = n.getAttribute('href'); } });
    $('.lb-prev', lb).setAttribute('aria-label', T[lang].prev);
    $('.lb-next', lb).setAttribute('aria-label', T[lang].next);
    $('.lb-close', lb).setAttribute('aria-label', T[lang].close);
  }
  function open(i) {
    if (typeof lb.showModal !== 'function') { location.href = items[i].getAttribute('href'); return; }
    opener = items[i];
    show(i, true);
    lb.showModal(); root.classList.add('lb-open');
    $('.lb-close', lb).focus();
  }
  if (lb && items.length) {
    items.forEach((a, i) => a.addEventListener('click', e => { if (e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); open(i); }));
    $('.lb-prev', lb).addEventListener('click', () => show(cur - 1));
    $('.lb-next', lb).addEventListener('click', () => show(cur + 1));
    $('.lb-close', lb).addEventListener('click', () => lb.close());
    lb.addEventListener('close', () => { root.classList.remove('lb-open'); lbImg.removeAttribute('src'); if (opener) opener.focus(); });
    lb.addEventListener('keydown', e => {
      if (e.key === 'ArrowLeft') { e.preventDefault(); show(cur - 1); }
      else if (e.key === 'ArrowRight') { e.preventDefault(); show(cur + 1); }
    });
    // un clic sur le fond (hors photo et boutons) ferme la visionneuse
    lb.addEventListener('click', e => { if (e.target === lb || e.target.classList.contains('lb-stage')) lb.close(); });
    // glisser du doigt : gauche = suivante, droite = précédente
    let x0 = null, y0 = 0;
    const stage = $('.lb-stage', lb);
    stage.addEventListener('pointerdown', e => { x0 = e.clientX; y0 = e.clientY; });
    stage.addEventListener('pointerup', e => {
      if (x0 === null) return;
      const dx = e.clientX - x0, dy = e.clientY - y0; x0 = null;
      if (Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(dy)) show(cur + (dx < 0 ? 1 : -1));
    });
  }

  applyLang(lang);
  // Installable app: the site's service worker (offline reading), shared with the home page
  if ('serviceWorker' in navigator) addEventListener('load', () => { navigator.serviceWorker.register('../../sw.js').catch(() => {}); });

  const yr = $('#yr'); if (yr) yr.textContent = String(new Date().getFullYear());
})();
