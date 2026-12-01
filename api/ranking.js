// Market.io time ranking, stored in Vercel Blob.
// Each run is one small blob whose pathname carries the data, so reading the whole ranking is a single
// `list()` call and two players saving at the same time never overwrite each other:
//   <folder>/<hero>/<time in tenths, 5 digits>-<score, 5 digits>-<timestamp>-<name as hex>-<random>.json
// Folder per difficulty: "ranking" (normal, the original folder), "ranking-facil", "ranking-dificil".
//
// Boards: today, this week (from Monday), this month and all time, in Brasília time (UTC-3).
// Each player (same name, ignoring case) appears once per board with their best time in that period.
// When a player saves, only the runs that are still their best for some current board are kept;
// beating your record deletes the old one.
import { list, put, del } from '@vercel/blob';

const HEROES = ['gilvan', 'watla', 'francisco', 'jardeson'];
const DIFFS = { facil: { folder: 'ranking-facil', max: 240 }, normal: { folder: 'ranking', max: 180 }, dificil: { folder: 'ranking-dificil', max: 135 } };
const PERIODS = ['day', 'week', 'month', 'all'];
const SHOW = 10;          // entries returned per board
const MIN_TIME = 15;      // seconds
const TZ = -3 * 3600e3;   // Brasília time (no daylight saving)

const json = (data, status = 200, cache = 'no-store') => new Response(JSON.stringify(data), {
  status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': cache }
});

export function cleanName(raw) {
  return String(raw ?? '').normalize('NFC')
    .replace(/[^\p{L}\p{N} ._-]/gu, '').replace(/\s+/g, ' ').trim().slice(0, 14);
}
const nameKey = n => cleanName(n).toLocaleLowerCase('pt-BR');

const PATH_RE = /^(ranking(?:-facil|-dificil)?)\/([a-z]+)\/(\d{5})-(\d{5})-(\d+)-([0-9a-f]+)-[a-z0-9]+\.json$/;
const FOLDER_DIFF = Object.fromEntries(Object.entries(DIFFS).map(([k, v]) => [v.folder, k]));
export function parsePath(pathname) {
  const m = PATH_RE.exec(pathname);
  if (!m) return null;
  return { diff: FOLDER_DIFF[m[1]], hero: m[2], time: +m[3] / 10, score: +m[4], date: +m[5], name: Buffer.from(m[6], 'hex').toString('utf8') };
}
const byRank = (a, b) => a.time - b.time || b.score - a.score || a.date - b.date;
const pub = ({ name, time, score, date }) => ({ name, time, score, date });

// Start of the current day, week (Monday) and month in Brasília time, as UTC timestamps.
export function periodStarts(now = Date.now()) {
  const local = new Date(now + TZ);
  const day = Date.UTC(local.getUTCFullYear(), local.getUTCMonth(), local.getUTCDate()) - TZ;
  const week = day - ((local.getUTCDay() + 6) % 7) * 86400e3;
  const month = Date.UTC(local.getUTCFullYear(), local.getUTCMonth(), 1) - TZ;
  return { day, week, month, all: 0 };
}

// Best run per player among runs since `from`, ranked.
export function board(entries, from) {
  const best = new Map();
  for (const e of entries) {
    if (e.date < from) continue;
    const k = nameKey(e.name), cur = best.get(k);
    if (!cur || byRank(e, cur) < 0) best.set(k, e);
  }
  return [...best.values()].sort(byRank);
}
function boards(entries, starts) {
  const out = {};
  for (const p of PERIODS) out[p] = board(entries, starts[p]).slice(0, SHOW).map(pub);
  return out;
}

async function listAll(prefix) {
  const out = [];
  let cursor;
  do {
    const page = await list({ prefix, cursor, limit: 1000 });
    for (const b of page.blobs) { const e = parsePath(b.pathname); if (e) out.push({ ...e, url: b.url }); }
    cursor = page.hasMore ? page.cursor : undefined;
  } while (cursor);
  return out;
}

