interface SearchItem {
  slug: string;
  href: string;
  tagBase: string;
  title: string;
  plainTitle: string;
  description: string;
  tags: string[];
  heroImage: string;
  date: string;
  readTime: string;
}

let searchAc: AbortController | null = null;
let cachedIndex: Promise<Record<string, SearchItem[]>> | null = null;

function getSearchIndex(): Promise<Record<string, SearchItem[]>> {
  if (!cachedIndex) {
    cachedIndex = fetch('/search-index.json')
      .then(r => (r.ok ? r.json() : {}))
      .catch(() => ({}));
  }
  return cachedIndex;
}

function teardownSearchPage() {
  searchAc?.abort();
  searchAc = null;
}

function renderCardHtml(post: SearchItem): string {
  const tags = post.tags.length
    ? `<div class="flex flex-wrap gap-1.5 mb-2">${post.tags.map(tag => `<a href="${post.tagBase}${tag}" class="relative z-20 text-xs font-medium px-2 py-0.5 rounded-full bg-amber-100 dark:bg-amber-900/30 text-amber-700 dark:text-amber-400 hover:bg-amber-200 dark:hover:bg-amber-900/50 transition-colors">${tag}</a>`).join('')}</div>`
    : '';
  const isLightChart = post.heroImage && (post.heroImage.endsWith('.svg') || post.heroImage.includes('monte-carlo-trading-'));
  const imgClass = isLightChart
    ? 'w-full h-full object-cover group-hover:scale-105 transition-transform duration-300 dark:brightness-[0.86] dark:contrast-[1.04]'
    : 'w-full h-full object-cover group-hover:scale-105 transition-transform duration-300';
  const safeAlt = post.plainTitle.replace(/"/g, '&quot;');
  const image = post.heroImage
    ? `<img src="${post.heroImage}" alt="${safeAlt}" class="${imgClass}" />`
    : `<div class="w-full h-full flex items-center justify-center"><span class="font-mono text-4xl text-zinc-300 dark:text-zinc-600">S</span></div>`;
  const desc = post.description
    ? `<p class="text-zinc-500 dark:text-zinc-400 text-sm line-clamp-2">${post.description}</p>`
    : '';
  return `
    <div class="spotlight-card group relative flex flex-col rounded-xl overflow-hidden border border-zinc-200 dark:border-zinc-800 hover:border-zinc-400 dark:hover:border-zinc-600 transition-colors bg-white dark:bg-zinc-900">
      <a href="${post.href}" class="absolute inset-0 z-10" aria-label="${safeAlt}"></a>
      <div class="w-full h-44 overflow-hidden bg-zinc-100 dark:bg-zinc-800">${image}</div>
      <div class="relative p-4 flex flex-col flex-1">
        ${tags}
        <h2 class="font-semibold text-zinc-900 dark:text-zinc-100 group-hover:text-amber-600 dark:group-hover:text-amber-400 transition-colors leading-snug mb-1.5">${post.title}</h2>
        ${desc}
        <div class="flex items-center justify-between mt-auto pt-3 text-xs text-zinc-400 dark:text-zinc-400">
          <span class="font-mono">${post.date}</span>
          <span>${post.readTime}</span>
        </div>
      </div>
    </div>`;
}

export async function initSearchPage() {
  teardownSearchPage();
  const root = document.getElementById('search-page-root');
  if (!root) return;

  searchAc = new AbortController();
  const { signal } = searchAc;

  const input = document.getElementById('search-input') as HTMLInputElement | null;
  const grid = document.getElementById('results-grid');
  const count = document.getElementById('search-count');
  const noResults = document.getElementById('no-results');
  if (!input || !grid || !count || !noResults) return;

  const lang = root.dataset.lang || 'en';
  const totalTpl = root.dataset.totalTpl || '{n}';
  const filteredTpl = root.dataset.filteredTpl || '{n} / {total}';

  const data = await getSearchIndex();
  if (signal.aborted) return;
  const posts: SearchItem[] = data[lang] || data.en || [];

  const render = (filtered: SearchItem[], isFiltered: boolean) => {
    grid.innerHTML = filtered.map(renderCardHtml).join('');
    count.textContent = isFiltered
      ? filteredTpl.replace('{n}', String(filtered.length)).replace('{total}', String(posts.length))
      : totalTpl.replace('{n}', String(posts.length));
    noResults.classList.toggle('hidden', filtered.length > 0);
    grid.classList.toggle('hidden', filtered.length === 0);
  };

  const runFilter = () => {
    const q = input.value.toLowerCase().trim();
    if (!q) {
      render(posts, false);
      return;
    }
    const filtered = posts.filter(p =>
      p.plainTitle.toLowerCase().includes(q) ||
      p.description.toLowerCase().includes(q) ||
      p.tags.some(tag => tag.toLowerCase().includes(q))
    );
    render(filtered, true);
  };

  render(posts, false);
  input.addEventListener('input', runFilter, { signal });
}

if (typeof document !== 'undefined' && !(window as unknown as { __sealSearchPageHooked?: boolean }).__sealSearchPageHooked) {
  (window as unknown as { __sealSearchPageHooked?: boolean }).__sealSearchPageHooked = true;
  document.addEventListener('astro:before-swap', teardownSearchPage);
  document.addEventListener('astro:page-load', () => { void initSearchPage(); });
}
