// Shared photos for Open Earth 3D. Runs on Cloudflare Workers with a D1 database: see community/README.md.
// Nothing is public until the owner approves it on /admin. Needs: binding DB (D1) and secret ADMIN_PASSWORD (12 characters or more).
// Optional variable SITES: web addresses that may send photos, separated by commas.
const SITES = 'https://gomleksiz.github.io', MAXJPG = 900_000, MAXDEEP = 420_000, NEED = 3, PERDAY = 10, WAITING = 200, FULL = 850;
const CORS = { 'access-control-allow-origin': '*', 'access-control-allow-headers': 'content-type,x-key', 'access-control-allow-methods': 'GET,POST,DELETE,OPTIONS', 'access-control-max-age': '86400', 'x-content-type-options': 'nosniff', 'referrer-policy': 'no-referrer' };
const json = (o, status = 200, more) => new Response(JSON.stringify(o), { status, headers: { ...CORS, 'content-type': 'application/json', 'cache-control': 'no-store', ...more } }), no = (s, error) => json({ error }, s);
const hex = b => [...new Uint8Array(b)].map(v => v.toString(16).padStart(2, '0')).join(''), enc = t => new TextEncoder().encode(t), sha = async t => hex(await crypto.subtle.digest('SHA-256', enc(t))), rnd = n => hex(crypto.getRandomValues(new Uint8Array(n)));
const same = async (a, b) => { const [x, y] = await Promise.all([sha('k' + a), sha('k' + b)]); let d = 0; for (let i = 0; i < x.length; i++) d |= x.charCodeAt(i) ^ y.charCodeAt(i); return !d; };
let made;
const setup = db => made ??= db.batch([
  `create table if not exists photo(id text primary key,key text not null,state text not null,la real not null,lo real not null,dir integer not null,kind text not null,rough integer not null,faces integer not null default 0,w integer not null,h integer not null,deep text,day text not null,seen integer not null default 0,reports integer not null default 0,why text,jpg blob not null,z blob)`,
  `create index if not exists photo_place on photo(state,la)`, `create table if not exists use(who text,what text,day text,n integer not null,primary key(who,what,day))`, `create table if not exists setting(k text primary key,v text)`,
].map(q => db.prepare(q))).catch(e => { made = null; throw e; });
const today = () => new Date().toISOString().slice(0, 10);
// counts what one visitor does in a day. The address itself is never stored, only a code that changes every day; old codes are deleted.
async function many(env, req, what, max) {
  const day = today(), who = (await sha(day + env.ADMIN_PASSWORD + (req.headers.get('cf-connecting-ip') || '-'))).slice(0, 24);
  const [, r] = await env.DB.batch([env.DB.prepare('delete from use where day<?').bind(day), env.DB.prepare('insert into use values(?,?,?,1) on conflict do update set n=n+1 returning n').bind(who, what, day)]);
  return { over: r.results[0].n > max, who, n: r.results[0].n };
}
// checks that it really is a JPEG picture and takes every hidden note out of it (place, time, phone, comments, small previews, anything after the end)
export function clean(u) {
  if (u[0] != 0xff || u[1] != 0xd8) return null; const out = [u.subarray(0, 2)]; let p = 2, w = 0, h = 0;
  while (p + 4 <= u.length) {
    if (u[p] != 0xff) return null; const m = u[p + 1]; if (m == 0xff) { p++; continue; }
    const L = u[p + 2] << 8 | u[p + 3]; if (m < 0xc0 || m == 0xd9 || L < 2 || p + 2 + L > u.length) return null;
    if (m >= 0xc0 && m <= 0xcf && m != 0xc4 && m != 0xc8 && m != 0xcc) { h = u[p + 5] << 8 | u[p + 6]; w = u[p + 7] << 8 | u[p + 8]; }
    if (!(m >= 0xe1 && m <= 0xef) && m != 0xfe) out.push(u.subarray(p, p + 2 + L)); p += 2 + L;
    if (m == 0xda) { let e = p; for (; e + 1 < u.length; e++) if (u[e] == 0xff && u[e + 1] != 0 && !(u[e + 1] >= 0xd0 && u[e + 1] <= 0xd7)) { if (u[e + 1] == 0xd9) break; return null; } if (e + 1 >= u.length || !w || !h) return null; out.push(u.subarray(p, e + 2)); break; }
  }
  if (!w) return null; const n = out.reduce((a, b) => a + b.length, 0), r = new Uint8Array(n); let o = 0; for (const b of out) { r.set(b, o); o += b.length; } return { jpg: r, w, h };
}
const num = (v, a, b) => v !== null && v !== '' && isFinite(+v) && +v >= a && +v <= b ? +v : null, ID = /^[0-9a-f]{16}$/, bytes = v => v instanceof ArrayBuffer ? v : new Uint8Array(v);
const open = async env => (await env.DB.prepare("select v from setting where k='open'").first())?.v !== '0';

