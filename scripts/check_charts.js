// Serve the final dist on port 8767, then run in desktop and mobile sessions:
// playwright-cli run-code --filename=scripts/check_charts.js
async (page) => {
  const results = [];
  const slug = 'austria-university-budget';
  for (const lang of ['ru', 'uk', 'en', 'de']) {
    await page.goto(`http://127.0.0.1:8767/${lang === 'en' ? '' : `${lang}/`}blog/${slug}/`);
    // Keyboard traversal spans the entire article; avoid smooth-scroll races.
    await page.addStyleTag({ content: 'html { scroll-behavior: auto !important; }' });
    const charts = page.locator('[data-interactive-chart]');
    if (await charts.count() !== 6) throw new Error(`${lang}: expected six charts`);
    for (const chart of await charts.all()) {
      const point = chart.locator('[data-chart-point]').first();
      await point.focus();
      const tooltip = chart.locator('.chart-tooltip');
      if (!await tooltip.isVisible() || await tooltip.textContent() !== await point.getAttribute('data-tooltip')) throw new Error(`${lang}: focus tooltip failed`);
      await page.keyboard.press('Escape');
      if (await tooltip.isVisible()) throw new Error(`${lang}: Escape failed`);
      if (!await chart.locator('figcaption a[href^="https://"]').count()) throw new Error(`${lang}: chart source missing`);
    }
    const point = charts.first().locator('[data-chart-point]').first();
    const tooltip = charts.first().locator('.chart-tooltip');
    if (await page.evaluate(() => navigator.maxTouchPoints > 0)) {
      await point.tap();
      if (!await tooltip.isVisible()) throw new Error(`${lang}: touch tooltip failed`);
    } else {
      await point.hover();
      await tooltip.hover();
      if (!await tooltip.isVisible()) throw new Error(`${lang}: hover tooltip failed`);
    }
    await page.locator('h1').click();
    if (await tooltip.isVisible()) throw new Error(`${lang}: outside dismissal failed`);
    const slider = page.locator('[data-pension-slider] input[type="range"]');
    for (const ratio of [4, 2]) {
      await slider.fill(String(ratio));
      const values = await page.evaluate(() => ({
        ratio: document.querySelector('[data-pension-ratio]').textContent,
        payment: document.querySelector('[data-pension-payment]').textContent,
      }));
      const expected = await page.evaluate(value => new Intl.NumberFormat(document.documentElement.lang, { style: 'currency', currency: 'EUR', maximumFractionDigits: 0 }).format(value), 1000 / ratio);
      if (values.ratio !== `${ratio}:1` || values.payment !== expected) throw new Error(`${lang}: slider failed: ${JSON.stringify(values)}`);
    }
    await slider.fill('4');
    const credit = page.locator('article > figure figcaption');
    if (!await credit.locator('a[href*="commons.wikimedia.org/wiki/File:"]').count() || !await credit.locator('a[href="https://creativecommons.org/licenses/by-sa/4.0/"]').count()) throw new Error(`${lang}: photo attribution links missing`);
    if (!await page.locator('article > figure img').evaluate(img => img.complete && img.naturalWidth > 0)) throw new Error(`${lang}: cover failed to load`);
    if (await page.evaluate(() => document.documentElement.scrollWidth > innerWidth)) throw new Error(`${lang}: horizontal page overflow`);
    if (await page.locator('html').getAttribute('lang') !== lang) throw new Error(`${lang}: wrong HTML language`);
    await page.waitForFunction(() => document.querySelector('audio').readyState >= 1);
    await page.locator('[data-audio-speed]').selectOption('1.5');
    const audio = await page.locator('audio').evaluate(async element => {
      await element.play();
      const data = { duration: element.duration, speed: element.playbackRate, paused: element.paused, source: element.currentSrc };
      element.pause();
      return data;
    });
    if (audio.duration < 300 || audio.speed !== 1.5 || audio.paused || !audio.source.endsWith(`${slug}-${lang}.mp3`)) throw new Error(`${lang}: audio playback failed: ${JSON.stringify(audio)}`);
    await page.goto(`http://127.0.0.1:8767/${lang === 'en' ? '' : `${lang}/`}`);
    const href = `/${lang === 'en' ? '' : `${lang}/`}blog/${slug}`;
    const card = page.locator('[data-year]').filter({ has: page.locator(`a[href="${href}"]`) }).first();
    if (!await card.locator('img').evaluate(img => img.complete && img.naturalWidth > 0)) throw new Error(`${lang}: article card image failed`);
    await card.locator(`a[href="${href}"]`).click({ position: { x: 20, y: 20 } });
    await page.waitForURL(url => url.pathname.replace(/\/$/, '') === href);
    await page.locator('#lang-btn').click();
    const links = page.locator('#lang-dropdown a');
    if (await links.count() !== 4) throw new Error(`${lang}: missing language option`);
    const nextLang = { ru: 'uk', uk: 'en', en: 'de', de: 'ru' }[lang];
    const nextHref = `/${nextLang === 'en' ? '' : `${nextLang}/`}blog/${slug}`;
    await page.locator(`#lang-dropdown a[href="${nextHref}"]`).click();
    await page.waitForURL(url => url.pathname.replace(/\/$/, '') === nextHref);
    if (await page.locator('html').getAttribute('lang') !== nextLang || !page.url().replace(/\/$/, '').endsWith(nextHref)) throw new Error(`${lang}: language switch lost the article`);
    results.push({ lang, charts: 6, audioSeconds: Math.round(audio.duration), cardAndLanguageSwitch: true });
  }
  return results;
}
