// Market.io time ranking, stored in Vercel Blob.
// Each finished run is one small blob whose pathname carries the data, so reading the whole ranking is a
// single `list()` call and two players saving at the same time never overwrite each other:
//   <folder>/<hero>/<time in tenths, 5 digits>-<score, 5 digits>-<timestamp>-<name as hex>-<random>.json
// Folder per difficulty: "ranking" (normal, the original folder), "ranking-facil", "ranking-dificil".
import { list, put, del } from '@vercel/blob';

const HEROES = ['gilvan', 'watla', 'francisco', 'jardeson'];
const DIFFS = { facil: { folder: 'ranking-facil', max: 240 }, normal: { folder: 'ranking', max: 180 }, dificil: { folder: 'ranking-dificil', max: 135 } };
const SHOW = 10;          // entries returned per hero and difficulty
const STORE_MAX = 40;     // entries kept per hero and difficulty; slower runs beyond this are deleted
const MIN_TIME = 15;      // seconds

const json = (data, status = 200, cache = 'no-store') => new Response(JSON.stringify(data), {
  status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': cache }
});

export function cleanName(raw) {
  return String(raw ?? '').normalize('NFC')
    .replace(/[^\p{L}\p{N} ._-]/gu, '').replace(/\s+/g, ' ').trim().slice(0, 14);
}

const PATH_RE = /^(ranking(?:-facil|-dificil)?)\/([a-z]+)\/(\d{5})-(\d{5})-(\d+)-([0-9a-f]+)-[a-z0-9]+\.json$/;
const FOLDER_DIFF = Object.fromEntries(Object.entries(DIFFS).map(([k, v]) => [v.folder, k]));
export function parsePath(pathname) {
  const m = PATH_RE.exec(pathname);
  if (!m) return null;
  return { diff: FOLDER_DIFF[m[1]], hero: m[2], time: +m[3] / 10, score: +m[4], date: +m[5], name: Buffer.from(m[6], 'hex').toString('utf8') };
}
const byRank = (a, b) => a.time - b.time || b.score - a.score || a.date - b.date;
const pub = ({ name, time, score, date }) => ({ name, time, score, date });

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
    const result = {};
    for (const d of Object.keys(DIFFS)) { result[d] = {}; for (const h of HEROES) result[d][h] = []; }
    for (const e of await listAll('ranking')) if (result[e.diff] && result[e.diff][e.hero]) result[e.diff][e.hero].push(e);
    for (const d of Object.keys(result)) for (const h of HEROES) result[d][h] = result[d][h].sort(byRank).slice(0, SHOW).map(pub);
    return json(result, 200, 'public, max-age=0, s-maxage=20, stale-while-revalidate=120');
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
    const date = Date.now();
    const rand = Math.random().toString(36).slice(2, 8).padEnd(6, '0');
    const pathname = `${folder}/${hero}/${String(tenths).padStart(5, '0')}-${String(score).padStart(5, '0')}-${date}-${Buffer.from(name, 'utf8').toString('hex')}-${rand}.json`;
    await put(pathname, JSON.stringify({ hero, diff, name, time: tenths / 10, score, date }), {
      access: 'public', addRandomSuffix: false, contentType: 'application/json'
    });
    const all = (await listAll(`${folder}/${hero}/`)).sort(byRank);
    const mine = { name, time: tenths / 10, score, date };
    // position even if the listing has not caught up with the new blob yet
    const position = all.filter(e => byRank(e, mine) < 0 && e.date !== date).length + 1;
    if (all.length > STORE_MAX) await del(all.slice(STORE_MAX).map(e => e.url));
    const top = all.some(e => e.date === date) ? all : [...all, mine].sort(byRank);
    return json({ ok: true, diff, position, top: top.slice(0, SHOW).map(pub) });
  } catch (err) {
    console.error('ranking POST failed', err);
    return json({ error: 'Não foi possível salvar no ranking.' }, 500);
  }
}
