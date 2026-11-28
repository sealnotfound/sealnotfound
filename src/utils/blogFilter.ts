let filterAc: AbortController | null = null;

function teardownBlogFilter() {
  filterAc?.abort();
  filterAc = null;
}

export function initBlogFilter() {
  teardownBlogFilter();
  const filterBar = document.getElementById('filter-bar');
  if (!filterBar) return;

  filterAc = new AbortController();
  const { signal } = filterAc;

  const buttons = filterBar.querySelectorAll<HTMLButtonElement>('.filter-btn');
  const monthSelect = document.getElementById('month-select') as HTMLSelectElement | null;
  const activeClass = ['border-zinc-900', 'dark:border-zinc-100', 'bg-zinc-900', 'dark:bg-zinc-100', 'text-white', 'dark:text-zinc-900'];
  const inactiveClass = ['border-zinc-300', 'dark:border-zinc-700', 'text-zinc-600', 'dark:text-zinc-400'];

  let activeYear = 'all';
  let activeMonth = 'all';

  function applyFilters() {
    document.querySelectorAll<HTMLElement>('#cards-grid [data-year]').forEach(card => {
      const yearMatch = activeYear === 'all' || card.dataset.year === activeYear;
      const monthMatch = activeMonth === 'all' || card.dataset.month === activeMonth;
      card.style.display = yearMatch && monthMatch ? '' : 'none';
    });
  }

  buttons.forEach(btn => {
    btn.addEventListener('click', () => {
      activeYear = btn.dataset.year || 'all';
      buttons.forEach(b => {
        b.classList.remove(...activeClass);
        b.classList.add(...inactiveClass);
      });
      btn.classList.remove(...inactiveClass);
      btn.classList.add(...activeClass);
      applyFilters();
    }, { signal });
  });

  monthSelect?.addEventListener('change', () => {
    activeMonth = monthSelect.value;
    applyFilters();
  }, { signal });
}

if (typeof document !== 'undefined' && !(window as unknown as { __sealBlogFilterHooked?: boolean }).__sealBlogFilterHooked) {
  (window as unknown as { __sealBlogFilterHooked?: boolean }).__sealBlogFilterHooked = true;
  document.addEventListener('astro:before-swap', teardownBlogFilter);
  document.addEventListener('astro:page-load', initBlogFilter);
}
