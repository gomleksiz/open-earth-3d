// Live flights for Open Earth 3D. adsb.lol does not answer web pages directly, so this small relay asks for them and passes the answer on.
// Runs on Cloudflare Workers (the free plan is enough to start): see relay/README.md. It keeps each answer for 15 seconds, so many visitors share one request.
// Data: adsb.lol, Open Database License (ODbL) 1.0.
const KEEP = 15;
const HEAD = { 'access-control-allow-origin': '*', 'content-type': 'application/json' };
const no = (status, error) => new Response(JSON.stringify({ error }), { status, headers: HEAD });
export default {
  async fetch(request, env, ctx) {
    if (request.method !== 'GET') return no(405, 'only GET');
    const m = new URL(request.url).pathname.match(/^\/(-?\d{1,2}(?:\.\d+)?)\/(-?\d{1,3}(?:\.\d+)?)\/(\d{1,3})$/);
    if (!m || Math.abs(m[1]) > 90 || Math.abs(m[2]) > 180) return no(400, 'use /latitude/longitude/miles');
    // coarse steps: neighbours get the same answer, and the exact place someone looks at is not passed on
    const r = [25, 60, 120, 250].find(v => v >= +m[3]) || 250, step = r / 100, la = (Math.round(m[1] / step) * step).toFixed(2), lo = (Math.round(m[2] / step) * step).toFixed(2);
    const key = new Request(`https://flights.cache/${la}/${lo}/${r}`), cache = globalThis.caches?.default, hit = await cache?.match(key);
    if (hit) return hit;
    let a;
    try { a = await fetch(`https://api.adsb.lol/v2/point/${la}/${lo}/${r}`, { signal: AbortSignal.timeout(8000) }); } catch { return no(502, 'adsb.lol did not answer'); }
    if (!a.ok) return no(a.status === 429 ? 429 : 502, 'adsb.lol answered ' + a.status);
    const keep = ['hex', 'flight', 't', 'lat', 'lon', 'alt_baro', 'alt_geom', 'gs', 'track', 'true_heading', 'baro_rate', 'geom_rate', 'category', 'seen_pos'];
    const ac = ((await a.json()).ac || []).filter(p => p.lat != null).map(p => Object.fromEntries(keep.filter(k => p[k] != null).map(k => [k, p[k]])));
    const out = new Response(JSON.stringify({ source: 'adsb.lol, ODbL 1.0', ac }), { headers: { ...HEAD, 'cache-control': `public, max-age=${KEEP}` } });
    if (cache) ctx.waitUntil(cache.put(key, out.clone()));
    return out;
  },
};
