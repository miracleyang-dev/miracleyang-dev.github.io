(function () {
  'use strict';

  var body = document.body;
  var lang = body.dataset.lang === 'zh' ? 'zh' : 'en';
  var theme = document.documentElement.dataset.theme === 'dark' ? 'dark' : 'light';
  var themeToggle = document.getElementById('themeToggle');
  var menuToggle = document.getElementById('menuToggle');
  var nav = document.getElementById('siteNav');
  var sectionObserver = null;

  /* Backward compatibility for the former /?lang=zh homepage URLs. */
  if (body.dataset.page === 'home') {
    var requestedLanguage = new URLSearchParams(location.search).get('lang');
    if ((requestedLanguage === 'zh' || requestedLanguage === 'en') && requestedLanguage !== lang) {
      var target = requestedLanguage === 'zh' ? 'zh/' : (lang === 'zh' ? '../' : './');
      location.replace(target + location.hash);
      return;
    }
  }

  function safeStore(key, value) {
    try { localStorage.setItem(key, value); } catch (e) {}
  }

  function updateThemeControl() {
    if (!themeToggle) return;
    var light = theme === 'light';
    themeToggle.textContent = light ? themeToggle.dataset.dark : themeToggle.dataset.light;
    themeToggle.setAttribute('aria-label', light ? themeToggle.dataset.switchDark : themeToggle.dataset.switchLight);
    document.querySelector('meta[name="theme-color"]').setAttribute('content', light ? '#FFFCF5' : '#1C1917');
  }

  function closeMenu() {
    if (!nav || !menuToggle) return;
    nav.classList.remove('open');
    menuToggle.setAttribute('aria-expanded', 'false');
    menuToggle.setAttribute('aria-label', lang === 'zh' ? '打开导航' : 'Open navigation');
    body.classList.remove('menu-open');
  }

  function observeSections() {
    if (!('IntersectionObserver' in window) || body.dataset.page !== 'home') return;
    var links = Array.from(document.querySelectorAll('.site-nav a'));
    sectionObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        links.forEach(function (link) {
          var active = link.getAttribute('href') === '#' + entry.target.id;
          link.classList.toggle('active', active);
          if (active) link.setAttribute('aria-current', 'location');
          else link.removeAttribute('aria-current');
        });
      });
    }, { rootMargin: '-20% 0px -65% 0px', threshold: 0 });
    ['about', 'research', 'projects', 'notes'].forEach(function (id) {
      var section = document.getElementById(id);
      if (section) sectionObserver.observe(section);
    });
  }

  if (themeToggle) {
    themeToggle.addEventListener('click', function () {
      theme = theme === 'light' ? 'dark' : 'light';
      document.documentElement.dataset.theme = theme;
      safeStore('yy-theme', theme);
      updateThemeControl();
    });
  }

  if (menuToggle && nav) {
    menuToggle.addEventListener('click', function () {
      var open = !nav.classList.contains('open');
      nav.classList.toggle('open', open);
      menuToggle.setAttribute('aria-expanded', String(open));
      menuToggle.setAttribute('aria-label', open ? (lang === 'zh' ? '关闭导航' : 'Close navigation') : (lang === 'zh' ? '打开导航' : 'Open navigation'));
      body.classList.toggle('menu-open', open);
    });
    nav.addEventListener('click', function (event) {
      if (event.target.closest('a')) closeMenu();
    });
  }

  document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape') closeMenu();
  });
  window.addEventListener('resize', function () {
    if (window.innerWidth > 900) closeMenu();
  });

  updateThemeControl();
  observeSections();
})();
