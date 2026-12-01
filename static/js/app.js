/* ============================================================
   TeacherMitra CRM & Partner Portal — Application JavaScript
   ============================================================ */

document.addEventListener('DOMContentLoaded', () => {
  const workspace = document.getElementById('workspace');
  const sidebar = document.getElementById('sidebar');
  const mainArea = workspace?.querySelector('.main-area');
  const menuToggle = document.getElementById('menu-toggle');
  const closeToggle = document.getElementById('sidebar-close-btn');
  const backdrop = document.getElementById('sidebar-backdrop');
  const collapseToggle = document.getElementById('sidebar-collapse-toggle');

  // --- Mobile Drawer Toggle (with inert background & focus return) ---
  function toggleMobileMenu(open) {
    if (!sidebar) return;
    const wasOpen = sidebar.classList.contains('is-open');
    const isOpen = open !== undefined ? open : !wasOpen;
    if (isOpen === wasOpen) return;

    sidebar.classList.toggle('is-open', isOpen);
    if (backdrop) backdrop.classList.toggle('is-visible', isOpen);
    if (menuToggle) menuToggle.setAttribute('aria-expanded', String(isOpen));
    document.body.classList.toggle('sidebar-mobile-open', isOpen);

    if (mainArea && 'inert' in mainArea) {
      mainArea.inert = isOpen;
    }

    if (isOpen) {
      const firstFocusable = sidebar.querySelector('a, button:not([disabled])');
      if (firstFocusable) firstFocusable.focus();
    } else if (wasOpen && menuToggle && window.matchMedia('(max-width: 991.98px)').matches) {
      menuToggle.focus();
    }
  }

  menuToggle?.addEventListener('click', (e) => {
    e.preventDefault();
    toggleMobileMenu();
  });

  closeToggle?.addEventListener('click', (e) => {
    e.preventDefault();
    toggleMobileMenu(false);
  });

  backdrop?.addEventListener('click', () => {
    toggleMobileMenu(false);
  });

  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') {
      toggleMobileMenu(false);
    }
  });

  // --- Desktop Sidebar Collapse Toggle ---
  const COLLAPSE_KEY = 'tm-sidebar-collapsed';
  const desktopSidebar = window.matchMedia('(min-width: 992px)');
  let sidebarTooltips = [];

  function syncSidebarTooltips(collapsed) {
    sidebarTooltips.forEach((tip) => tip.dispose());
    sidebarTooltips = [];
    if (!collapsed || !desktopSidebar.matches) return;
    if (typeof bootstrap === 'undefined' || !bootstrap.Tooltip) return;
    document.querySelectorAll('[data-sidebar-tooltip]').forEach((el) => {
      const label = el.getAttribute('data-sidebar-tooltip');
      if (!label) return;
      sidebarTooltips.push(new bootstrap.Tooltip(el, {
        title: label,
        placement: 'right',
        trigger: 'hover focus',
        boundary: document.body,
      }));
    });
  }

  function updateCollapseButton(collapsed) {
    if (!collapseToggle) return;
    collapseToggle.setAttribute('aria-controls', 'sidebar');
    collapseToggle.setAttribute('aria-expanded', String(!collapsed));
    collapseToggle.setAttribute('aria-label', collapsed ? 'Expand sidebar' : 'Collapse sidebar');
    collapseToggle.title = collapsed ? 'Expand sidebar' : 'Collapse sidebar';
  }

  function setSidebarCollapsed(collapsed) {
    if (!workspace) return;
    workspace.classList.toggle('sidebar-collapsed', collapsed);
    updateCollapseButton(collapsed);
    syncSidebarTooltips(collapsed);
    try {
      localStorage.setItem(COLLAPSE_KEY, collapsed ? 'true' : 'false');
    } catch (_) {}
  }

  function restoreSidebarState() {
    if (!desktopSidebar.matches) {
      toggleMobileMenu(false);
      syncSidebarTooltips(false);
      return;
    }
    try {
      setSidebarCollapsed(localStorage.getItem(COLLAPSE_KEY) === 'true');
    } catch (_) {
      setSidebarCollapsed(false);
    }
  }
  restoreSidebarState();
  if (desktopSidebar.addEventListener) desktopSidebar.addEventListener('change', restoreSidebarState);
  else desktopSidebar.addListener(restoreSidebarState);

  // Delegate from the workspace so clicks on the SVG/icon inside the button
  // are handled consistently, including after page navigation or template changes.
  workspace?.addEventListener('click', (event) => {
    const toggle = event.target instanceof Element
      ? event.target.closest('#sidebar-collapse-toggle')
      : null;
    if (!toggle || !workspace) return;
    event.preventDefault();
    event.stopPropagation();
    setSidebarCollapsed(!workspace.classList.contains('sidebar-collapsed'));
  });

  // --- Accessible Keyboard Scrolling for Responsive Tables ---
  document.querySelectorAll('.table-responsive').forEach((wrapper) => {
    if (!wrapper.hasAttribute('tabindex')) {
      wrapper.setAttribute('tabindex', '0');
    }
    if (!wrapper.hasAttribute('role')) {
      wrapper.setAttribute('role', 'region');
    }
    if (!wrapper.hasAttribute('aria-label')) {
      const heading = wrapper.closest('.panel, .card')?.querySelector('h2, h3, h4, h5');
      wrapper.setAttribute('aria-label', heading ? `${heading.textContent.trim()} table` : 'Scrollable data table');
    }
  });

  // --- Initialize Bootstrap Tooltips if available ---
  if (typeof bootstrap !== 'undefined' && bootstrap.Tooltip) {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map((el) => new bootstrap.Tooltip(el, { boundary: document.body }));
  }

  // --- Bulk Selection ---
  document.getElementById('select-all-leads')?.addEventListener('change', (event) => {
    document.querySelectorAll('input[name="selected"]').forEach((input) => {
      input.checked = event.target.checked;
    });
  });

  // --- Accessible Show / Hide Password Toggle ---
  document.querySelectorAll('[data-password-toggle]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const targetId = btn.getAttribute('data-password-toggle');
      const input = targetId ? document.getElementById(targetId) : null;
      if (!input) return;
      const showing = input.type === 'text';
      input.type = showing ? 'password' : 'text';
      btn.classList.toggle('is-visible', !showing);
      btn.setAttribute('aria-pressed', String(!showing));
      btn.setAttribute('aria-label', showing ? 'Show password' : 'Hide password');
      btn.setAttribute('title', showing ? 'Show password' : 'Hide password');
    });
  });

  // --- Form Double-Submission Prevention ---
  document.querySelectorAll('form[method="post"]:not([data-no-busy])').forEach((form) => {
    form.addEventListener('submit', () => {
      form.setAttribute('aria-busy', 'true');
      const button = form.querySelector('button[type="submit"]:not(.btn-no-busy)');
      if (button) {
        button.classList.add('is-submitting');
        const spinner = document.createElement('span');
        spinner.className = 'spinner-border spinner-border-sm me-2';
        spinner.setAttribute('role', 'status');
        spinner.setAttribute('aria-hidden', 'true');
        if (!button.querySelector('.spinner-border')) {
          button.prepend(spinner);
        }
      }
    });
  });
});

