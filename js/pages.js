// Anantaboga Creative Studio: the extra pages (work/, work/<film>/, our-team/).
// Header, menu and clock as on the homepage; the film filter; the click-to-play film; a gentle reveal.
(() => {
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Header turns solid once the page is scrolled
  const head = document.querySelector('.site-head');
  const onScroll = () => head.classList.toggle('is-solid', window.scrollY > 40);
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });

  // Mobile menu
  const menuBtn = document.querySelector('.menu-btn');
  const nav = document.getElementById('nav');
  const setMenu = open => {
    menuBtn.setAttribute('aria-expanded', String(open));
    menuBtn.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    nav.classList.toggle('is-open', open);
    head.classList.toggle('menu-open', open);
    scrim.classList.toggle('is-on', open);
  };
  // Everything behind the open phone menu is dimmed and blurred by a layer under the header;
  // tapping it closes the menu
  const scrim = document.createElement('div');
  scrim.className = 'menu-scrim';
  scrim.setAttribute('aria-hidden', 'true');
  document.body.append(scrim);
  scrim.addEventListener('click', () => setMenu(false));
  menuBtn.addEventListener('click', () => setMenu(menuBtn.getAttribute('aria-expanded') !== 'true'));
  nav.addEventListener('click', e => { if (e.target.closest('a')) setMenu(false); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') setMenu(false); });

  // Local time in Kota Batu
  const clocks = document.querySelectorAll('[data-clock]');
  if (clocks.length) {
    const tick = () => {
      const t = new Date().toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit', timeZone: 'Asia/Jakarta' });
      clocks.forEach(c => { c.textContent = t; });
    };
    tick(); setInterval(tick, 15000);
  }

  // Contact: the project form. GitHub Pages has no server, so a valid form opens the visitor's
  // email app with the inquiry written out, addressed to the studio.
  const form = document.getElementById('project-form');
  if (form) {
    const status = form.querySelector('.cp-status');
    // Packages: choosing one shows its add-ons. "Book Photo" etc. on the homepage arrive as
    // ?package=photo, with that package already chosen.
    const picks = [...form.querySelectorAll('input[name="package"]')];
    const extras = [...form.querySelectorAll('.pkg-extras')];
    const showExtras = () => {
      const on = picks.find(r => r.checked)?.value;
      extras.forEach(x => {
        const show = x.dataset.for === on;
        x.hidden = !show;
        if (!show) x.querySelectorAll('input').forEach(i => { i.checked = false; });
      });
    };
    picks.forEach(r => r.addEventListener('change', showExtras));
    const q = new URLSearchParams(location.search);
    const wantedPkg = q.get('package');
    if (wantedPkg) picks.forEach(r => { if (r.value === wantedPkg) r.checked = true; });
    showExtras();
    const wanted = q.get('service');
    if (wanted) form.querySelectorAll('input[name="service"]').forEach(b => { if (b.value === wanted) b.checked = true; });
    const TO = 'anantabogacreativestudio@gmail.com';
    form.addEventListener('input', e => e.target.closest('.field, .cp-agree')?.classList.remove('is-bad'));
    form.addEventListener('submit', e => {
      e.preventDefault();
      const bad = [...form.querySelectorAll('[required]')].filter(el => !el.checkValidity());
      form.querySelectorAll('.is-bad').forEach(el => el.classList.remove('is-bad'));
      if (bad.length) {
        bad.forEach(el => el.closest('.field, .cp-agree')?.classList.add('is-bad'));
        status.textContent = bad.some(el => el.name === 'agree') && bad.length === 1
          ? 'Please tick the box so we can reply to you.'
          : 'Please fill in the highlighted fields.';
        status.dataset.tone = 'bad';
        bad[0].focus();
        return;
      }
      const f = new FormData(form);
      const name = [f.get('first'), f.get('last')].filter(Boolean).join(' ');
      const services = f.getAll('service');
      const pick = picks.find(r => r.checked);
      const pkgLine = pick && (pick.dataset.price ? `${pick.dataset.name} (${pick.dataset.price})` : pick.dataset.name);
      const extrasPicked = f.getAll('extra');
      const lines = [
        `Name: ${name}`,
        `Email: ${f.get('email')}`,
        f.get('phone') && `WhatsApp / phone: ${f.get('phone')}`,
        f.get('org') && `Organisation: ${f.get('org')}`,
        pkgLine && `Package: ${pkgLine}`,
        extrasPicked.length && `Add-ons: ${extrasPicked.join(', ')}`,
        services.length && `Looking for: ${services.join(', ')}`,
        f.get('date') && `Date: ${f.get('date')}`,
        f.get('place') && `Where: ${f.get('place')}`,
        '',
        f.get('message'),
      ].filter(l => typeof l === 'string'); // drops the optional lines left empty
      const subject = `Project inquiry from ${name}${pick && pick.value !== 'custom' ? ' (' + pick.dataset.name + ' package)' : services.length ? ' (' + services.join(', ') + ')' : ''}`;
      window.location.href = `mailto:${TO}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(lines.join('\n'))}`;
      status.dataset.tone = 'ok';
      status.innerHTML = `Your email app should open with the message ready to send. Nothing opened? Write to <a href="mailto:${TO}">${TO}</a>.`;
    });
  }

  // In-page links (#top, #main) scroll without leaving #… in the address bar
  document.addEventListener('click', e => {
    const a = e.target.closest('a[href^="#"]');
    if (!a || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey) return;
    const id = a.getAttribute('href').slice(1);
    const target = id === 'top' ? null : document.getElementById(id);
    if (id !== 'top' && !target) return;
    e.preventDefault();
    window.scrollTo({ top: target ? target.getBoundingClientRect().top + window.scrollY : 0, behavior: reduce ? 'auto' : 'smooth' });
    if (target) { target.setAttribute('tabindex', '-1'); target.focus({ preventScroll: true }); }
  });

  // Work index: filter by kind; ?type=event (from a film page's "See them all") opens on that kind
  const filterBtns = [...document.querySelectorAll('.filters button')];
  if (filterBtns.length) {
    const cards = [...document.querySelectorAll('.wk-grid .wk')];
    const shown = document.querySelector('[data-shown]');
    const apply = (type, push) => {
      const btn = filterBtns.find(b => b.dataset.filter === type) || filterBtns[0];
      type = btn.dataset.filter;
      filterBtns.forEach(b => b.setAttribute('aria-pressed', String(b === btn)));
      let n = 0;
      cards.forEach(c => {
        const on = type === 'all' || c.dataset.type === type;
        c.hidden = !on;
        if (on) { n++; c.classList.remove('is-in'); void c.offsetWidth; c.classList.add('is-in'); }
      });
      if (shown) shown.textContent = n;
      if (push) history.replaceState(null, '', type === 'all' ? location.pathname : '?type=' + type);
    };
    filterBtns.forEach(b => b.addEventListener('click', () => apply(b.dataset.filter, true)));
    const q = new URLSearchParams(location.search).get('type');
    if (q) apply(q, false);
  }

  // Team page: the crew stand in a row. Pressing one moves the camera in on them (the row is scaled
  // and shifted so they fill the left of the stage) and their details slide in on the right.
  const stage = document.querySelector('[data-crew]');
  if (stage) {
    stage.classList.add('is-ready');
    const lineup = stage.querySelector('.lineup');
    const figs = [...stage.querySelectorAll('.fig')];
    const whos = [...stage.querySelectorAll('.who')];
    let cur = -1;
    const place = () => {
      if (cur < 0) { lineup.style.transform = ''; return; }
      const b = figs[cur].querySelector('button');
      const W = stage.clientWidth, H = stage.clientHeight, narrow = window.innerWidth <= 760;
      // Where this person stands in the row when nothing is zoomed: take the zoom off for an instant
      // (no transition), measure, and put it back, so the slide below starts from where it was.
      const was = lineup.style.transform;
      lineup.style.transition = 'none';
      lineup.style.transform = 'none';
      const L = lineup.getBoundingClientRect(), r = b.getBoundingClientRect();
      lineup.style.transform = was;
      void lineup.offsetWidth;
      lineup.style.transition = '';
      const bx = r.left - L.left, by = r.top - L.top, bw = r.width, bh = r.height;
      // wide screens: head to knees fill the stage, on the left third; phones: the whole figure above the details sheet
      const s = narrow ? (H * 0.5) / bh : (H * 1.45) / bh;
      const cx = narrow ? W / 2 : W * 0.27, top = H * 0.03;
      const tx = cx - lineup.offsetLeft - s * (bx + bw / 2);
      const ty = top - lineup.offsetTop - s * by;
      lineup.style.transform = `translate(${tx.toFixed(1)}px, ${ty.toFixed(1)}px) scale(${s.toFixed(3)})`;
    };
    const open = (i, quiet) => {
      cur = (i + figs.length) % figs.length;
      stage.classList.add('is-zoomed');
      figs.forEach((f, k) => { f.classList.toggle('is-on', k === cur); f.querySelector('button').setAttribute('aria-expanded', String(k === cur)); });
      whos.forEach((w, k) => w.classList.toggle('is-on', k === cur));
      place();
      history.replaceState(null, '', '#' + figs[cur].dataset.slug);
      if (!quiet) whos[cur].querySelector('.who-name').setAttribute('tabindex', '-1');
      if (!quiet) setTimeout(() => whos[cur].querySelector('.who-name').focus({ preventScroll: true }), 600);
    };
    const close = () => {
      const was = cur;
      cur = -1;
      stage.classList.remove('is-zoomed');
      figs.forEach(f => { f.classList.remove('is-on'); f.querySelector('button').setAttribute('aria-expanded', 'false'); });
      place();
      history.replaceState(null, '', location.pathname);
      if (was >= 0) figs[was].querySelector('button').focus({ preventScroll: true });
    };
    figs.forEach((f, i) => f.querySelector('button').addEventListener('click', () => {
      if (cur >= 0) return;               // zoomed in: only the arrows move to someone else
      if (stage.getBoundingClientRect().top < -40 || stage.getBoundingClientRect().bottom > window.innerHeight + 40) stage.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'end' });
      open(i);
    }));
    stage.querySelectorAll('.crew-nav').forEach(b => b.addEventListener('click', () => open(cur + Number(b.dataset.step))));
    stage.querySelector('.crew-close').addEventListener('click', close);
    document.addEventListener('keydown', e => {
      if (cur < 0) return;
      if (e.key === 'Escape') close();
      if (e.key === 'ArrowRight') open(cur + 1);
      if (e.key === 'ArrowLeft') open(cur - 1);
    });
    // Swipe left or right on the stage to move to the next or previous person
    let sx = null, sy = null;
    stage.addEventListener('touchstart', e => { sx = e.touches[0].clientX; sy = e.touches[0].clientY; }, { passive: true });
    stage.addEventListener('touchend', e => {
      if (sx === null || cur < 0) return;
      const dx = e.changedTouches[0].clientX - sx, dy = e.changedTouches[0].clientY - sy;
      sx = null;
      if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.5) open(cur + (dx < 0 ? 1 : -1), true);
    }, { passive: true });
    window.addEventListener('resize', place);
    // our-team/#cak-ji (from the homepage) opens that person
    const start = figs.findIndex(f => '#' + f.dataset.slug === location.hash);
    if (start >= 0) {
      window.addEventListener('load', () => {
        stage.scrollIntoView({ block: 'end' });
        setTimeout(() => open(start, true), 350);
      });
    }
  }

  // Film page: the poster swaps for the Google Drive player when pressed
  const box = document.querySelector('.film-box');
  box?.querySelector('.film-poster').addEventListener('click', () => {
    const id = box.dataset.drive;
    const title = box.dataset.title.replace(/"/g, '&quot;');
    box.innerHTML = `<iframe src="https://drive.google.com/file/d/${id}/preview" title="${title}" allow="autoplay; fullscreen" allowfullscreen></iframe>`;
    box.classList.add('is-playing');
    box.querySelector('iframe').focus();
  });

  // Gentle reveal as blocks come into view
  if (!reduce && 'IntersectionObserver' in window) {
    const els = document.querySelectorAll('.page-title, .page-lede, .facts, .film-box, .detail-grid > div, .wk, .mate, .crew-card, .cuk li, .detail-pager a');
    const io = new IntersectionObserver(entries => entries.forEach(en => {
      if (en.isIntersecting) { en.target.classList.add('is-shown'); io.unobserve(en.target); }
    }), { rootMargin: '0px 0px -8% 0px' });
    els.forEach((el, i) => { el.classList.add('reveal'); el.style.transitionDelay = (el.matches('.wk, .mate') ? (i % 3) * 80 : 0) + 'ms'; io.observe(el); });
  }
})();
