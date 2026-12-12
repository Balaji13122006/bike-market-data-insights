(() => {
  'use strict';

  const CSV_URL = 'data/cleaned_bike_sales_india.csv';
  const REFERENCE_YEAR = 2026;
  const BUDGET_MAX = 150000;
  const PREMIUM_MIN = 275000;
  const TOTAL_EXPECTED = 10000;
  const PALETTE = ['#2e86ab', '#0f9d9d', '#b8912a', '#7c5cbf', '#c26a3a', '#16896b', '#5d7089', '#c0392b', '#4f6fa8'];

  const COLUMNS = [
    'state', 'avg_daily_distance_km', 'brand', 'model', 'price_inr', 'year_of_manufacture',
    'engine_capacity_cc', 'fuel_type', 'mileage_kmpl', 'owner_type', 'registration_year',
    'insurance_status', 'seller_type', 'resale_price_inr', 'city_tier', 'price_inr_scaled',
    'mileage_kmpl_scaled', 'engine_capacity_cc_scaled', 'avg_daily_distance_km_scaled',
    'resale_price_inr_scaled', 'bike_age', 'depreciation', 'depreciation_percentage'
  ];

  const NUMERIC_FIELDS = new Set([
    'avg_daily_distance_km', 'price_inr', 'year_of_manufacture', 'engine_capacity_cc',
    'mileage_kmpl', 'registration_year', 'resale_price_inr', 'price_inr_scaled',
    'mileage_kmpl_scaled', 'engine_capacity_cc_scaled', 'avg_daily_distance_km_scaled',
    'resale_price_inr_scaled', 'bike_age', 'depreciation', 'depreciation_percentage'
  ]);

  const INTEGER_FIELDS = new Set(['year_of_manufacture', 'engine_capacity_cc', 'registration_year', 'bike_age']);
  const MONEY_FIELDS = new Set(['price_inr', 'resale_price_inr', 'depreciation']);

  const COLUMN_LABELS = {
    state: 'State',
    avg_daily_distance_km: 'Avg Daily Distance (km)',
    brand: 'Brand',
    model: 'Model',
    price_inr: 'Price (INR)',
    year_of_manufacture: 'Mfg Year',
    engine_capacity_cc: 'Engine (cc)',
    fuel_type: 'Fuel Type',
    mileage_kmpl: 'Mileage (km/l)',
    owner_type: 'Owner',
    registration_year: 'Reg. Year',
    insurance_status: 'Insurance',
    seller_type: 'Seller',
    resale_price_inr: 'Resale Price (INR)',
    city_tier: 'City Tier',
    price_inr_scaled: 'Price (scaled)',
    mileage_kmpl_scaled: 'Mileage (scaled)',
    engine_capacity_cc_scaled: 'Engine (scaled)',
    avg_daily_distance_km_scaled: 'Distance (scaled)',
    resale_price_inr_scaled: 'Resale (scaled)',
    bike_age: 'Bike Age',
    depreciation: 'Depreciation (INR)',
    depreciation_percentage: 'Depreciation (%)'
  };

  const COLUMN_META = {
    state: ['object', 'Categorical', 'Registration state of the bike.'],
    avg_daily_distance_km: ['float64', 'Numeric measure', 'Average daily riding distance in kilometres.'],
    brand: ['object', 'Categorical', 'Bike manufacturer.'],
    model: ['object', 'Categorical', 'Bike model name.'],
    price_inr: ['int64', 'Numeric measure', 'Listed bike price in Indian rupees.'],
    year_of_manufacture: ['int64', 'Numeric measure', 'Year the bike was manufactured (2015–2024).'],
    engine_capacity_cc: ['int64', 'Numeric measure', 'Engine displacement in cubic centimetres.'],
    fuel_type: ['object', 'Categorical', 'Fuel type: Petrol, Electric or Hybrid.'],
    mileage_kmpl: ['float64', 'Numeric measure', 'Recorded mileage or efficiency value.'],
    owner_type: ['object', 'Categorical', 'Owner history: First, Second or Third.'],
    registration_year: ['int64', 'Numeric measure', 'Vehicle registration year.'],
    insurance_status: ['object', 'Categorical', 'Current insurance status.'],
    seller_type: ['object', 'Categorical', 'Seller category: Individual or Dealer.'],
    resale_price_inr: ['float64', 'Numeric measure', 'Recorded resale value in Indian rupees.'],
    city_tier: ['object', 'Categorical', 'City classification: Tier 1, Tier 2 or Tier 3.'],
    price_inr_scaled: ['float64', 'Scaled feature', 'StandardScaler transformation of price_inr.'],
    mileage_kmpl_scaled: ['float64', 'Scaled feature', 'StandardScaler transformation of mileage_kmpl.'],
    engine_capacity_cc_scaled: ['float64', 'Scaled feature', 'StandardScaler transformation of engine_capacity_cc.'],
    avg_daily_distance_km_scaled: ['float64', 'Scaled feature', 'StandardScaler transformation of avg_daily_distance_km.'],
    resale_price_inr_scaled: ['float64', 'Scaled feature', 'StandardScaler transformation of resale_price_inr.'],
    bike_age: ['int64', 'Engineered measure', 'Reference year 2026 minus year of manufacture.'],
    depreciation: ['float64', 'Engineered measure', 'Price minus resale price.'],
    depreciation_percentage: ['float64', 'Engineered measure', 'Depreciation divided by price, multiplied by 100.']
  };

  const PAGE_INFO = {
    dashboard: {
      title: 'Dashboard Overview',
      subtitle: 'Live KPIs and business intelligence from the cleaned dataset',
      filters: true
    },
    overview: {
      title: 'Dataset Overview',
      subtitle: 'Structure, quality and column dictionary of the cleaned dataset',
      filters: false
    },
    preprocessing: {
      title: 'Data Preprocessing',
      subtitle: 'Cleaning, standardisation, transformation and feature engineering workflow',
      filters: false
    },
    brand: {
      title: 'Brand Analysis',
      subtitle: 'Price, resale, retention, depreciation and mileage by manufacturer',
      filters: true
    },
    compare: {
      title: 'Brand Comparison',
      subtitle: 'Side-by-side comparison of selected brands using live dataset values',
      filters: false
    },
    geo: {
      title: 'Geographical Analysis',
      subtitle: 'Record coverage and average price across Indian states',
      filters: true
    },
    segment: {
      title: 'Market Segmentation',
      subtitle: 'Budget, Mid-range and Premium price-band performance',
      filters: true
    },
    fuel: {
      title: 'Fuel and Mileage',
      subtitle: 'Fuel-type distribution, recorded mileage and engine relationships',
      filters: true
    },
    resale: {
      title: 'Resale and Depreciation',
      subtitle: 'Resale value, retention corridors and age-related depreciation',
      filters: true
    },
    stats: {
      title: 'Statistical Analysis',
      subtitle: 'Descriptive statistics, distributions and Pearson correlations',
      filters: true
    },
    explorer: {
      title: 'Dataset Explorer',
      subtitle: 'Search, sort, page and download the cleaned records',
      filters: true
    },
    insights: {
      title: 'Business Insights',
      subtitle: 'Factual findings, assumptions and recommendations',
      filters: false
    },
    reports: {
      title: 'Reports and Downloads',
      subtitle: 'PDF, Word, CSV, insight files and analytical figures',
      filters: false
    },
    about: {
      title: 'About Project',
      subtitle: 'Objectives, methodology, technologies and responsible-use notes',
      filters: false
    }
  };

  const state = {
    records: [],
    loaded: false,
    filters: { brand: '', model: '', state: '', fuel: '', year: '', segment: '', minPrice: null, maxPrice: null },
    charts: new Map(),
    heatmapLayout: null,
    explorer: { search: '', page: 1, pageSize: 25, sortKey: 'price_inr', sortDir: 'desc' },
    galleryIndex: 0,
    compare: { brands: [], state: '', fuel: '', year: '', active: false }
  };

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));
  const esc = (value) => String(value ?? '').replace(/[&<>"']/g, (char) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[char]));
  const unique = (values) => Array.from(new Set(values.filter((value) => value !== null && value !== undefined && value !== '')));
  const clamp = (value, min, max) => Math.min(Math.max(value, min), max);
  const debounce = (fn, wait = 180) => {
    let timer;
    return (...args) => {
      clearTimeout(timer);
      timer = setTimeout(() => fn(...args), wait);
    };
  };

  const formatInt = (value) => Number.isFinite(Number(value)) ? new Intl.NumberFormat('en-IN', { maximumFractionDigits: 0 }).format(Number(value)) : '—';
  const formatNumber = (value, digits = 2) => Number.isFinite(Number(value)) ? new Intl.NumberFormat('en-IN', { minimumFractionDigits: digits, maximumFractionDigits: digits }).format(Number(value)) : '—';
  const formatINR = (value, digits = 0) => Number.isFinite(Number(value)) ? new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', minimumFractionDigits: digits, maximumFractionDigits: digits }).format(Number(value)) : '—';
  const formatPct = (value, digits = 2) => Number.isFinite(Number(value)) ? `${formatNumber(value, digits)}%` : '—';

  function formatCompactINR(value) {
    if (!Number.isFinite(Number(value))) return '—';
    const amount = Number(value);
    if (Math.abs(amount) >= 10000000) return `₹${formatNumber(amount / 10000000, 1)}Cr`;
    if (Math.abs(amount) >= 100000) return `₹${formatNumber(amount / 100000, 1)}L`;
    if (Math.abs(amount) >= 1000) return `₹${formatNumber(amount / 1000, 1)}k`;
    return `₹${formatNumber(amount, 0)}`;
  }

  function formatCell(key, value) {
    if (value === null || value === undefined || value === '' || (typeof value === 'number' && !Number.isFinite(value))) return '—';
    if (MONEY_FIELDS.has(key)) return formatINR(value, 2);
    if (key === 'depreciation_percentage') return formatPct(value);
    if (key.endsWith('_scaled')) return formatNumber(value, 4);
    if (INTEGER_FIELDS.has(key)) return formatInt(value);
    if (NUMERIC_FIELDS.has(key)) return formatNumber(value, 2);
    return String(value);
  }

  function segmentFor(price) {
    if (!Number.isFinite(price)) return '';
    if (price <= BUDGET_MAX) return 'Budget';
    if (price <= PREMIUM_MIN) return 'Mid-range';
    return 'Premium';
  }

  function sum(values) {
    return values.reduce((total, value) => total + (Number.isFinite(value) ? value : 0), 0);
  }

  function mean(values) {
    const clean = values.filter(Number.isFinite);
    return clean.length ? sum(clean) / clean.length : 0;
  }

  function quantileSorted(sorted, q) {
    if (!sorted.length) return 0;
    const position = (sorted.length - 1) * q;
    const base = Math.floor(position);
    const rest = position - base;
    if (sorted[base + 1] !== undefined) return sorted[base] + rest * (sorted[base + 1] - sorted[base]);
    return sorted[base];
  }

  function median(values) {
    const sorted = values.filter(Number.isFinite).sort((a, b) => a - b);
    return quantileSorted(sorted, 0.5);
  }

  function mode(values) {
    const clean = values.filter(Number.isFinite);
    if (!clean.length) return 0;
    const counts = new Map();
    clean.forEach((value) => counts.set(value, (counts.get(value) || 0) + 1));
    let best = clean[0];
    let bestCount = 0;
    counts.forEach((count, value) => {
      if (count > bestCount || (count === bestCount && value < best)) {
        best = value;
        bestCount = count;
      }
    });
    return best;
  }

  function variance(values) {
    const clean = values.filter(Number.isFinite);
    if (clean.length < 2) return 0;
    const avg = mean(clean);
    return sum(clean.map((value) => (value - avg) ** 2)) / (clean.length - 1);
  }

  function stdDev(values) {
    return Math.sqrt(variance(values));
  }

  function skewness(values) {
    const clean = values.filter(Number.isFinite);
    const n = clean.length;
    if (n < 3) return 0;
    const avg = mean(clean);
    const deviation = stdDev(clean);
    if (!deviation) return 0;
    const cubed = sum(clean.map((value) => ((value - avg) / deviation) ** 3));
    return (n / ((n - 1) * (n - 2))) * cubed;
  }

  function pearson(left, right) {
    const pairs = left.map((value, index) => [value, right[index]]).filter(([a, b]) => Number.isFinite(a) && Number.isFinite(b));
    const n = pairs.length;
    if (n < 2) return 0;
    const avgA = mean(pairs.map(([a]) => a));
    const avgB = mean(pairs.map(([, b]) => b));
    let numerator = 0;
    let denominatorA = 0;
    let denominatorB = 0;
    pairs.forEach(([a, b]) => {
      const deltaA = a - avgA;
      const deltaB = b - avgB;
      numerator += deltaA * deltaB;
      denominatorA += deltaA ** 2;
      denominatorB += deltaB ** 2;
    });
    const denominator = Math.sqrt(denominatorA * denominatorB);
    return denominator ? numerator / denominator : 0;
  }

  function numbers(records, key) {
    return records.map((record) => record[key]).filter(Number.isFinite);
  }

  function groupRecords(records, key) {
    const map = new Map();
    records.forEach((record) => {
      const value = record[key];
      if (!map.has(value)) map.set(value, []);
      map.get(value).push(record);
    });
    return map;
  }

  function aggregate(records, key, labels = {}) {
    return Array.from(groupRecords(records, key), ([value, rows]) => {
      const totalPrice = sum(rows.map((row) => row.price_inr));
      const totalResale = sum(rows.map((row) => row.resale_price_inr));
      return {
        key: value,
        label: labels[value] || String(value),
        records: rows.length,
        avgPrice: mean(rows.map((row) => row.price_inr)),
        avgResale: mean(rows.map((row) => row.resale_price_inr)),
        retention: totalPrice ? (totalResale / totalPrice) * 100 : 0,
        avgDepreciation: mean(rows.map((row) => row.depreciation_percentage)),
        avgMileage: mean(rows.map((row) => row.mileage_kmpl)),
        avgAge: mean(rows.map((row) => row.bike_age)),
        rows
      };
    });
  }

  function sampleRecords(records, limit = 3000) {
    if (records.length <= limit) return records.slice();
    const step = records.length / limit;
    const sampled = [];
    for (let index = 0; index < limit; index += 1) sampled.push(records[Math.floor(index * step)]);
    return sampled;
  }

  function getFilteredRecords() {
    const filters = state.filters;
    return state.records.filter((record) => {
      if (filters.brand && record.brand !== filters.brand) return false;
      if (filters.model && record.model !== filters.model) return false;
      if (filters.state && record.state !== filters.state) return false;
      if (filters.fuel && record.fuel_type !== filters.fuel) return false;
      if (filters.year && String(record.year_of_manufacture) !== String(filters.year)) return false;
      if (filters.segment && record.segment !== filters.segment) return false;
      if (filters.minPrice !== null && record.price_inr < filters.minPrice) return false;
      if (filters.maxPrice !== null && record.price_inr > filters.maxPrice) return false;
      return true;
    });
  }

  function normalizeRow(raw) {
    const row = {};
    COLUMNS.forEach((key) => {
      const value = raw[key];
      if (NUMERIC_FIELDS.has(key)) {
        const parsed = Number(String(value ?? '').replace(/,/g, '').trim());
        row[key] = Number.isFinite(parsed) ? parsed : NaN;
      } else {
        row[key] = String(value ?? '').trim();
      }
    });
    if (!Number.isFinite(row.bike_age)) row.bike_age = REFERENCE_YEAR - row.year_of_manufacture;
    if (!Number.isFinite(row.depreciation)) row.depreciation = row.price_inr - row.resale_price_inr;
    if (!Number.isFinite(row.depreciation_percentage)) row.depreciation_percentage = row.price_inr ? (row.depreciation / row.price_inr) * 100 : 0;
    row.segment = segmentFor(row.price_inr);
    return row;
  }

  function setChartEmpty(id, empty) {
    const canvas = document.getElementById(id);
    const body = canvas ? canvas.closest('.chart-body') : document.getElementById(id);
    if (body) body.classList.toggle('empty', Boolean(empty));
  }

  function setNote(id, html) {
    const element = document.getElementById(id);
    if (element) element.innerHTML = html;
  }

  function refreshIcons() {
    if (window.lucide && typeof window.lucide.createIcons === 'function') window.lucide.createIcons();
  }

  function showToast(message, type = 'default') {
    const toast = $('#toast');
    if (!toast) return;
    toast.textContent = message;
    toast.className = `toast show${type === 'error' ? ' error' : ''}`;
    clearTimeout(showToast.timer);
    showToast.timer = setTimeout(() => { toast.classList.remove('show'); }, 2600);
  }

  function hideLoader() {
    const loader = $('#app-loader');
    if (loader) setTimeout(() => loader.classList.add('hidden'), 240);
  }

  function failLoader(message) {
    const loader = $('#app-loader');
    if (!loader) return;
    const ring = $('.loader-ring', loader);
    const title = $('h2', loader);
    const text = $('p', loader);
    if (ring) ring.classList.add('error');
    if (title) title.textContent = 'Unable to load the dashboard';
    if (text) text.textContent = message;
  }

  function populateSelect(id, values, allLabel, formatter = (value) => value) {
    const select = document.getElementById(id);
    if (!select) return;
    const previous = select.value;
    select.innerHTML = `<option value="">${esc(allLabel)}</option>` + values.map((value) => `<option value="${esc(value)}">${esc(formatter(value))}</option>`).join('');
    if (values.map(String).includes(previous)) select.value = previous;
  }

  function updateModelOptions(brand = '') {
    const models = unique(state.records.filter((record) => !brand || record.brand === brand).map((record) => record.model)).sort((a, b) => a.localeCompare(b));
    const select = $('#filter-model');
    const previous = select ? select.value : '';
    populateSelect('filter-model', models, 'All models');
    if (select && models.includes(previous)) select.value = previous;
  }

  function initFilterOptions() {
    populateSelect('filter-brand', unique(state.records.map((record) => record.brand)).sort(), 'All brands');
    populateSelect('filter-state', unique(state.records.map((record) => record.state)).sort(), 'All states');
    populateSelect('filter-fuel', unique(state.records.map((record) => record.fuel_type)).sort(), 'All fuel types');
    populateSelect('filter-year', unique(state.records.map((record) => record.year_of_manufacture)).sort((a, b) => a - b), 'All years', (value) => String(value));
    updateModelOptions('');
  }

  function readFilters() {
    const min = Number.parseFloat($('#filter-min-price')?.value);
    const max = Number.parseFloat($('#filter-max-price')?.value);
    return {
      brand: $('#filter-brand')?.value || '',
      model: $('#filter-model')?.value || '',
      state: $('#filter-state')?.value || '',
      fuel: $('#filter-fuel')?.value || '',
      year: $('#filter-year')?.value || '',
      segment: $('#filter-segment')?.value || '',
      minPrice: Number.isFinite(min) ? min : null,
      maxPrice: Number.isFinite(max) ? max : null
    };
  }

  function applyFilters() {
    const filters = readFilters();
    if (filters.minPrice !== null && filters.maxPrice !== null && filters.minPrice > filters.maxPrice) {
      showToast('Minimum price cannot exceed maximum price.', 'error');
      return;
    }
    state.filters = filters;
    state.explorer.page = 1;
    refreshAnalytics();
    renderExplorer();
    showToast(`Filters applied · ${formatInt(getFilteredRecords().length)} records in view`);
  }

  function resetFilters() {
    ['filter-brand', 'filter-model', 'filter-state', 'filter-fuel', 'filter-year', 'filter-segment', 'filter-min-price', 'filter-max-price'].forEach((id) => {
      const element = document.getElementById(id);
      if (element) element.value = '';
    });
    updateModelOptions('');
    state.filters = { brand: '', model: '', state: '', fuel: '', year: '', segment: '', minPrice: null, maxPrice: null };
    state.explorer.page = 1;
    refreshAnalytics();
    renderExplorer();
    showToast('All filters reset');
  }

  function updateFilterSummary() {
    const total = state.records.length;
    const visible = getFilteredRecords().length;
    const summary = $('#filter-summary');
    const badge = $('#kpi-record-badge');
    if (summary) summary.textContent = `Showing ${formatInt(visible)} of ${formatInt(total)} records`;
    if (badge) badge.textContent = `${formatInt(visible)} records`;
  }

  function currentPage() {
    const hash = window.location.hash.replace('#', '');
    return PAGE_INFO[hash] ? hash : 'dashboard';
  }

  function closeMobileSidebar() {
    document.body.classList.remove('sidebar-open');
  }

  function navigate(page, updateHash = true) {
    const info = PAGE_INFO[page] ? page : 'dashboard';
    if (updateHash && window.location.hash !== `#${info}`) {
      window.location.hash = info;
      return;
    }
    $$('.page').forEach((section) => section.classList.toggle('active', section.id === `page-${info}`));
    $$('.nav-item').forEach((link) => link.classList.toggle('active', link.dataset.page === info));
    const title = $('#page-title');
    const subtitle = $('#page-subtitle');
    if (title) title.textContent = PAGE_INFO[info].title;
    if (subtitle) subtitle.textContent = PAGE_INFO[info].subtitle;
    const filterPanel = $('#filter-panel');
    if (filterPanel) filterPanel.classList.toggle('hidden', !PAGE_INFO[info].filters);
    closeMobileSidebar();
    window.scrollTo({ top: 0, behavior: 'smooth' });
    if (state.loaded) requestAnimationFrame(() => renderChartsForPage(info));
  }

  function applyTheme(theme) {
    document.documentElement.dataset.theme = theme;
    try { localStorage.setItem('bsi-theme', theme); } catch (error) { /* ignored */ }
    const button = $('#theme-toggle');
    if (button) button.innerHTML = `<i data-lucide="${theme === 'dark' ? 'sun' : 'moon'}"></i>`;
    refreshIcons();
    if (state.loaded) requestAnimationFrame(() => renderChartsForPage(currentPage()));
  }

  function initTheme() {
    let stored = null;
    try { stored = localStorage.getItem('bsi-theme'); } catch (error) { stored = null; }
    const preferred = stored || (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
    applyTheme(preferred);
  }

  function updateSidebarButton() {
    const button = $('#sidebar-collapse');
    if (!button) return;
    const collapsed = document.body.classList.contains('sidebar-collapsed');
    button.innerHTML = `<i data-lucide="${collapsed ? 'panel-left-open' : 'panel-left-close'}"></i>`;
    button.setAttribute('title', collapsed ? 'Expand sidebar' : 'Collapse sidebar');
    button.setAttribute('aria-label', collapsed ? 'Expand sidebar' : 'Collapse sidebar');
    refreshIcons();
  }

  function initSidebar() {
    let collapsed = false;
    try { collapsed = localStorage.getItem('bsi-collapsed') === '1'; } catch (error) { collapsed = false; }
    document.body.classList.toggle('sidebar-collapsed', collapsed);
    updateSidebarButton();
  }

  function initGalleryModal() {
    const modal = $('#image-modal');
    if (!modal) return;
    modal.addEventListener('click', (event) => {
      if (event.target.closest('[data-close-modal]')) closeGallery();
    });
    $('#modal-prev')?.addEventListener('click', () => moveGallery(-1));
    $('#modal-next')?.addEventListener('click', () => moveGallery(1));
    document.addEventListener('keydown', (event) => {
      if (modal.hidden) return;
      if (event.key === 'Escape') closeGallery();
      if (event.key === 'ArrowLeft') moveGallery(-1);
      if (event.key === 'ArrowRight') moveGallery(1);
    });
  }

  function bindEvents() {
    document.addEventListener('click', (event) => {
      const nav = event.target.closest('[data-nav], [data-page]');
      if (nav) {
        const page = nav.dataset.nav || nav.dataset.page;
        if (PAGE_INFO[page]) {
          event.preventDefault();
          closeMobileSidebar();
          navigate(page);
        }
      }
      const gallery = event.target.closest('[data-gallery-index]');
      if (gallery) {
        event.preventDefault();
        openGallery(Number(gallery.dataset.galleryIndex));
      }
      const chartButton = event.target.closest('[data-chart]');
      if (chartButton) downloadChart(chartButton.dataset.chart);
      const svgButton = event.target.closest('[data-svg-download]');
      if (svgButton) downloadSvg(svgButton.dataset.svgDownload);
    });

    window.addEventListener('hashchange', () => navigate(currentPage(), false));
    $('#filter-brand')?.addEventListener('change', (event) => updateModelOptions(event.target.value));
    $('#apply-filters')?.addEventListener('click', applyFilters);
    $('#reset-filters')?.addEventListener('click', resetFilters);
    $('#theme-toggle')?.addEventListener('click', () => {
      applyTheme(document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark');
    });
    $('#sidebar-collapse')?.addEventListener('click', () => {
      document.body.classList.toggle('sidebar-collapsed');
      try { localStorage.setItem('bsi-collapsed', document.body.classList.contains('sidebar-collapsed') ? '1' : '0'); } catch (error) { /* ignored */ }
      updateSidebarButton();
      if (state.loaded) requestAnimationFrame(() => renderChartsForPage(currentPage()));
    });
    $('#menu-btn')?.addEventListener('click', () => document.body.classList.toggle('sidebar-open'));
    $('#sidebar-overlay')?.addEventListener('click', closeMobileSidebar);
    $('#explorer-page-size')?.addEventListener('change', (event) => {
      state.explorer.pageSize = Number(event.target.value) || 25;
      state.explorer.page = 1;
      renderExplorer();
    });
    $('#explorer-search')?.addEventListener('input', debounce((event) => {
      state.explorer.search = event.target.value.trim().toLowerCase();
      state.explorer.page = 1;
      renderExplorer();
    }, 160));
    $('#explorer-download-filtered')?.addEventListener('click', downloadFilteredCsv);
    $('#explorer-thead')?.addEventListener('click', (event) => {
      const header = event.target.closest('[data-sort]');
      if (!header) return;
      const key = header.dataset.sort;
      if (state.explorer.sortKey === key) {
        state.explorer.sortDir = state.explorer.sortDir === 'asc' ? 'desc' : 'asc';
      } else {
        state.explorer.sortKey = key;
        state.explorer.sortDir = NUMERIC_FIELDS.has(key) ? 'desc' : 'asc';
      }
      state.explorer.page = 1;
      renderExplorer();
    });
    $('#explorer-pagination')?.addEventListener('click', (event) => {
      const button = event.target.closest('[data-page]');
      if (!button || button.disabled) return;
      state.explorer.page = Number(button.dataset.page);
      renderExplorer();
    });
    window.addEventListener('resize', debounce(() => {
      if (!state.loaded) return;
      if (currentPage() === 'stats') {
        renderHeatmap(getFilteredRecords());
      }
      if (currentPage() === 'compare' && state.compare.active) {
        renderCompareCharts();
      }
    }, 250));
  }

  function bindHeatmapEvents() {
    const canvas = document.getElementById('chart-corr-heatmap');
    if (!canvas || canvas.dataset.bound === '1') return;
    canvas.dataset.bound = '1';
    canvas.addEventListener('mousemove', (event) => {
      const layout = state.heatmapLayout;
      const tooltip = $('#heatmap-tooltip');
      if (!layout || !tooltip) return;
      const rect = canvas.getBoundingClientRect();
      const x = (event.clientX - rect.left) * (layout.width / rect.width);
      const y = (event.clientY - rect.top) * (layout.height / rect.height);
      const column = Math.floor((x - layout.left) / layout.cell);
      const row = Math.floor((y - layout.top) / layout.cell);
      if (column < 0 || row < 0 || column >= layout.labels.length || row >= layout.labels.length) {
        tooltip.hidden = true;
        return;
      }
      const value = layout.matrix[row][column];
      const bodyRect = canvas.closest('.chart-body').getBoundingClientRect();
      tooltip.textContent = `${layout.labels[row]} × ${layout.labels[column]}: r = ${formatNumber(value, 3)}`;
      tooltip.style.left = `${event.clientX - bodyRect.left}px`;
      tooltip.style.top = `${event.clientY - bodyRect.top}px`;
      tooltip.hidden = false;
    });
    canvas.addEventListener('mouseleave', () => {
      const tooltip = $('#heatmap-tooltip');
      if (tooltip) tooltip.hidden = true;
    });
  }

  function loadData() {
    if (!window.Papa) {
      failLoader('Papa Parse is unavailable. Confirm the local vendor files are present and serve the site over HTTP.');
      return;
    }
    Papa.parse(CSV_URL, {
      download: true,
      header: true,
      skipEmptyLines: 'greedy',
      complete: (result) => {
        try {
          state.records = result.data.map(normalizeRow).filter((row) => Number.isFinite(row.price_inr) && row.price_inr > 0 && row.brand && row.state);
          if (!state.records.length) throw new Error('No valid records were found in the CSV file.');
          state.loaded = true;
          initFilterOptions();
          initCompareControls();
          initExplorer();
          renderStaticContent();
          refreshAnalytics();
          renderExplorer();
          navigate(currentPage(), false);
          bindHeatmapEvents();
          hideLoader();
        } catch (error) {
          failLoader(error.message || 'The dataset could not be prepared.');
          showToast(error.message || 'The dataset could not be prepared.', 'error');
        }
      },
      error: () => {
        failLoader('The CSV could not be loaded. Run a local server from the frontend folder, then open http://localhost:8000.');
        showToast('Dataset request failed. Use a local HTTP server.', 'error');
      }
    });
  }

  function tableEmpty(colspan, message = 'No records match the selected filters.') {
    return `<tr><td colspan="${colspan}" class="muted" style="text-align:center;padding:26px">${esc(message)}</td></tr>`;
  }

  function emptyCard(icon, title, message) {
    return `<div class="empty-state"><i data-lucide="${icon}"></i><strong>${esc(title)}</strong><span>${esc(message)}</span></div>`;
  }

  function renderStaticContent() {
    renderOverview();
    renderPreprocessing();
    renderGallery();
  }

  function refreshAnalytics() {
    updateFilterSummary();
    renderKPIs();
    renderBrandAnalytics();
    renderGeoAnalytics();
    renderSegmentAnalytics();
    renderFuelAnalytics();
    renderResaleAnalytics();
    renderStatsAnalytics();
    renderInsights();
    renderChartsForPage(currentPage());
  }

  function renderKPIs() {
    const records = getFilteredRecords();
    const count = records.length;
    const brandStats = aggregate(records, 'brand').sort((a, b) => b.avgPrice - a.avgPrice);
    const avgPrice = mean(records.map((record) => record.price_inr));
    const avgResale = mean(records.map((record) => record.resale_price_inr));
    const totalPrice = sum(records.map((record) => record.price_inr));
    const totalResale = sum(records.map((record) => record.resale_price_inr));
    const retention = totalPrice ? (totalResale / totalPrice) * 100 : 0;
    const avgDepreciation = mean(records.map((record) => record.depreciation_percentage));
    const avgMileage = mean(records.map((record) => record.mileage_kmpl));
    const avgAge = mean(records.map((record) => record.bike_age));
    const minPrice = count ? Math.min(...records.map((record) => record.price_inr)) : null;
    const maxPrice = count ? Math.max(...records.map((record) => record.price_inr)) : null;
    const cards = [
      { label: 'Total records', value: count ? formatInt(count) : '—', hint: count ? `${formatPct(count / TOTAL_EXPECTED * 100, 1)} of the cleaned dataset` : 'No matching records', icon: 'database', tone: 'teal' },
      { label: 'Average price', value: count ? formatINR(avgPrice, 2) : '—', hint: brandStats.length ? `${brandStats[0].label} is highest at ${formatINR(brandStats[0].avgPrice, 0)}` : 'No brand detail', icon: 'tag', tone: 'navy' },
      { label: 'Average resale price', value: count ? formatINR(avgResale, 2) : '—', hint: count ? `Total resale value ${formatCompactINR(totalResale)}` : 'No matching records', icon: 'refresh-ccw', tone: 'blue' },
      { label: 'Resale retention', value: count ? formatPct(retention) : '—', hint: 'Total resale value ÷ total price', icon: 'percent', tone: 'green' },
      { label: 'Average depreciation', value: count ? formatPct(avgDepreciation) : '—', hint: 'Mean depreciation percentage', icon: 'trending-down', tone: 'orange' },
      { label: 'Average mileage', value: count ? `${formatNumber(avgMileage, 2)} km/l` : '—', hint: 'Recorded efficiency; units require verification', icon: 'gauge', tone: 'violet' },
      { label: 'Average bike age', value: count ? `${formatNumber(avgAge, 2)} years` : '—', hint: 'Reference year 2026 minus manufacturing year', icon: 'calendar', tone: 'gold' },
      { label: 'Price range', value: count ? `${formatCompactINR(minPrice)} – ${formatCompactINR(maxPrice)}` : '—', hint: count ? `${formatINR(minPrice, 0)} to ${formatINR(maxPrice, 0)}` : 'No matching records', icon: 'arrow-left-right', tone: 'slate' }
    ];
    const grid = $('#kpi-grid');
    if (!grid) return;
    grid.innerHTML = cards.map((card) => `
      <article class="kpi-card kpi-${card.tone}">
        <div class="kpi-top"><span class="kpi-icon"><i data-lucide="${card.icon}"></i></span><span class="kpi-label">${esc(card.label)}</span></div>
        <div class="kpi-value" title="${esc(card.value)}">${esc(card.value)}</div>
        <div class="kpi-hint" title="${esc(card.hint)}">${esc(card.hint)}</div>
      </article>
    `).join('');
    refreshIcons();
  }

  function renderOverview() {
    const records = state.records;
    const stringColumns = COLUMNS.filter((key) => !NUMERIC_FIELDS.has(key));
    const numericColumns = COLUMNS.filter((key) => NUMERIC_FIELDS.has(key));
    const missingByColumn = COLUMNS.map((key) => ({
      key,
      count: records.filter((record) => record[key] === null || record[key] === undefined || record[key] === '' || (typeof record[key] === 'number' && !Number.isFinite(record[key]))).length
    }));
    const totalMissing = sum(missingByColumn.map((item) => item.count));
    const duplicates = records.length - new Set(records.map((record) => JSON.stringify(record))).size;
    const statGrid = $('#overview-stat-grid');
    if (statGrid) {
      const cards = [
        ['Records', formatInt(records.length), 'Cleaned analytical rows', 'rows-3'],
        ['Columns', formatInt(COLUMNS.length), '23 analytical fields', 'columns-3'],
        ['Categorical fields', formatInt(stringColumns.length), 'Text and identifier fields', 'type'],
        ['Numerical fields', formatInt(numericColumns.length), 'Measures and scaled features', 'sigma'],
        ['Missing values', formatInt(totalMissing), 'Across all cleaned columns', 'circle-slash'],
        ['Duplicate rows', formatInt(duplicates), 'Removed before analysis', 'copy-check'],
        ['States covered', formatInt(unique(records.map((record) => record.state)).length), 'Indian state coverage', 'map'],
        ['Brands covered', formatInt(unique(records.map((record) => record.brand)).length), 'Manufacturers represented', 'tags']
      ];
      statGrid.innerHTML = cards.map(([label, value, hint, icon]) => `
        <div class="stat-card"><div class="stat-label"><i data-lucide="${icon}"></i>${esc(label)}</div><div class="stat-value">${esc(value)}</div><div class="stat-hint">${esc(hint)}</div></div>
      `).join('');
    }
    const missingTotal = $('#overview-missing-total');
    if (missingTotal) missingTotal.textContent = `${formatInt(totalMissing)} missing`;
    const missingBody = $('#overview-missing-body');
    if (missingBody) {
      missingBody.innerHTML = missingByColumn.map((item) => `
        <tr><td>${esc(COLUMN_LABELS[item.key])}</td><td class="num">${formatInt(item.count)}</td><td class="num">${records.length ? formatPct(item.count / records.length * 100, 3) : '0.000%'}</td></tr>
      `).join('');
    }
    const qualityList = $('#overview-quality-list');
    if (qualityList) {
      const invalidPrices = records.filter((record) => !Number.isFinite(record.price_inr) || record.price_inr <= 0).length;
      const negativeMileage = records.filter((record) => record.mileage_kmpl < 0).length;
      const missingBrand = records.filter((record) => !record.brand).length;
      const extras = [
        ['Duplicate rows removed', formatInt(duplicates)],
        ['Complete records retained', formatInt(records.length)],
        ['Invalid or non-positive prices', formatInt(invalidPrices)],
        ['Negative mileage values', formatInt(negativeMileage)],
        ['Records without a brand', formatInt(missingBrand)],
        ['Missing values in cleaned data', formatInt(totalMissing)]
      ];
      qualityList.innerHTML = extras.map(([label, value]) => `<div class="quality-item"><span>${esc(label)}</span><strong>${esc(value)}</strong></div>`).join('');
    }
    const columnBadge = $('#overview-column-count');
    if (columnBadge) columnBadge.textContent = `${COLUMNS.length} columns`;
    const columnsBody = $('#overview-columns-body');
    if (columnsBody) {
      columnsBody.innerHTML = COLUMNS.map((key, index) => {
        const meta = COLUMN_META[key] || ['unknown', 'Field', 'Dataset field.'];
        return `<tr><td class="num">${index + 1}</td><td><strong>${esc(key)}</strong></td><td><span class="tag-mini">${esc(meta[0])}</span></td><td>${esc(meta[1])}</td><td>${esc(meta[2])}</td></tr>`;
      }).join('');
    }
    refreshIcons();
  }

  function iqrOutlierCount(records, key) {
    const values = numbers(records, key).sort((a, b) => a - b);
    if (values.length < 4) return 0;
    const q1 = quantileSorted(values, 0.25);
    const q3 = quantileSorted(values, 0.75);
    const iqr = q3 - q1;
    const low = q1 - 1.5 * iqr;
    const high = q3 + 1.5 * iqr;
    return values.filter((value) => value < low || value > high).length;
  }

  function renderPreprocessing() {
    const records = state.records;
    const duplicates = records.length - new Set(records.map((record) => JSON.stringify(record))).size;
    const totalMissing = COLUMNS.reduce((total, key) => total + records.filter((record) => record[key] === '' || record[key] === null || record[key] === undefined || (typeof record[key] === 'number' && !Number.isFinite(record[key]))).length, 0);
    const outlierCount = iqrOutlierCount(records, 'price_inr');
    const grid = $('#prep-cleaning-grid');
    if (grid) {
      const cards = [
        ['Source rows', formatInt(TOTAL_EXPECTED), 'Original dataset records', 'file-input'],
        ['Cleaned rows', formatInt(records.length), 'Analytical rows retained', 'rows-3'],
        ['Original columns', '15', 'Raw dataset fields', 'columns-2'],
        ['Analytical columns', formatInt(COLUMNS.length), 'Cleaned dataset fields', 'columns-3'],
        ['Duplicate records', formatInt(duplicates), 'Dropped with drop_duplicates()', 'copy-check'],
        ['Missing values', formatInt(totalMissing), 'Median/mode imputed where needed', 'circle-slash'],
        ['IQR price outliers', formatInt(outlierCount), 'Reported and reviewed', 'scan-search'],
        ['Engineered fields', '9', '8 in CSV plus runtime segment', 'wand-sparkles']
      ];
      grid.innerHTML = cards.map(([label, value, hint, icon]) => `
        <div class="stat-card"><div class="stat-label"><i data-lucide="${icon}"></i>${esc(label)}</div><div class="stat-value">${esc(value)}</div><div class="stat-hint">${esc(hint)}</div></div>
      `).join('');
    }
    const standardBody = $('#prep-standard-body');
    if (standardBody) {
      const rows = [
        ['Column names', 'Converted to snake_case and stripped of display punctuation.'],
        ['Text whitespace', 'Leading/trailing spaces removed; repeated internal spaces collapsed.'],
        ['Brand spelling', 'Title-cased and corrected for KTM, TVS, BMW and Royal Enfield.'],
        ['Categorical labels', 'Brand, fuel type, state and other labels title-cased consistently.'],
        ['Numeric dtypes', 'Coerced with pd.to_numeric; integer fields cast to int64.']
      ];
      standardBody.innerHTML = rows.map(([action, result]) => `<tr><td><strong>${esc(action)}</strong></td><td>${esc(result)}</td></tr>`).join('');
    }
    const transformBody = $('#prep-transform-body');
    if (transformBody) {
      const rows = [
        ['bike_age', '2026 minus year_of_manufacture.'],
        ['depreciation', 'price_inr minus resale_price_inr.'],
        ['depreciation_percentage', 'depreciation ÷ price_inr × 100, rounded to 2 decimals.'],
        ['Five *_scaled fields', 'StandardScaler transformations retaining the original columns.'],
        ['market_segment', 'Runtime Budget / Mid-range / Premium label from price thresholds.']
      ];
      transformBody.innerHTML = rows.map(([field, definition]) => `<tr><td><strong>${esc(field)}</strong></td><td>${esc(definition)}</td></tr>`).join('');
    }
    const newColsBody = $('#prep-newcols-body');
    if (newColsBody) {
      const rows = [
        ['price_inr_scaled', 'float64', 'Standardised listed price using StandardScaler.'],
        ['mileage_kmpl_scaled', 'float64', 'Standardised recorded mileage using StandardScaler.'],
        ['engine_capacity_cc_scaled', 'float64', 'Standardised engine capacity using StandardScaler.'],
        ['avg_daily_distance_km_scaled', 'float64', 'Standardised daily riding distance using StandardScaler.'],
        ['resale_price_inr_scaled', 'float64', 'Standardised resale price using StandardScaler.'],
        ['bike_age', 'int64', 'Reference year 2026 minus year of manufacture.'],
        ['depreciation', 'float64', 'Price minus resale price in INR.'],
        ['depreciation_percentage', 'float64', 'Depreciation as a percentage of listed price.'],
        ['market_segment', 'object', 'Runtime price band: Budget, Mid-range or Premium.']
      ];
      newColsBody.innerHTML = rows.map(([column, type, definition]) => `<tr><td><strong>${esc(column)}</strong></td><td><span class="tag-mini">${esc(type)}</span></td><td>${esc(definition)}</td></tr>`).join('');
    }
    refreshIcons();
  }

  function renderBrandAnalytics() {
    const records = getFilteredRecords();
    const stats = aggregate(records, 'brand').sort((a, b) => b.records - a.records);
    const badge = $('#brand-count-badge');
    if (badge) badge.textContent = `${formatInt(stats.length)} ${stats.length === 1 ? 'brand' : 'brands'}`;
    const body = $('#brand-table-body');
    if (!body) return;
    body.innerHTML = stats.length ? stats.map((item) => `
      <tr>
        <td><strong>${esc(item.label)}</strong></td>
        <td class="num">${formatInt(item.records)}</td>
        <td class="num">${formatINR(item.avgPrice, 2)}</td>
        <td class="num">${formatINR(item.avgResale, 2)}</td>
        <td class="num">${formatPct(item.retention)}</td>
        <td class="num">${formatPct(item.avgDepreciation)}</td>
        <td class="num">${formatNumber(item.avgMileage, 2)}</td>
        <td class="num">${formatNumber(item.avgAge, 2)}</td>
      </tr>
    `).join('') : tableEmpty(8);
    refreshIcons();
  }

  function renderGeoAnalytics() {
    const records = getFilteredRecords();
    const total = records.length;
    const stats = aggregate(records, 'state').sort((a, b) => b.records - a.records);
    const badge = $('#geo-count-badge');
    if (badge) badge.textContent = `${formatInt(stats.length)} ${stats.length === 1 ? 'state' : 'states'}`;
    const body = $('#geo-table-body');
    if (!body) return;
    body.innerHTML = stats.length ? stats.map((item) => `
      <tr>
        <td><strong>${esc(item.label)}</strong></td>
        <td class="num">${formatInt(item.records)}</td>
        <td class="num">${formatPct(total ? item.records / total * 100 : 0)}</td>
        <td class="num">${formatINR(item.avgPrice, 2)}</td>
        <td class="num">${formatINR(item.avgResale, 2)}</td>
        <td class="num">${formatPct(item.retention)}</td>
        <td class="num">${formatPct(item.avgDepreciation)}</td>
      </tr>
    `).join('') : tableEmpty(7);
    refreshIcons();
  }

  function renderSegmentAnalytics() {
    const records = getFilteredRecords();
    const total = records.length;
    const order = ['Budget', 'Mid-range', 'Premium'];
    const stats = aggregate(records, 'segment').sort((a, b) => order.indexOf(a.key) - order.indexOf(b.key));
    const body = $('#segment-table-body');
    if (!body) return;
    body.innerHTML = stats.length ? stats.map((item) => `
      <tr>
        <td><strong>${esc(item.label)}</strong></td>
        <td class="num">${formatInt(item.records)}</td>
        <td class="num">${formatPct(total ? item.records / total * 100 : 0)}</td>
        <td class="num">${formatINR(item.avgPrice, 2)}</td>
        <td class="num">${formatINR(item.avgResale, 2)}</td>
        <td class="num">${formatNumber(item.avgMileage, 2)}</td>
        <td class="num">${formatPct(item.avgDepreciation)}</td>
        <td class="num">${formatNumber(item.avgAge, 2)}</td>
      </tr>
    `).join('') : tableEmpty(8);
    refreshIcons();
  }

  function renderFuelAnalytics() {
    const records = getFilteredRecords();
    const total = records.length;
    const stats = aggregate(records, 'fuel_type').sort((a, b) => b.records - a.records);
    const badge = $('#fuel-count-badge');
    if (badge) badge.textContent = `${formatInt(stats.length)} ${stats.length === 1 ? 'fuel type' : 'fuel types'}`;
    const body = $('#fuel-table-body');
    if (!body) return;
    body.innerHTML = stats.length ? stats.map((item) => `
      <tr>
        <td><strong>${esc(item.label)}</strong></td>
        <td class="num">${formatInt(item.records)}</td>
        <td class="num">${formatPct(total ? item.records / total * 100 : 0)}</td>
        <td class="num">${formatNumber(item.avgMileage, 2)}</td>
        <td class="num">${formatINR(item.avgPrice, 2)}</td>
        <td class="num">${formatINR(item.avgResale, 2)}</td>
        <td class="num">${formatPct(item.avgDepreciation)}</td>
      </tr>
    `).join('') : tableEmpty(7);
    refreshIcons();
  }

  function renderResaleAnalytics() {
    const records = getFilteredRecords();
    const count = records.length;
    const totalPrice = sum(records.map((record) => record.price_inr));
    const totalResale = sum(records.map((record) => record.resale_price_inr));
    const retention = totalPrice ? (totalResale / totalPrice) * 100 : 0;
    const avgDepreciation = mean(records.map((record) => record.depreciation));
    const avgDepreciationPct = mean(records.map((record) => record.depreciation_percentage));
    const avgAge = mean(records.map((record) => record.bike_age));
    const brandStats = aggregate(records, 'brand').sort((a, b) => b.retention - a.retention);
    const corrAgeDep = pearson(records.map((record) => record.bike_age), records.map((record) => record.depreciation_percentage));
    const grid = $('#resale-stat-grid');
    if (grid) {
      const cards = [
        ['Overall retention', count ? formatPct(retention) : '—', 'Total resale value ÷ total price', 'percent'],
        ['Average depreciation', count ? formatINR(avgDepreciation, 2) : '—', 'Mean price minus resale value', 'trending-down'],
        ['Average depreciation %', count ? formatPct(avgDepreciationPct) : '—', 'Mean depreciation percentage', 'activity'],
        ['Average bike age', count ? `${formatNumber(avgAge, 2)} years` : '—', 'Reference year 2026', 'calendar'],
        ['Strongest retention', brandStats.length ? brandStats[0].label : '—', brandStats.length ? formatPct(brandStats[0].retention) : 'No brand detail', 'award'],
        ['Age vs depreciation r', count ? formatNumber(corrAgeDep, 3) : '—', 'Pearson correlation coefficient', 'sigma']
      ];
      grid.innerHTML = cards.map(([label, value, hint, icon]) => `
        <div class="stat-card"><div class="stat-label"><i data-lucide="${icon}"></i>${esc(label)}</div><div class="stat-value">${esc(value)}</div><div class="stat-hint">${esc(hint)}</div></div>
      `).join('');
    }
    const body = $('#resale-brand-table-body');
    if (body) {
      const rows = aggregate(records, 'brand').sort((a, b) => b.records - a.records);
      body.innerHTML = rows.length ? rows.map((item) => `
        <tr>
          <td><strong>${esc(item.label)}</strong></td>
          <td class="num">${formatInt(item.records)}</td>
          <td class="num">${formatINR(item.avgPrice, 2)}</td>
          <td class="num">${formatINR(item.avgResale, 2)}</td>
          <td class="num">${formatPct(item.retention)}</td>
          <td class="num">${formatPct(item.avgDepreciation)}</td>
        </tr>
      `).join('') : tableEmpty(6);
    }
    refreshIcons();
  }

  function correlationStrength(value) {
    const abs = Math.abs(value);
    if (abs >= 0.8) return 'Very strong';
    if (abs >= 0.6) return 'Strong';
    if (abs >= 0.4) return 'Moderate';
    if (abs >= 0.2) return 'Weak';
    if (abs >= 0.05) return 'Very weak';
    return 'Effectively none';
  }

  function renderStatsAnalytics() {
    const records = getFilteredRecords();
    const variables = [
      { key: 'price_inr', label: 'Price (INR)', type: 'money' },
      { key: 'resale_price_inr', label: 'Resale Price (INR)', type: 'money' },
      { key: 'mileage_kmpl', label: 'Mileage (km/l)', type: 'decimal' },
      { key: 'engine_capacity_cc', label: 'Engine Capacity (cc)', type: 'int' },
      { key: 'bike_age', label: 'Bike Age (years)', type: 'decimal' },
      { key: 'depreciation', label: 'Depreciation (INR)', type: 'money' },
      { key: 'depreciation_percentage', label: 'Depreciation (%)', type: 'percent' },
      { key: 'avg_daily_distance_km', label: 'Daily Distance (km)', type: 'decimal' }
    ];
    const formatStat = (value, type) => {
      if (!records.length) return '—';
      if (type === 'money') return formatINR(value, 2);
      if (type === 'percent') return formatPct(value);
      if (type === 'int') return formatInt(value);
      return formatNumber(value, 2);
    };
    const body = $('#stats-table-body');
    if (body) {
      body.innerHTML = variables.map((variable) => {
        const values = numbers(records, variable.key);
        const sorted = values.slice().sort((a, b) => a - b);
        const q1 = quantileSorted(sorted, 0.25);
        const q3 = quantileSorted(sorted, 0.75);
        return `<tr>
          <td><strong>${esc(variable.label)}</strong></td>
          <td class="num">${formatStat(mean(values), variable.type)}</td>
          <td class="num">${formatStat(median(values), variable.type)}</td>
          <td class="num">${formatStat(mode(values), variable.type)}</td>
          <td class="num">${formatStat(sorted.length ? sorted[0] : 0, variable.type)}</td>
          <td class="num">${formatStat(sorted.length ? sorted[sorted.length - 1] : 0, variable.type)}</td>
          <td class="num">${formatStat(stdDev(values), variable.type)}</td>
          <td class="num">${formatNumber(variance(values), 2)}</td>
          <td class="num">${formatStat(q1, variable.type)}</td>
          <td class="num">${formatStat(q3, variable.type)}</td>
          <td class="num">${formatStat(q3 - q1, variable.type)}</td>
          <td class="num">${records.length ? formatNumber(skewness(values), 3) : '—'}</td>
        </tr>`;
      }).join('') || tableEmpty(12);
    }
    const badge = $('#stats-row-badge');
    if (badge) badge.textContent = `${variables.length} variables`;
    const pairs = [
      ['price_inr', 'resale_price_inr', 'Price × Resale Price', 'Partly structural because depreciation uses both fields.'],
      ['price_inr', 'engine_capacity_cc', 'Price × Engine Capacity', 'Association between engine size and listed price.'],
      ['bike_age', 'depreciation_percentage', 'Bike Age × Depreciation %', 'Whether older bikes lose a larger share of value.'],
      ['engine_capacity_cc', 'mileage_kmpl', 'Engine Capacity × Mileage', 'Relationship between displacement and recorded efficiency.'],
      ['mileage_kmpl', 'price_inr', 'Mileage × Price', 'Whether efficiency tracks listed price.'],
      ['price_inr', 'depreciation_percentage', 'Price × Depreciation %', 'Whether expensive bikes retain value differently.']
    ];
    const corrGrid = $('#stat-corr-cards');
    if (corrGrid) {
      corrGrid.innerHTML = pairs.map(([left, right, label, note]) => {
        const value = pearson(records.map((record) => record[left]), records.map((record) => record[right]));
        const color = value >= 0.5 ? 'var(--success)' : value <= -0.5 ? 'var(--danger)' : 'var(--accent)';
        return `
          <div class="corr-card" style="--corr-color:${color}">
            <div class="corr-label">${esc(label)}</div>
            <div class="corr-value">${records.length ? formatNumber(value, 3) : '—'}</div>
            <p>${esc(correlationStrength(value))} ${value < 0 ? 'negative' : 'positive'} association. ${esc(note)}</p>
          </div>
        `;
      }).join('');
    }
    const priceSkew = skewness(numbers(records, 'price_inr'));
    const mileageSkew = skewness(numbers(records, 'mileage_kmpl'));
    const depSkew = skewness(numbers(records, 'depreciation_percentage'));
    const ageSkew = skewness(numbers(records, 'bike_age'));
    const describeSkew = (value) => {
      const abs = Math.abs(value);
      if (abs < 0.25) return 'near-symmetric';
      if (abs < 0.75) return 'moderately skewed';
      return 'strongly skewed';
    };
    const shapeNotes = $('#stats-shape-notes');
    if (shapeNotes) {
      shapeNotes.innerHTML = [
        `Price skewness is <strong>${formatNumber(priceSkew, 3)}</strong>, a ${describeSkew(priceSkew)} distribution.`,
        `Mileage skewness is <strong>${formatNumber(mileageSkew, 3)}</strong>; check fuel units before interpreting.`,
        `Depreciation percentage skewness is <strong>${formatNumber(depSkew, 3)}</strong>, ${describeSkew(depSkew)}.`,
        `Bike age skewness is <strong>${formatNumber(ageSkew, 3)}</strong>, reflecting the 2–11 year range.`,
        'The mean is sensitive to extreme values; the median and IQR provide a more robust summary.'
      ].map((item) => `<li>${item}</li>`).join('');
    }
    refreshIcons();
  }

  function renderInsights() {
    const records = getFilteredRecords();
    const brandStats = aggregate(records, 'brand');
    const stateStats = aggregate(records, 'state').sort((a, b) => b.records - a.records);
    const fuelStats = aggregate(records, 'fuel_type').sort((a, b) => b.records - a.records);
    const segmentStats = aggregate(records, 'segment');
    const prices = numbers(records, 'price_inr');
    const avgPrice = mean(prices);
    const medianPrice = median(prices);
    const priceSkew = skewness(prices);
    const totalPrice = sum(prices);
    const totalResale = sum(records.map((record) => record.resale_price_inr));
    const retention = totalPrice ? totalResale / totalPrice * 100 : 0;
    const avgDep = mean(records.map((record) => record.depreciation_percentage));
    const sortedByPrice = brandStats.slice().sort((a, b) => b.avgPrice - a.avgPrice);
    const sortedByRetention = brandStats.slice().sort((a, b) => b.retention - a.retention);
    const stateByPrice = stateStats.slice().sort((a, b) => b.avgPrice - a.avgPrice);
    const mostFrequentBrand = brandStats.slice().sort((a, b) => b.records - a.records)[0];
    const segmentCount = (label) => segmentStats.find((item) => item.key === label)?.records || 0;
    const fuelText = fuelStats.map((item) => `${esc(item.label)} ${formatNumber(item.avgMileage, 2)}`).join(', ');
    const highState = stateByPrice[0];
    const lowState = stateByPrice[stateByPrice.length - 1];
    const priceSpread = sortedByPrice.length ? sortedByPrice[0].avgPrice - sortedByPrice[sortedByPrice.length - 1].avgPrice : 0;
    const cards = [
      {
        icon: 'banknote',
        title: 'Price and resale',
        items: [
          ['fact', `Average price is ${formatINR(avgPrice, 2)} and median is ${formatINR(medianPrice, 2)}; skewness is ${formatNumber(priceSkew, 3)}.`],
          ['fact', `Overall resale retention is ${formatPct(retention)} with average depreciation of ${formatPct(avgDep)}.`],
          ['fact', `The observed resale corridor is part of a descriptive dataset, not a guaranteed market return.`]
        ]
      },
      {
        icon: 'tags',
        title: 'Brand dynamics',
        items: [
          ['fact', sortedByPrice.length ? `${esc(sortedByPrice[0].label)} has the highest average price at ${formatINR(sortedByPrice[0].avgPrice, 2)}; ${esc(sortedByPrice[sortedByPrice.length - 1].label)} has the lowest at ${formatINR(sortedByPrice[sortedByPrice.length - 1].avgPrice, 2)}.` : 'No brand-level records are available in the current view.'],
          ['fact', sortedByRetention.length ? `${esc(sortedByRetention[0].label)} leads retention at ${formatPct(sortedByRetention[0].retention)}; ${esc(sortedByRetention[sortedByRetention.length - 1].label)} is lowest at ${formatPct(sortedByRetention[sortedByRetention.length - 1].retention)}.` : 'No retention detail is available.'],
          ['assumption', `Average brand prices differ by about ${formatPct(avgPrice ? priceSpread / avgPrice * 100 : 0)} in the current view, so segment messaging may matter more than brand positioning.`]
        ]
      },
      {
        icon: 'map',
        title: 'Coverage and geography',
        items: [
          ['fact', stateStats.length ? `${esc(stateStats[0].label)} has the most records (${formatInt(stateStats[0].records)}), but state counts are comparatively close.` : 'No state-level records are available.'],
          ['fact', highState && lowState ? `Average price ranges from ${formatINR(lowState.avgPrice, 2)} in ${esc(lowState.label)} to ${formatINR(highState.avgPrice, 2)} in ${esc(highState.label)}.` : 'No state price range is available.'],
          ['assumption', 'Record counts describe dataset coverage, not regional sales volume or demand.']
        ]
      },
      {
        icon: 'fuel',
        title: 'Fuel and mileage',
        items: [
          ['fact', fuelStats.length ? `${fuelStats[0].label} is the most frequent fuel type with ${formatInt(fuelStats[0].records)} records (${formatPct(records.length ? fuelStats[0].records / records.length * 100 : 0)}).` : 'No fuel-type records are available.'],
          ['fact', `Mean recorded mileage by fuel type: ${fuelText || 'no records'}.`],
          ['assumption', 'Electric and hybrid mileage units differ from petrol km/l and require verification before marketing use.']
        ]
      },
      {
        icon: 'pie-chart',
        title: 'Market segments',
        items: [
          ['fact', `Budget contains ${formatInt(segmentCount('Budget'))} records; Mid-range ${formatInt(segmentCount('Mid-range'))}; Premium ${formatInt(segmentCount('Premium'))}.`],
          ['fact', segmentStats.length ? `Average segment mileage ranges from ${formatNumber(Math.min(...segmentStats.map((item) => item.avgMileage)), 2)} to ${formatNumber(Math.max(...segmentStats.map((item) => item.avgMileage)), 2)} km/l.` : 'No segment detail is available.'],
          ['assumption', 'Segments are analyst-defined price bands, not verified customer segments.']
        ]
      },
      {
        icon: 'clipboard-check',
        title: 'Assumptions',
        items: [
          ['assumption', 'Budget, Mid-range and Premium thresholds are analyst-defined from rounded 33rd and 67th percentiles.'],
          ['assumption', 'Customer segments are inferred from price and bike attributes only; no income or buyer data exists.'],
          ['assumption', 'Record counts are representation in the dataset, not sales volume; no transaction or sales-date field exists.']
        ]
      },
      {
        icon: 'lightbulb',
        title: 'Recommendations',
        items: [
          ['recommendation', 'Validate and standardise efficiency units, especially for electric and hybrid bikes, before marketing claims.'],
          ['recommendation', 'Plan inventory around the three observed price bands rather than relying only on brand positioning.'],
          ['recommendation', 'Use the observed 59–60% retention corridor as a starting benchmark, then validate with local transactions.'],
          ['recommendation', 'Validate every recommendation with actual sales, cost and customer data before financial commitments.'],
          ['recommendation', 'Treat correlations as associations only; price and resale are partly structural.'],
          ['recommendation', mostFrequentBrand ? `${esc(mostFrequentBrand.label)} is the most represented brand, but this does not establish market leadership.` : 'Use brand counts only as dataset coverage.']
        ]
      }
    ];
    const grid = $('#insights-grid');
    if (!grid) return;
    grid.innerHTML = cards.map((card) => `
      <article class="insight-card">
        <div class="insight-card-head"><span class="insight-icon"><i data-lucide="${card.icon}"></i></span><h3>${esc(card.title)}</h3></div>
        <div class="insight-items">
          ${card.items.map(([tag, text]) => `<div class="insight-item"><span class="tag tag-${tag}">${esc(tag)}</span><span>${text}</span></div>`).join('')}
        </div>
      </article>
    `).join('');
    refreshIcons();
  }

  const GALLERY = [
    { file: 'chart_01_line_price_by_year.png', title: 'Price Trend by Manufacturing Year', caption: 'Average listed price by year of manufacture.', description: 'Shows how average price changes across manufacturing years 2015–2024.' },
    { file: 'chart_02_bar_price_by_brand.png', title: 'Average Price by Brand', caption: 'Brand-wise mean listed price.', description: 'Compares average listed price across the eight represented manufacturers.' },
    { file: 'chart_03_histogram_price.png', title: 'Bike Price Distribution', caption: 'Histogram of listed prices with 30 bins.', description: 'Profiles the distribution, central tendency and spread of bike prices.' },
    { file: 'chart_04_pie_fuel_type.png', title: 'Fuel Type Distribution', caption: 'Share of records by fuel type.', description: 'Shows the composition of Petrol, Electric and Hybrid records.' },
    { file: 'chart_05_scatter_engine_mileage.png', title: 'Engine Capacity vs Mileage', caption: 'Scatter plot coloured by fuel type.', description: 'Explores the relationship between engine capacity and recorded mileage.' },
    { file: 'chart_06_heatmap_correlation.png', title: 'Correlation Heatmap', caption: 'Pearson correlation across numerical fields.', description: 'Highlights the strength and direction of linear associations.' },
    { file: 'chart_07_box_price_by_brand.png', title: 'Price Distribution by Brand', caption: 'Box plot of price quartiles by brand.', description: 'Compares median, quartiles, whiskers and outliers across brands.' },
    { file: 'chart_08_segment_analysis.png', title: 'Market Segment Analysis', caption: 'Segment-level pricing and record profile.', description: 'Visualises Budget, Mid-range and Premium segment structure.' },
    { file: 'chart_09_state_analysis.png', title: 'State Analysis', caption: 'Geographical record and price patterns.', description: 'Compares state-level record representation and average price.' },
    { file: 'chart_10_brand_retention.png', title: 'Brand Resale Retention', caption: 'Resale price divided by listed price.', description: 'Shows the narrow resale-retention corridor across brands.' },
    { file: 'chart_11_price_resale_age_depreciation.png', title: 'Price, Resale, Age and Depreciation', caption: 'Combined resale and depreciation analysis.', description: 'Explores price, resale value, bike age and depreciation together.' }
  ];

  function renderGallery() {
    const grid = $('#reports-gallery');
    if (!grid) return;
    grid.innerHTML = GALLERY.map((item, index) => `
      <article class="gallery-card">
        <button class="gallery-thumb" type="button" data-gallery-index="${index}" aria-label="Preview ${esc(item.title)}">
          <img src="assets/charts/${esc(item.file)}" alt="${esc(item.title)}" loading="lazy">
        </button>
        <div class="gallery-meta">
          <h3>${esc(item.title)}</h3>
          <p>${esc(item.description)}</p>
          <div class="gallery-actions">
            <button class="btn btn-secondary btn-sm" type="button" data-gallery-index="${index}"><i data-lucide="maximize-2"></i> View</button>
            <a class="btn btn-ghost btn-sm" href="assets/charts/${esc(item.file)}" download="${esc(item.file)}"><i data-lucide="download"></i> PNG</a>
          </div>
        </div>
      </article>
    `).join('');
    refreshIcons();
  }

  function openGallery(index) {
    const modal = $('#image-modal');
    if (!modal) return;
    const safeIndex = clamp(index, 0, GALLERY.length - 1);
    state.galleryIndex = safeIndex;
    const item = GALLERY[safeIndex];
    const image = $('#modal-img');
    const title = $('#modal-title');
    const caption = $('#modal-caption');
    const counter = $('#modal-count');
    if (image) {
      image.src = `assets/charts/${item.file}`;
      image.alt = item.title;
    }
    if (title) title.textContent = item.title;
    if (caption) caption.textContent = item.caption;
    if (counter) counter.textContent = `${safeIndex + 1} / ${GALLERY.length}`;
    modal.hidden = false;
    document.body.style.overflow = 'hidden';
    refreshIcons();
  }

  function closeGallery() {
    const modal = $('#image-modal');
    if (!modal) return;
    modal.hidden = true;
    document.body.style.overflow = '';
  }

  function moveGallery(direction) {
    const next = (state.galleryIndex + direction + GALLERY.length) % GALLERY.length;
    openGallery(next);
  }

  function downloadCanvas(canvasId, filename) {
    const canvas = document.getElementById(canvasId);
    if (!canvas || canvas.width < 2 || canvas.height < 2) {
      showToast('No rendered chart is available to download.', 'error');
      return;
    }
    const output = document.createElement('canvas');
    output.width = canvas.width;
    output.height = canvas.height;
    const context = output.getContext('2d');
    const styles = getComputedStyle(document.documentElement);
    context.fillStyle = styles.getPropertyValue('--surface').trim() || '#ffffff';
    context.fillRect(0, 0, output.width, output.height);
    context.drawImage(canvas, 0, 0);
    const link = document.createElement('a');
    link.download = `${filename || canvasId}.png`;
    link.href = output.toDataURL('image/png');
    document.body.append(link);
    link.click();
    link.remove();
    showToast('Chart image downloaded');
  }

  function downloadChart(chartId) {
    if (state.charts.has(chartId) || document.getElementById(chartId)) {
      downloadCanvas(chartId, chartId);
    } else {
      showToast('No rendered chart is available to download.', 'error');
    }
  }

  function downloadSvg(containerId) {
    const container = document.getElementById(containerId);
    const svg = container?.querySelector('svg');
    if (!svg) {
      showToast('No SVG chart is available to download.', 'error');
      return;
    }
    const clone = svg.cloneNode(true);
    clone.setAttribute('xmlns', 'http://www.w3.org/2000/svg');
    const blob = new Blob([new XMLSerializer().serializeToString(clone)], { type: 'image/svg+xml;charset=utf-8' });
    const link = document.createElement('a');
    link.download = `${containerId}.svg`;
    link.href = URL.createObjectURL(blob);
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(link.href), 10000);
    showToast('Chart SVG downloaded');
  }

  function getExplorerRows() {
    const search = state.explorer.search;
    let rows = getFilteredRecords();
    if (search) {
      rows = rows.filter((record) => COLUMNS.some((key) => String(record[key] ?? '').toLowerCase().includes(search)) || String(record.segment).toLowerCase().includes(search));
    }
    const key = state.explorer.sortKey;
    const dir = state.explorer.sortDir === 'asc' ? 1 : -1;
    return rows.slice().sort((left, right) => {
      const a = left[key];
      const b = right[key];
      if (NUMERIC_FIELDS.has(key)) {
        const numericA = Number.isFinite(a) ? a : Number.NEGATIVE_INFINITY;
        const numericB = Number.isFinite(b) ? b : Number.NEGATIVE_INFINITY;
        if (numericA !== numericB) return (numericA - numericB) * dir;
        return 0;
      }
      return String(a ?? '').localeCompare(String(b ?? '')) * dir;
    });
  }

  function pageNumbers(current, total) {
    const pages = [];
    for (let page = 1; page <= total; page += 1) {
      if (page === 1 || page === total || Math.abs(page - current) <= 2) pages.push(page);
      else if (pages[pages.length - 1] !== '…') pages.push('…');
    }
    return pages;
  }

  function renderExplorer() {
    const rows = getExplorerRows();
    const pageSize = state.explorer.pageSize;
    const totalPages = Math.max(1, Math.ceil(rows.length / pageSize));
    state.explorer.page = clamp(state.explorer.page, 1, totalPages);
    const start = (state.explorer.page - 1) * pageSize;
    const pageRows = rows.slice(start, start + pageSize);
    const countBadge = $('#explorer-count');
    if (countBadge) countBadge.textContent = state.explorer.search ? `${formatInt(rows.length)} matching records` : `${formatInt(rows.length)} records`;
    const head = $('#explorer-thead');
    if (head) {
      head.innerHTML = `<tr>${COLUMNS.map((key) => {
        const indicator = state.explorer.sortKey === key ? `<span class="sort-ind">${state.explorer.sortDir === 'asc' ? '▲' : '▼'}</span>` : '';
        return `<th class="${NUMERIC_FIELDS.has(key) ? 'num' : ''}" data-sort="${esc(key)}" title="Sort by ${esc(COLUMN_LABELS[key])}">${esc(COLUMN_LABELS[key])}${indicator}</th>`;
      }).join('')}</tr>`;
    }
    const body = $('#explorer-tbody');
    if (body) {
      body.innerHTML = pageRows.length ? pageRows.map((record) => `<tr>${COLUMNS.map((key) => `<td class="${NUMERIC_FIELDS.has(key) ? 'num' : ''}" title="${esc(formatCell(key, record[key]))}">${esc(formatCell(key, record[key]))}</td>`).join('')}</tr>`).join('') : tableEmpty(COLUMNS.length);
    }
    const meta = $('#explorer-meta');
    if (meta) {
      const first = rows.length ? start + 1 : 0;
      const last = Math.min(start + pageSize, rows.length);
      meta.textContent = `Showing ${formatInt(first)}–${formatInt(last)} of ${formatInt(rows.length)} records · Page ${state.explorer.page} of ${totalPages} · Sorted by ${COLUMN_LABELS[state.explorer.sortKey]} ${state.explorer.sortDir === 'asc' ? 'ascending' : 'descending'}`;
    }
    const pagination = $('#explorer-pagination');
    if (pagination) {
      const numbers = pageNumbers(state.explorer.page, totalPages);
      pagination.innerHTML = `
        <button class="page-btn" type="button" data-page="1" ${state.explorer.page === 1 ? 'disabled' : ''}>First</button>
        <button class="page-btn" type="button" data-page="${Math.max(1, state.explorer.page - 1)}" ${state.explorer.page === 1 ? 'disabled' : ''}>Prev</button>
        ${numbers.map((page) => page === '…' ? '<span class="page-ellipsis">…</span>' : `<button class="page-btn ${page === state.explorer.page ? 'active' : ''}" type="button" data-page="${page}">${page}</button>`).join('')}
        <button class="page-btn" type="button" data-page="${Math.min(totalPages, state.explorer.page + 1)}" ${state.explorer.page === totalPages ? 'disabled' : ''}>Next</button>
        <button class="page-btn" type="button" data-page="${totalPages}" ${state.explorer.page === totalPages ? 'disabled' : ''}>Last</button>
      `;
    }
    refreshIcons();
  }

  function downloadFilteredCsv() {
    const rows = getExplorerRows();
    if (!rows.length) {
      showToast('No records are available to download.', 'error');
      return;
    }
    const payload = [COLUMNS].concat(rows.map((record) => COLUMNS.map((key) => record[key]))).map((row) => row.map((value) => value === undefined || value === null ? '' : value));
    const csv = Papa.unparse(payload);
    const blob = new Blob([`\ufeff${csv}`], { type: 'text/csv;charset=utf-8' });
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = `bike_sales_india_filtered_${new Date().toISOString().slice(0, 10)}.csv`;
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(link.href), 10000);
    showToast(`Filtered CSV downloaded · ${formatInt(rows.length)} records`);
  }

  function initExplorer() {
    state.explorer.page = 1;
    state.explorer.pageSize = Number($('#explorer-page-size')?.value) || 25;
    state.explorer.sortKey = 'price_inr';
    state.explorer.sortDir = 'desc';
  }

  /* ================= BRAND COMPARISON ================= */
  const COMPARE_COLORS = ['#2e86ab', '#b8912a', '#0f9d9d', '#7c5cbf'];

  function compareBrandColor(index) {
    return COMPARE_COLORS[index % COMPARE_COLORS.length];
  }

  function initCompareControls() {
    const brands = unique(state.records.map((r) => r.brand)).sort((a, b) => a.localeCompare(b));
    const states = unique(state.records.map((r) => r.state)).sort((a, b) => a.localeCompare(b));
    const fuels = unique(state.records.map((r) => r.fuel_type)).sort((a, b) => a.localeCompare(b));
    const years = unique(state.records.map((r) => r.year_of_manufacture)).sort((a, b) => a - b);
    const fill = (id, items, allLabel) => {
      const el = document.getElementById(id);
      if (!el) return;
      const current = el.value;
      el.innerHTML = `<option value="">${esc(allLabel)}</option>` + items.map((v) => `<option value="${esc(String(v))}">${esc(String(v))}</option>`).join('');
      if (items.map(String).includes(String(current))) el.value = current;
    };
    state.compare.allBrands = brands;
    ['compare-brand-1', 'compare-brand-2', 'compare-brand-3'].forEach((id, idx) => {
      populateCompareBrandSelect(id, idx, '');
    });
    fill('compare-state', states, 'All states');
    fill('compare-fuel', fuels, 'All fuel types');
    fill('compare-year', years, 'All years');
    syncCompareBrandOptions();
  }

  function populateCompareBrandSelect(id, idx, query) {
    const el = document.getElementById(id);
    if (!el) return;
    const brands = state.compare.allBrands || [];
    const current = el.value;
    const q = String(query || '').trim().toLowerCase();
    const label = idx === 2 ? 'Select brand (optional)' : 'Select brand';
    const filtered = brands.filter((b) => !q || b.toLowerCase().includes(q));
    const options = [`<option value="">${label}</option>`];
    // keep current visible even if filtered out
    if (current && !filtered.includes(current)) {
      options.push(`<option value="${esc(current)}">${esc(current)}</option>`);
    }
    filtered.forEach((b) => { options.push(`<option value="${esc(b)}">${esc(b)}</option>`); });
    el.innerHTML = options.join('');
    if (brands.includes(current) || (current && !filtered.includes(current))) el.value = current;
  }

  function getCompareSelection() {
    const ids = ['compare-brand-1', 'compare-brand-2', 'compare-brand-3'];
    return ids.map((id) => document.getElementById(id)?.value || '').filter(Boolean);
  }

  function syncCompareBrandOptions() {
    const ids = ['compare-brand-1', 'compare-brand-2', 'compare-brand-3'];
    const selected = ids.map((id) => document.getElementById(id)?.value || '');
    ids.forEach((id, idx) => {
      const el = document.getElementById(id);
      if (!el) return;
      Array.from(el.options).forEach((opt) => {
        if (!opt.value) { opt.disabled = false; return; }
        const takenElsewhere = selected.some((v, i) => i !== idx && v === opt.value);
        opt.disabled = takenElsewhere;
      });
    });
  }

  function setCompareValidation(message, ok = false) {
    const el = document.getElementById('compare-validation');
    if (!el) return;
    el.textContent = message || '';
    el.classList.toggle('ok', Boolean(ok && message));
  }

  function getCompareFilteredRecords() {
    const c = state.compare;
    return state.records.filter((record) => {
      if (c.state && record.state !== c.state) return false;
      if (c.fuel && record.fuel_type !== c.fuel) return false;
      if (c.year && String(record.year_of_manufacture) !== String(c.year)) return false;
      return true;
    });
  }

  function compareMetricSpec() {
    return [
      { key: 'records', label: 'Total bike records', hint: 'Dataset coverage (not actual sales)', type: 'int', better: 'high', tooltip: 'Number of rows in the cleaned dataset for this brand under the selected comparison filters. This is dataset coverage, not sales volume.' },
      { key: 'avgPrice', label: 'Average price', hint: 'Mean listed price (INR)', type: 'money', better: 'low', tooltip: 'Average of price_inr. Lower is more affordable for buyers.' },
      { key: 'medianPrice', label: 'Median price', hint: 'Typical listed price (INR)', type: 'money', better: 'low', tooltip: 'Median of price_inr, less affected by extremes.' },
      { key: 'minPrice', label: 'Minimum price', hint: 'Lowest listed price (INR)', type: 'money', better: 'low', tooltip: 'Minimum price_inr observed.' },
      { key: 'maxPrice', label: 'Maximum price', hint: 'Highest listed price (INR)', type: 'money', better: 'high', tooltip: 'Maximum price_inr observed (indicates premium reach, not inherently better).' , neutral: true},
      { key: 'avgMileage', label: 'Average mileage', hint: 'Recorded efficiency value', type: 'decimal', suffix: ' km/l', better: 'high', tooltip: 'Average of mileage_kmpl. Compared only when fuel contexts are comparable; Electric/Hybrid units require verification.', mileage: true },
      { key: 'avgEngine', label: 'Average engine capacity', hint: 'Mean engine size (cc)', type: 'decimal', suffix: ' cc', better: 'neutral', tooltip: 'Average engine_capacity_cc. Higher is not universally better; depends on use case.' , neutral: true},
      { key: 'avgResale', label: 'Average resale price', hint: 'Mean resale value (INR)', type: 'money', better: 'high', tooltip: 'Average of resale_price_inr. Higher indicates stronger resale value in this dataset.' },
      { key: 'avgDepPct', label: 'Average depreciation', hint: 'Mean depreciation percentage', type: 'percent', better: 'low', tooltip: 'Average of depreciation_percentage. Lower means slower value loss.' },
      { key: 'retention', label: 'Resale value retention', hint: 'Total resale ? total price', type: 'percent', better: 'high', tooltip: 'Sum(resale_price_inr) / Sum(price_inr) * 100. Higher means better value retained.' },
      { key: 'avgAge', label: 'Average bike age', hint: 'Reference year 2026', type: 'decimal', suffix: ' yrs', better: 'low', tooltip: 'Average bike_age (2026 - year_of_manufacture). Lower means newer stock in the dataset.' },
      { key: 'fuelDist', label: 'Fuel type distribution', hint: 'Share by fuel type', type: 'text', better: 'neutral', tooltip: 'Distribution of fuel_type records for the brand under current filters.', neutral: true },
      { key: 'topStates', label: 'Top state distribution', hint: 'Most represented states', type: 'text', better: 'neutral', tooltip: 'Top states by record count for this brand (dataset coverage).', neutral: true },
      { key: 'insuranceDist', label: 'Insurance status distribution', hint: 'Share by insurance status', type: 'text', better: 'neutral', tooltip: 'Distribution of insurance_status for the brand under current filters.', neutral: true }
    ];
  }

  function formatMetricValue(metric, value) {
    if (value === null || value === undefined || (typeof value === 'number' && !Number.isFinite(value))) return 'N/A';
    if (metric.type === 'money') return formatINR(value, 2);
    if (metric.type === 'percent') return formatPct(value);
    if (metric.type === 'int') return formatInt(value);
    if (metric.type === 'decimal') return `${formatNumber(value, 2)}${metric.suffix || ''}`;
    return String(value);
  }

  function computeBrandComparison(records, brand) {
    const rows = records.filter((r) => r.brand === brand);
    const count = rows.length;
    const prices = rows.map((r) => r.price_inr).filter(Number.isFinite);
    const resales = rows.map((r) => r.resale_price_inr).filter(Number.isFinite);
    const totalPrice = sum(prices);
    const totalResale = sum(resales);
    const fuelCounts = {};
    rows.forEach((r) => { fuelCounts[r.fuel_type] = (fuelCounts[r.fuel_type] || 0) + 1; });
    const stateCounts = {};
    rows.forEach((r) => { stateCounts[r.state] = (stateCounts[r.state] || 0) + 1; });
    const insCounts = {};
    rows.forEach((r) => { insCounts[r.insurance_status] = (insCounts[r.insurance_status] || 0) + 1; });
    const distText = (obj) => {
      const entries = Object.entries(obj).sort((a, b) => b[1] - a[1]);
      if (!entries.length) return 'N/A';
      return entries.map(([k, v]) => `${k}: ${formatInt(v)} (${formatPct(count ? v / count * 100 : 0, 1)})`).join(', ');
    };
    const topStates = Object.entries(stateCounts).sort((a, b) => b[1] - a[1]).slice(0, 3);
    const dominantFuel = Object.entries(fuelCounts).sort((a, b) => b[1] - a[1])[0];
    return {
      brand,
      rows,
      records: count,
      avgPrice: count ? mean(prices) : NaN,
      medianPrice: count ? median(prices) : NaN,
      minPrice: count ? Math.min(...prices) : NaN,
      maxPrice: count ? Math.max(...prices) : NaN,
      avgMileage: count ? mean(rows.map((r) => r.mileage_kmpl)) : NaN,
      avgEngine: count ? mean(rows.map((r) => r.engine_capacity_cc)) : NaN,
      avgResale: count ? mean(resales) : NaN,
      avgDepPct: count ? mean(rows.map((r) => r.depreciation_percentage)) : NaN,
      retention: totalPrice ? (totalResale / totalPrice) * 100 : NaN,
      avgAge: count ? mean(rows.map((r) => r.bike_age)) : NaN,
      fuelDist: distText(fuelCounts),
      topStates: topStates.length ? topStates.map(([k, v]) => `${k} (${formatInt(v)})`).join(', ') : 'N/A',
      insuranceDist: distText(insCounts),
      fuelCounts,
      stateCounts,
      dominantFuel: dominantFuel ? dominantFuel[0] : '',
      dominantFuelShare: dominantFuel && count ? dominantFuel[1] / count : 0
    };
  }

  function compareIsMileageComparable(stats) {
    // Comparable if user applied a fuel filter, OR all selected brands have a single dominant fuel type and it's the same.
    if (state.compare.fuel) return { comparable: true, reason: `Fuel filter applied (${state.compare.fuel}); mileage units are within the same fuel context.` };
    const fuels = stats.map((s) => s.dominantFuel).filter(Boolean);
    const allSame = fuels.length === stats.length && new Set(fuels).size === 1;
    if (allSame) return { comparable: true, reason: `All selected brands are predominantly ${fuels[0]} in this scope; mileage comparison is within the same dominant fuel context (units still require verification).` };
    return { comparable: false, reason: 'Selected brands have different dominant fuel mixes; mileage units/contexts may not be comparable across Electric/Hybrid/Petrol. Mileage winner is not declared.' };
  }

  function getBestWorst(metric, stats) {
    if (metric.neutral) return { best: new Set(), worst: new Set(), note: 'neutral' };
    const vals = stats.map((s) => ({ brand: s.brand, value: s[metric.key] }));
    const valid = vals.filter((v) => Number.isFinite(v.value));
    if (valid.length < 2) return { best: new Set(), worst: new Set(), note: 'insufficient' };
    const bestVal = metric.better === 'low' ? Math.min(...valid.map((v) => v.value)) : Math.max(...valid.map((v) => v.value));
    const worstVal = metric.better === 'low' ? Math.max(...valid.map((v) => v.value)) : Math.min(...valid.map((v) => v.value));
    const best = new Set(valid.filter((v) => v.value === bestVal).map((v) => v.brand));
    const worst = new Set(valid.filter((v) => v.value === worstVal && bestVal !== worstVal).map((v) => v.brand));
    return { best, worst, bestVal, worstVal };
  }

  function renderComparison() {
    const selected = getCompareSelection();
    const uniqueSelected = unique(selected);
    const empty = document.getElementById('compare-empty');
    const results = document.getElementById('compare-results');
    const badge = document.getElementById('compare-record-badge');

    if (selected.length < 2) {
      setCompareValidation('Select at least two brands to compare.');
      state.compare.active = false;
      if (empty) empty.classList.remove('hidden');
      if (results) results.classList.add('hidden');
      if (badge) badge.textContent = 'Select brands to compare';
      return;
    }
    if (uniqueSelected.length !== selected.length) {
      setCompareValidation('Each selected brand must be different.');
      state.compare.active = false;
      if (empty) empty.classList.remove('hidden');
      if (results) results.classList.add('hidden');
      return;
    }

    state.compare.brands = selected;
    state.compare.state = document.getElementById('compare-state')?.value || '';
    state.compare.fuel = document.getElementById('compare-fuel')?.value || '';
    state.compare.year = document.getElementById('compare-year')?.value || '';
    state.compare.active = true;

    const scope = getCompareFilteredRecords();
    const stats = selected.map((b) => computeBrandComparison(scope, b));
    const totalInScope = scope.length;
    const anyData = stats.some((s) => s.records > 0);

    if (!anyData) {
      setCompareValidation('No records found for the selected brands under the current comparison filters. Try clearing State/Fuel/Year filters.', false);
      if (empty) empty.classList.remove('hidden');
      if (results) results.classList.add('hidden');
      if (badge) badge.textContent = 'No matching records';
      return;
    }

    const missing = stats.filter((s) => s.records === 0).map((s) => s.brand);
    setCompareValidation(missing.length ? `No records for: ${missing.join(', ')} under current filters. Showing available brands.` : `Comparing ${stats.filter(s=>s.records>0).length} brands across ${formatInt(totalInScope)} filtered records.`, missing.length === 0);
    if (empty) empty.classList.add('hidden');
    if (results) results.classList.remove('hidden');
    if (badge) badge.textContent = `${selected.length} brands ? ${formatInt(totalInScope)} records in scope`;

    const ctx = document.getElementById('compare-context');
    const filters = [state.compare.state ? `State: ${state.compare.state}` : null, state.compare.fuel ? `Fuel: ${state.compare.fuel}` : null, state.compare.year ? `Year: ${state.compare.year}` : null].filter(Boolean);
    if (ctx) ctx.textContent = `Based on ${formatInt(totalInScope)} cleaned records${filters.length ? ` (filters: ${filters.join(', ')})` : ' (no comparison filters)'}. Favourable values are highlighted per metric; highlighting is not a universal ranking.`;

    renderCompareSummaryCards(stats);
    renderCompareTable(stats);
    renderCompareInsights(stats);
    renderCompareCharts(stats);
  }


  function chartTheme() {
    const styles = getComputedStyle(document.documentElement);
    return {
      surface: styles.getPropertyValue('--surface').trim() || '#ffffff',
      surface2: styles.getPropertyValue('--surface-2').trim() || '#f7fafc',
      text: styles.getPropertyValue('--text').trim() || '#14243d',
      textSoft: styles.getPropertyValue('--text-soft').trim() || '#3d5069',
      muted: styles.getPropertyValue('--muted').trim() || '#6b7c93',
      border: styles.getPropertyValue('--border').trim() || '#e1e8f0',
      accent: styles.getPropertyValue('--accent').trim() || '#2e86ab',
      teal: styles.getPropertyValue('--teal').trim() || '#0f9d9d',
      gold: styles.getPropertyValue('--gold').trim() || '#b8912a',
      danger: styles.getPropertyValue('--danger').trim() || '#c0392b',
      success: styles.getPropertyValue('--success').trim() || '#16896b',
      primary: styles.getPropertyValue('--primary').trim() || '#1f3864'
    };
  }

  function withAlpha(hex, alpha) {
    const value = String(hex || '').replace('#', '');
    if (value.length !== 3 && value.length !== 6) return hex;
    const normalized = value.length === 3 ? value.split('').map((char) => char + char).join('') : value;
    const number = Number.parseInt(normalized, 16);
    const red = (number >> 16) & 255;
    const green = (number >> 8) & 255;
    const blue = number & 255;
    return `rgba(${red}, ${green}, ${blue}, ${alpha})`;
  }

  function applyChartDefaults() {
    if (!window.Chart) return;
    const theme = chartTheme();
    Chart.defaults.font.family = getComputedStyle(document.body).fontFamily || 'Segoe UI, sans-serif';
    Chart.defaults.font.size = 11;
    Chart.defaults.color = theme.muted;
    Chart.defaults.borderColor = theme.border;
  }

  function destroyChart(id) {
    if (window.Chart && state.charts.has(id)) {
      state.charts.get(id).destroy();
      state.charts.delete(id);
    }
  }

  function createChart(id, config) {
    if (!window.Chart) {
      setChartEmpty(id, true);
      return null;
    }
    const canvas = document.getElementById(id);
    if (!canvas) return null;
    destroyChart(id);
    const body = canvas.closest('.chart-body');
    if (body) body.classList.remove('empty');
    applyChartDefaults();
    const chart = new Chart(canvas.getContext('2d'), config);
    state.charts.set(id, chart);
    return chart;
  }

  function emptyChart(id, noteId, message) {
    destroyChart(id);
    const canvas = document.getElementById(id);
    if (canvas) {
      canvas.width = 1;
      canvas.height = 1;
    }
    setChartEmpty(id, true);
    if (noteId) setNote(noteId, message || 'No records match the selected filters.');
  }

  function baseOptions(theme, settings = {}) {
    const {
      legend = false,
      xCurrency = false,
      yCurrency = false,
      xPercent = false,
      yPercent = false,
      xTitle = '',
      yTitle = '',
      xMaxRotation = 0
    } = settings;
    return {
      responsive: true,
      maintainAspectRatio: false,
      animation: { duration: 380 },
      interaction: { mode: 'nearest', intersect: false },
      plugins: {
        legend: {
          display: legend,
          position: 'bottom',
          labels: { color: theme.textSoft, usePointStyle: true, pointStyle: 'circle', boxWidth: 8, padding: 14, font: { size: 11 } }
        },
        tooltip: {
          backgroundColor: theme.text,
          titleColor: theme.surface,
          bodyColor: theme.surface,
          borderColor: theme.border,
          borderWidth: 1,
          padding: 10,
          displayColors: true
        }
      },
      scales: {
        x: {
          grid: { display: false, color: 'transparent' },
          border: { display: false },
          ticks: { color: theme.muted, maxRotation: xMaxRotation, autoSkip: true, callback: xCurrency ? (value) => formatCompactINR(value) : xPercent ? (value) => `${value}%` : undefined },
          title: xTitle ? { display: true, text: xTitle, color: theme.muted, font: { size: 11 } } : { display: false }
        },
        y: {
          grid: { color: theme.border, drawBorder: false },
          border: { display: false },
          ticks: { color: theme.muted, callback: yCurrency ? (value) => formatCompactINR(value) : yPercent ? (value) => `${value}%` : undefined },
          title: yTitle ? { display: true, text: yTitle, color: theme.muted, font: { size: 11 } } : { display: false }
        }
      }
    };
  }

  function currencyTooltip(theme, usePercent = false, suffix = '') {
    return {
      backgroundColor: theme.text,
      titleColor: theme.surface,
      bodyColor: theme.surface,
      borderColor: theme.border,
      borderWidth: 1,
      padding: 10,
      callbacks: {
        label: (context) => {
          const value = context.parsed.y ?? context.parsed.x ?? context.parsed;
          const label = context.dataset.label ? `${context.dataset.label}: ` : '';
          return `${label}${usePercent ? formatPct(value) : formatINR(value, 0)}${suffix}`;
        }
      }
    };
  }

  function renderChartsForPage(page) {
    if (!state.loaded) return;
    const renderers = {
      dashboard: renderDashboardCharts,
      brand: renderBrandCharts,
      geo: renderGeoCharts,
      segment: renderSegmentCharts,
      fuel: renderFuelCharts,
      resale: renderResaleCharts,
      stats: renderStatsCharts,
      compare: renderCompareCharts
    };
    if (renderers[page]) renderers[page]();
  }

  function renderDashboardCharts() {
    const records = getFilteredRecords();
    renderYearPriceChart(records);
    renderBrandPriceChart(records);
    renderFuelShareChart(records, 'chart-fuel-pie', 'note-fuel-pie');
    renderSegmentCountChart(records, 'chart-segment-doughnut', 'note-segment-doughnut');
  }

  function renderYearPriceChart(records) {
    const theme = chartTheme();
    const stats = aggregate(records, 'year_of_manufacture').sort((a, b) => a.key - b.key);
    if (!stats.length) {
      emptyChart('chart-year-price', 'note-year-price');
      return;
    }
    const labels = stats.map((item) => String(item.key));
    const values = stats.map((item) => item.avgPrice);
    const maxIndex = values.indexOf(Math.max(...values));
    const minIndex = values.indexOf(Math.min(...values));
    const options = baseOptions(theme, { yCurrency: true, yTitle: 'Average price' });
    options.plugins.tooltip = currencyTooltip(theme);
    options.interaction = { mode: 'index', intersect: false };
    createChart('chart-year-price', {
      type: 'line',
      data: {
        labels,
        datasets: [{
          label: 'Average price',
          data: values,
          borderColor: theme.accent,
          backgroundColor: withAlpha(theme.accent, 0.13),
          fill: true,
          tension: 0.32,
          pointRadius: 4,
          pointHoverRadius: 6,
          pointBackgroundColor: theme.surface,
          pointBorderColor: theme.accent,
          pointBorderWidth: 2
        }]
      },
      options
    });
    setNote('note-year-price', `Average price peaks at <strong>${formatINR(values[maxIndex], 0)}</strong> in <strong>${labels[maxIndex]}</strong> and is lowest at <strong>${formatINR(values[minIndex], 0)}</strong> in <strong>${labels[minIndex]}</strong>.`);
  }

  function renderBrandPriceChart(records) {
    const theme = chartTheme();
    const stats = aggregate(records, 'brand').sort((a, b) => b.avgPrice - a.avgPrice);
    if (!stats.length) {
      emptyChart('chart-brand-price', 'note-brand-price');
      return;
    }
    const options = baseOptions(theme, { xCurrency: true, xTitle: 'Average price' });
    options.indexAxis = 'y';
    options.plugins.tooltip = currencyTooltip(theme);
    createChart('chart-brand-price', {
      type: 'bar',
      data: {
        labels: stats.map((item) => item.label),
        datasets: [{
          label: 'Average price',
          data: stats.map((item) => item.avgPrice),
          backgroundColor: stats.map((item, index) => withAlpha(PALETTE[index % PALETTE.length], 0.78)),
          borderColor: stats.map((item, index) => PALETTE[index % PALETTE.length]),
          borderWidth: 1,
          borderRadius: 6,
          maxBarThickness: 26
        }]
      },
      options
    });
    setNote('note-brand-price', `<strong>${stats[0].label}</strong> has the highest average price at <strong>${formatINR(stats[0].avgPrice, 0)}</strong>; <strong>${stats[stats.length - 1].label}</strong> is lowest at <strong>${formatINR(stats[stats.length - 1].avgPrice, 0)}</strong>.`);
  }

  function fuelColor(label, index = 0) {
    const map = { Petrol: '#c26a3a', Electric: '#2e86ab', Hybrid: '#0f9d9d' };
    return map[label] || PALETTE[index % PALETTE.length];
  }

  function renderFuelShareChart(records, chartId, noteId, doughnut = true) {
    const theme = chartTheme();
    const stats = aggregate(records, 'fuel_type').sort((a, b) => b.records - a.records);
    if (!stats.length) {
      emptyChart(chartId, noteId);
      return;
    }
    const total = records.length;
    const colors = stats.map((item, index) => fuelColor(item.label, index));
    const options = baseOptions(theme, { legend: true });
    options.plugins.tooltip = {
      backgroundColor: theme.text,
      titleColor: theme.surface,
      bodyColor: theme.surface,
      borderColor: theme.border,
      borderWidth: 1,
      padding: 10,
      callbacks: { label: (context) => `${context.label}: ${formatInt(context.parsed)} records (${formatPct(total ? context.parsed / total * 100 : 0)})` }
    };
    createChart(chartId, {
      type: doughnut ? 'doughnut' : 'pie',
      data: {
        labels: stats.map((item) => item.label),
        datasets: [{
          data: stats.map((item) => item.records),
          backgroundColor: colors.map((color) => withAlpha(color, 0.78)),
          borderColor: colors,
          borderWidth: 2,
          hoverOffset: 6
        }]
      },
      options: { ...options, cutout: doughnut ? '58%' : undefined }
    });
    setNote(noteId, `<strong>${stats[0].label}</strong> is the most represented fuel type with <strong>${formatInt(stats[0].records)}</strong> records (${formatPct(total ? stats[0].records / total * 100 : 0)}).`);
  }

  function renderSegmentCountChart(records, chartId, noteId) {
    const theme = chartTheme();
    const order = ['Budget', 'Mid-range', 'Premium'];
    const stats = aggregate(records, 'segment').sort((a, b) => order.indexOf(a.key) - order.indexOf(b.key));
    if (!stats.length) {
      emptyChart(chartId, noteId);
      return;
    }
    const total = records.length;
    const colors = ['#b8912a', '#2e86ab', '#0f9d9d'];
    const options = baseOptions(theme, { legend: true });
    options.plugins.tooltip = {
      backgroundColor: theme.text,
      titleColor: theme.surface,
      bodyColor: theme.surface,
      borderColor: theme.border,
      borderWidth: 1,
      padding: 10,
      callbacks: { label: (context) => `${context.label}: ${formatInt(context.parsed)} records (${formatPct(total ? context.parsed / total * 100 : 0)})` }
    };
    createChart(chartId, {
      type: 'doughnut',
      data: {
        labels: stats.map((item) => item.label),
        datasets: [{
          data: stats.map((item) => item.records),
          backgroundColor: stats.map((item) => withAlpha(colors[order.indexOf(item.key)] || theme.accent, 0.78)),
          borderColor: stats.map((item) => colors[order.indexOf(item.key)] || theme.accent),
          borderWidth: 2,
          hoverOffset: 6
        }]
      },
      options: { ...options, cutout: '58%' }
    });
    const largest = stats.slice().sort((a, b) => b.records - a.records)[0];
    setNote(noteId, `<strong>${largest.label}</strong> is the largest band with <strong>${formatInt(largest.records)}</strong> records (${formatPct(total ? largest.records / total * 100 : 0)}).`);
  }

  function renderBrandCharts() {
    const records = getFilteredRecords();
    const theme = chartTheme();
    const stats = aggregate(records, 'brand').sort((a, b) => b.avgPrice - a.avgPrice);
    if (!stats.length) {
      emptyChart('chart-brand-price-resale', 'note-brand-price-resale');
      emptyChart('chart-brand-retention', 'note-brand-retention');
      renderBrandBoxPlot(records);
      return;
    }
    const options = baseOptions(theme, { legend: true, yCurrency: true, yTitle: 'Average value', xMaxRotation: 30 });
    options.plugins.tooltip = currencyTooltip(theme);
    createChart('chart-brand-price-resale', {
      type: 'bar',
      data: {
        labels: stats.map((item) => item.label),
        datasets: [
          { label: 'Average price', data: stats.map((item) => item.avgPrice), backgroundColor: withAlpha(theme.accent, 0.72), borderColor: theme.accent, borderWidth: 1, borderRadius: 5 },
          { label: 'Average resale price', data: stats.map((item) => item.avgResale), backgroundColor: withAlpha(theme.teal, 0.68), borderColor: theme.teal, borderWidth: 1, borderRadius: 5 }
        ]
      },
      options
    });
    const priceLeader = stats[0];
    const retentionLeader = stats.slice().sort((a, b) => b.retention - a.retention)[0];
    setNote('note-brand-price-resale', `<strong>${priceLeader.label}</strong> leads average price at <strong>${formatINR(priceLeader.avgPrice, 0)}</strong>; <strong>${retentionLeader.label}</strong> leads retention at <strong>${formatPct(retentionLeader.retention)}</strong>.`);
    const retentionStats = stats.slice().sort((a, b) => b.retention - a.retention);
    const retentionOptions = baseOptions(theme, { yPercent: true, yTitle: 'Retention', xMaxRotation: 30 });
    retentionOptions.scales.y.suggestedMin = 0;
    retentionOptions.scales.y.suggestedMax = 100;
    retentionOptions.plugins.tooltip = {
      backgroundColor: theme.text,
      titleColor: theme.surface,
      bodyColor: theme.surface,
      borderColor: theme.border,
      borderWidth: 1,
      padding: 10,
      callbacks: { label: (context) => `Retention: ${formatPct(context.parsed.y)}` }
    };
    createChart('chart-brand-retention', {
      type: 'bar',
      data: {
        labels: retentionStats.map((item) => item.label),
        datasets: [{
          label: 'Retention',
          data: retentionStats.map((item) => item.retention),
          backgroundColor: retentionStats.map((item, index) => withAlpha(PALETTE[index % PALETTE.length], 0.76)),
          borderColor: retentionStats.map((item, index) => PALETTE[index % PALETTE.length]),
          borderWidth: 1,
          borderRadius: 5,
          maxBarThickness: 34
        }]
      },
      options: retentionOptions
    });
    setNote('note-brand-retention', `Retention ranges from <strong>${formatPct(retentionStats[retentionStats.length - 1].retention)}</strong> for ${retentionStats[retentionStats.length - 1].label} to <strong>${formatPct(retentionStats[0].retention)}</strong> for ${retentionStats[0].label}. The corridor is narrow.`);
    renderBrandBoxPlot(records);
  }

  function quartileProfile(values) {
    const sorted = values.filter(Number.isFinite).sort((a, b) => a - b);
    const q1 = quantileSorted(sorted, 0.25);
    const q2 = quantileSorted(sorted, 0.5);
    const q3 = quantileSorted(sorted, 0.75);
    const iqr = q3 - q1;
    const lowFence = q1 - 1.5 * iqr;
    const highFence = q3 + 1.5 * iqr;
    return {
      sorted,
      min: sorted.length ? sorted[0] : 0,
      max: sorted.length ? sorted[sorted.length - 1] : 0,
      q1,
      q2,
      q3,
      low: sorted.find((value) => value >= lowFence) ?? (sorted.length ? sorted[0] : 0),
      high: sorted.slice().reverse().find((value) => value <= highFence) ?? (sorted.length ? sorted[sorted.length - 1] : 0),
      outliers: sorted.filter((value) => value < lowFence || value > highFence)
    };
  }

  function renderBrandBoxPlot(records) {
    const container = document.getElementById('chart-brand-box');
    if (!container) return;
    const theme = chartTheme();
    const stats = aggregate(records, 'brand').map((item) => ({ ...item, profile: quartileProfile(item.rows.map((row) => row.price_inr)) })).sort((a, b) => b.profile.q2 - a.profile.q2);
    if (!stats.length) {
      container.classList.add('empty');
      container.innerHTML = '<div class="chart-empty">No records match the selected filters.</div>';
      setNote('note-brand-box', 'No records match the selected filters.');
      return;
    }
    container.classList.remove('empty');
    const width = 1100;
    const height = 460;
    const margin = { top: 30, right: 24, bottom: 72, left: 78 };
    const plotWidth = width - margin.left - margin.right;
    const plotHeight = height - margin.top - margin.bottom;
    const allValues = stats.flatMap((item) => [item.profile.min, item.profile.max]);
    const rawMin = Math.min(...allValues);
    const rawMax = Math.max(...allValues);
    const padding = (rawMax - rawMin) * 0.06 || 10000;
    const yMin = rawMin - padding;
    const yMax = rawMax + padding;
    const y = (value) => margin.top + (yMax - value) / (yMax - yMin) * plotHeight;
    const step = plotWidth / stats.length;
    const boxWidth = Math.min(42, step * 0.42);
    const ticks = Array.from({ length: 5 }, (_, index) => yMin + (yMax - yMin) * index / 4);
    const grid = ticks.map((value) => `<line x1="${margin.left}" x2="${width - margin.right}" y1="${y(value)}" y2="${y(value)}" stroke="${theme.border}" stroke-width="1"/><text x="${margin.left - 10}" y="${y(value) + 4}" text-anchor="end" fill="${theme.muted}" font-size="11">${esc(formatCompactINR(value))}</text>`).join('');
    const boxes = stats.map((item, index) => {
      const center = margin.left + step * (index + 0.5);
      const color = PALETTE[index % PALETTE.length];
      const outliers = item.profile.outliers.slice(0, 50);
      const outlierMarks = outliers.map((value) => `<circle cx="${center}" cy="${y(value)}" r="1.6" fill="${color}" opacity="0.45"/>`).join('');
      return `<g>
        <title>${esc(item.label)} — min ${esc(formatINR(item.profile.min, 0))}, Q1 ${esc(formatINR(item.profile.q1, 0))}, median ${esc(formatINR(item.profile.q2, 0))}, Q3 ${esc(formatINR(item.profile.q3, 0))}, max ${esc(formatINR(item.profile.max, 0))}</title>
        <line x1="${center}" x2="${center}" y1="${y(item.profile.low)}" y2="${y(item.profile.high)}" stroke="${color}" stroke-width="1.8"/>
        <line x1="${center - boxWidth * 0.3}" x2="${center + boxWidth * 0.3}" y1="${y(item.profile.low)}" y2="${y(item.profile.low)}" stroke="${color}" stroke-width="1.8"/>
        <line x1="${center - boxWidth * 0.3}" x2="${center + boxWidth * 0.3}" y1="${y(item.profile.high)}" y2="${y(item.profile.high)}" stroke="${color}" stroke-width="1.8"/>
        <rect x="${center - boxWidth / 2}" y="${y(item.profile.q3)}" width="${boxWidth}" height="${Math.max(1, y(item.profile.q1) - y(item.profile.q3))}" rx="4" fill="${withAlpha(color, 0.26)}" stroke="${color}" stroke-width="1.6"/>
        <line x1="${center - boxWidth / 2}" x2="${center + boxWidth / 2}" y1="${y(item.profile.q2)}" y2="${y(item.profile.q2)}" stroke="${color}" stroke-width="2.5"/>
        ${outlierMarks}
        <text x="${center}" y="${height - margin.bottom + 22}" text-anchor="middle" fill="${theme.textSoft}" font-size="11" font-weight="600">${esc(item.label)}</text>
        <text x="${center}" y="${height - margin.bottom + 39}" text-anchor="middle" fill="${theme.muted}" font-size="10">${formatCompactINR(item.profile.q2)}</text>
      </g>`;
    }).join('');
    container.innerHTML = `<svg viewBox="0 0 ${width} ${height}" role="img" aria-label="Price distribution by brand box plot"><rect width="${width}" height="${height}" fill="${theme.surface}"/>${grid}<line x1="${margin.left}" x2="${margin.left}" y1="${margin.top}" y2="${height - margin.bottom}" stroke="${theme.border}" stroke-width="1"/>${boxes}</svg>`;
    const medianValues = stats.map((item) => item.profile.q2);
    setNote('note-brand-box', `Median price ranges from <strong>${formatINR(Math.min(...medianValues), 0)}</strong> to <strong>${formatINR(Math.max(...medianValues), 0)}</strong>. Boxes show the interquartile range; whiskers extend to 1.5 × IQR.`);
  }

  function renderGeoCharts() {
    const records = getFilteredRecords();
    const theme = chartTheme();
    const byRecords = aggregate(records, 'state').sort((a, b) => b.records - a.records);
    if (!byRecords.length) {
      emptyChart('chart-state-records', 'note-state-records');
      emptyChart('chart-state-price', 'note-state-price');
      return;
    }
    const recordOptions = baseOptions(theme, { xTitle: 'Record count' });
    recordOptions.indexAxis = 'y';
    recordOptions.plugins.tooltip = {
      backgroundColor: theme.text,
      titleColor: theme.surface,
      bodyColor: theme.surface,
      borderColor: theme.border,
      borderWidth: 1,
      padding: 10,
      callbacks: { label: (context) => `${formatInt(context.parsed.x)} records` }
    };
    createChart('chart-state-records', {
      type: 'bar',
      data: {
        labels: byRecords.map((item) => item.label),
        datasets: [{
          label: 'Records',
          data: byRecords.map((item) => item.records),
          backgroundColor: byRecords.map((item, index) => withAlpha(PALETTE[index % PALETTE.length], 0.72)),
          borderColor: byRecords.map((item, index) => PALETTE[index % PALETTE.length]),
          borderWidth: 1,
          borderRadius: 5,
          maxBarThickness: 24
        }]
      },
      options: recordOptions
    });
    setNote('note-state-records', `<strong>${byRecords[0].label}</strong> has the most records (<strong>${formatInt(byRecords[0].records)}</strong>), but all states are relatively close in coverage.`);
    const byPrice = aggregate(records, 'state').sort((a, b) => b.avgPrice - a.avgPrice);
    const priceOptions = baseOptions(theme, { xCurrency: true, xTitle: 'Average price' });
    priceOptions.indexAxis = 'y';
    priceOptions.plugins.tooltip = currencyTooltip(theme);
    createChart('chart-state-price', {
      type: 'bar',
      data: {
        labels: byPrice.map((item) => item.label),
        datasets: [{
          label: 'Average price',
          data: byPrice.map((item) => item.avgPrice),
          backgroundColor: byPrice.map((item, index) => withAlpha(theme.accent, 0.72 - index * 0.035)),
          borderColor: theme.accent,
          borderWidth: 1,
          borderRadius: 5,
          maxBarThickness: 24
        }]
      },
      options: priceOptions
    });
    const spread = byPrice[0].avgPrice - byPrice[byPrice.length - 1].avgPrice;
    setNote('note-state-price', `<strong>${byPrice[0].label}</strong> has the highest average price at <strong>${formatINR(byPrice[0].avgPrice, 0)}</strong>; the state-level spread is only <strong>${formatINR(spread, 0)}</strong>.`);
  }

  function renderSegmentCharts() {
    const records = getFilteredRecords();
    const theme = chartTheme();
    renderSegmentCountChart(records, 'chart-segment-count', 'note-segment-count');
    const order = ['Budget', 'Mid-range', 'Premium'];
    const stats = aggregate(records, 'segment').sort((a, b) => order.indexOf(a.key) - order.indexOf(b.key));
    if (!stats.length) {
      emptyChart('chart-segment-price-resale', 'note-segment-price-resale');
      return;
    }
    const options = baseOptions(theme, { legend: true, yCurrency: true, yTitle: 'Average value', xMaxRotation: 20 });
    options.plugins.tooltip = currencyTooltip(theme);
    createChart('chart-segment-price-resale', {
      type: 'bar',
      data: {
        labels: stats.map((item) => item.label),
        datasets: [
          { label: 'Average price', data: stats.map((item) => item.avgPrice), backgroundColor: withAlpha(theme.accent, 0.72), borderColor: theme.accent, borderWidth: 1, borderRadius: 5 },
          { label: 'Average resale price', data: stats.map((item) => item.avgResale), backgroundColor: withAlpha(theme.teal, 0.68), borderColor: theme.teal, borderWidth: 1, borderRadius: 5 }
        ]
      },
      options
    });
    const highest = stats.slice().sort((a, b) => b.avgPrice - a.avgPrice)[0];
    setNote('note-segment-price-resale', `<strong>${highest.label}</strong> has the highest average price at <strong>${formatINR(highest.avgPrice, 0)}</strong>; the grouped bars show price and resale differences across the three bands.`);
  }

  function renderFuelCharts() {
    const records = getFilteredRecords();
    const theme = chartTheme();
    renderFuelShareChart(records, 'chart-fuel-share', 'note-fuel-share', false);
    const stats = aggregate(records, 'fuel_type').sort((a, b) => b.records - a.records);
    if (!stats.length) {
      emptyChart('chart-fuel-mileage', 'note-fuel-mileage');
    } else {
      const options = baseOptions(theme, { yTitle: 'Average mileage (km/l)', xMaxRotation: 20 });
      options.plugins.tooltip = {
        backgroundColor: theme.text,
        titleColor: theme.surface,
        bodyColor: theme.surface,
        borderColor: theme.border,
        borderWidth: 1,
        padding: 10,
        callbacks: { label: (context) => `${formatNumber(context.parsed.y, 2)} km/l` }
      };
      createChart('chart-fuel-mileage', {
        type: 'bar',
        data: {
          labels: stats.map((item) => item.label),
          datasets: [{
            label: 'Average mileage',
            data: stats.map((item) => item.avgMileage),
            backgroundColor: stats.map((item, index) => withAlpha(fuelColor(item.label, index), 0.72)),
            borderColor: stats.map((item, index) => fuelColor(item.label, index)),
            borderWidth: 1,
            borderRadius: 6,
            maxBarThickness: 54
          }]
        },
        options
      });
      setNote('note-fuel-mileage', `Average recorded mileage ranges from <strong>${formatNumber(Math.min(...stats.map((item) => item.avgMileage)), 2)}</strong> to <strong>${formatNumber(Math.max(...stats.map((item) => item.avgMileage)), 2)} km/l</strong> across fuel types. Electric and hybrid units require verification.`);
    }
    renderEngineMileageScatter(records);
  }

  function renderEngineMileageScatter(records) {
    const theme = chartTheme();
    const sampled = sampleRecords(records, 3000);
    if (!sampled.length) {
      emptyChart('chart-engine-mileage', 'note-engine-mileage');
      return;
    }
    const fuels = unique(sampled.map((row) => row.fuel_type));
    const datasets = fuels.map((fuel, index) => {
      const points = sampled.filter((row) => row.fuel_type === fuel).map((row) => ({ x: row.engine_capacity_cc, y: row.mileage_kmpl }));
      const color = fuelColor(fuel, index);
      return {
        label: fuel,
        data: points,
        backgroundColor: withAlpha(color, 0.50),
        borderColor: color,
        pointRadius: 2,
        pointHoverRadius: 5
      };
    });
    const options = baseOptions(theme, { legend: true, xTitle: 'Engine capacity (cc)', yTitle: 'Mileage (km/l)' });
    options.plugins.tooltip = {
      backgroundColor: theme.text,
      titleColor: theme.surface,
      bodyColor: theme.surface,
      borderColor: theme.border,
      borderWidth: 1,
      padding: 10,
      callbacks: {
        label: (context) => `${context.dataset.label}: ${formatInt(context.parsed.x)} cc, ${formatNumber(context.parsed.y, 2)} km/l`
      }
    };
    createChart('chart-engine-mileage', { type: 'scatter', data: { datasets }, options });
    const r = pearson(records.map((row) => row.engine_capacity_cc), records.map((row) => row.mileage_kmpl));
    setNote('note-engine-mileage', `Engine capacity and mileage have a Pearson correlation of <strong>r = ${formatNumber(r, 3)}</strong> in the current view. The plot samples up to 3,000 actual records for performance.`);
  }

  function renderResaleCharts() {
    const records = getFilteredRecords();
    const theme = chartTheme();
    const sampled = sampleRecords(records, 2500);
    if (!sampled.length) {
      emptyChart('chart-age-dep', 'note-age-dep');
      emptyChart('chart-price-resale', 'note-price-resale');
      return;
    }
    const ageOptions = baseOptions(theme, { xTitle: 'Bike age (years)', yPercent: true, yTitle: 'Depreciation %' });
    ageOptions.plugins.tooltip = {
      backgroundColor: theme.text,
      titleColor: theme.surface,
      bodyColor: theme.surface,
      borderColor: theme.border,
      borderWidth: 1,
      padding: 10,
      callbacks: { label: (context) => `${context.parsed.x} years, ${formatPct(context.parsed.y)} depreciation` }
    };
    createChart('chart-age-dep', {
      type: 'scatter',
      data: {
        datasets: [{
          label: 'Actual records',
          data: sampled.map((row) => ({ x: row.bike_age, y: row.depreciation_percentage })),
          backgroundColor: withAlpha(theme.accent, 0.45),
          borderColor: theme.accent,
          pointRadius: 2,
          pointHoverRadius: 5
        }]
      },
      options: ageOptions
    });
    const ageCorr = pearson(records.map((row) => row.bike_age), records.map((row) => row.depreciation_percentage));
    setNote('note-age-dep', `Bike age and depreciation percentage have <strong>r = ${formatNumber(ageCorr, 3)}</strong>, an effectively ${correlationStrength(ageCorr).toLowerCase()} association. Points are sampled from up to 2,500 actual records.`);
    const prices = records.map((row) => row.price_inr);
    const resales = records.map((row) => row.resale_price_inr);
    const priceMin = Math.min(...prices);
    const priceMax = Math.max(...prices);
    const avgX = mean(prices);
    const avgY = mean(resales);
    const covariance = sum(prices.map((value, index) => (value - avgX) * (resales[index] - avgY)));
    const varianceX = sum(prices.map((value) => (value - avgX) ** 2));
    const slope = varianceX ? covariance / varianceX : 0;
    const intercept = avgY - slope * avgX;
    const priceOptions = baseOptions(theme, { legend: true, xCurrency: true, yCurrency: true, xTitle: 'Price (INR)', yTitle: 'Resale price (INR)' });
    priceOptions.plugins.tooltip = {
      backgroundColor: theme.text,
      titleColor: theme.surface,
      bodyColor: theme.surface,
      borderColor: theme.border,
      borderWidth: 1,
      padding: 10,
      callbacks: {
        label: (context) => context.dataset.type === 'line' ? 'Linear trend' : `Price ${formatINR(context.parsed.x, 0)}, resale ${formatINR(context.parsed.y, 0)}`
      }
    };
    createChart('chart-price-resale', {
      type: 'scatter',
      data: {
        datasets: [
          {
            label: 'Actual records',
            type: 'scatter',
            data: sampleRecords(records, 2500).map((row) => ({ x: row.price_inr, y: row.resale_price_inr })),
            backgroundColor: withAlpha(theme.teal, 0.38),
            borderColor: theme.teal,
            pointRadius: 2,
            pointHoverRadius: 5
          },
          {
            label: 'Linear trend',
            type: 'line',
            data: [{ x: priceMin, y: slope * priceMin + intercept }, { x: priceMax, y: slope * priceMax + intercept }],
            borderColor: theme.gold,
            backgroundColor: theme.gold,
            borderWidth: 2.5,
            pointRadius: 0,
            pointHoverRadius: 0,
            fill: false
          }
        ]
      },
      options: priceOptions
    });
    const r = pearson(prices, resales);
    setNote('note-price-resale', `Price and resale price have <strong>r = ${formatNumber(r, 3)}</strong>. The relationship is partly structural because depreciation is calculated from these two fields.`);
  }

  function renderStatsCharts() {
    const records = getFilteredRecords();
    renderPriceHistogram(records);
    renderHeatmap(records);
  }

  function renderPriceHistogram(records) {
    const theme = chartTheme();
    const values = numbers(records, 'price_inr');
    if (!values.length) {
      emptyChart('chart-price-histogram', 'note-price-histogram');
      return;
    }
    const min = Math.min(...values);
    const max = Math.max(...values);
    const binCount = 30;
    const width = (max - min) / binCount || 1;
    const counts = Array(binCount).fill(0);
    values.forEach((value) => {
      const index = clamp(Math.floor((value - min) / width), 0, binCount - 1);
      counts[index] += 1;
    });
    const labels = counts.map((_, index) => {
      const lower = min + index * width;
      return formatCompactINR(lower);
    });
    const options = baseOptions(theme, { xTitle: 'Price bin (INR)', yTitle: 'Record count', xMaxRotation: 45 });
    options.plugins.tooltip = {
      backgroundColor: theme.text,
      titleColor: theme.surface,
      bodyColor: theme.surface,
      borderColor: theme.border,
      borderWidth: 1,
      padding: 10,
      callbacks: {
        label: (context) => `${formatInt(context.parsed.y)} records`,
        title: (items) => {
          const index = items[0]?.dataIndex ?? 0;
          const lower = min + index * width;
          const upper = lower + width;
          return `${formatINR(lower, 0)} – ${formatINR(upper, 0)}`;
        }
      }
    };
    createChart('chart-price-histogram', {
      type: 'bar',
      data: {
        labels,
        datasets: [{
          label: 'Records',
          data: counts,
          backgroundColor: withAlpha(theme.accent, 0.68),
          borderColor: theme.accent,
          borderWidth: 1,
          borderRadius: 2,
          barPercentage: 1,
          categoryPercentage: 1
        }]
      },
      options
    });
    const peakIndex = counts.indexOf(Math.max(...counts));
    const peakLower = min + peakIndex * width;
    setNote('note-price-histogram', `The modal bin contains <strong>${formatInt(counts[peakIndex])}</strong> records around <strong>${formatINR(peakLower, 0)}–${formatINR(peakLower + width, 0)}</strong>. Thirty equal-width bins cover the full filtered price range.`);
  }

  function correlationHeatColor(value) {
    if (value >= 0) return `rgba(46, 134, 171, ${0.06 + Math.abs(value) * 0.78})`;
    return `rgba(192, 57, 43, ${0.06 + Math.abs(value) * 0.78})`;
  }

  function renderHeatmap(records) {
    const canvas = document.getElementById('chart-corr-heatmap');
    if (!canvas) return;
    const body = canvas.closest('.chart-body');
    const theme = chartTheme();
    const fields = [
      ['price_inr', 'Price'],
      ['resale_price_inr', 'Resale'],
      ['mileage_kmpl', 'Mileage'],
      ['engine_capacity_cc', 'Engine'],
      ['bike_age', 'Bike age'],
      ['depreciation', 'Dep. ₹'],
      ['depreciation_percentage', 'Dep. %'],
      ['avg_daily_distance_km', 'Daily km'],
      ['year_of_manufacture', 'Mfg year'],
      ['registration_year', 'Reg. year']
    ];
    if (!records.length) {
      if (body) body.classList.add('empty');
      canvas.width = 1;
      canvas.height = 1;
      canvas.style.width = '1px';
      canvas.style.height = '1px';
      state.heatmapLayout = null;
      setNote('note-corr-heatmap', 'No records match the selected filters.');
      return;
    }
    if (body) body.classList.remove('empty');
    const labels = fields.map((field) => field[1]);
    const matrix = fields.map(([left]) => fields.map(([right]) => left === right ? 1 : pearson(records.map((row) => row[left]), records.map((row) => row[right]))));
    const cell = 58;
    const left = 122;
    const top = 122;
    const right = 18;
    const bottom = 18;
    const width = left + cell * labels.length + right;
    const height = top + cell * labels.length + bottom;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = width * dpr;
    canvas.height = height * dpr;
    canvas.style.width = `${width}px`;
    canvas.style.height = `${height}px`;
    const context = canvas.getContext('2d');
    context.setTransform(dpr, 0, 0, dpr, 0, 0);
    context.clearRect(0, 0, width, height);
    context.fillStyle = theme.surface;
    context.fillRect(0, 0, width, height);
    const fontFamily = getComputedStyle(document.body).fontFamily || 'Segoe UI, sans-serif';
    for (let row = 0; row < labels.length; row += 1) {
      for (let column = 0; column < labels.length; column += 1) {
        const value = matrix[row][column];
        const x = left + column * cell;
        const y = top + row * cell;
        context.fillStyle = correlationHeatColor(value);
        context.fillRect(x, y, cell, cell);
        context.strokeStyle = theme.surface;
        context.lineWidth = 2;
        context.strokeRect(x, y, cell, cell);
        context.fillStyle = Math.abs(value) > 0.55 ? '#ffffff' : theme.text;
        context.font = `600 11px ${fontFamily}`;
        context.textAlign = 'center';
        context.textBaseline = 'middle';
        context.fillText(value.toFixed(2), x + cell / 2, y + cell / 2);
      }
    }
    context.fillStyle = theme.textSoft;
    context.font = `600 10.5px ${fontFamily}`;
    context.textBaseline = 'middle';
    labels.forEach((label, index) => {
      context.textAlign = 'right';
      context.fillText(label, left - 10, top + index * cell + cell / 2);
    });
    labels.forEach((label, index) => {
      context.save();
      context.translate(left + index * cell + cell / 2, top - 12);
      context.rotate(-Math.PI / 4);
      context.textAlign = 'left';
      context.textBaseline = 'middle';
      context.fillText(label, 0, 0);
      context.restore();
    });
    context.strokeStyle = theme.border;
    context.lineWidth = 1;
    context.strokeRect(left, top, cell * labels.length, cell * labels.length);
    state.heatmapLayout = { width, height, left, top, cell, labels, matrix };
    let strongest = { value: 0, row: 0, column: 1 };
    for (let row = 0; row < labels.length; row += 1) {
      for (let column = row + 1; column < labels.length; column += 1) {
        if (Math.abs(matrix[row][column]) > Math.abs(strongest.value)) strongest = { value: matrix[row][column], row, column };
      }
    }
    setNote('note-corr-heatmap', `The strongest off-diagonal association is <strong>${labels[strongest.row]} × ${labels[strongest.column]}</strong> with <strong>r = ${formatNumber(strongest.value, 3)}</strong>. Positive values are blue; negative values are red.`);
    bindHeatmapEvents();
  }

  function renderCompareCharts(passedStats) {
    if (!state.compare.active) {
      // clear compare charts silently
      ['chart-compare-price-resale','chart-compare-mileage','chart-compare-dep-ret','chart-compare-radar','chart-compare-state'].forEach((id)=>{ if (state.charts.has(id)) { try{state.charts.get(id).destroy();}catch(e){} state.charts.delete(id);} const c=document.getElementById(id); const b=c?c.closest('.chart-body'):null; if(b) b.classList.add('empty'); });
      const box = document.getElementById('chart-compare-box'); if (box) { box.classList.add('empty'); box.innerHTML='<div class="chart-empty">Select brands to compare.</div>'; }
      const fg = document.getElementById('compare-fuel-grid'); if (fg) fg.innerHTML='';
      return;
    }
    const stats = passedStats || (() => {
      const scope = getCompareFilteredRecords();
      return (state.compare.brands || []).map((b) => computeBrandComparison(scope, b));
    })();
    const valid = stats.filter((s) => s.records > 0);
    const theme = chartTheme();
    const labels = valid.map((s) => s.brand);
    const colors = valid.map((s, i) => compareBrandColor(state.compare.brands.indexOf(s.brand) >= 0 ? state.compare.brands.indexOf(s.brand) : i));
    // Fix colors to match selection order
    const colorFor = (brand) => compareBrandColor(stats.findIndex((x) => x.brand === brand));
    const colors2 = valid.map((s) => colorFor(s.brand));

    // Price vs resale grouped bar
    if (!valid.length) {
      emptyChart('chart-compare-price-resale', 'note-compare-price-resale', 'Select brands to compare.');
    } else {
      const options = baseOptions(theme, { legend: true, yCurrency: true, yTitle: 'INR' });
      options.plugins.tooltip = currencyTooltip(theme);
      createChart('chart-compare-price-resale', {
        type: 'bar',
        data: { labels, datasets: [
          { label: 'Avg price', data: valid.map((s) => s.avgPrice), backgroundColor: colors2.map((c) => withAlpha(c, 0.75)), borderColor: colors2, borderWidth: 1, borderRadius: 5 },
          { label: 'Avg resale', data: valid.map((s) => s.avgResale), backgroundColor: colors2.map((c) => withAlpha(c, 0.35)), borderColor: colors2, borderWidth: 2, borderRadius: 5 }
        ]},
        options
      });
      const bestPrice = valid.slice().sort((a,b)=>a.avgPrice-b.avgPrice)[0];
      const bestResale = valid.slice().sort((a,b)=>b.avgResale-a.avgResale)[0];
      setNote('note-compare-price-resale', `Lowest avg price: <strong>${esc(bestPrice.brand)}</strong> (${formatINR(bestPrice.avgPrice,0)}). Highest avg resale: <strong>${esc(bestResale.brand)}</strong> (${formatINR(bestResale.avgResale,0)}).`);
    }

    // Mileage bar
    const mileageCheck = compareIsMileageComparable(valid);
    if (!valid.length) {
      emptyChart('chart-compare-mileage', 'note-compare-mileage', 'Select brands to compare.');
    } else {
      const options = baseOptions(theme, { yTitle: 'Mileage (recorded)' });
      options.scales.y.ticks.callback = (v) => formatNumber(v, 0);
      options.plugins.tooltip = { backgroundColor: theme.text, titleColor: theme.surface, bodyColor: theme.surface, borderColor: theme.border, borderWidth:1, padding:10, callbacks:{ label:(ctx)=>`${ctx.dataset.label}: ${formatNumber(ctx.parsed.y,2)} km/l (recorded)` } };
      createChart('chart-compare-mileage', {
        type: 'bar',
        data: { labels, datasets: [{ label: 'Avg mileage', data: valid.map((s)=>s.avgMileage), backgroundColor: colors2.map((c)=>withAlpha(c,0.72)), borderColor: colors2, borderWidth:1, borderRadius:6, maxBarThickness: 80 }]},
        options
      });
      if (mileageCheck.comparable) {
        const best = valid.slice().sort((a,b)=>b.avgMileage-a.avgMileage)[0];
        setNote('note-compare-mileage', `Highest recorded mileage: <strong>${esc(best.brand)}</strong> (${formatNumber(best.avgMileage,2)} km/l). ${esc(mileageCheck.reason)}`);
      } else {
        setNote('note-compare-mileage', `<span class="compare-note-warn"><strong>Caution:</strong></span> ${esc(mileageCheck.reason)}`);
      }
    }

    // Depreciation & retention grouped
    if (!valid.length) {
      emptyChart('chart-compare-dep-ret', 'note-compare-dep-ret', 'Select brands to compare.');
    } else {
      const options = baseOptions(theme, { legend: true, yPercent: true, yTitle: 'Percent' });
      options.plugins.tooltip = { backgroundColor: theme.text, titleColor: theme.surface, bodyColor: theme.surface, borderColor: theme.border, borderWidth:1, padding:10, callbacks:{ label:(ctx)=>`${ctx.dataset.label}: ${formatPct(ctx.parsed.y)}` } };
      createChart('chart-compare-dep-ret', {
        type: 'bar',
        data: { labels, datasets: [
          { label: 'Avg depreciation %', data: valid.map((s)=>s.avgDepPct), backgroundColor: 'rgba(192,57,43,0.55)', borderColor: '#c0392b', borderWidth:1, borderRadius:5 },
          { label: 'Resale retention %', data: valid.map((s)=>s.retention), backgroundColor: 'rgba(22,137,107,0.55)', borderColor: '#16896b', borderWidth:1, borderRadius:5 }
        ]},
        options
      });
      const lowDep = valid.slice().sort((a,b)=>a.avgDepPct-b.avgDepPct)[0];
      const highRet = valid.slice().sort((a,b)=>b.retention-a.retention)[0];
      setNote('note-compare-dep-ret', `Lowest depreciation: <strong>${esc(lowDep.brand)}</strong> (${formatPct(lowDep.avgDepPct)}). Highest retention: <strong>${esc(highRet.brand)}</strong> (${formatPct(highRet.retention)}).`);
    }

    // Radar (normalized)
    if (!valid.length) {
      emptyChart('chart-compare-radar', 'note-compare-radar', 'Select brands to compare.');
    } else {
      const metrics = [
        { label: 'Affordability', get: (s)=>s.avgPrice, invert: true },
        { label: 'Resale value', get: (s)=>s.avgResale, invert: false },
        { label: 'Retention', get: (s)=>s.retention, invert: false },
        { label: 'Low depreciation', get: (s)=>s.avgDepPct, invert: true },
        { label: 'Mileage', get: (s)=>s.avgMileage, invert: false, skip: !mileageCheck.comparable },
        { label: 'Newer stock', get: (s)=>s.avgAge, invert: true }
      ].filter(m=>!m.skip);
      const norm = (metric) => {
        const vals = valid.map((s)=>metric.get(s)).filter(Number.isFinite);
        const min = Math.min(...vals), max = Math.max(...vals);
        return valid.map((s) => {
          const v = metric.get(s);
          if (!Number.isFinite(v) || max === min) return 50;
          const n = (v - min) / (max - min);
          return Math.round((metric.invert ? (1 - n) : n) * 100);
        });
      };
      const datasets = valid.map((s, i) => {
        const data = metrics.map((m) => norm(m)[i]);
        const c = colorFor(s.brand);
        return { label: s.brand, data, backgroundColor: withAlpha(c, 0.16), borderColor: c, pointBackgroundColor: c, borderWidth: 2 };
      });
      createChart('chart-compare-radar', {
        type: 'radar',
        data: { labels: metrics.map((m)=>m.label), datasets },
        options: {
          responsive: true, maintainAspectRatio: false,
          plugins: { legend: { display: true, position: 'bottom', labels: { color: theme.textSoft, boxWidth: 12, usePointStyle: true } }, tooltip: { callbacks: { label: (ctx)=>`${ctx.dataset.label}: ${ctx.parsed.r}/100 (normalized)` } } },
          scales: { r: { min:0, max:100, ticks:{ display:false }, grid:{ color: theme.border }, angleLines:{ color: theme.border }, pointLabels:{ color: theme.textSoft, font:{ size: 11 } } } }
        }
      });
      setNote('note-compare-radar', `Radar shows normalized scores (0?100) within the selected brands only. "Affordability" and "Low depreciation" are inverted so higher is better.${!mileageCheck.comparable ? ' Mileage excluded because fuel contexts are not comparable.' : ''}`);
    }

    // Box plot
    renderCompareBoxPlot(valid);

    // State-wise comparison
    if (!valid.length) {
      emptyChart('chart-compare-state', 'note-compare-state', 'Select brands to compare.');
    } else {
      const allStates = unique(valid.flatMap((s) => Object.keys(s.stateCounts))).sort();
      const options = baseOptions(theme, { legend: true, yTitle: 'Record count' });
      options.plugins.tooltip = { backgroundColor: theme.text, titleColor: theme.surface, bodyColor: theme.surface, borderColor: theme.border, borderWidth:1, padding:10, callbacks:{ label:(ctx)=>`${ctx.dataset.label}: ${formatInt(ctx.parsed.y)} records` } };
      createChart('chart-compare-state', {
        type: 'bar',
        data: { labels: allStates, datasets: valid.map((s) => { const c = colorFor(s.brand); return { label: s.brand, data: allStates.map((st)=>s.stateCounts[st] || 0), backgroundColor: withAlpha(c,0.72), borderColor: c, borderWidth:1, borderRadius:4 }; }) },
        options
      });
      setNote('note-compare-state', `State-wise record coverage for the selected scope. Counts reflect dataset representation, not sales.`);
    }

    // Fuel doughnuts per brand
    renderCompareFuelCharts(valid);
  }

  function renderCompareBoxPlot(stats) {
    const container = document.getElementById('chart-compare-box');
    if (!container) return;
    const theme = chartTheme();
    const items = stats.map((s, i) => ({ label: s.brand, color: compareBrandColor(state.compare.brands.indexOf(s.brand)), profile: quartileProfile(s.rows.map(r=>r.price_inr).filter(Number.isFinite)) })).filter((x) => x.profile.sorted.length);
    if (!items.length) {
      container.classList.add('empty');
      container.innerHTML = '<div class="chart-empty">No records match the selected comparison.</div>';
      setNote('note-compare-box', 'No records match the selected comparison.');
      return;
    }
    container.classList.remove('empty');
    const width = 900, height = 420;
    const margin = { top: 24, right: 24, bottom: 60, left: 78 };
    const plotW = width - margin.left - margin.right;
    const plotH = height - margin.top - margin.bottom;
    const allVals = items.flatMap((it)=>[it.profile.min, it.profile.max]);
    const rawMin = Math.min(...allVals), rawMax = Math.max(...allVals);
    const pad = (rawMax - rawMin) * 0.08 || 10000;
    const yMin = rawMin - pad, yMax = rawMax + pad;
    const y = (v) => margin.top + (yMax - v) / (yMax - yMin) * plotH;
    const step = plotW / items.length;
    const boxW = Math.min(60, step * 0.45);
    const ticks = Array.from({length:5}, (_,i)=> yMin + (yMax-yMin)*i/4);
    const grid = ticks.map((v)=>`<line x1="${margin.left}" x2="${width-margin.right}" y1="${y(v)}" y2="${y(v)}" stroke="${theme.border}"/><text x="${margin.left-10}" y="${y(v)+4}" text-anchor="end" fill="${theme.muted}" font-size="11">${esc(formatCompactINR(v))}</text>`).join('');
    const boxes = items.map((it, idx) => {
      const cx = margin.left + step*(idx+0.5);
      const p = it.profile;
      return `<g>
        <line x1="${cx}" x2="${cx}" y1="${y(p.low)}" y2="${y(p.high)}" stroke="${it.color}" stroke-width="1.8"/>
        <line x1="${cx-boxW*0.35}" x2="${cx+boxW*0.35}" y1="${y(p.low)}" y2="${y(p.low)}" stroke="${it.color}" stroke-width="1.8"/>
        <line x1="${cx-boxW*0.35}" x2="${cx+boxW*0.35}" y1="${y(p.high)}" y2="${y(p.high)}" stroke="${it.color}" stroke-width="1.8"/>
        <rect x="${cx-boxW/2}" y="${y(p.q3)}" width="${boxW}" height="${Math.max(2,y(p.q1)-y(p.q3))}" rx="5" fill="${withAlpha(it.color,0.25)}" stroke="${it.color}" stroke-width="1.8"/>
        <line x1="${cx-boxW/2}" x2="${cx+boxW/2}" y1="${y(p.q2)}" y2="${y(p.q2)}" stroke="${it.color}" stroke-width="2.6"/>
        <text x="${cx}" y="${height-margin.bottom+24}" text-anchor="middle" fill="${theme.textSoft}" font-size="12" font-weight="600">${esc(it.label)}</text>
        <text x="${cx}" y="${height-margin.bottom+40}" text-anchor="middle" fill="${theme.muted}" font-size="10">Median ${esc(formatCompactINR(p.q2))}</text>
      </g>`;
    }).join('');
    container.innerHTML = `<svg viewBox="0 0 ${width} ${height}" role="img" aria-label="Brand price distribution box plot"><rect width="${width}" height="${height}" fill="${theme.surface}"/>${grid}<line x1="${margin.left}" x2="${margin.left}" y1="${margin.top}" y2="${height-margin.bottom}" stroke="${theme.border}"/>${boxes}</svg>`;
    const medians = items.map((it)=>it.profile.q2);
    setNote('note-compare-box', `Median listed price ranges from <strong>${formatINR(Math.min(...medians),0)}</strong> to <strong>${formatINR(Math.max(...medians),0)}</strong> across selected brands.`);
  }

  function renderCompareFuelCharts(stats) {
    const container = document.getElementById('compare-fuel-grid');
    if (!container) return;
    container.innerHTML = stats.map((s, i) => `
      <article class="chart-card compare-fuel-card">
        <div class="chart-head">
          <div><h3 style="display:flex;align-items:center;gap:8px"><span style="width:10px;height:10px;border-radius:50%;background:${compareBrandColor(state.compare.brands.indexOf(s.brand))};display:inline-block"></span>${esc(s.brand)}</h3><p>Fuel mix in selected scope</p></div>
        </div>
        <div class="chart-body"><canvas id="chart-compare-fuel-${i}"></canvas><div class="chart-empty">No data.</div></div>
        <p class="chart-note" id="note-compare-fuel-${i}"></p>
      </article>`).join('');
    const theme = chartTheme();
    const fuelColors = { 'Petrol': '#2e86ab', 'Electric': '#0f9d9d', 'Hybrid': '#b8912a' };
    stats.forEach((s, i) => {
      const id = `chart-compare-fuel-${i}`;
      const noteId = `note-compare-fuel-${i}`;
      const entries = Object.entries(s.fuelCounts).sort((a,b)=>b[1]-a[1]);
      if (!entries.length || s.records === 0) { emptyChart(id, noteId, 'No records for this brand in scope.'); return; }
      createChart(id, {
        type: 'doughnut',
        data: { labels: entries.map(([k])=>k), datasets: [{ data: entries.map(([,v])=>v), backgroundColor: entries.map(([k])=>withAlpha(fuelColors[k] || '#7c5cbf', 0.75)), borderColor: entries.map(([k])=>fuelColors[k] || '#7c5cbf'), borderWidth: 2, hoverOffset: 6 }] },
        options: { responsive:true, maintainAspectRatio:false, plugins:{ legend:{ display:true, position:'bottom', labels:{ color: theme.textSoft, boxWidth:12, usePointStyle:true } }, tooltip:{ callbacks:{ label:(ctx)=>`${ctx.label}: ${formatInt(ctx.parsed)} (${formatPct(s.records?ctx.parsed/s.records*100:0)})` } } }, cutout:'58%' }
      });
      setNote(noteId, `${entries[0][0]} dominates (${formatPct(entries[0][1]/s.records*100,1)} of ${formatInt(s.records)} records).`);
    });
  }

  function downloadComparisonCsv() {
    if (!state.compare.active) { showToast('Run a comparison first.', 'error'); return; }
    const scope = getCompareFilteredRecords();
    const stats = (state.compare.brands || []).map((b) => computeBrandComparison(scope, b));
    const metrics = compareMetricSpec();
    const header = ['Metric', ...stats.map((s)=>s.brand)];
    const rows = metrics.map((m) => [m.label, ...stats.map((s) => {
      const v = s[m.key];
      if (v === null || v === undefined || (typeof v === 'number' && !Number.isFinite(v))) return 'N/A';
      if (m.type === 'money') return Number(v.toFixed(2));
      if (m.type === 'percent') return Number(v.toFixed(2));
      if (m.type === 'decimal') return Number(v.toFixed(2));
      if (m.type === 'int') return Number(v);
      return String(v);
    })]);
    const csv = Papa.unparse([header, ...rows]);
    const blob = new Blob([`\ufeff${csv}`], { type: 'text/csv;charset=utf-8' });
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = `brand_comparison_${new Date().toISOString().slice(0,10)}.csv`;
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(link.href), 10000);
    showToast('Comparison CSV downloaded');
  }

  function printComparison() {
    if (!state.compare.active) { showToast('Run a comparison first.', 'error'); return; }
    // ensure we're on compare page then print
    const prev = currentPage();
    if (prev !== 'compare') navigate('compare');
    setTimeout(() => { window.print(); }, 350);
  }

  function resetComparison() {
    ['compare-brand-1','compare-brand-2','compare-brand-3','compare-state','compare-fuel','compare-year','compare-brand-search-1','compare-brand-search-2','compare-brand-search-3'].forEach((id) => { const el = document.getElementById(id); if (el) el.value = ''; });
    ['compare-brand-1','compare-brand-2','compare-brand-3'].forEach((id, idx) => populateCompareBrandSelect(id, idx, ''));
    state.compare = { brands: [], state: '', fuel: '', year: '', active: false };
    syncCompareBrandOptions();
    setCompareValidation('');
    const empty = document.getElementById('compare-empty');
    const results = document.getElementById('compare-results');
    if (empty) empty.classList.remove('hidden');
    if (results) results.classList.add('hidden');
    const badge = document.getElementById('compare-record-badge');
    if (badge) badge.textContent = 'Select brands to compare';
    showToast('Comparison reset');
  }

  function bindCompareEvents() {
    ['compare-brand-1','compare-brand-2','compare-brand-3'].forEach((id, idx) => {
      document.getElementById(id)?.addEventListener('change', () => { syncCompareBrandOptions(); setCompareValidation(''); });
      const search = document.getElementById(`compare-brand-search-${idx + 1}`);
      search?.addEventListener('input', debounce((e) => {
        populateCompareBrandSelect(id, idx, e.target.value);
        syncCompareBrandOptions();
      }, 120));
    });
    document.getElementById('compare-run')?.addEventListener('click', () => { renderComparison(); if (state.compare.active) showToast('Comparison updated'); });
    document.getElementById('compare-reset')?.addEventListener('click', resetComparison);
    document.getElementById('compare-download')?.addEventListener('click', downloadComparisonCsv);
    document.getElementById('compare-print')?.addEventListener('click', printComparison);
  }

  function init() {
    initTheme();
    initSidebar();
    initGalleryModal();
    bindEvents();
    bindCompareEvents();
    loadData();
  }

  init();
})();

