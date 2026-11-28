import { defaultLang, useTranslations, type Lang } from '@/i18n/index';

export function readingTime(body: string, lang: Lang = defaultLang): string {
  const words = body.trim().split(/\s+/).length;
  const minutes = Math.max(1, Math.ceil(words / 200));
  const t = useTranslations(lang);
  return t('read.min', { n: minutes });
}
