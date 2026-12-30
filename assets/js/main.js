(() => {
  'use strict';

  const root = document.documentElement;
  const body = document.body;
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

  /* ---------- Language toggle ---------- */
  const langButtons = Array.from(document.querySelectorAll('[data-set-lang]'));
  const menuToggle = document.getElementById('menuToggle');
  const mobileMenu = document.getElementById('mobileMenu');

  function menuLabel(open, lang) {
    if (lang === 'en') return open ? 'Close menu / 关闭菜单' : 'Open menu / 打开菜单';
    return open ? '关闭菜单 / Close menu' : '打开菜单 / Open menu';
  }

  function updateTocActive() {
    const links = Array.from(document.querySelectorAll('.toc-link'));
    if (!links.length) return;
    const lang = root.dataset.lang === 'en' ? 'en' : 'zh';
    const sections = Array.from(document.querySelectorAll('.essay-lang[data-lang="' + lang + '"] .essay-section'));
    if (!sections.length) return;
    const line = (parseInt(getComputedStyle(root).getPropertyValue('--header-h'), 10) || 76) + 110;
    let current = sections[0].dataset.sec;
    sections.forEach((sec) => {
      if (sec.getBoundingClientRect().top <= line) current = sec.dataset.sec;
    });
    links.forEach((link) => {
      link.classList.toggle('is-active', link.dataset.target === current);
    });
  }

  function setLang(lang, persist = true) {
    const next = lang === 'en' ? 'en' : 'zh';
    root.dataset.lang = next;
    root.lang = next === 'zh' ? 'zh-CN' : 'en';

    langButtons.forEach((btn) => {
      btn.setAttribute('aria-pressed', String(btn.dataset.setLang === next));
    });

    const title = next === 'zh' ? body.dataset.titleZh : body.dataset.titleEn;
    const desc = next === 'zh' ? body.dataset.descZh : body.dataset.descEn;
    if (title) document.title = title;
    if (desc) {
      const meta = document.querySelector('meta[name="description"]');
      if (meta) meta.setAttribute('content', desc);
    }

    if (menuToggle) {
      menuToggle.setAttribute('aria-label', menuLabel(body.classList.contains('menu-open'), next));
    }

    if (persist) {
      try { localStorage.setItem('kh-lang', next); } catch (e) {}
    }
    window.setTimeout(updateTocActive, 40);
  }

  langButtons.forEach((btn) => {
    btn.addEventListener('click', () => setLang(btn.dataset.setLang));
  });
  setLang(root.dataset.lang === 'en' ? 'en' : 'zh', false);

  /* ---------- Mobile menu ---------- */
  function setMenu(open) {
    if (!menuToggle || !mobileMenu) return;
    const lang = root.dataset.lang === 'en' ? 'en' : 'zh';
    body.classList.toggle('menu-open', open);
    menuToggle.setAttribute('aria-expanded', String(open));
    menuToggle.setAttribute('aria-label', menuLabel(open, lang));
    mobileMenu.setAttribute('aria-hidden', String(!open));
  }

  if (menuToggle && mobileMenu) {
    menuToggle.addEventListener('click', () => {
      setMenu(!body.classList.contains('menu-open'));
    });
    mobileMenu.querySelectorAll('a').forEach((link) => {
      link.addEventListener('click', () => setMenu(false));
    });
    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape' && body.classList.contains('menu-open')) {
        setMenu(false);
        menuToggle.focus();
      }
    });
    const desktopQuery = window.matchMedia('(min-width: 1041px)');
    const handleDesktop = (event) => { if (event.matches) setMenu(false); };
    if (desktopQuery.addEventListener) desktopQuery.addEventListener('change', handleDesktop);
    else if (desktopQuery.addListener) desktopQuery.addListener(handleDesktop);
  }

  /* ---------- Header state, scroll progress, TOC highlight ---------- */
  const header = document.getElementById('siteHeader');
  const progressBar = document.getElementById('scrollBar');
  let ticking = false;

  function onScroll() {
    const y = window.scrollY || window.pageYOffset || 0;
    if (header) header.classList.toggle('is-scrolled', y > 14);
    if (progressBar) {
      const max = document.documentElement.scrollHeight - window.innerHeight;
      const ratio = max > 0 ? Math.min(Math.max(y / max, 0), 1) : 0;
      progressBar.style.transform = 'scaleX(' + ratio.toFixed(4) + ')';
    }
    updateTocActive();
    ticking = false;
  }

  window.addEventListener('scroll', () => {
    if (!ticking) {
      ticking = true;
      window.requestAnimationFrame(onScroll);
    }
  }, { passive: true });
  window.addEventListener('resize', onScroll);
  onScroll();

  /* ---------- Reveal on scroll ---------- */
  const revealEls = Array.from(document.querySelectorAll('.reveal'));
  if ('IntersectionObserver' in window && !reduceMotion.matches) {
    const revealObserver = new IntersectionObserver((entries, observer) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-visible');
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.1, rootMargin: '0px 0px -6% 0px' });
    revealEls.forEach((el) => revealObserver.observe(el));
  } else {
    revealEls.forEach((el) => el.classList.add('is-visible'));
  }

  /* ---------- Publication filters ---------- */
  const filterButtons = Array.from(document.querySelectorAll('.filter-btn'));
  const pubs = Array.from(document.querySelectorAll('.pub'));
  const pubList = document.getElementById('pubList');
  const pubCount = document.getElementById('pubCount');
  let activeFilter = 'all';

  function applyFilter(filter, animate) {
    const changed = filter !== activeFilter;
    activeFilter = filter;
    let shown = 0;

    pubs.forEach((pub) => {
      // A filtered-out row may never have been observed by the reveal observer.
      pub.classList.add('is-visible');
      const match = filter === 'all' || pub.dataset.kind === filter;
      if (match) {
        pub.hidden = false;
        shown += 1;
        if (changed && animate && typeof pub.animate === 'function' && !reduceMotion.matches) {
          pub.animate(
            [
              { opacity: 0, transform: 'translateY(14px)' },
              { opacity: 1, transform: 'translateY(0)' }
            ],
            {
              duration: 440,
              delay: Math.min((shown - 1) * 40, 280),
              easing: 'cubic-bezier(.2,.7,.2,1)',
              fill: 'backwards'
            }
          );
        }
      } else {
        pub.hidden = true;
      }
    });

    if (pubCount) pubCount.textContent = String(shown).padStart(2, '0');
    filterButtons.forEach((btn) => {
      const isActive = btn.dataset.filter === filter;
      btn.classList.toggle('is-active', isActive);
      btn.setAttribute('aria-pressed', String(isActive));
    });
  }

  filterButtons.forEach((btn) => {
    btn.addEventListener('click', () => applyFilter(btn.dataset.filter, true));
  });

  /* ---------- Essay table of contents ---------- */
  const tocLinks = Array.from(document.querySelectorAll('.toc-link'));
  tocLinks.forEach((link) => {
    link.addEventListener('click', () => {
      const lang = root.dataset.lang === 'en' ? 'en' : 'zh';
      const target = document.querySelector('.essay-lang[data-lang="' + lang + '"] .essay-section[data-sec="' + link.dataset.target + '"]');
      if (!target) return;
      target.scrollIntoView({ behavior: reduceMotion.matches ? 'auto' : 'smooth', block: 'start' });
      tocLinks.forEach((l) => l.classList.toggle('is-active', l === link));
    });
  });

  /* ---------- Copy email ---------- */
  const copyBtn = document.querySelector('[data-copy-email]');
  const toast = document.getElementById('toast');
  let toastTimer = null;
  let copiedTimer = null;

  async function copyText(text) {
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(text);
        return true;
      }
    } catch (e) {}
    try {
      const helper = document.createElement('textarea');
      helper.value = text;
      helper.setAttribute('readonly', '');
      helper.style.position = 'fixed';
      helper.style.top = '-1000px';
      helper.style.opacity = '0';
      body.appendChild(helper);
      helper.select();
      const ok = document.execCommand('copy');
      helper.remove();
      return ok;
    } catch (e) {
      return false;
    }
  }

  if (copyBtn) {
    copyBtn.addEventListener('click', async () => {
      const email = copyBtn.dataset.copyEmail;
      const ok = await copyText(email);
      if (ok) {
        copyBtn.classList.add('is-copied');
        if (toast) {
          toast.classList.add('show');
          window.clearTimeout(toastTimer);
          toastTimer = window.setTimeout(() => toast.classList.remove('show'), 2400);
        }
        window.clearTimeout(copiedTimer);
        copiedTimer = window.setTimeout(() => copyBtn.classList.remove('is-copied'), 2100);
      } else {
        window.location.href = 'mailto:' + email;
      }
    });
  }
})();
