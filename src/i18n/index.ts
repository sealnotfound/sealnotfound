export const languages = {
  ru: 'Русский',
  en: 'English',
  uk: 'Українська',
  de: 'Deutsch',
} as const;

export type Lang = keyof typeof languages;
export const defaultLang: Lang = 'en';

export const langLocales: Record<Lang, string> = {
  en: 'en-US',
  ru: 'ru-RU',
  uk: 'uk-UA',
  de: 'de-DE',
};

export function formatDate(date: Date, lang: Lang = defaultLang): string {
  return date.toLocaleDateString(langLocales[lang] ?? 'en-US', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
  });
}

export function getMonthNames(lang: Lang = defaultLang): string[] {
  const fmt = new Intl.DateTimeFormat(langLocales[lang] ?? 'en-US', { month: 'long' });
  return Array.from({ length: 12 }, (_, i) => {
    const raw = fmt.format(new Date(Date.UTC(2026, i, 15)));
    return raw.charAt(0).toUpperCase() + raw.slice(1);
  });
}

export const ui = {
  ru: {
    'nav.home': 'Главная',
    'nav.articles': 'Статьи',
    'nav.search': 'Поиск',
    'home.bio': 'Заметки о фьючерсах, геополитике и трейдинге в реальном мире.',
    'home.coming_soon': 'Скоро',
    'home.recent': 'Последние статьи',
    'home.featured': 'Новое',
    'home.all': 'Все статьи →',
    'blog.title': 'Статьи',
    'blog.empty': 'Статей пока нет.',
    'blog.all': 'Все',
    'blog.all_months': 'Все месяцы',
    'search.title': 'Поиск',
    'search.placeholder': 'Поиск статей...',
    'search.empty': 'Статьи не найдены.',
    'search.total': '{n} статей всего',
    'search.filtered': '{n} из {total} статей',
    'post.older': 'Старше',
    'post.newer': 'Новее',
    'post.back': '← Все статьи',
    'tag.back': '← Все статьи',
    'tag.articles': 'статья',
    'audio.listen': 'Слушать статью',
    'audio.speed': 'Скорость',
    'audio.unsupported': 'Ваш браузер не поддерживает воспроизведение аудио.',
    'read.min': '{n} мин',
    'hero.snow': 'Снегопад',
    'hero.avatar_action': 'Встряхнуть снежный шар',
    'hero.era_winter': 'Зима',
    'hero.era_summer': 'Лето',
    'hero.era_pirate': 'Пират',
    'hero.era_spring': 'Весна',
    'lightbox.close': 'Закрыть',
  },
  en: {
    'nav.home': 'Home',
    'nav.articles': 'Articles',
    'nav.search': 'Search',
    'home.bio': 'Market notes on futures, geopolitics, and real-world trading.',
    'home.coming_soon': 'Coming soon',
    'home.recent': 'Recent articles',
    'home.featured': 'Latest',
    'home.all': 'All articles →',
    'blog.title': 'Articles',
    'blog.empty': 'No articles yet.',
    'blog.all': 'All',
    'blog.all_months': 'All months',
    'search.title': 'Search',
    'search.placeholder': 'Search articles...',
    'search.empty': 'No articles found.',
    'search.total': '{n} articles total',
    'search.filtered': '{n} of {total} articles',
    'post.older': 'Older',
    'post.newer': 'Newer',
    'post.back': '← All articles',
    'tag.back': '← All articles',
    'tag.articles': 'article',
    'audio.listen': 'Listen to article',
    'audio.speed': 'Speed',
    'audio.unsupported': 'Your browser does not support audio playback.',
    'read.min': '{n} min read',
    'hero.snow': 'Toggle snowfall',
    'hero.avatar_action': 'Shake snow globe',
    'hero.era_winter': 'Winter',
    'hero.era_summer': 'Summer',
    'hero.era_pirate': 'Pirate',
    'hero.era_spring': 'Spring',
    'lightbox.close': 'Close',
  },
  uk: {
    'nav.home': 'Головна',
    'nav.articles': 'Статті',
    'nav.search': 'Пошук',
    'home.bio': 'Нотатки про ф\'ючерси, геополітику та трейдинг у реальному світі.',
    'home.coming_soon': 'Незабаром',
    'home.recent': 'Останні статті',
    'home.featured': 'Нове',
    'home.all': 'Всі статті →',
    'blog.title': 'Статті',
    'blog.empty': 'Статей поки немає.',
    'blog.all': 'Всі',
    'blog.all_months': 'Усі місяці',
    'search.title': 'Пошук',
    'search.placeholder': 'Пошук статей...',
    'search.empty': 'Статей не знайдено.',
    'search.total': '{n} статей загалом',
    'search.filtered': '{n} з {total} статей',
    'post.older': 'Старіше',
    'post.newer': 'Новіше',
    'post.back': '← Всі статті',
    'tag.back': '← Всі статті',
    'tag.articles': 'стаття',
    'audio.listen': 'Слухати статтю',
    'audio.speed': 'Швидкість',
    'audio.unsupported': 'Ваш браузер не підтримує відтворення аудіо.',
    'read.min': '{n} хв',
    'hero.snow': 'Снігопад',
    'hero.avatar_action': 'Струснути снігову кулю',
    'hero.era_winter': 'Зима',
    'hero.era_summer': 'Літо',
    'hero.era_pirate': 'Пірат',
    'hero.era_spring': 'Весна',
    'lightbox.close': 'Закрити',
  },
  de: {
    'nav.home': 'Start',
    'nav.articles': 'Artikel',
    'nav.search': 'Suche',
    'home.bio': 'Notizen zu Futures, Geopolitik und Trading in der Praxis.',
    'home.coming_soon': 'Demnächst',
    'home.recent': 'Neueste Artikel',
    'home.featured': 'Neu',
    'home.all': 'Alle Artikel →',
    'blog.title': 'Artikel',
    'blog.empty': 'Noch keine Artikel.',
    'blog.all': 'Alle',
    'blog.all_months': 'Alle Monate',
    'search.title': 'Suche',
    'search.placeholder': 'Artikel suchen...',
    'search.empty': 'Keine Artikel gefunden.',
    'search.total': '{n} Artikel gesamt',
    'search.filtered': '{n} von {total} Artikeln',
    'post.older': 'Älter',
    'post.newer': 'Neuer',
    'post.back': '← Alle Artikel',
    'tag.back': '← Alle Artikel',
    'tag.articles': 'Artikel',
    'audio.listen': 'Artikel anhören',
    'audio.speed': 'Tempo',
    'audio.unsupported': 'Ihr Browser unterstützt keine Audiowiedergabe.',
    'read.min': '{n} Min.',
    'hero.snow': 'Schneefall',
    'hero.avatar_action': 'Schneekugel schütteln',
    'hero.era_winter': 'Winter',
    'hero.era_summer': 'Sommer',
    'hero.era_pirate': 'Pirat',
    'hero.era_spring': 'Frühling',
    'lightbox.close': 'Schließen',
  },
} as const;

export function getLangFromUrl(url: URL): Lang {
  const [, lang] = url.pathname.split('/');
  if (lang in ui) return lang as Lang;
  return defaultLang;
}

export function useTranslations(lang: Lang) {
  return function t(key: keyof typeof ui[typeof defaultLang], vars?: Record<string, number | string>): string {
    const dict = ui[lang] ?? ui[defaultLang];
    const str = (dict as any)[key] ?? (ui[defaultLang] as any)[key] ?? key;
    if (!vars) return str;
    return str.replace(/\{(\w+)\}/g, (_: string, k: string) => String(vars[k] ?? ''));
  };
}

export function getLocalePath(lang: Lang, path: string): string {
  if (lang === defaultLang) return path;
  return `/${lang}${path}`;
}

export const langFlags: Record<Lang, string> = {
  ru: '🇷🇺',
  en: '🇬🇧',
  uk: '🇺🇦',
  de: '🇩🇪',
};
