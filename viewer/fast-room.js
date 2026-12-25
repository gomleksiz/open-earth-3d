/* Fast multiplayer with a backup, for the games on this site.
 *
 *   <script src="https://cdn.jsdelivr.net/npm/peerjs@1.5.4/dist/peerjs.min.js"></script>
 *   <script src="/games/mp/peer-room.js"></script>   players connect to each other (WebRTC): quick and lively
 *   <script src="/games/mp/room.js"></script>        players connect through this website: works everywhere
 *   <script src="/games/mp/fast-room.js"></script>   this file: uses both, gives the game one claude.use('room')
 *
 * Each page joins a game over both connections at once. Every player shows up once (each page puts its own
 * id, "_c", in its presence), and the WebRTC copy is used whenever it's there, so the game feels live.
 * When a network blocks WebRTC, that player still plays through the website; while WebRTC carries
 * everyone, the website connection slows down to once a second to save the server.
 * Moments (emit) go out on both and are passed to the game once (each carries an id, "_e").
 */
(() => {
  const T = window.ROOM_TRANSPORTS || {};
  if (!T.site && !T.peer) return;
  const PEER_WAIT = 8000;                       // how long to try WebRTC before playing through the website only
  const err = (code, message) => Object.assign(new Error(message || code), { code });
  const rnd = () => Array.from(crypto.getRandomValues(new Uint8Array(8)), (b) => b.toString(16).padStart(2, '0')).join('');
  const strip = (p) => { const o = Object.assign({}, p); delete o._c; return Object.freeze(o); };
  const rooms = new Map();

  function openRoom(name) {
    const cid = 'c' + rnd();                    // this page's player id, the same on both connections
    let alive = true, mine = {}, flushT = 0, delivered = false;
    const parts = {};                           // 'peer' | 'site' -> that connection's room
    const unsubs = [];
    let merged = new Map();                     // player id -> {src, obj}
    let snapshot = Object.freeze([]);
    const peerFns = new Set(), connFns = new Set(), topicFns = new Map();
    const seen = new Set(), seenOrder = [];
    let lastConn = false;

    const safely = (fn, arg) => { try { fn(arg); } catch (e) { setTimeout(() => { throw e; }); } };

    function recompute() {
      flushT = 0;
      const next = new Map();
      for (const kind of ['site', 'peer']) {    // later wins: WebRTC beats the website
        const r = parts[kind];
        if (!r) continue;
        for (const p of r.peers()) {
          const id = p.presence && typeof p.presence._c === 'string' ? p.presence._c : null;
          if (!id) continue;                    // not ours yet: it says who it is in a moment
          next.set(id, p);
        }
      }
      const joined = [], updated = [], left = [], out = new Map();
      next.forEach((src, id) => {
        const old = merged.get(id);
        if (old && old.src.presence === src.presence) { out.set(id, old); return; }
        const obj = Object.freeze({ peer: id, by: null, isMe: id === cid, sameTab: id === cid, kind: 'viewer', guest: false,
          presence: strip(src.presence), updatedAt: Date.now() });
        out.set(id, { src, obj });
        (old ? updated : joined).push(obj);
      });
      merged.forEach((v, id) => { if (!out.has(id)) left.push(v.obj); });
      merged = out;
      const changed = joined.length || updated.length || left.length;
      if (changed || !delivered) snapshot = Object.freeze([...out.values()].map((v) => v.obj));
      if (!delivered && (joined.length || parts.peer || parts.site)) {
        delivered = true;
        peerFns.forEach((h) => safely(h.fn, { peers: snapshot, joined: snapshot, left: [], updated: [] }));
      } else if (changed) {
        const ch = { peers: snapshot, joined: Object.freeze(joined), updated: Object.freeze(updated), left: Object.freeze(left) };
        peerFns.forEach((h) => safely(h.fn, ch));
      }
      // while WebRTC carries everyone the website has, the website only needs to keep us listed
      if (parts.site && parts.site._pace) {
        let covered = !!(parts.peer && parts.peer.connected());
        if (covered) {
          const viaPeer = new Set(parts.peer.peers().map((p) => p.presence && p.presence._c));
          for (const p of parts.site.peers()) { const id = p.presence && p.presence._c; if (id && !viaPeer.has(id)) { covered = false; break; } }
        }
        parts.site._pace(covered ? 1000 : 0);
      }
      const c = connected();
      if (c !== lastConn) { lastConn = c; connFns.forEach((f) => safely(f, c)); }
    }
    const queue = () => { if (!flushT) flushT = setTimeout(recompute, 0); };
    const connected = () => Object.values(parts).some((r) => r.connected());

    function hear(topic, m) {
      const d = m && m.data;
      if (!d || typeof d !== 'object' || typeof d._e !== 'string' || typeof d._c !== 'string') return;
      if (seen.has(d._e)) return;               // already heard it on the other connection
      seen.add(d._e); seenOrder.push(d._e);
      if (seenOrder.length > 500) seen.delete(seenOrder.shift());
      const fns = topicFns.get(topic);
      if (fns) fns.forEach((h) => safely(h.fn, Object.freeze({ peer: d._c, by: null, isMe: d._c === cid, sameTab: d._c === cid,
        kind: 'viewer', guest: false, topic, data: d.d })));
    }

    function attach(kind, r) {
      if (!alive) { r.leave(); return; }
      parts[kind] = r;
      r.presence(Object.assign({}, mine, { _c: cid })).catch(() => {});
      unsubs.push(r.onPeers(queue));
      unsubs.push(r.onConnection(queue));
      topicFns.forEach((_, topic) => unsubs.push(r.on(topic, (m) => hear(topic, m))));
      queue();
    }

    const room = {
      name,
      presence(patch) {
        if (!alive) return Promise.reject(err('invalid_argument', 'left'));
        if (!patch || typeof patch !== 'object' || Array.isArray(patch)) return Promise.reject(err('invalid_argument', 'patch must be an object'));
        const next = Object.assign({}, mine);
        for (const [k, v] of Object.entries(patch)) { if (v === null) delete next[k]; else next[k] = v; }
        mine = next;
        const send = Object.assign({}, patch, { _c: cid });
        return Promise.all(Object.values(parts).map((r) => r.presence(send))).then(() => {});
      },
      emit(topic, data) {
        if (!alive) return Promise.reject(err('invalid_argument', 'left'));
        const env = { _e: rnd(), _c: cid, d: data === undefined ? null : data };
        const sent = Object.values(parts).map((r) => r.emit(topic, env).catch((e) => e));
        return Promise.all(sent).then((rs) => { const e = rs.find((x) => x instanceof Error && x.code === 'invalid_argument'); if (e) throw e; });
      },
      on(topic, fn, onError) {
        if (typeof fn !== 'function') throw new TypeError('handler must be a function');
        const h = { fn, onError };
        if (!topicFns.has(topic)) {
          topicFns.set(topic, new Set());
          Object.values(parts).forEach((r) => unsubs.push(r.on(topic, (m) => hear(topic, m))));
        }
        topicFns.get(topic).add(h);
        return () => { const s = topicFns.get(topic); if (s) s.delete(h); };
      },
      peers: () => snapshot,
      onPeers(fn, onError) {
        if (typeof fn !== 'function') throw new TypeError('handler must be a function');
        const h = { fn, onError };
        peerFns.add(h);
        if (delivered) Promise.resolve().then(() => { if (peerFns.has(h)) safely(fn, { peers: snapshot, joined: snapshot, left: [], updated: [] }); });
        return () => { peerFns.delete(h); };
      },
      connected,
      onConnection(fn) {
        connFns.add(fn);
        Promise.resolve().then(() => { if (connFns.has(fn)) safely(fn, connected()); });
        return () => { connFns.delete(fn); };
      },
      async leave() {
        if (!alive) return;
        alive = false; rooms.delete(name);
        unsubs.forEach((u) => { try { u(); } catch (e) {} });
        Object.values(parts).forEach((r) => r.leave().catch(() => {}));
        peerFns.clear(); topicFns.clear(); connFns.clear();
      },
    };

    // join on both; the game can start as soon as either one is in
    const tries = [];
    if (T.peer) tries.push(T.peer.join(name, { timeout: PEER_WAIT }).then((r) => { attach('peer', r); return room; }));
    if (T.site) tries.push(T.site.join(name).then((r) => { attach('site', r); return room; }));
    return new Promise((resolve, reject) => {
      let failed = 0, last = null;
      tries.forEach((p) => p.then(resolve, (e) => { last = e; if (++failed === tries.length) { alive = false; reject(last || err('upstream_error')); } }));
    });
  }

  const lobby = {
    join(name) {
      if (!rooms.has(name)) {
        const p = openRoom(name);
        rooms.set(name, p);
        p.catch(() => rooms.delete(name));
      }
      return rooms.get(name);
    },
    connected: () => true,
  };

  window.claude = { use: async (what) => (what === 'room' ? lobby : null) };
})();
