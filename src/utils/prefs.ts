export type ThemeMode = 'dark' | 'light';
export type EraMode = 'winter' | 'summer' | 'pirate' | 'spring';

export const ERA_AVATARS: Record<EraMode, string> = {
  winter: '/avatars/avatarNewYear.jpg',
  summer: '/avatars/avatarSummer.png',
  pirate: '/avatars/avatarPirate.jpg',
  spring: '/avatars/avatarApril26.jpg',
};

const VALID_ERAS = new Set<string>(['winter', 'summer', 'pirate', 'spring']);

export function getTheme(): ThemeMode {
  return localStorage.getItem('theme') === 'light' ? 'light' : 'dark';
}

export function getEra(): EraMode {
  const saved = localStorage.getItem('seal-era');
  return saved && VALID_ERAS.has(saved) ? (saved as EraMode) : 'winter';
}

export function getSnow(): boolean {
  return localStorage.getItem('seal-snow') === 'on';
}

export function getTerminal(): boolean {
  try {
    return sessionStorage.getItem('seal-terminal') === 'on';
  } catch {
    return false;
  }
}

export function applyPrefsToDocument(doc: Document = document): void {
  const root = doc.documentElement;
  const theme = getTheme();
  const era = getEra();
  const snow = getSnow();
  const terminal = getTerminal();

  root.classList.toggle('dark', theme === 'dark');
  root.dataset.era = era;
  root.dataset.snow = snow ? 'on' : 'off';
  if (terminal) {
    root.dataset.terminal = 'on';
  } else {
    delete root.dataset.terminal;
  }

  const avatarImg = doc.getElementById('hero-avatar-img');
  if (avatarImg && ERA_AVATARS[era]) {
    avatarImg.setAttribute('src', ERA_AVATARS[era]);
  }
}

function notify(): void {
  window.dispatchEvent(new CustomEvent('seal:prefs-change'));
}

export function setTheme(theme: ThemeMode): void {
  localStorage.setItem('theme', theme);
  document.documentElement.classList.toggle('dark', theme === 'dark');
  notify();
}

export function toggleTheme(): ThemeMode {
  const next: ThemeMode = document.documentElement.classList.contains('dark') ? 'light' : 'dark';
  setTheme(next);
  return next;
}

export function setEra(era: EraMode): void {
  if (!VALID_ERAS.has(era)) return;
  localStorage.setItem('seal-era', era);
  document.documentElement.dataset.era = era;
  const avatarImg = document.getElementById('hero-avatar-img');
  if (avatarImg) avatarImg.setAttribute('src', ERA_AVATARS[era]);
  notify();
}

export function setSnow(on: boolean): void {
  localStorage.setItem('seal-snow', on ? 'on' : 'off');
  document.documentElement.dataset.snow = on ? 'on' : 'off';
  notify();
}

export function toggleSnow(): boolean {
  const next = document.documentElement.dataset.snow !== 'on';
  setSnow(next);
  return next;
}

export function setTerminal(on: boolean): void {
  try {
    sessionStorage.setItem('seal-terminal', on ? 'on' : 'off');
  } catch {
    // ignore storage restrictions
  }
  if (on) {
    document.documentElement.dataset.terminal = 'on';
  } else {
    delete document.documentElement.dataset.terminal;
  }
  notify();
}

export function toggleTerminal(): boolean {
  const next = document.documentElement.dataset.terminal !== 'on';
  setTerminal(next);
  return next;
}