// A place shows only when it has enough approved photos, so that they make a reasonable 3D view together. The owner chooses the number on /admin.
const need = async env => Math.min(20, Math.max(1, +(await env.DB.prepare("select v from setting where k='need'").first())?.v || NEED));
const metres = (a, b) => Math.hypot((a.la - b.la) * 111195, ((a.lo - b.lo + 540) % 360 - 180) * 111195 * Math.cos(a.la * Math.PI / 180)), together = (a, b) => Math.abs(a.la - b.la) < .0012 && metres(a, b) < (a.rough || b.rough ? 130 : 45);
// a reported photo still counts, so that one report cannot hide its neighbours
async function around(env, la, lo, d) { const e = Math.min(180, d / Math.max(.02, Math.cos(la * Math.PI / 180))); return (await env.DB.prepare("select la,lo,rough from photo where state in('ok','told') and la between ?1 and ?2 and (abs(lo-?3)<?4 or abs(lo-?3)>360-?4) limit 1000").bind(la - d, la + d, lo, e).all()).results; }
// how many photos the fullest spot near a photo has: photos from opposite sides of one building belong together
const size = L => L.map(a => ({ ...a, n: L.reduce((n, b) => n + together(a, b), 0) })), most = (p, S) => S.reduce((m, b) => b.n > m && together(p, b) ? b.n : m, 0);
const count = async (env, p) => most(p, size(await around(env, p.la, p.lo, .003)));

