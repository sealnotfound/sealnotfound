import type { APIRoute } from 'astro';
import { getCollection } from 'astro:content';
import { defaultLang, formatDate, type Lang } from '@/i18n/index';
import { readingTime } from '@/utils/readingTime';

export interface SearchIndexItem {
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

export const GET: APIRoute = async () => {
  const all = await getCollection('blog');
  const langs: Lang[] = ['en', 'ru', 'uk', 'de'];
  const index: Record<Lang, SearchIndexItem[]> = { en: [], ru: [], uk: [], de: [] };

  for (const lang of langs) {
    const base = lang === defaultLang ? '' : `/${lang}`;
    index[lang] = all
      .filter(p => p.slug.startsWith(`${lang}/`) && !p.data.draft)
      .sort((a, b) => b.data.pubDate.valueOf() - a.data.pubDate.valueOf())
      .map(p => {
        const slug = p.slug.replace(`${lang}/`, '');
        return {
          slug,
          href: `${base}/blog/${slug}`,
          tagBase: `${base}/tags/`,
          title: p.data.title,
          plainTitle: p.data.title.replace(/<[^>]+>/g, ''),
          description: p.data.description ?? '',
          tags: p.data.tags,
          heroImage: p.data.heroImage ?? '',
          date: formatDate(p.data.pubDate, lang),
          readTime: readingTime(p.body, lang),
        };
      });
  }

  return new Response(JSON.stringify(index), {
    headers: { 'Content-Type': 'application/json; charset=utf-8' },
  });
};
