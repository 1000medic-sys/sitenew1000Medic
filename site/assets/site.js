/* 1000Medic — comportamento do site (sem dependências) */
{
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.documentElement.classList.add('js');

  /* cabeçalho: sombra ao rolar */
  const hd = $('.hd');
  const onScroll = () => hd && hd.classList.toggle('is-scrolled', scrollY > 8);
  addEventListener('scroll', onScroll, { passive: true }); onScroll();

  /* menu Produtos (clique e teclado; hover no desktop) */
  for (const dd of $$('.dd')) {
    const btn = $('button', dd);
    let t;
    const set = (o) => { dd.classList.toggle('is-open', o); btn.setAttribute('aria-expanded', o); };
    btn.addEventListener('click', () => set(!dd.classList.contains('is-open')));
    dd.addEventListener('mouseenter', () => { clearTimeout(t); if (matchMedia('(hover:hover)').matches) set(true); });
    dd.addEventListener('mouseleave', () => { t = setTimeout(() => set(false), 160); });
    dd.addEventListener('keydown', (e) => { if (e.key === 'Escape') { set(false); btn.focus(); } });
    document.addEventListener('click', (e) => { if (!dd.contains(e.target)) set(false); });
  }

  /* menu mobile */
  const mnav = $('.mnav');
  const openers = $$('[data-menu-open]'), closers = $$('[data-menu-close]');
  const setMenu = (o) => {
    if (!mnav) return;
    mnav.classList.toggle('is-open', o);
    openers.forEach((b) => b.setAttribute('aria-expanded', o));
    document.body.style.overflow = o ? 'hidden' : '';
    if (o) { const f = $('a,button,summary', mnav); f && f.focus(); }
  };
  openers.forEach((b) => b.addEventListener('click', () => setMenu(true)));
  closers.forEach((b) => b.addEventListener('click', () => { setMenu(false); openers[0] && openers[0].focus(); }));
  mnav && mnav.addEventListener('keydown', (e) => { if (e.key === 'Escape') setMenu(false); });

  /* busca de produtos */
  const sBox = $('.search'), sIn = $('#q'), sRes = $('.search__res');
  const IDX = window.__IDX || [];
  const ROOT = document.documentElement.dataset.root || '';
  const norm = (s) => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  let active = -1;
  const render = () => {
    const q = norm(sIn.value.trim());
    const hits = q ? IDX.filter((p) => norm(p.n + ' ' + p.c + ' ' + p.b).includes(q)).slice(0, 8) : IDX.slice(0, 6);
    active = -1;
    sRes.innerHTML = hits.length
      ? hits.map((p) => `<a href="${esc(ROOT + p.u)}"><img src="${esc(ROOT + p.i)}" alt=""><span><b>${esc(p.n)}</b><small>${esc(p.c)} · ${esc(p.b)}</small></span></a>`).join('')
      : '<p class="search__empty">Nenhum produto com esse nome. Tente pela categoria, como “injetora” ou “contraste”.</p>';
  };
  const setSearch = (o) => {
    if (!sBox) return;
    sBox.classList.toggle('is-open', o);
    document.body.style.overflow = o ? 'hidden' : '';
    if (o) { sIn.value = ''; render(); setTimeout(() => sIn.focus(), 20); }
  };
  $$('[data-search-open]').forEach((b) => b.addEventListener('click', () => { setMenu(false); setSearch(true); }));
  sBox && sBox.addEventListener('click', (e) => { if (e.target === sBox) setSearch(false); });
  sIn && sIn.addEventListener('input', render);
  sBox && sBox.addEventListener('keydown', (e) => {
    const links = $$('a', sRes);
    if (e.key === 'Escape') setSearch(false);
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault(); if (!links.length) return;
      active = (active + (e.key === 'ArrowDown' ? 1 : -1) + links.length) % links.length;
      links.forEach((l, i) => l.classList.toggle('is-active', i === active));
      links[active].scrollIntoView({ block: 'nearest' });
    }
    if (e.key === 'Enter' && document.activeElement === sIn) { const l = links[Math.max(active, 0)]; if (l) l.click(); }
  });
  addEventListener('keydown', (e) => { if ((e.key === '/' || (e.key === 'k' && (e.ctrlKey || e.metaKey))) && !/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)) { e.preventDefault(); setSearch(true); } });

  /* galeria do produto */
  for (const g of $$('.gal')) {
    const track = $('.gal__track', g), slides = $$('.gal__slide', g), thumbs = $$('.gal__thumbs button', g);
    let cur = 0;
    const go = (i) => { cur = (i + slides.length) % slides.length; track.scrollTo({ left: slides[cur].offsetLeft, behavior: reduce ? 'auto' : 'smooth' }); mark(); };
    const mark = () => thumbs.forEach((t, i) => t.setAttribute('aria-current', i === cur));
    thumbs.forEach((t, i) => t.addEventListener('click', () => go(i)));
    $$('[data-gal]', g).forEach((b) => b.addEventListener('click', () => go(cur + (+b.dataset.gal))));
    g.addEventListener('keydown', (e) => { if (e.key === 'ArrowRight') go(cur + 1); if (e.key === 'ArrowLeft') go(cur - 1); });
    let st; track.addEventListener('scroll', () => { clearTimeout(st); st = setTimeout(() => { cur = Math.round(track.scrollLeft / track.clientWidth); mark(); }, 80); }, { passive: true });
  }

  /* subnavegação: marca a seção visível */
  const sub = $$('.subnav__in a[href^="#"]');
  if (sub.length) {
    const map = new Map(sub.map((a) => [a.getAttribute('href').slice(1), a]));
    const io = new IntersectionObserver((es) => {
      for (const e of es) if (e.isIntersecting) { sub.forEach((a) => a.classList.remove('is-on')); const a = map.get(e.target.id); a && a.classList.add('is-on'); }
    }, { rootMargin: '-40% 0px -55% 0px' });
    map.forEach((_, id) => { const el = document.getElementById(id); el && io.observe(el); });
  }

  /* linha do tempo: o ano ativo é o último cujo topo passou de 40% da altura da tela.
     Calculado pela posição na rolagem (e não por IntersectionObserver com rootMargin, que o navegador
     ignora quando o site roda dentro de um iframe de outro domínio, como no link do Claude). */
  const tl = $('.tl');
  if (tl) {
    const media = $('.tl__media', tl), pins = $$('.tl__media img', tl), year = $('.tl__year', tl), steps = $$('.tl__step', tl), bar = $$('.tl__bar a', tl);
    const dotsBox = $('.tl__dots', tl);
    let cur = -1, slides = [], slide = 0;
    const paint = () => {
      const want = slides[slide];
      let light = false;
      pins.forEach((p) => { const on = p.dataset.img === want; p.classList.toggle('is-on', on); if (on) light = p.dataset.light === '1'; });
      media.classList.toggle('is-light', light);
      media.classList.toggle('has-more', slides.length > 1);
      if (dotsBox) dotsBox.innerHTML = slides.length > 1 ? slides.map((_, k) => '<i' + (k === slide ? ' class="is-on"' : '') + '></i>').join('') : '';
    };
    const show = (i) => {
      if (i === cur || i < 0) return; cur = i;
      steps.forEach((s, k) => s.classList.toggle('is-on', k === i));
      bar.forEach((b, k) => { b.classList.toggle('is-on', k === i); if (k === i) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current'); });
      if (year) year.textContent = steps[i].dataset.year;
      slides = steps[i].dataset.img.split(' '); slide = 0; paint();
    };
    const go = (d) => { if (slides.length < 2) return; slide = (slide + d + slides.length) % slides.length; paint(); };
    /* home: a linha azul desce junto com a leitura até a bolinha do ano da vez */
    const stepsBox = $('.tl__steps', tl), draw = tl.classList.contains('tl--draw');
    const pick = () => {
      const line = innerHeight * 0.4; let i = 0;
      for (let k = 0; k < steps.length; k++) { if (steps[k].getBoundingClientRect().top <= line) i = k; else break; }
      show(i);
      if (draw) {
        const end = steps[steps.length - 1].offsetTop + 14;
        const h = reduce ? end : Math.max(0, Math.min(end, line - stepsBox.getBoundingClientRect().top));
        stepsBox.style.setProperty('--fill', h.toFixed(1) + 'px');
      }
    };
    addEventListener('scroll', pick, { passive: true });
    addEventListener('resize', pick);
    bar.forEach((b, k) => b.addEventListener('click', () => show(k)));
    $$('.tl__nav', tl).forEach((b) => b.addEventListener('click', () => go(+b.dataset.dir)));
    /* arrastar a foto para o lado (mouse ou toque) também troca */
    let x0 = null;
    media.addEventListener('pointerdown', (e) => { if (!e.target.closest('button')) x0 = e.clientX; });
    media.addEventListener('pointerup', (e) => { if (x0 === null) return; const dx = e.clientX - x0; x0 = null; if (Math.abs(dx) > 40) go(dx < 0 ? 1 : -1); });
    media.addEventListener('pointercancel', () => { x0 = null; });
    pick();
  }

  /* celular: carrossel deslizante dentro do ano (as bolinhas acompanham e levam à foto) */
  for (const rail of $$('.m--rail')) {
    const track = $('.m__track', rail), dots = $$('.m__dots button', rail), items = [...track.children];
    const upd = () => {
      const x = track.scrollLeft; let i = 0, best = Infinity;
      items.forEach((it, k) => { const d = Math.abs(it.offsetLeft - track.offsetLeft - x); if (d < best) { best = d; i = k; } });
      dots.forEach((d, k) => d.setAttribute('aria-current', k === i ? 'true' : 'false'));
    };
    track.addEventListener('scroll', upd, { passive: true });
    dots.forEach((d, k) => d.addEventListener('click', () => track.scrollTo({ left: items[k].offsetLeft - track.offsetLeft, behavior: reduce ? 'auto' : 'smooth' })));
    upd();
  }

  /* home: efeitos ligados à rolagem. Tudo é calculado pela posição na página (funciona também dentro do
     iframe do link do Claude) e cada efeito só liga quando cabe na tela. */
  const clamp01 = (v) => Math.min(1, Math.max(0, v));
  const fx = [], setups = [];

  /* frase: começa a acender quando o topo dela entra na tela (90% da altura) e termina
     quando o centro dela chega um pouco abaixo do meio da tela (55%), antes de ela sair */
  const say = $('.say');
  if (say && !reduce) {
    const box = $('.say__txt', say), ws = $$('.sw', say);
    let lit = -1;
    say.classList.add('is-live');
    fx.push(() => {
      const r = box.getBoundingClientRect(), vh = innerHeight;
      const n = Math.round(clamp01((vh * 0.9 - r.top) / (vh * 0.35 + r.height / 2)) * ws.length);
      if (n === lit) return;
      lit = n; ws.forEach((w, i) => w.classList.toggle('is-on', i < n));
    });
  }

  /* linha 1000Medic: no computador a seção fica presa e a fila de cartões anda de lado com a rolagem.
     Tela baixa (zoom no navegador, notebook pequeno): o título sobe e só os cartões ficam presos.
     Se nem assim couber, a fila vira uma faixa que se arrasta, com setas para quem usa mouse. */
  const hs = $('.hs');
  if (hs) {
    const pin = $('.hs__pin', hs), view = $('.hs__view', hs), track = $('.hs__track', hs), bar = $('.hs__prog i', hs);
    const prev = $('[data-hs="-1"]', hs), next = $('[data-hs="1"]', hs);
    /* com mouse a fila anda com a rolagem em qualquer largura (zoom alto deixa a janela estreita); no toque, arrasta com o dedo */
    const fine = matchMedia('(hover: hover) and (pointer: fine)').matches;
    let on = false, max = 0, top0 = 0;
    setups.push(() => {
      hs.classList.remove('is-pin', 'is-short', 'is-free'); hs.style.height = ''; pin.style.top = ''; track.style.transform = '';
      on = false; top0 = 0;
      if (!reduce && (innerWidth > 900 || (fine && innerWidth > 480))) {
        hs.classList.add('is-pin');
        max = track.offsetWidth - view.clientWidth;
        if (max > 0) {
          if (pin.scrollHeight <= pin.clientHeight + 2) on = true;
          else {
            hs.classList.add('is-short');
            /* presa pela base: o que fica visível embaixo do cabeçalho precisa caber os cartões inteiros */
            if (pin.offsetHeight - view.offsetTop <= innerHeight - (hd ? hd.offsetHeight : 0)) {
              on = true; top0 = Math.min(0, innerHeight - pin.offsetHeight); pin.style.top = top0 + 'px';
            }
          }
        }
        if (on) hs.style.height = pin.offsetHeight + max + 'px';
        else hs.classList.remove('is-pin', 'is-short');
      }
      if (!on) hs.classList.add('is-free');
    });
    const move = () => {
      let p, m = 0;
      if (on) {
        p = clamp01((top0 - hs.getBoundingClientRect().top) / max);
        track.style.transform = 'translate3d(' + (-p * max).toFixed(1) + 'px,0,0)';
      } else {
        m = view.scrollWidth - view.clientWidth;
        p = m > 0 ? view.scrollLeft / m : 0;
        if (prev) { prev.disabled = view.scrollLeft < 4; next.disabled = view.scrollLeft > m - 4; }
      }
      if (bar) bar.style.transform = 'scaleX(' + p.toFixed(4) + ')';
    };
    fx.push(move);
    view.addEventListener('scroll', () => { if (!on) move(); }, { passive: true });
    /* setas: um cartão por clique */
    hs.addEventListener('click', (e) => {
      const b = e.target.closest('[data-hs]');
      if (!b) return;
      const c = $('.hcard', track), d = +b.dataset.hs * (c ? c.offsetWidth + 16 : view.clientWidth * 0.8);
      if (on) scrollBy({ top: d, behavior: reduce ? 'auto' : 'smooth' });
      else view.scrollBy({ left: d, behavior: reduce ? 'auto' : 'smooth' });
    });
    /* faixa solta com mouse: arrastar os cartões para o lado (sem abrir o produto ao soltar) */
    if (fine) {
      let down = false, drag = false, sx = 0, sl = 0;
      view.addEventListener('pointerdown', (e) => {
        if (on || e.pointerType !== 'mouse' || e.button !== 0) return;
        down = true; drag = false; sx = e.clientX; sl = view.scrollLeft;
      });
      addEventListener('pointermove', (e) => {
        if (!down) return;
        const dx = e.clientX - sx;
        if (!drag && Math.abs(dx) > 6) { drag = true; hs.classList.add('is-drag'); }
        if (drag) view.scrollLeft = sl - dx;
      });
      addEventListener('pointerup', () => {
        if (!down) return;
        down = false;
        if (drag) { hs.classList.remove('is-drag'); setTimeout(() => { drag = false; }, 0); }
      });
      view.addEventListener('click', (e) => { if (drag) { e.preventDefault(); e.stopPropagation(); } }, true);
      view.addEventListener('dragstart', (e) => e.preventDefault());
    }
    /* teclado: o cartão que recebe o foco entra na tela */
    track.addEventListener('focusin', (e) => {
      const c = e.target.closest('.hcard');
      if (!on || !c) return;
      const x = Math.min(max, Math.max(0, c.offsetLeft - (view.clientWidth - c.offsetWidth) / 2));
      scrollTo({ top: hs.getBoundingClientRect().top + scrollY - top0 + x, behavior: 'auto' });
    });
  }

  if (fx.length) {
    let queued = false, lw = innerWidth, lh = innerHeight, rt;
    const frame = () => { queued = false; fx.forEach((f) => f()); };
    const setup = () => { setups.forEach((s) => s()); frame(); };
    addEventListener('scroll', () => { if (!queued) { queued = true; requestAnimationFrame(frame); } }, { passive: true });
    /* refaz as medidas quando a janela muda de verdade (e não só quando a barra do navegador do celular some) */
    addEventListener('resize', () => {
      if (innerWidth === lw && Math.abs(innerHeight - lh) < 120) return;
      lw = innerWidth; lh = innerHeight; clearTimeout(rt); rt = setTimeout(setup, 120);
    });
    addEventListener('load', setup);
    setup();
  }

  /* revelação ao rolar (uma vez) */
  const rvs = $$('.rv');
  if (rvs.length) {
    const ro = new IntersectionObserver((es) => { for (const e of es) if (e.isIntersecting) { e.target.classList.add('is-in'); ro.unobserve(e.target); } }, { rootMargin: '0px 0px -12% 0px' });
    rvs.forEach((el) => { const r = el.getBoundingClientRect(); if (r.top < innerHeight * 0.9) el.classList.add('is-in'); else ro.observe(el); });
  }

  /* contadores (23 anos, números) */
  const counters = $$('[data-count]');
  const run = (el) => {
    const to = +el.dataset.count;
    if (reduce || !to) { el.textContent = to; return; }
    const t0 = performance.now(), dur = 1400;
    const tick = (t) => { const k = Math.min(1, (t - t0) / dur); el.textContent = Math.round(to * (1 - Math.pow(1 - k, 3))); if (k < 1) requestAnimationFrame(tick); };
    el.textContent = '0'; requestAnimationFrame(tick);
  };
  if (counters.length) {
    const co = new IntersectionObserver((es) => { for (const e of es) if (e.isIntersecting) { run(e.target); co.unobserve(e.target); } }, { threshold: 0.4 });
    counters.forEach((el) => co.observe(el));
  }

  /* abas da vitrine (Equipamentos / Insumos) */
  for (const list of $$('[data-tabs]')) {
    const tabs = $$('[role="tab"]', list);
    const panels = tabs.map((t) => document.getElementById(t.getAttribute('aria-controls')));
    const sel = (i, focus) => {
      tabs.forEach((t, k) => { t.setAttribute('aria-selected', k === i); t.tabIndex = k === i ? 0 : -1; });
      panels.forEach((p, k) => { p.hidden = k !== i; });
      if (focus) tabs[i].focus();
    };
    tabs.forEach((t, i) => {
      t.addEventListener('click', () => sel(i));
      t.addEventListener('keydown', (e) => {
        if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { e.preventDefault(); sel((i + (e.key === 'ArrowRight' ? 1 : -1) + tabs.length) % tabs.length, true); }
      });
    });
    sel(0);
  }

  /* formulários: valida e monta a mensagem para WhatsApp ou e-mail.
     Para enviar direto ao CRM, defina data-endpoint="https://..." no <form>. */
  for (const f of $$('form[data-lead]')) {
    const ok = $('.form__ok', f.parentElement);
    f.addEventListener('submit', async (e) => {
      e.preventDefault();
      let bad = null;
      for (const fl of $$('.field', f)) {
        const inp = $('input,select,textarea', fl);
        const v = (inp.value || '').trim();
        let fail = inp.required && !v;
        if (!fail && inp.type === 'email' && v) fail = !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v);
        if (!fail && inp.type === 'tel' && v) fail = v.replace(/\D/g, '').length < 10;
        fl.classList.toggle('is-bad', fail);
        inp.setAttribute('aria-invalid', fail);
        if (fail && !bad) bad = inp;
      }
      if (bad) { bad.focus(); return; }
      if (f.hasAttribute('data-off')) {
        ok.innerHTML = '<b>Esta é uma versão de apresentação do site.</b> O envio de formulários está desativado por enquanto.';
        ok.classList.add('is-on');
        ok.scrollIntoView({ block: 'nearest', behavior: reduce ? 'auto' : 'smooth' });
        return;
      }
      const data = Object.fromEntries(new FormData(f));
      const labels = Object.fromEntries($$('.field', f).map((fl) => [$('input,select,textarea', fl).name, $('label', fl).textContent.trim()]));
      const lines = [f.dataset.lead];
      for (const [k, v] of Object.entries(data)) if (String(v).trim()) lines.push(`${labels[k] || k}: ${v}`);
      const text = lines.join('\n');
      if (f.dataset.endpoint) {
        try {
          const r = await fetch(f.dataset.endpoint, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) });
          if (r.ok) { ok.innerHTML = '<b>Recebemos sua mensagem.</b> Nossa equipe vai entrar em contato pelo telefone ou e-mail informado.'; ok.classList.add('is-on'); f.reset(); return; }
        } catch (_) { /* segue para o envio manual */ }
      }
      const wa = 'https://wa.me/5546999091114?text=' + encodeURIComponent(text);
      const mail = 'mailto:contato@1000medic.com.br?subject=' + encodeURIComponent(f.dataset.lead) + '&body=' + encodeURIComponent(text);
      ok.innerHTML = '<b>Sua mensagem está pronta.</b> Escolha por onde enviar para a equipe 1000Medic:<div class="btns" style="margin-top:12px"><a class="btn btn--wa btn--ghost" target="_blank" rel="noopener" href="' + wa + '">Enviar pelo WhatsApp</a><a class="btn btn--ghost" href="' + mail + '">Enviar por e-mail</a></div><small style="display:block;margin-top:10px;color:var(--ink-3)">WhatsApp +55 46 99909-1114 · contato@1000medic.com.br</small>';
      ok.classList.add('is-on');
      ok.scrollIntoView({ block: 'nearest', behavior: reduce ? 'auto' : 'smooth' });
    });
    $$('input,select,textarea', f).forEach((i) => i.addEventListener('input', () => i.closest('.field').classList.remove('is-bad')));
  }
}