export default { async fetch(req, env) {
  try {
    if (req.method == 'OPTIONS') return new Response(null, { status: 204, headers: CORS });
    if (!env.DB) return no(500, 'The database is not connected yet (binding DB).'); if (!env.ADMIN_PASSWORD || env.ADMIN_PASSWORD.length < 12) return no(500, 'Set the secret ADMIN_PASSWORD, 12 characters or more.');
    await setup(env.DB); const u = new URL(req.url), P = u.pathname.split('/').filter(Boolean), q = k => u.searchParams.get(k), M = req.method;
    if (P[0] == 'admin') return admin(req, env, P, M);
    if (!P.length || P[0] != 'photos') return P.length ? no(404, 'Nothing here.') : json({ open: await open(env) });
    // what is approved near a place
    if (P.length == 1 && M == 'GET') {
      const la = num(q('la'), -90, 90), lo = num(q('lo'), -180, 180); if (la === null || lo === null) return no(400, 'Use ?la=..&lo=..'); const d = .013, e = Math.min(180, d / Math.max(.02, Math.cos(la * Math.PI / 180)));
      const r = await env.DB.prepare(`select id,la,lo,dir,kind,rough,w,h,deep from photo where state='ok' and la between ?1 and ?2 and (abs(lo-?3)<?4 or abs(lo-?3)>360-?4) order by (la-?5)*(la-?5)+(lo-?3)*(lo-?3)*?6 limit 200`).bind(la - d, la + d, lo, e, la, (d / e) ** 2).all(), N = await need(env), all = N > 1 ? size(await around(env, la, lo, d + .003)) : [], L = r.results.filter(p => N < 2 || most(p, all) >= N).slice(0, 24);
      return json({ open: await open(env), photos: L.map(p => ({ ...p, deep: p.deep ? JSON.parse(p.deep) : null })) }, 200, { 'cache-control': 'public,max-age=60' });
    }
    // send one: the body is the picture, then (for a 3D photo) its depths
    if (P.length == 1 && M == 'POST') {
      const from = req.headers.get('origin') || ''; if (!(env.SITES || SITES).split(',').map(s => s.trim()).includes(from)) return no(403, 'Photos can only be sent from the map itself.');
      if (!await open(env)) return no(403, 'Sharing is switched off at the moment.');
      const jl = num(q('jpg'), 100, MAXJPG), la = num(q('la'), -90, 90), lo = num(q('lo'), -180, 180), dir = num(q('dir'), 0, 360), kind = q('kind'), rough = q('rough') == '1' ? 1 : 0;
      if (jl === null) return no(413, 'This photo is too large.'); if (la === null || lo === null || !la && !lo) return no(400, 'The coordinates are missing.'); if (dir === null || !['flat', '360'].includes(kind) || q('yes') != 'mine,public,free,age') return no(400, 'Something is missing. Tick every box first.');
      const faces = num(q('faces') ?? 0, 0, 200); if (faces === null || faces % 1 || faces && q('faceok') != '1') return no(400, 'A face may only show if that person gave permission.');
      if (+req.headers.get('content-length') > MAXJPG + MAXDEEP) return no(413, 'This photo is too large.');
      const use = await many(env, req, 'send', PERDAY); if (use.over) return no(429, `You can share ${PERDAY} photos a day. Try again tomorrow.`);
      const n = await env.DB.prepare("select count(*) as a,coalesce(sum(state='new'),0) as b from photo").first(); if (n.a >= FULL) return no(507, 'The photo store is full.'); if (n.b >= WAITING) return no(503, 'Many photos are waiting for approval. Try again later.');
      const b = new Uint8Array(await req.arrayBuffer()); if (b.length < jl || b.length > jl + MAXDEEP) return no(400, 'The photo did not arrive whole.'); const c = clean(b.subarray(0, jl)); if (!c || Math.max(c.w, c.h) > 4096 || Math.min(c.w, c.h) < 64) return no(400, 'This is not a photo the map can use.');
      let deep = null, z = null; if (kind == 'flat' && b.length > jl) { const g = (k, a, z) => num(q(k), a, z), o = { w: g('dw', 14, 420), h: g('dh', 14, 420), f: g('f', 20, 9000), top: g('top', 0, 1e4), v0: g('v0', -2, 2), k: g('k', 0, 1e6) }; if (Object.values(o).includes(null) || o.w % 1 || o.h % 1 || b.length - jl != o.w * o.h * 2) return no(400, 'The 3D part is wrong.'); deep = JSON.stringify(o); z = b.slice(jl); }
      const id = rnd(8), key = rnd(20), R = v => rough ? Math.round(v * 1e3) / 1e3 : Math.round(v * 1e5) / 1e5;
      await env.DB.prepare('insert into photo(id,key,state,la,lo,dir,kind,rough,faces,w,h,deep,day,jpg,z) values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)').bind(id, await sha(key), 'new', R(la), R(lo), Math.round(dir) % 360, kind, rough, faces, c.w, c.h, deep, today(), c.jpg, z).run(); return json({ id, key }, 201);
    }
    const [, id, what] = P, file = id?.match(/^([0-9a-f]{16})\.(jpg|z)$/);
    if (file && M == 'GET') { const r = await env.DB.prepare(`select la,lo,rough,${file[2]} as b from photo where id=? and state='ok'`).bind(file[1]).first(); return r?.b && await count(env, r) >= await need(env) ? new Response(bytes(r.b), { headers: { ...CORS, 'content-type': file[2] == 'jpg' ? 'image/jpeg' : 'application/octet-stream', 'cache-control': 'public,max-age=300' } }) : no(404, 'This photo is not here.'); }
    if (!ID.test(id || '')) return no(404, 'Nothing here.');
    // the person who shared it can ask how it is going, and take it back
    if (P.length == 2 && (M == 'GET' || M == 'DELETE')) {
      const r = await env.DB.prepare('select key,state,la,lo,rough from photo where id=?').bind(id).first(); if (!r) return no(404, 'This photo is not here.'); const k = await many(env, req, 'key', 300); if (k.over || !await same(await sha(req.headers.get('x-key') || ''), r.key)) return no(403, 'Wrong key.');
      if (M == 'GET') { const have = await count(env, r), n = await need(env); return json({ state: r.state == 'ok' && have < n ? 'held' : r.state, have, need: n }); } await env.DB.prepare('delete from photo where id=?').bind(id).run(); return json({ gone: 1 });
    }
    // one report hides a photo until the owner has looked. After that look it takes three.
    if (what == 'report' && M == 'POST') {
      const r = await many(env, req, 'report', 10), once = await many(env, req, 'r' + id, 1); if (r.over) return no(429, 'Too many reports today.'); if (once.over) return json({ thanks: 1 });
      const t = ['me', 'home', 'bad', 'copy', 'other'].includes(q('why')) ? q('why') : 'other'; await env.DB.prepare("update photo set reports=reports+1,why=?1,state=case when seen=0 or reports>=2 or ?1 in('me','home') then 'told' else state end where id=?2 and state='ok'").bind(t, id).run(); return json({ thanks: 1 });
    }
    return no(404, 'Nothing here.');
  } catch (e) { console.error(e?.message); return no(500, 'Something went wrong. Try again later.'); }
} };

