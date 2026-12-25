/* Multiplayer for the games on this site, for players without a Claude account.
 *
 * The games were made as claude.ai artifacts, where `await claude.use('room')` connects players.
 * Off claude.ai that isn't there, so this file provides the same calls (join, presence, peers,
 * onPeers, emit, on, connected, onConnection, leave) backed by /games/api/mp.php. Load it before
 * the game's own script and the game works unchanged:
 *
 *   <script src="/games/mp/room.js"></script>
 *
 * Every page sends its own state and fetches everyone else's about 10 times a second.
 * Pages that also load peer-room.js and fast-room.js use this as the backup for WebRTC.
 * Anything else asked for with claude.use() (like Claude translating) is not available here: null.
 */
(() => {
  const API = 'https://aaron.gomleksizoglu.com/games/api/mp.php';   // the relay: it only answers its own site and this one
  const POLL_MS = 100, HIDDEN_MS = 1000, STATE_MAX = 4096, EVENT_MAX = 4096;
  const ROOM_RE = /^[a-z0-9][a-z0-9_.-]{0,47}$/, TOPIC_RE = /^[a-z][a-z0-9_.-]{0,47}$/;
  const err = (code, message) => Object.assign(new Error(message || code), { code });
  const bytes = (s) => new Blob([s]).size;
  const rooms = new Map();

  function openRoom(name) {
    let tok = null, me = null, since = null, alive = true, busy = false, timer = 0, fails = 0;
    let isConnected = false, mine = {}, dirty = true, outbox = [], pace = 0;
    let snapshot = Object.freeze([]), byPeer = new Map(), delivered = false;
    const peerFns = new Set(), connFns = new Set(), topicFns = new Map();

    const sender = (peer) => ({ peer, by: null, isMe: peer === me, sameTab: peer === me, kind: 'viewer', guest: false });
    const safely = (fn, arg) => { try { fn(arg); } catch (e) { setTimeout(() => { throw e; }); } };
    function setConnected(v) {
      if (v === isConnected) return;
      isConnected = v;
      connFns.forEach((f) => safely(f, v));
    }

    function applyPeers(list) {
      const next = new Map(), joined = [], updated = [];
      for (const r of list) {
        const text = JSON.stringify(r.p || {});
        const old = byPeer.get(r.peer);
        if (old && old.text === text) { next.set(r.peer, old); continue; }
        const obj = Object.freeze(Object.assign(sender(r.peer), { presence: Object.freeze(r.p || {}), updatedAt: Date.now() }));
        next.set(r.peer, { obj, text });
        (old ? updated : joined).push(obj);
      }
      const left = [];
      byPeer.forEach((v, k) => { if (!next.has(k)) left.push(v.obj); });
      const changed = joined.length || updated.length || left.length;
      byPeer = next;
      if (changed || !delivered) snapshot = Object.freeze([...next.values()].map((v) => v.obj));
      if (!delivered) { delivered = true; deliver({ peers: snapshot, joined: snapshot, left: [], updated: [] }); }
      else if (changed) deliver({ peers: snapshot, joined: Object.freeze(joined), left: Object.freeze(left), updated: Object.freeze(updated) });
    }
    function deliver(change) { peerFns.forEach((p) => safely(p.fn, change)); }

    async function call(body) {
      const r = await fetch(API, { method: 'POST', credentials: 'omit', cache: 'no-store', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
      const j = await r.json().catch(() => ({}));
      if (!r.ok) throw err(r.status === 409 && j.error === 'full' ? 'limit_reached' : 'upstream_error', j.error || String(r.status));
      return j;
    }

    async function poll() {
      if (!alive || busy) return;
      busy = true;
      const body = { room: name };
      if (since !== null) body.since = since;
      if (tok) body.tok = tok;
      if (dirty) { body.p = mine; dirty = false; }
      if (outbox.length) body.ev = outbox.splice(0, 4);
      try {
        const j = await call(body);
        if (!alive) return;
        if (j.tok !== tok) { tok = j.tok; me = j.me; dirty = true; } // new ticket (first call, or the old one ran out)
        fails = 0;
        setConnected(true);
        applyPeers(Array.isArray(j.peers) ? j.peers : []);
        since = Number.isInteger(j.since) ? j.since : since;
        for (const e of Array.isArray(j.ev) ? j.ev : []) {
          const fns = topicFns.get(e.t);
          if (fns) fns.forEach((h) => safely(h.fn, Object.freeze(Object.assign(sender(e.peer), { topic: e.t, data: e.d }))));
        }
      } catch (e) {
        if (body.p) dirty = true;
        if (++fails >= 8) setConnected(false);
        if (!tok && (e.code === 'limit_reached' || fails >= 3)) throw e; // never got in
      } finally {
        busy = false;
      }
    }
    function loop() {
      if (!alive) return;
      poll().catch(() => {}).finally(() => {
        if (alive) timer = setTimeout(loop, document.hidden ? HIDDEN_MS : fails ? Math.min(4000, POLL_MS * 2 ** fails) : pace || POLL_MS);
      });
    }

    const room = {
      name,
      presence(patch) {
        if (!alive) return Promise.reject(err('invalid_argument', 'left'));
        if (!patch || typeof patch !== 'object' || Array.isArray(patch)) return Promise.reject(err('invalid_argument', 'patch must be an object'));
        const next = Object.assign({}, mine);
        for (const [k, v] of Object.entries(patch)) { if (v === null) delete next[k]; else next[k] = v; }
        let text;
        try { text = JSON.stringify(next); } catch (e) { return Promise.reject(err('invalid_argument', 'not JSON')); }
        if (bytes(text) > STATE_MAX) return Promise.reject(err('invalid_argument', 'presence is over 4 KiB'));
        mine = JSON.parse(text); dirty = true;
        return Promise.resolve();
      },
      emit(topic, data) {
        if (!alive) return Promise.reject(err('invalid_argument', 'left'));
        if (typeof topic !== 'string' || !TOPIC_RE.test(topic)) return Promise.reject(err('invalid_argument', 'bad topic'));
        let text;
        try { text = JSON.stringify(data === undefined ? null : data); } catch (e) { return Promise.reject(err('invalid_argument', 'not JSON')); }
        if (bytes(text) > EVENT_MAX) return Promise.reject(err('invalid_argument', 'data is over 4 KiB'));
        if (isConnected && outbox.length < 8) outbox.push({ t: topic, d: JSON.parse(text) }); // like claude.ai: dropped while disconnected
        return Promise.resolve();
      },
      on(topic, fn, onError) {
        if (typeof fn !== 'function') throw new TypeError('handler must be a function');
        const h = { fn, onError };
        if (!topicFns.has(topic)) topicFns.set(topic, new Set());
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
      connected: () => isConnected,
      // not in claude.ai's room: fast-room.js slows this down while a faster connection carries the game
      _pace(ms) { pace = ms || 0; },
      onConnection(fn) {
        connFns.add(fn);
        Promise.resolve().then(() => { if (connFns.has(fn)) safely(fn, isConnected); });
        return () => { connFns.delete(fn); };
      },
      async leave() {
        if (!alive) return;
        alive = false; clearTimeout(timer); rooms.delete(name);
        peerFns.clear(); topicFns.clear(); connFns.clear();
        if (tok) call({ room: name, tok, leave: true }).catch(() => {});
      },
    };

    const goodbye = () => {
      if (!alive || !tok) return;
      try { fetch(API, { method: 'POST', credentials: 'omit', keepalive: true, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ room: name, tok, leave: true }) }).catch(() => {}); } catch (e) {}
    };
    addEventListener('pagehide', goodbye);

    return (async () => {
      for (let i = 0; i < 3 && !tok; i++) {
        try { await poll(); } catch (e) { alive = false; throw e; }
        if (!tok) await new Promise((r) => setTimeout(r, 600));
      }
      if (!tok) { alive = false; throw err('upstream_error', "couldn't reach the game server"); }
      timer = setTimeout(loop, POLL_MS);
      return room;
    })();
  }

  const lobby = {
    join(name) {
      if (typeof name !== 'string' || !ROOM_RE.test(name)) return Promise.reject(err('invalid_argument', 'bad room name'));
      if (!rooms.has(name)) {
        const p = openRoom(name);
        rooms.set(name, p);
        p.catch(() => rooms.delete(name));
      }
      return rooms.get(name);
    },
    connected: () => true,
  };

  // fast-room.js can use this one together with the WebRTC one (peer-room.js)
  (window.ROOM_TRANSPORTS = window.ROOM_TRANSPORTS || {}).site = lobby;
  if (!window.claude) window.claude = { use: async (what) => (what === 'room' ? lobby : null) }; // on claude.ai the real one is used
})();
