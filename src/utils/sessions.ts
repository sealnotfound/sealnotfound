interface ZoneParts {
  year: number;
  month: number;
  day: number;
  weekday: string;
  hour: number;
  minute: number;
}

export interface MarketStatus {
  label: string;
  shortLabel: string;
  live: boolean;
  etaText: string;
  tooltip: string;
}

const SCHEDULE_HINT = 'TOKYO 09:00–15:30 JST · LONDON 08:00–16:30 · NY 09:30–16:00 ET';

function getZoneParts(date: Date, timeZone: string): ZoneParts {
  const parts = new Intl.DateTimeFormat('en-US', {
    timeZone,
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    weekday: 'short',
    hour: '2-digit',
    minute: '2-digit',
    hourCycle: 'h23',
  }).formatToParts(date);
  const map: Record<string, string> = {};
  for (const p of parts) {
    if (p.type !== 'literal') map[p.type] = p.value;
  }
  return {
    year: Number(map.year),
    month: Number(map.month),
    day: Number(map.day),
    weekday: map.weekday || 'Mon',
    hour: Number(map.hour) % 24,
    minute: Number(map.minute),
  };
}

// Exact 2-iteration conversion of a wall-clock time in an IANA zone to UTC ms (DST-safe)
function zonedWallTimeToUtcMs(y: number, m: number, d: number, h: number, min: number, timeZone: string): number {
  let guess = Date.UTC(y, m - 1, d, h, min, 0);
  for (let i = 0; i < 2; i++) {
    const p = getZoneParts(new Date(guess), timeZone);
    const asUtc = Date.UTC(p.year, p.month - 1, p.day, p.hour, p.minute, 0);
    const targetAsUtc = Date.UTC(y, m - 1, d, h, min, 0);
    guess += targetAsUtc - asUtc;
  }
  return guess;
}

function formatEta(ms: number): string {
  const totalMin = Math.max(1, Math.round(ms / 60000));
  const days = Math.floor(totalMin / 1440);
  const hours = Math.floor((totalMin % 1440) / 60);
  const mins = totalMin % 60;
  if (days > 0) return `${days}d ${hours}h`;
  if (hours > 0) return `${hours}h ${String(mins).padStart(2, '0')}m`;
  return `${mins}m`;
}

export function computeMarketStatus(now: Date = new Date()): MarketStatus {
  const isWeekday = (wd: string) => wd !== 'Sat' && wd !== 'Sun';
  const minsOf = (p: ZoneParts) => p.hour * 60 + p.minute;

  const ty = getZoneParts(now, 'Asia/Tokyo');
  const ld = getZoneParts(now, 'Europe/London');
  const ny = getZoneParts(now, 'America/New_York');

  const tokyoOpen = isWeekday(ty.weekday) && minsOf(ty) >= 9 * 60 && minsOf(ty) < 15 * 60 + 30;
  const londonOpen = isWeekday(ld.weekday) && minsOf(ld) >= 8 * 60 && minsOf(ld) < 16 * 60 + 30;
  const nyOpen = isWeekday(ny.weekday) && minsOf(ny) >= 9 * 60 + 30 && minsOf(ny) < 16 * 60;

  const activeFull: string[] = [];
  const activeShort: string[] = [];
  if (tokyoOpen) {
    activeFull.push('TOKYO');
    activeShort.push('TKY');
  }
  if (londonOpen) {
    activeFull.push('LONDON');
    activeShort.push('LDN');
  }
  if (nyOpen) {
    activeFull.push('NY');
    activeShort.push('NY');
  }

  let label = 'OFF-HOURS';
  let shortLabel = 'OFF';
  let live = false;
  if (activeFull.length > 0) {
    label = activeFull.length === 1 && nyOpen ? 'NY OPEN' : activeFull.join(' + ');
    shortLabel = activeShort.join('+');
    live = true;
  } else if (!isWeekday(ny.weekday) && !isWeekday(ty.weekday) && !isWeekday(ld.weekday)) {
    label = 'WEEKEND';
    shortLabel = 'WKND';
  }

  // Next NY RTH event (09:30 open or 16:00 close)
  let etaText = '';
  if (nyOpen) {
    const closeMs = zonedWallTimeToUtcMs(ny.year, ny.month, ny.day, 16, 0, 'America/New_York');
    etaText = `· NY -${formatEta(closeMs - now.getTime())}`;
  } else {
    const baseDate = new Date(Date.UTC(ny.year, ny.month - 1, ny.day));
    let addDays = 0;
    if (isWeekday(ny.weekday) && minsOf(ny) < 9 * 60 + 30) {
      addDays = 0;
    } else {
      addDays = 1;
      while (true) {
        const probe = new Date(baseDate.getTime() + addDays * 86400000);
        const wd = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'][probe.getUTCDay()];
        if (wd !== 'Sat' && wd !== 'Sun') break;
        addDays += 1;
      }
    }
    const target = new Date(baseDate.getTime() + addDays * 86400000);
    const openMs = zonedWallTimeToUtcMs(
      target.getUTCFullYear(),
      target.getUTCMonth() + 1,
      target.getUTCDate(),
      9,
      30,
      'America/New_York'
    );
    etaText = `· NY +${formatEta(openMs - now.getTime())}`;
  }

  const tooltip = `${label} ${etaText} — ${SCHEDULE_HINT}`;
  return { label, shortLabel, live, etaText, tooltip };
}
