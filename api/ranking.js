// Market.io time ranking, stored in Vercel Blob.
// Each finished run is one small blob whose pathname carries the data, so reading the ranking is a
// single `list()` call and two players saving at the same time never overwrite each other:
//   ranking/<hero>/<time in tenths, 5 digits>-<score, 5 digits>-<timestamp>-<name as hex>-<random>.json
import { list, put, del } from '@vercel/blob';

const HEROES = ['gilvan', 'watla', 'francisco', 'jardeson'];
const SHOW = 10;          // entries returned per hero
const STORE_MAX = 40;     // entries kept per hero; slower runs beyond this are deleted
const MIN_TIME = 15, MAX_TIME = 180;   // seconds; a full match lasts 3:00

const json = (data, status = 200) => new Response(JSON.stringify(data), {
  status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' }
});

export function cleanName(raw) {
  return String(raw ?? '').normalize('NFC')
    .replace(/[^\p{L}\p{N} ._-]/gu, '').replace(/\s+/g, ' ').trim().slice(0, 14);
}

const PATH_RE = /^ranking\/([a-z]+)\/(\d{5})-(\d{5})-(\d+)-([0-9a-f]+)-[a-z0-9]+\.json$/;
export function parsePath(pathname) {
  const m = PATH_RE.exec(pathname);
  if (!m) return null;
  return { hero: m[1], time: +m[2] / 10, score: +m[3], date: +m[4], name: Buffer.from(m[5], 'hex').toString('utf8') };
}
const byRank = (a, b) => a.time - b.time || b.score - a.score || a.date - b.date;
const pub = ({ name, time, score, date }) => ({ name, time, score, date });

async function entries(hero) {
  const out = [];
  let cursor;
  do {
    const page = await list({ prefix: `ranking/${hero}/`, cursor, limit: 1000 });
    for (const b of page.blobs) { const e = parsePath(b.pathname); if (e) out.push({ ...e, url: b.url }); }
    cursor = page.hasMore ? page.cursor : undefined;
  } while (cursor);
  return out.sort(byRank);
}

export async function GET() {
  try {
    const result = {};
    await Promise.all(HEROES.map(async h => { result[h] = (await entries(h)).slice(0, SHOW).map(pub); }));
    return json(result);
  } catch (err) {
    console.error('ranking GET failed', err);
    return json({ error: 'Não foi possível carregar o ranking.' }, 500);
  }
}

export async function POST(request) {
  let body;
  try { body = await request.json(); } catch { return json({ error: 'Pedido inválido.' }, 400); }
  const hero = String(body?.hero ?? '');
  const name = cleanName(body?.name);
  const tenths = Math.round(Number(body?.time) * 10);
  const score = Math.round(Number(body?.score));
  if (!HEROES.includes(hero)) return json({ error: 'Personagem inválido.' }, 400);
  if (!name) return json({ error: 'Digite um nome.' }, 400);
  if (!(tenths >= MIN_TIME * 10 && tenths <= MAX_TIME * 10)) return json({ error: 'Tempo inválido.' }, 400);
  if (!(score >= 0 && score <= 5000)) return json({ error: 'Pontuação inválida.' }, 400);
  try {
    const date = Date.now();
    const rand = Math.random().toString(36).slice(2, 8).padEnd(6, '0');
    const pathname = `ranking/${hero}/${String(tenths).padStart(5, '0')}-${String(score).padStart(5, '0')}-${date}-${Buffer.from(name, 'utf8').toString('hex')}-${rand}.json`;
    await put(pathname, JSON.stringify({ hero, name, time: tenths / 10, score, date }), {
      access: 'public', addRandomSuffix: false, contentType: 'application/json'
    });
    const all = await entries(hero);
    const mine = { name, time: tenths / 10, score, date };
    // position even if the listing has not caught up with the new blob yet
    const position = all.filter(e => byRank(e, mine) < 0 && e.date !== date).length + 1;
    if (all.length > STORE_MAX) await del(all.slice(STORE_MAX).map(e => e.url));
    const top = all.some(e => e.date === date) ? all : [...all, mine].sort(byRank);
    return json({ ok: true, position, top: top.slice(0, SHOW).map(pub) });
  } catch (err) {
    console.error('ranking POST failed', err);
    return json({ error: 'Não foi possível salvar no ranking.' }, 500);
  }
}