async function admin(req, env, P, M) {
  if (P.length == 1 && M == 'GET') return new Response(PAGE, { headers: { 'content-type': 'text/html;charset=utf-8', 'cache-control': 'no-store', 'x-frame-options': 'DENY', 'x-robots-tag': 'noindex', 'referrer-policy': 'no-referrer', 'content-security-policy': "default-src 'none';img-src blob:;connect-src 'self';style-src 'unsafe-inline';script-src 'unsafe-inline';base-uri 'none';form-action 'none';frame-ancestors 'none'" } });
  const mine = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { 'content-type': 'application/json', 'cache-control': 'no-store', 'x-content-type-options': 'nosniff' } });
  // 20 wrong passwords a day from one address, then that address is shut out until tomorrow
  const day = today(), who = (await sha(day + env.ADMIN_PASSWORD + (req.headers.get('cf-connecting-ip') || '-'))).slice(0, 24), bad = await env.DB.prepare("select n from use where who=? and what='wrong' and day=?").bind(who, day).first(); if (bad?.n >= 20) return mine({ error: 'Too many wrong passwords. Try again tomorrow.' }, 429);
  if (!await same((req.headers.get('authorization') || '').replace(/^Bearer /, ''), env.ADMIN_PASSWORD)) { await many(env, req, 'wrong', 20); return mine({ error: 'Wrong password.' }, 401); }
  const [, a, id] = P;
  if (a == 'list' && M == 'GET') { const r = await env.DB.prepare("select id,state,la,lo,dir,kind,rough,faces,w,h,day,reports,why,length(jpg)+coalesce(length(z),0) as size from photo order by case state when 'told' then 0 when 'new' then 1 else 2 end,day desc limit 400").all(); const N = await need(env), A = size(r.results.filter(p => p.state != 'new')); return mine({ open: await open(env), need: N, photos: r.results.map(p => ({ ...p, have: most(p, A) })), max: FULL }); }
  if (a == 'photo' && ID.test(id || '') && M == 'GET') { const r = await env.DB.prepare('select jpg from photo where id=?').bind(id).first(); return r ? new Response(bytes(r.jpg), { headers: { 'content-type': 'image/jpeg', 'cache-control': 'no-store' } }) : mine({ error: 'Gone' }, 404); }
  if (M == 'POST' && a == 'approve' && ID.test(id || '')) { await env.DB.prepare("update photo set state='ok',seen=seen+(state='told'),reports=0,why=null where id=?").bind(id).run(); return mine({ ok: 1 }); }
  if (M == 'POST' && a == 'delete' && ID.test(id || '')) { await env.DB.prepare('delete from photo where id=?').bind(id).run(); return mine({ ok: 1 }); }
  if (M == 'POST' && (a == 'on' || a == 'off')) { await env.DB.prepare("insert into setting values('open',?) on conflict do update set v=excluded.v").bind(a == 'on' ? '1' : '0').run(); return mine({ ok: 1 }); }
  if (M == 'POST' && a == 'need' && /^([1-9]|1\d|20)$/.test(id || '')) { await env.DB.prepare("insert into setting values('need',?) on conflict do update set v=excluded.v").bind(id).run(); return mine({ ok: 1 }); }
  return mine({ error: 'Nothing here.' }, 404);
}

