(() => {
  'use strict';

  const root = document.documentElement;
  const body = document.body;

  /* ---------- Language toggle ---------- */
  const COPY = {
    zh: {
      title: '郝士铭 Kevin Hao｜定量法学 · 云南大学法学院',
      desc: '郝士铭（Kevin Hao），云南大学法学院助理教授，云南省“兴滇英才”高层次青年人才。研究聚焦法学、犯罪学与社会学中的定量方法、因果推断与数学建模。',
      menuOpen: '打开菜单 / Open menu',
      menuClose: '关闭菜单 / Close menu'
    },
    en: {
      title: 'Kevin Hao (郝士铭) | Quantitative Jurisprudence · Yunnan University',
      desc: 'Shiming (Kevin) Hao is an Assistant Professor at Yunnan University School of Law and a Yunnan “Xingdian Talent” Young High-level Talent, working on quantitative law, causal inference, criminology, and mathematical modeling.',
      menuOpen: 'Open menu / 打开菜单',
      menuClose: 'Close menu / 关闭菜单'
    }
  };

  const langButtons = Array.from(document.querySelectorAll('[data-set-lang]'));
  const menuToggle = document.getElementById('menuToggle');
  const mobileMenu = document.getElementById('mobileMenu');

  function setLang(lang, persist = true) {
    const next = lang === 'en' ? 'en' : 'zh';
    root.dataset.lang = next;
    root.lang = next === 'zh' ? 'zh-CN' : 'en';

    langButtons.forEach((btn) => {
      btn.setAttribute('aria-pressed', String(btn.dataset.setLang === next));
    });

    document.title = COPY[next].title;
    const desc = document.querySelector('meta[name="description"]');
    if (desc) desc.setAttribute('content', COPY[next].desc);

    if (menuToggle) {
      const open = body.classList.contains('menu-open');
      menuToggle.setAttribute('aria-label', open ? COPY[next].menuClose : COPY[next].menuOpen);
    }

    if (persist) {
      try { localStorage.setItem('kh-lang', next); } catch (e) {}
    }
  }

  langButtons.forEach((btn) => {
    btn.addEventListener('click', () => setLang(btn.dataset.setLang));
  });

  setLang(root.dataset.lang === 'en' ? 'en' : 'zh', false);

  /* ---------- Mobile menu ---------- */
  function setMenu(open) {
    const lang = root.dataset.lang === 'en' ? 'en' : 'zh';
    body.classList.toggle('menu-open', open);
    menuToggle.setAttribute('aria-expanded', String(open));
    menuToggle.setAttribute('aria-label', open ? COPY[lang].menuClose : COPY[lang].menuOpen);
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

  /* ---------- Header state & scroll progress ---------- */
  const header = document.getElementById('siteHeader');
  const progressBar = document.getElementById('scrollBar');
  let scrollTicking = false;

  function onScroll() {
    const y = window.scrollY || window.pageYOffset || 0;
    if (header) header.classList.toggle('is-scrolled', y > 14);

    if (progressBar) {
      const max = document.documentElement.scrollHeight - window.innerHeight;
      const ratio = max > 0 ? Math.min(Math.max(y / max, 0), 1) : 0;
      progressBar.style.transform = 'scaleX(' + ratio.toFixed(4) + ')';
    }
    scrollTicking = false;
  }

  window.addEventListener('scroll', () => {
    if (!scrollTicking) {
      scrollTicking = true;
      window.requestAnimationFrame(onScroll);
    }
  }, { passive: true });
  window.addEventListener('resize', onScroll);
  onScroll();

  /* ---------- Reveal on scroll ---------- */
  const revealEls = Array.from(document.querySelectorAll('.reveal'));
  if ('IntersectionObserver' in window) {
    const revealObserver = new IntersectionObserver((entries, observer) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-visible');
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -7% 0px' });

    revealEls.forEach((el) => revealObserver.observe(el));
  } else {
    revealEls.forEach((el) => el.classList.add('is-visible'));
  }

  /* ---------- Active navigation ---------- */
  const navLinks = Array.from(document.querySelectorAll('.primary-nav a'));
  const navSections = navLinks
    .map((link) => document.querySelector(link.getAttribute('href')))
    .filter(Boolean);

  if ('IntersectionObserver' in window && navSections.length) {
    const navObserver = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          const id = '#' + entry.target.id;
          navLinks.forEach((link) => {
            link.classList.toggle('is-active', link.getAttribute('href') === id);
          });
        }
      });
    }, { rootMargin: '-44% 0px -50% 0px', threshold: 0 });

    navSections.forEach((section) => navObserver.observe(section));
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

        if (changed && animate && typeof pub.animate === 'function') {
          pub.animate(
            [
              { opacity: 0, transform: 'translateY(16px)' },
              { opacity: 1, transform: 'translateY(0)' }
            ],
            {
              duration: 460,
              delay: Math.min((shown - 1) * 42, 300),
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
