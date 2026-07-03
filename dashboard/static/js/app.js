/** ConfigMaster dashboard interactions */

function initDeviceTabs() {
  const tabs = document.querySelectorAll('.tab');
  const panels = document.querySelectorAll('.tab-panel');
  if (!tabs.length) return;

  tabs.forEach((tab) => {
    tab.addEventListener('click', () => {
      const target = tab.dataset.tab;
      tabs.forEach((t) => t.classList.remove('active'));
      panels.forEach((p) => p.classList.remove('active'));
      tab.classList.add('active');
      const panel = document.getElementById(`tab-${target}`);
      if (panel) panel.classList.add('active');
    });
  });
}

function initCopyConfig() {
  const btn = document.getElementById('copy-config');
  const content = document.getElementById('config-content');
  if (!btn || !content) return;

  btn.addEventListener('click', async () => {
    const text = content.textContent || '';
    try {
      await navigator.clipboard.writeText(text);
      const original = btn.textContent;
      btn.textContent = 'Copied!';
      setTimeout(() => { btn.textContent = original; }, 2000);
    } catch {
      btn.textContent = 'Copy failed';
    }
  });
}

function initInventoryFilters() {
  const search = document.getElementById('device-search');
  const filters = document.querySelectorAll('.chip-filter');
  const rows = document.querySelectorAll('.inventory-row');
  const panels = document.querySelectorAll('[data-group-panel]');
  const noResults = document.getElementById('no-results');
  if (!search || !rows.length) return;

  let activeType = 'all';

  function applyFilters() {
    const query = search.value.toLowerCase().trim();
    let visible = 0;

    rows.forEach((row) => {
      const type = row.dataset.type || '';
      const searchText = (row.dataset.search || '').toLowerCase();
      const typeMatch = activeType === 'all' || type === activeType;
      const searchMatch = !query || searchText.includes(query);
      const show = typeMatch && searchMatch;
      row.style.display = show ? '' : 'none';
      if (show) visible += 1;
    });

    panels.forEach((panel) => {
      const panelRows = panel.querySelectorAll('.inventory-row');
      const anyVisible = Array.from(panelRows).some((r) => r.style.display !== 'none');
      panel.style.display = anyVisible ? '' : 'none';
    });

    if (noResults) {
      noResults.classList.toggle('hidden', visible > 0);
    }
  }

  search.addEventListener('input', applyFilters);

  filters.forEach((chip) => {
    chip.addEventListener('click', () => {
      filters.forEach((c) => c.classList.remove('active'));
      chip.classList.add('active');
      activeType = chip.dataset.filter || 'all';
      applyFilters();
    });
  });
}
