document.addEventListener('DOMContentLoaded', () => {
  // --- Mobile Navigation Drawer ---
  const toggle = document.querySelector('.nav-toggle');
  const mobileNav = document.getElementById('mobile-nav');

  if (toggle && mobileNav) {
    const closeMenu = (returnFocus = false) => {
      if (mobileNav.hidden) return;
      mobileNav.hidden = true;
      toggle.setAttribute('aria-expanded', 'false');
      toggle.setAttribute('aria-label', 'Open navigation menu');
      if (returnFocus) toggle.focus();
    };

    toggle.addEventListener('click', () => {
      const isOpen = toggle.getAttribute('aria-expanded') === 'true';
      mobileNav.hidden = isOpen;
      toggle.setAttribute('aria-expanded', String(!isOpen));
      toggle.setAttribute('aria-label', isOpen ? 'Open navigation menu' : 'Close navigation menu');
    });

    mobileNav.querySelectorAll('a').forEach((link) => {
      link.addEventListener('click', () => closeMenu(false));
    });

    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape') closeMenu(true);
    });

    const desktopMQ = window.matchMedia('(min-width: 821px)');
    if (desktopMQ.addEventListener) {
      desktopMQ.addEventListener('change', (e) => {
        if (e.matches) closeMenu(false);
      });
    }
  }

  // --- Theme Switcher (synced with CRM workspace via localStorage['alp-theme']) ---
  const themeButtons = document.querySelectorAll('.theme-toggle');

  function syncThemeUI() {
    const dark = document.documentElement.dataset.bsTheme === 'dark';
    themeButtons.forEach((btn) => {
      btn.setAttribute('aria-pressed', String(dark));
      btn.setAttribute('aria-label', `Switch to ${dark ? 'light' : 'dark'} theme`);
    });
  }

  function applyTheme(theme, persist = true) {
    document.documentElement.dataset.bsTheme = theme;
    document.documentElement.setAttribute('data-bs-theme', theme);
    const meta = document.querySelector('meta[name="color-scheme"]');
    if (meta) meta.content = theme;
    if (persist) {
      try { localStorage.setItem('alp-theme', theme); } catch (_) {}
    }
    syncThemeUI();
  }

  themeButtons.forEach((btn) => {
    btn.addEventListener('click', () => {
      const next = document.documentElement.dataset.bsTheme === 'dark' ? 'light' : 'dark';
      applyTheme(next, true);
    });
  });

  window.addEventListener('storage', (event) => {
    if (event.key === 'alp-theme' && (event.newValue === 'light' || event.newValue === 'dark')) {
      applyTheme(event.newValue, false);
    }
  });

  try {
    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', (e) => {
      let stored;
      try { stored = localStorage.getItem('alp-theme'); } catch (_) {}
      if (!stored) applyTheme(e.matches ? 'dark' : 'light', false);
    });
  } catch (_) {}

  syncThemeUI();

  // --- Interactive Hero Workspace Preview Switcher (with hidden="until-found" + beforematch sync) ---
  const previewRoot = document.querySelector('[data-preview-switcher]');
  if (previewRoot) {
    const switchButtons = Array.from(previewRoot.querySelectorAll('.preview-switch-btn'));
    const panels = Array.from(previewRoot.querySelectorAll('.preview-panel'));

    const activatePanel = (targetId) => {
      panels.forEach((panel) => {
        if (panel.id === targetId) {
          panel.removeAttribute('hidden');
        } else {
          panel.hidden = 'until-found';
        }
      });
      switchButtons.forEach((btn) => {
        const isActive = btn.getAttribute('aria-controls') === targetId;
        btn.setAttribute('aria-expanded', String(isActive));
      });
    };

    switchButtons.forEach((btn) => {
      btn.addEventListener('click', () => {
        const targetId = btn.getAttribute('aria-controls');
        if (targetId) activatePanel(targetId);
      });
    });

    // Keep switcher state synchronized when browser Find-in-Page reveals a hidden="until-found" panel
    previewRoot.addEventListener('beforematch', (event) => {
      const matchedPanel = event.target.closest('.preview-panel');
      if (matchedPanel && matchedPanel.id) {
        activatePanel(matchedPanel.id);
      }
    });
  }

  // --- Interactive English / Bengali Spotlight Preview ---
  const langPreview = document.querySelector('[data-lang-preview]');
  if (langPreview) {
    const langButtons = Array.from(langPreview.querySelectorAll('[data-lang-choice]'));
    const translatable = Array.from(langPreview.querySelectorAll('[data-en][data-bn]'));

    const setPreviewLang = (lang) => {
      langButtons.forEach((btn) => {
        btn.setAttribute('aria-pressed', String(btn.dataset.langChoice === lang));
      });
      translatable.forEach((el) => {
        const text = lang === 'bn' ? el.dataset.bn : el.dataset.en;
        if (text) {
          el.textContent = text;
          if (lang === 'bn') el.setAttribute('lang', 'bn');
          else el.removeAttribute('lang');
        }
      });
    };

    langButtons.forEach((btn) => {
      btn.addEventListener('click', () => setPreviewLang(btn.dataset.langChoice || 'en'));
    });
  }

  // --- FAQ Expand All / Collapse All (Invoker Commands + click fallback) ---
  const faqAccordion = document.getElementById('faq-accordion');
  const faqToggleBtn = document.querySelector('.faq-toggle-all');

  if (faqAccordion && faqToggleBtn) {
    const syncFaqToggleButton = () => {
      const items = faqAccordion.querySelectorAll(':scope > details');
      const allOpen = items.length > 0 && Array.prototype.every.call(items, (d) => d.open);
      faqToggleBtn.setAttribute('aria-expanded', String(allOpen));
    };

    const toggleAllFaq = () => {
      const expand = faqToggleBtn.getAttribute('aria-expanded') !== 'true';
      faqAccordion.querySelectorAll(':scope > details').forEach((details) => {
        details.open = expand;
      });
      syncFaqToggleButton();
    };

    if (Object.hasOwn(HTMLButtonElement.prototype, 'commandForElement')) {
      faqAccordion.addEventListener('command', (event) => {
        if (event.command !== '--toggle-all') return;
        toggleAllFaq();
      });
    } else {
      faqToggleBtn.addEventListener('click', toggleAllFaq);
    }

    // toggle does not bubble, hence capture
    faqAccordion.addEventListener('toggle', (event) => {
      if (!event.target.matches('#faq-accordion > details')) return;
      syncFaqToggleButton();
    }, { capture: true });

    syncFaqToggleButton();
  }
});