// --- Global Search '/' Shortcut ---
document.addEventListener('keydown', (event) => {
  if (event.key !== '/' || event.ctrlKey || event.metaKey || event.altKey) return;
  const tag = document.activeElement?.tagName;
  if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || document.activeElement?.isContentEditable) return;
  const searchInput = document.querySelector('.topbar-search-input');
  if (searchInput) {
    event.preventDefault();
    searchInput.focus();
  }
});

// --- Theme Management ---
const themeButtons = document.querySelectorAll('.theme-toggle');
function updateThemeButtons() {
  const dark = document.documentElement.dataset.bsTheme === 'dark';
  themeButtons.forEach((button) => {
    button.classList.toggle('is-dark', dark);
    button.setAttribute('aria-pressed', String(dark));
    button.setAttribute('aria-label', `Switch to ${dark ? 'light' : 'dark'} theme`);
    button.setAttribute('title', `Switch to ${dark ? 'light' : 'dark'} mode`);
    const label = button.querySelector('.theme-label');
    if (label) label.textContent = dark ? 'Light' : 'Dark';
  });
}

function setTheme(theme) {
  document.documentElement.dataset.bsTheme = theme;
  document.documentElement.setAttribute('data-bs-theme', theme);
  const meta = document.querySelector('meta[name="color-scheme"]');
  if (meta) { meta.content = theme; }
  try { localStorage.setItem('alp-theme', theme); } catch (_) {}
  updateThemeButtons();
  window.dispatchEvent(new CustomEvent('alp-theme-change', { detail: { theme, dark: theme === 'dark' } }));
}

themeButtons.forEach((button) => button.addEventListener('click', () => {
  const nextTheme = document.documentElement.dataset.bsTheme === 'dark' ? 'light' : 'dark';
  setTheme(nextTheme);
}));

window.addEventListener('storage', (event) => {
  if (event.key === 'alp-theme' && ['light', 'dark'].includes(event.newValue)) {
    setTheme(event.newValue);
  }
});

try {
  window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', (e) => {
    let stored;
    try { stored = localStorage.getItem('alp-theme'); } catch (_) {}
    if (!stored) {
      setTheme(e.matches ? 'dark' : 'light');
    }
  });
} catch (_) {}

updateThemeButtons();