// One listing covers every difficulty ("ranking", "ranking-facil" and "ranking-dificil" all start with "ranking").
// The answer is cached on Vercel's CDN for a few seconds, so menus opening the ranking do not each cost a Blob operation.
export async function GET() {
  try {
    const starts = periodStarts(), groups = {};
    for (const e of await listAll('ranking')) { if (!DIFFS[e.diff] || !HEROES.includes(e.hero)) continue; (groups[e.diff + '/' + e.hero] ||= []).push(e); }
    const result = {};
    for (const d of Object.keys(DIFFS)) {
      result[d] = {}; for (const p of PERIODS) result[d][p] = {};
      for (const h of HEROES) { const b = boards(groups[d + '/' + h] || [], starts); for (const p of PERIODS) result[d][p][h] = b[p]; }
    }
    return json({ periods: starts, ...result }, 200, 'public, max-age=0, s-maxage=20, stale-while-revalidate=120');
  } catch (err) {
    console.error('ranking GET failed', err);
    return json({ error: 'Não foi possível carregar o ranking.' }, 500);
  }
}

export async function POST(request) {
  let body;
  try { body = await request.json(); } catch { return json({ error: 'Pedido inválido.' }, 400); }
  const hero = String(body?.hero ?? '');
  const diff = DIFFS[body?.diff] ? body.diff : 'normal';
  const { folder, max } = DIFFS[diff];
  const name = cleanName(body?.name);
  const tenths = Math.round(Number(body?.time) * 10);
  const score = Math.round(Number(body?.score));
  if (!HEROES.includes(hero)) return json({ error: 'Personagem inválido.' }, 400);
  if (!name) return json({ error: 'Digite um nome.' }, 400);
  if (!(tenths >= MIN_TIME * 10 && tenths <= max * 10)) return json({ error: 'Tempo inválido.' }, 400);
  if (!(score >= 0 && score <= 5000)) return json({ error: 'Pontuação inválida.' }, 400);
  try {
    const date = Date.now(), starts = periodStarts(date), key = nameKey(name);
    const mine = { name, time: tenths / 10, score, date };
    const all = await listAll(`${folder}/${hero}/`);
    const own = all.filter(e => nameKey(e.name) === key);
    // the boards on which this run beats the player's own best
    const improved = PERIODS.filter(p => { const prev = board(own, starts[p])[0]; return !prev || byRank(mine, prev) < 0; });
    const prevAll = board(own, 0)[0] || null;
    if (improved.length) {
      const rand = Math.random().toString(36).slice(2, 8).padEnd(6, '0');
      const pathname = `${folder}/${hero}/${String(tenths).padStart(5, '0')}-${String(score).padStart(5, '0')}-${date}-${Buffer.from(name, 'utf8').toString('hex')}-${rand}.json`;
      await put(pathname, JSON.stringify({ hero, diff, ...mine }), { access: 'public', addRandomSuffix: false, contentType: 'application/json' });
      // keep only the player's runs that are still the best of some current board
      const withMine = [...own, { ...mine, url: null }];
      const keep = new Set(PERIODS.map(p => board(withMine, starts[p])[0]).filter(Boolean));
      const stale = own.filter(e => !keep.has(e)).map(e => e.url);
      if (stale.length) await del(stale);
      const staleSet = new Set(stale);
      const fresh = [...all.filter(e => !staleSet.has(e.url)), mine];
      const top = boards(fresh, starts);
      const positions = {}; for (const p of PERIODS) { const b = board(fresh, starts[p]); positions[p] = b.findIndex(e => e === mine) + 1; }
      return json({ ok: true, stored: true, diff, improved, record: improved.includes('all'), previous: prevAll && pub(prevAll), positions, top });
    }
    // not better than anything the player already has on any board: nothing is stored
    const top = boards(all, starts), best = board(own, starts.day)[0] || prevAll;
    return json({ ok: true, stored: false, diff, improved: [], record: false, previous: prevAll && pub(prevAll), today: best && pub(best), positions: {}, top });
  } catch (err) {
    console.error('ranking POST failed', err);
    return json({ error: 'Não foi possível salvar no ranking.' }, 500);
  }
}