const PAGE = `<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Approve photos</title><style>
body{margin:0 auto;max-width:1100px;padding:20px 16px 60px;background:#101216;color:#f4f3ef;font:16px/1.45 system-ui,sans-serif}h1{font-size:24px;margin:0 0 6px}h2{font-size:18px;margin:28px 0 8px}p{color:#cfcfc8;margin:4px 0 12px;max-width:65ch}button,input{font:inherit;min-height:44px;border-radius:7px;border:0;padding:0 14px}input{background:#0b0c0f;color:#f4f3ef;border:1px solid #6b7280;width:min(320px,90%);box-sizing:border-box}button{background:#3a3f48;color:#f4f3ef;cursor:pointer;margin:6px 6px 0 0}.main{background:#ffd23f;color:#14171c;font-weight:600}.red{background:#8f2a22}:focus-visible{outline:3px solid #fff;outline-offset:2px}
.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));gap:16px}article{background:#1b1e24;border-radius:10px;padding:12px}img{width:100%;display:block;border-radius:6px;background:#000;min-height:120px}small{display:block;color:#cfcfc8;margin-top:8px}a,.warn{color:#ffd23f}[hidden]{display:none!important}</style>
<h1>Approve photos</h1><form id="f"><p>Type the password you chose in Cloudflare.</p><input id="p" type="password" autocomplete="current-password" aria-label="Password"> <button class="main">Open</button></form><p id="s" role="status"></p><main id="m" hidden><p>Before you approve, check: no faces without permission, no licence plates, no names or addresses, nothing rude or dangerous, and the place looks right.</p><button id="t"></button><button id="r">Look for new photos</button><p><label for="n">Show a place when it has this many approved photos close together</label><br><input id="n" type="number" min="1" max="20" style="width:90px"> <button id="ns">Save</button></p><div id="l"></div></main>
<script>
const $=i=>document.getElementById(i);let pw='',need=1;try{pw=sessionStorage.getItem('pw')||''}catch{}const WHY={me:'It shows me or someone I know',home:'It shows a home',bad:'Rude or dangerous',copy:'Not their own photo',other:'Something else'};
const go=async(u,m)=>{const r=await fetch('/admin/'+u,{method:m||'GET',headers:{authorization:'Bearer '+pw}});if(!r.ok)throw Error((await r.json().catch(()=>({}))).error||'It did not work.');return r};
const el=(t,x,c)=>{const e=document.createElement(t);if(x)e.textContent=x;if(c)e.className=c;return e};
async function show(){try{const d=await(await go('list')).json();$('f').hidden=true;$('m').hidden=false;$('t').textContent=d.open?'Switch sharing off':'Switch sharing on';$('t').onclick=async()=>{await go(d.open?'off':'on','POST');show()};$('n').value=d.need;need=d.need;$('ns').onclick=async()=>{try{await go('need/'+$('n').value,'POST');show()}catch(e){$('s').textContent='Choose a number from 1 to 20.'}};const N={told:'Reported, hidden now',new:'Waiting for you',ok:'Public',held:'Approved, waiting for more photos of the place'};for(const p of d.photos)if(p.state=='ok'&&p.have<need)p.state='held';$('s').textContent=(d.open?'Sharing is on. ':'Sharing is off. ')+d.photos.length+' of '+d.max+' places used.';$('l').replaceChildren(...['told','new','held','ok'].flatMap(k=>{const L=d.photos.filter(p=>p.state==k),g=el('div','','g');g.append(...L.map(card));return[el('h2',N[k]+' ('+L.length+')'),g]}))}catch(e){$('s').textContent=e.message;$('f').hidden=false;$('m').hidden=true}}
function card(p){const a=el('article'),i=el('img');i.alt='Photo sent on '+p.day;const see=async()=>{try{i.src=URL.createObjectURL(await(await go('photo/'+p.id)).blob())}catch{}};if('IntersectionObserver'in window){const o=new IntersectionObserver(e=>{if(e[0].isIntersecting){o.disconnect();see()}});o.observe(i)}else see();const w=el('a','See the place');w.href='https://www.openstreetmap.org/?mlat='+p.la+'&mlon='+p.lo+'#map=18/'+p.la+'/'+p.lo;w.target='_blank';w.rel='noopener noreferrer';
a.append(i,el('small',(p.kind=='360'?'360 photo':'Photo')+', sent '+p.day+', '+p.la+', '+p.lo+(p.rough?' (about 100 m off, on purpose)':'')),w);if(p.faces)a.append(el('small',(p.faces==1?'1 face shows':p.faces+' faces show')+'. The sender says each person gave permission. Delete it if you doubt that.','warn'));else a.append(el('small','The sender says no face shows. Delete it if you see one.'));if(p.why)a.append(el('small','Reported: '+(WHY[p.why]||p.why)));a.append(document.createElement('br'));const b=(t,c,f)=>{const e=el('button',t,c);e.onclick=async()=>{e.disabled=true;try{await f();show()}catch(x){$('s').textContent=x.message;e.disabled=false}};a.append(e)};if(p.state=='held')a.append(el('small','This place has '+p.have+' of '+need+' photos.'));if(p.state!='ok'&&p.state!='held')b(p.state=='told'?'Show it again':'Approve','main',()=>go('approve/'+p.id,'POST'));let sure=0;const d=el('button','Delete','red');d.onclick=async()=>{if(!sure){sure=1;d.textContent='Delete for good?';return}await go('delete/'+p.id,'POST');show()};a.append(d);return a}
$('f').onsubmit=e=>{e.preventDefault();pw=$('p').value;try{sessionStorage.setItem('pw',pw)}catch{}$('p').value='';show()};$('r').onclick=show;if(pw)show();
</script></html>`;
