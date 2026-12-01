/**
 * TeacherMitra Analytics Dashboard — Theme-Aware Chart.js v4 Controller
 * Supports Combo/Bar/Area trend switcher, Doughnut charts with center readouts,
 * horizontal funnel & source bar graphs, live Light/Dark theme sync, and calendar.
 */
document.addEventListener('DOMContentLoaded', () => {
  const readJson = (id, fallback) => {
    const el = document.getElementById(id);
    if (!el) return fallback;
    try {
      return JSON.parse(el.textContent);
    } catch (_) {
      return fallback;
    }
  };

  const statusData = readJson('status-chart-data', []);
  const trendData = readJson('trend-chart-data', { labels: [], leads: [], admissions: [] });
  const sourcesData = readJson('sources-chart-data', []);
  const funnelData = readJson('funnel-chart-data', []);
  const priorityData = readJson('priority-chart-data', []);
  const partnerData = readJson('partner-chart-data', []);

  const PALETTE = [
    '#0284c7', '#f97316', '#8b5cf6', '#10b981',
    '#0ea5e9', '#ec4899', '#14b8a6', '#f59e0b',
    '#6366f1', '#64748b',
  ];

  const PRIORITY_COLORS = {
    URGENT: '#ef4444',
    HIGH: '#f97316',
    MEDIUM: '#0284c7',
    LOW: '#10b981',
  };

  const PARTNER_COLORS = {
    ACTIVE: '#10b981',
    SUBMITTED: '#f59e0b',
    ONBOARDING: '#0ea5e9',
    REGISTERED: '#6366f1',
    PENDING: '#f97316',
    CHANGES_REQUIRED: '#ec4899',
    REJECTED: '#ef4444',
    SUSPENDED: '#64748b',
    INACTIVE: '#94a3b8',
  };

  const reducedMotion = () =>
    window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  const getThemeTokens = () => {
    const dark = document.documentElement.dataset.bsTheme === 'dark';
    return {
      dark,
      text: dark ? '#cbd5e1' : '#334155',
      muted: dark ? '#94a3b8' : '#64748b',
      ink: dark ? '#f8fafc' : '#0f172a',
      grid: dark ? 'rgba(148, 163, 184, 0.14)' : 'rgba(15, 23, 42, 0.08)',
      surface: dark ? '#131e33' : '#ffffff',
      emptyRing: dark ? '#243552' : '#e2e8f0',
      tooltipBg: dark ? '#0b1322' : '#0f172a',
      tooltipBorder: dark ? '#334155' : '#1e293b',
    };
  };

  // Custom Doughnut Center Readout Plugin
  const centerReadoutPlugin = {
    id: 'tmCenterReadout',
    afterDraw(chart) {
      const cfg = chart.options?.plugins?.tmCenterReadout;
      if (!cfg) return;
      const meta = chart.getDatasetMeta(0);
      if (!meta || !meta.data || !meta.data.length) return;
      const { x, y } = meta.data[0];
      const { ctx } = chart;
      const tokens = getThemeTokens();
      ctx.save();
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillStyle = tokens.ink;
      ctx.font = '800 22px system-ui, -apple-system, "Segoe UI", sans-serif';
      ctx.fillText(String(cfg.value), x, y - 7);
      ctx.fillStyle = tokens.muted;
      ctx.font = '600 11px system-ui, -apple-system, "Segoe UI", sans-serif';
      ctx.fillText(String(cfg.label), x, y + 13);
      ctx.restore();
    },
  };

  // Render crisp custom HTML legend next to/under Doughnuts
  const renderLegend = (containerId, items, colors, emptyText) => {
    const el = document.getElementById(containerId);
    if (!el) return;
    el.innerHTML = '';
    if (!items.length) {
      const p = document.createElement('p');
      p.className = 'dash-legend-empty';
      p.textContent = emptyText;
      el.appendChild(p);
      return;
    }
    const total = items.reduce((acc, it) => acc + (Number(it.value) || 0), 0);
    items.slice(0, 6).forEach((item, idx) => {
      const row = document.createElement('div');
      row.className = 'dash-legend-row';
      const pct = total ? Math.round((item.value * 100) / total) : 0;

      const left = document.createElement('span');
      left.className = 'dash-legend-label';
      const dot = document.createElement('span');
      dot.className = 'dash-legend-dot';
      dot.style.backgroundColor = colors[idx % colors.length];
      left.appendChild(dot);
      left.appendChild(document.createTextNode(item.label));

      const right = document.createElement('span');
      right.className = 'dash-legend-val';
      const strong = document.createElement('strong');
      strong.textContent = String(item.value);
      const pctSpan = document.createElement('small');
      pctSpan.textContent = `${pct}%`;
      right.appendChild(strong);
      right.appendChild(pctSpan);

      row.appendChild(left);
      row.appendChild(right);
      el.appendChild(row);
    });
  };

  let trendChart = null;
  let statusChart = null;
  let funnelChart = null;
  let sourcesChart = null;
  let mixChart = null;

  let currentTrendMode = 'combo';
  let currentMixMode = partnerData.length ? 'partners' : 'priority';

  const buildTrendChart = () => {
    const canvas = document.getElementById('monthlyTrend');
    if (!canvas || typeof Chart === 'undefined') return;
    if (trendChart) trendChart.destroy();

    const tokens = getThemeTokens();
    const ctx = canvas.getContext('2d');
    const skyGrad = ctx.createLinearGradient(0, 0, 0, 240);
    skyGrad.addColorStop(0, 'rgba(14, 165, 233, 0.30)');
    skyGrad.addColorStop(1, 'rgba(14, 165, 233, 0.01)');

    const orangeGrad = ctx.createLinearGradient(0, 0, 0, 240);
    orangeGrad.addColorStop(0, 'rgba(249, 115, 22, 0.28)');
    orangeGrad.addColorStop(1, 'rgba(249, 115, 22, 0.01)');

    const labels = trendData.labels && trendData.labels.length ? trendData.labels : ['No data'];
    const leads = trendData.leads || [];
    const admits = trendData.admissions || [];
    const maxVal = Math.max(0, ...leads, ...admits);

    let datasets;
    if (currentTrendMode === 'bar') {
      datasets = [
        {
          type: 'bar',
          label: 'Leads',
          data: leads,
          backgroundColor: '#0ea5e9',
          hoverBackgroundColor: '#0284c7',
          borderRadius: 6,
          maxBarThickness: 26,
        },
        {
          type: 'bar',
          label: 'Admissions',
          data: admits,
          backgroundColor: '#f97316',
          hoverBackgroundColor: '#ea580c',
          borderRadius: 6,
          maxBarThickness: 26,
        },
      ];
    } else if (currentTrendMode === 'area') {
      datasets = [
        {
          type: 'line',
          label: 'Leads',
          data: leads,
          borderColor: '#0ea5e9',
          backgroundColor: skyGrad,
          fill: true,
          tension: 0.36,
          borderWidth: 2.5,
          pointRadius: 3.5,
          pointHoverRadius: 5.5,
          pointBackgroundColor: '#0ea5e9',
          pointBorderColor: tokens.surface,
          pointBorderWidth: 2,
        },
        {
          type: 'line',
          label: 'Admissions',
          data: admits,
          borderColor: '#f97316',
          backgroundColor: orangeGrad,
          fill: true,
          tension: 0.36,
          borderWidth: 2.5,
          pointRadius: 3.5,
          pointHoverRadius: 5.5,
          pointBackgroundColor: '#f97316',
          pointBorderColor: tokens.surface,
          pointBorderWidth: 2,
        },
      ];
    } else {
      datasets = [
        {
          type: 'bar',
          label: 'Leads',
          data: leads,
          backgroundColor: 'rgba(14, 165, 233, 0.85)',
          hoverBackgroundColor: '#0284c7',
          borderRadius: 7,
          maxBarThickness: 28,
          order: 2,
        },
        {
          type: 'line',
          label: 'Admissions',
          data: admits,
          borderColor: '#f97316',
          backgroundColor: orangeGrad,
          fill: true,
          tension: 0.36,
          borderWidth: 2.6,
          pointRadius: 4,
          pointHoverRadius: 6,
          pointBackgroundColor: '#f97316',
          pointBorderColor: tokens.surface,
          pointBorderWidth: 2,
          order: 1,
        },
      ];
    }

    trendChart = new Chart(canvas, {
      type: 'bar',
      data: { labels, datasets },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        animation: reducedMotion() ? false : { duration: 420 },
        interaction: { mode: 'index', intersect: false },
        scales: {
          x: {
            grid: { display: false },
            border: { display: false },
            ticks: { color: tokens.muted, font: { size: 11.5, weight: '600' } },
          },
          y: {
            beginAtZero: true,
            suggestedMax: maxVal < 5 ? 5 : undefined,
            border: { display: false },
            grid: { color: tokens.grid },
            ticks: { precision: 0, color: tokens.muted, font: { size: 11 } },
          },
        },
        plugins: {
          legend: {
            position: 'top',
            align: 'end',
            labels: {
              color: tokens.text,
              usePointStyle: true,
              pointStyle: 'circle',
              boxWidth: 8,
              padding: 14,
              font: { size: 11.5, weight: '600' },
            },
          },
          tooltip: {
            backgroundColor: tokens.tooltipBg,
            borderColor: tokens.tooltipBorder,
            borderWidth: 1,
            padding: 10,
            cornerRadius: 8,
          },
        },
      },
    });
  };

  const buildStatusDoughnut = () => {
    const canvas = document.getElementById('statusDoughnut');
    if (!canvas || typeof Chart === 'undefined') return;
    if (statusChart) statusChart.destroy();

    const tokens = getThemeTokens();
    const total = statusData.reduce((s, d) => s + (Number(d.value) || 0), 0);
    const hasData = total > 0;
    const colors = statusData.map((_, i) => PALETTE[i % PALETTE.length]);

    statusChart = new Chart(canvas, {
      type: 'doughnut',
      plugins: [centerReadoutPlugin],
      data: {
        labels: hasData ? statusData.map((d) => d.label) : ['No leads'],
        datasets: [
          {
            data: hasData ? statusData.map((d) => d.value) : [1],
            backgroundColor: hasData ? colors : [tokens.emptyRing],
            borderWidth: hasData ? 3 : 0,
            borderColor: tokens.surface,
            hoverOffset: hasData ? 5 : 0,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        cutout: '72%',
        animation: reducedMotion() ? false : { duration: 420 },
        plugins: {
          legend: { display: false },
          tooltip: {
            enabled: hasData,
            backgroundColor: tokens.tooltipBg,
            padding: 10,
            cornerRadius: 8,
          },
          tmCenterReadout: {
            value: total,
            label: total === 1 ? 'Lead' : 'Total Leads',
          },
        },
      },
    });

    renderLegend(
      'statusDoughnutLegend',
      statusData,
      colors,
      'No leads recorded in this period yet.',
    );
  };

  const buildFunnelBar = () => {
    const canvas = document.getElementById('funnelBar');
    if (!canvas || typeof Chart === 'undefined') return;
    if (funnelChart) funnelChart.destroy();

    const tokens = getThemeTokens();
    const labels = funnelData.map((s) =>
      s.label === 'Interested / Counselling' ? 'Interested' : s.label === 'Admissions Confirmed' ? 'Admitted' : s.label,
    );
    const values = funnelData.map((s) => Number(s.count) || 0);
    const percents = funnelData.map((s) => Number(s.percent) || 0);
    const maxVal = Math.max(0, ...values);
    const barColors = ['#0284c7', '#0ea5e9', '#6366f1', '#8b5cf6', '#f97316', '#10b981'];

    funnelChart = new Chart(canvas, {
      type: 'bar',
      data: {
        labels,
        datasets: [
          {
            label: 'Students',
            data: values,
            backgroundColor: barColors,
            borderRadius: 6,
            maxBarThickness: 18,
          },
        ],
      },
      options: {
        indexAxis: 'y',
        responsive: true,
        maintainAspectRatio: false,
        animation: reducedMotion() ? false : { duration: 420 },
        scales: {
          x: {
            beginAtZero: true,
            suggestedMax: maxVal < 5 ? 5 : undefined,
            border: { display: false },
            grid: { color: tokens.grid },
            ticks: { precision: 0, color: tokens.muted, font: { size: 11 } },
          },
          y: {
            border: { display: false },
            grid: { display: false },
            ticks: { color: tokens.text, font: { size: 11.5, weight: '600' } },
          },
        },
        plugins: {
          legend: { display: false },
          tooltip: {
            backgroundColor: tokens.tooltipBg,
            padding: 10,
            cornerRadius: 8,
            callbacks: {
              label(ctx) {
                const pct = percents[ctx.dataIndex] || 0;
                return ` ${ctx.raw} (${pct}%)`;
              },
            },
          },
        },
      },
    });
  };

  const buildSourcesBar = () => {
    const canvas = document.getElementById('sourcesBar');
    if (!canvas || typeof Chart === 'undefined') return;
    if (sourcesChart) sourcesChart.destroy();

    const tokens = getThemeTokens();
    const hasData = sourcesData.length > 0;
    const labels = hasData
      ? sourcesData.map((s) => s.label)
      : ['Website', 'Partner', 'Facebook', 'Instagram', 'Referral'];
    const values = hasData ? sourcesData.map((s) => Number(s.count) || 0) : [0, 0, 0, 0, 0];
    const maxVal = Math.max(0, ...values);
    const barColors = labels.map((_, i) => PALETTE[i % PALETTE.length]);

    sourcesChart = new Chart(canvas, {
      type: 'bar',
      data: {
        labels,
        datasets: [
          {
            label: 'Leads',
            data: values,
            backgroundColor: hasData ? barColors : tokens.emptyRing,
            borderRadius: 6,
            maxBarThickness: 18,
          },
        ],
      },
      options: {
        indexAxis: 'y',
        responsive: true,
        maintainAspectRatio: false,
        animation: reducedMotion() ? false : { duration: 420 },
        scales: {
          x: {
            beginAtZero: true,
            suggestedMax: maxVal < 5 ? 5 : undefined,
            border: { display: false },
            grid: { color: tokens.grid },
            ticks: { precision: 0, color: tokens.muted, font: { size: 11 } },
          },
          y: {
            border: { display: false },
            grid: { display: false },
            ticks: { color: tokens.text, font: { size: 11.5, weight: '600' } },
          },
        },
        plugins: {
          legend: { display: false },
          tooltip: {
            backgroundColor: tokens.tooltipBg,
            padding: 10,
            cornerRadius: 8,
          },
        },
      },
    });
  };

  const buildMixDoughnut = () => {
    const canvas = document.getElementById('mixDoughnut');
    if (!canvas || typeof Chart === 'undefined') return;
    if (mixChart) mixChart.destroy();

    const tokens = getThemeTokens();
    const isPartner = currentMixMode === 'partners';
    const items = isPartner ? partnerData : priorityData;
    const colorMap = isPartner ? PARTNER_COLORS : PRIORITY_COLORS;
    const colors = items.map((d, i) => colorMap[d.key] || PALETTE[i % PALETTE.length]);
    const total = items.reduce((s, d) => s + (Number(d.value) || 0), 0);
    const hasData = total > 0;

    const kickerEl = document.getElementById('mix-kicker');
    const titleEl = document.getElementById('mix-title');
    if (kickerEl) kickerEl.textContent = isPartner ? 'PARTNER NETWORK' : 'URGENCY MIX';
    if (titleEl) titleEl.textContent = isPartner ? 'Partner Status' : 'Lead Priority';

    mixChart = new Chart(canvas, {
      type: 'doughnut',
      plugins: [centerReadoutPlugin],
      data: {
        labels: hasData ? items.map((d) => d.label) : ['No data'],
        datasets: [
          {
            data: hasData ? items.map((d) => d.value) : [1],
            backgroundColor: hasData ? colors : [tokens.emptyRing],
            borderWidth: hasData ? 3 : 0,
            borderColor: tokens.surface,
            hoverOffset: hasData ? 5 : 0,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        cutout: '68%',
        animation: reducedMotion() ? false : { duration: 420 },
        plugins: {
          legend: { display: false },
          tooltip: {
            enabled: hasData,
            backgroundColor: tokens.tooltipBg,
            padding: 10,
            cornerRadius: 8,
          },
          tmCenterReadout: {
            value: total,
            label: isPartner ? (total === 1 ? 'Partner' : 'Partners') : 'Leads',
          },
        },
      },
    });

    renderLegend(
      'mixDoughnutLegend',
      items,
      colors,
      isPartner ? 'No partners registered yet.' : 'No leads with priority in this range.',
    );
  };

  const renderAllCharts = () => {
    if (typeof Chart === 'undefined') return;
    buildTrendChart();
    buildStatusDoughnut();
    buildFunnelBar();
    buildSourcesBar();
    buildMixDoughnut();
  };

  // Interactive Mode Switchers
  document.querySelectorAll('[data-trend-mode]').forEach((btn) => {
    btn.addEventListener('click', () => {
      currentTrendMode = btn.dataset.trendMode || 'combo';
      document.querySelectorAll('[data-trend-mode]').forEach((b) => {
        b.setAttribute('aria-pressed', String(b === btn));
      });
      buildTrendChart();
    });
  });

  document.querySelectorAll('[data-mix-mode]').forEach((btn) => {
    btn.addEventListener('click', () => {
      currentMixMode = btn.dataset.mixMode || 'priority';
      document.querySelectorAll('[data-mix-mode]').forEach((b) => {
        b.setAttribute('aria-pressed', String(b === btn));
      });
      buildMixDoughnut();
    });
  });

  // Live Light / Dark Theme Re-Render Observer
  const themeObserver = new MutationObserver((mutations) => {
    for (const m of mutations) {
      if (m.attributeName === 'data-bs-theme') {
        renderAllCharts();
        break;
      }
    }
  });
  themeObserver.observe(document.documentElement, { attributes: true, attributeFilter: ['data-bs-theme'] });

  renderAllCharts();

  // Interactive Compact Monthly Calendar
  const grid = document.getElementById('crm-cal-grid');
  const monthLabel = document.getElementById('crm-cal-month-label');
  const prevBtn = document.getElementById('crm-cal-prev');
  const nextBtn = document.getElementById('crm-cal-next');
  const todayLabel = document.getElementById('crm-cal-today-label');

  if (grid && monthLabel) {
    const today = new Date();
    let viewYear = today.getFullYear();
    let viewMonth = today.getMonth();
    const months = [
      'January', 'February', 'March', 'April', 'May', 'June',
      'July', 'August', 'September', 'October', 'November', 'December',
    ];
    if (todayLabel) {
      todayLabel.textContent = `${today.getDate()} ${months[today.getMonth()].slice(0, 3)} ${today.getFullYear()}`;
    }

    const renderCal = () => {
      monthLabel.textContent = `${months[viewMonth]} ${viewYear}`;
      grid.innerHTML = '';
      const firstDay = new Date(viewYear, viewMonth, 1).getDay();
      const daysInMonth = new Date(viewYear, viewMonth + 1, 0).getDate();
      for (let i = 0; i < firstDay; i += 1) {
        const empty = document.createElement('span');
        empty.className = 'crm-cal-day is-empty';
        grid.appendChild(empty);
      }
      for (let d = 1; d <= daysInMonth; d += 1) {
        const cell = document.createElement('span');
        cell.className = 'crm-cal-day';
        cell.textContent = String(d);
        if (d === today.getDate() && viewMonth === today.getMonth() && viewYear === today.getFullYear()) {
          cell.classList.add('is-today');
          cell.setAttribute('aria-current', 'date');
        }
        grid.appendChild(cell);
      }
    };

    if (prevBtn) {
      prevBtn.addEventListener('click', () => {
        viewMonth -= 1;
        if (viewMonth < 0) {
          viewMonth = 11;
          viewYear -= 1;
        }
        renderCal();
      });
    }
    if (nextBtn) {
      nextBtn.addEventListener('click', () => {
        viewMonth += 1;
        if (viewMonth > 11) {
          viewMonth = 0;
          viewYear += 1;
        }
        renderCal();
      });
    }
    renderCal();
  }
});
