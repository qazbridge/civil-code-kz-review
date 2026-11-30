// Comments API for the GitHub Pages site. Anonymous posting, public reading.
const ORIGIN = 'https://qazbridge.github.io';
const PAGES = { voprosy: /^vopros-(?:[1-9]|1[0-5])$/ };
const LIMIT_PER_10MIN = 5;

function cors(extra = {}) {
  return { 'Access-Control-Allow-Origin': ORIGIN, 'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type', 'Vary': 'Origin', ...extra };
}
function json(data, status = 200) {
  return new Response(JSON.stringify(data), { status, headers: cors({ 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' }) });
}
const clean = (v, max) => (typeof v === 'string' ? v.replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F]/g, '').trim().slice(0, max) : '');

async function ipHash(req, salt) {
  const ip = req.headers.get('CF-Connecting-IP') || '';
  const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(salt + ip));
  return [...new Uint8Array(buf)].slice(0, 12).map(b => b.toString(16).padStart(2, '0')).join('');
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: cors() });
    if (url.pathname !== '/comments') return json({ error: 'not_found' }, 404);

    if (req.method === 'GET') {
      const page = url.searchParams.get('page');
      if (!PAGES[page]) return json({ error: 'bad_page' }, 400);
      const { results } = await env.DB.prepare(
        'SELECT id, item, name, role, body, created FROM comments WHERE page = ? AND hidden = 0 ORDER BY created ASC LIMIT 2000'
      ).bind(page).all();
      return json({ comments: results });
    }

    if (req.method === 'POST') {
      if (req.headers.get('Origin') !== ORIGIN) return json({ error: 'forbidden' }, 403);
      let d; try { d = await req.json(); } catch { return json({ error: 'bad_json' }, 400); }
      if (clean(d.website, 200)) return json({ ok: true });
      const page = clean(d.page, 40), item = clean(d.item, 40);
      if (!PAGES[page] || !PAGES[page].test(item)) return json({ error: 'bad_item' }, 400);
      const body = clean(d.body, 4000), name = clean(d.name, 80), role = clean(d.role, 80);
      if (body.length < 3) return json({ error: 'empty' }, 400);
      if (name.length < 2) return json({ error: 'name' }, 400);
      const h = await ipHash(req, env.SALT || 'civil-code');
      const recent = await env.DB.prepare(
        "SELECT COUNT(*) AS n FROM comments WHERE ip_hash = ? AND created > strftime('%Y-%m-%dT%H:%M:%SZ','now','-10 minutes')"
      ).bind(h).first();
      if (recent && recent.n >= LIMIT_PER_10MIN) return json({ error: 'too_many' }, 429);
      const row = await env.DB.prepare(
        'INSERT INTO comments (page, item, name, role, body, ip_hash) VALUES (?, ?, ?, ?, ?, ?) RETURNING id, item, name, role, body, created'
      ).bind(page, item, name, role || null, body, h).first();
      return json({ ok: true, comment: row }, 201);
    }
    return json({ error: 'method' }, 405);
  },
};
