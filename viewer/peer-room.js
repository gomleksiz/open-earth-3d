/* Playing together over WebRTC (PeerJS): a small room, no server of our own.
 *
 * claude.ai artifacts can't use WebRTC, so the games were written against `await claude.use('room')`.
 * This file provides the same calls (join, presence, peers, onPeers, emit, on, connected, onConnection,
 * leave) on top of PeerJS data channels, so the game code doesn't change. Load PeerJS first, then this.
 *
 * How players find each other: every room has a well-known hub id on the PeerJS server. The first page
 * to arrive takes that id and becomes the hub; everyone else connects to it. The hub passes each
 * player's state ("presence") and moments ("emit", like a chat line or a new snowman) on to everyone.
 * Nothing is stored: a page that arrives later only sees what happens from then on.
 * If the hub's page closes, the others notice, wait a moment, and one of them becomes the new hub.
 */
(() => {
  if (!window.Peer) { console.warn('peer-room: PeerJS is not loaded'); return; }

  const PREFIX = 'oe3d-';                 // PeerJS ids are shared by everyone on the server
  const STATE_MAX = 4096, EVENT_MAX = 4096;     // the same limits claude.ai has
  const SEND_MS = 33;                           // presence goes out at most ~30 times a second
  const MAX_PLAYERS = 7, EVENTS_PER_SEC = 8;
  const JOIN_TIMEOUT = 30000, OPEN_MS = 12000;
  const LINK_LOST = ['network', 'server-error', 'socket-error', 'socket-closed'];   // only the PeerJS server is out of reach: players who are connected stay connected
  const ROOM_RE = /^[a-z0-9][a-z0-9_.-]{0,47}$/, TOPIC_RE = /^[a-z][a-z0-9_.-]{0,47}$/;
  const PEER_OPTS = { debug: 0, config: { iceServers: [{ urls: 'stun:stun.l.google.com:19302' }, { urls: 'stun:global.stun.twilio.com:3478' }] } };

  const err = (code, message) => Object.assign(new Error(message || code), { code });
  const bytes = (s) => new Blob([s]).size;
  const rnd = () => Array.from(crypto.getRandomValues(new Uint8Array(8)), (b) => b.toString(16).padStart(2, '0')).join('');
  const isObj = (v) => v && typeof v === 'object' && !Array.isArray(v);
  const fits = (v, max) => { try { return bytes(JSON.stringify(v)) <= max; } catch (e) { return false; } };
  const rooms = new Map();

  // opts.join: only enter a room that is already there. opts.ask(id, answer): the hub's page decides who may enter;
  // until then a newcomer is told nothing about the players.
  function openRoom(name, opts) {
    const joinTimeout = opts.timeout;
    let admitted = !opts.join, waiting = false, failed = '', missing = 0, blocked = false, openT = 0, reviveT = 0, hubBeat = 0;
    const known = new Set(), asking = new Map();
    const hubId = PREFIX + name.replace(/[^a-z0-9-]/g, '-') + '-hub';
    const me = PREFIX + rnd();                  // this page's player id, the same for its whole life
    let alive = true, peer = null, hubConn = null, isHub = false, ready = false, retryT = 0, sendT = 0;
    let mine = {}, dirty = false;
    const clients = new Map();                  // hub only: player id -> {conn, p, evT, evN}
    let world = new Map();                      // player id -> {obj, text}; what everyone sees
    let snapshot = Object.freeze([]);
    let pend = { joined: new Map(), updated: new Map(), left: new Map() }, flushT = 0, delivered = false;
    const peerFns = new Set(), connFns = new Set(), topicFns = new Map();

    const sender = (id) => ({ peer: id, by: null, isMe: id === me, sameTab: id === me, kind: 'viewer', guest: false });
    const safely = (fn, arg) => { try { fn(arg); } catch (e) { setTimeout(() => { throw e; }); } };

    // ---- what everyone sees: the room's players and their presence ----
    function setPlayer(id, p) {
      known.add(id);
      const text = JSON.stringify(p || {});
      const old = world.get(id);
      if (old && old.text === text) return;
      const obj = Object.freeze(Object.assign(sender(id), { presence: Object.freeze(JSON.parse(text)), updatedAt: Date.now() }));
      world.set(id, { obj, text });
      if (old) { if (!pend.joined.has(id)) pend.updated.set(id, obj); else pend.joined.set(id, obj); }
      else { pend.left.delete(id); pend.joined.set(id, obj); }
      queueFlush();
    }
    function dropPlayer(id) {
      const old = world.get(id);
      if (!old) return;
      world.delete(id);
      if (pend.joined.has(id)) pend.joined.delete(id); else pend.left.set(id, old.obj);
      pend.updated.delete(id);
      queueFlush();
    }
    function resetWorld(list) {               // a new roster from the hub: who is here right now
      const keep = new Set(list.map((r) => r.peer));
      [...world.keys()].forEach((id) => { if (id !== me && !keep.has(id)) dropPlayer(id); });
      list.forEach((r) => { if (r.peer !== me) setPlayer(r.peer, r.p); });
    }
    function queueFlush() { if (!flushT) flushT = setTimeout(flush, 0); }
    function flush() {
      flushT = 0;
      snapshot = Object.freeze([...world.values()].map((v) => v.obj));
      const change = delivered
        ? { peers: snapshot, joined: Object.freeze([...pend.joined.values()]), updated: Object.freeze([...pend.updated.values()]), left: Object.freeze([...pend.left.values()]) }
        : { peers: snapshot, joined: snapshot, updated: Object.freeze([]), left: Object.freeze([]) };
      pend = { joined: new Map(), updated: new Map(), left: new Map() };
      delivered = true;
      peerFns.forEach((h) => safely(h.fn, change));
    }
    function hear(id, topic, data) {
      const fns = topicFns.get(topic);
      if (fns) fns.forEach((h) => safely(h.fn, Object.freeze(Object.assign(sender(id), { topic, data }))));
    }
    function setReady(v) {
      if (v === ready) return;
      ready = v;
      connFns.forEach((f) => safely(f, v));
    }

    // ---- hub: passes everything on ----
    function toAll(msg, except) { clients.forEach((c, id) => { if (id !== except && c.conn.open) { try { c.conn.send(msg); } catch (e) {} } }); }
    function hubFromClient(id, msg) {
      const c = clients.get(id);
      if (!c || !isObj(msg)) return;
      if (msg.type === 'h') c.beat = 1; if (c.beat) c.beat = Date.now();
      if (msg.type === 'p' && isObj(msg.p) && fits(msg.p, STATE_MAX)) {
        c.p = msg.p; setPlayer(id, msg.p);
        toAll({ type: 'p', peer: id, p: msg.p }, id);
      } else if (msg.type === 'e' && typeof msg.topic === 'string' && TOPIC_RE.test(msg.topic) && fits(msg.data === undefined ? null : msg.data, EVENT_MAX)) {
        const now = Date.now();
        if (now - c.evT > 1000) { c.evT = now; c.evN = 0; }
        if (++c.evN > EVENTS_PER_SEC) return;    // too many: dropped, like claude.ai does
        hear(id, msg.topic, msg.data);
        toAll({ type: 'e', peer: id, topic: msg.topic, data: msg.data });
      }
    }
    function hubAccept(conn) {
      conn.on('open', () => {
        if (!alive || !isHub) { conn.close(); return; }
        if (clients.size >= MAX_PLAYERS || clients.has(conn.peer) || !conn.peer.startsWith(PREFIX)) { try { conn.send({ type: 'full' }); } catch (e) {} setTimeout(() => conn.close(), 300); return; }
        if (opts.ask && !known.has(conn.peer)) {
          if (asking.size >= 5 || asking.has(conn.peer)) { conn.close(); return; }
          asking.set(conn.peer, conn); conn.send({ type: 'wait' });
          opts.ask(conn.peer, (yes) => {
            if (asking.get(conn.peer) !== conn) return;
            asking.delete(conn.peer);
            if (!alive || !isHub || !conn.open) return;
            if (yes && clients.size < MAX_PLAYERS) admit(conn);
            else { conn.send({ type: yes ? 'full' : 'no' }); setTimeout(() => conn.close(), 300); }
          });
          return;
        }
        admit(conn);
      });
      function admit(conn) {
        clients.set(conn.peer, { conn, p: {}, evT: 0, evN: 0, beat: 0, gone: () => { gone(); try { conn.close(); } catch (e) {} } });
        const roster = [{ peer: me, p: mine }];
        clients.forEach((c, id) => roster.push({ peer: id, p: c.p }));
        conn.send({ type: 'roster', peers: roster });
        setPlayer(conn.peer, {});
        toAll({ type: 'p', peer: conn.peer, p: {} }, conn.peer);
      }
      conn.on('data', (msg) => hubFromClient(conn.peer, msg));
      const gone = () => {
        if (asking.get(conn.peer) === conn) { asking.delete(conn.peer); if (opts.gone) opts.gone(conn.peer); }
        if (!clients.has(conn.peer) || clients.get(conn.peer).conn !== conn) return;
        clients.delete(conn.peer); dropPlayer(conn.peer);
        toAll({ type: 'left', peer: conn.peer });
      };
      conn.on('close', gone); conn.on('error', gone);
    }

    // ---- client: talks only to the hub ----
    function clientFromHub(msg) {
      if (!isObj(msg)) return;
      if (msg.type === 'h') hubBeat = 1; if (hubBeat) hubBeat = Date.now();
      if (msg.type === 'roster' && Array.isArray(msg.peers)) { admitted = true; resetWorld(msg.peers.filter((r) => isObj(r) && typeof r.peer === 'string')); setReady(true); dirty = true; }
      else if (msg.type === 'p' && typeof msg.peer === 'string' && msg.peer !== me) setPlayer(msg.peer, isObj(msg.p) ? msg.p : {});
      else if (msg.type === 'left' && typeof msg.peer === 'string') dropPlayer(msg.peer);
      else if (msg.type === 'e' && typeof msg.peer === 'string' && typeof msg.topic === 'string') hear(msg.peer, msg.topic, msg.data);
      else if (msg.type === 'wait') { waiting = true; if (opts.waiting) opts.waiting(me); }
      else if (msg.type === 'full' || msg.type === 'no') { failed = msg.type === 'no' ? 'refused' : 'limit_reached'; alive = false; stop(); }
    }

    // ---- getting in: become the hub, or connect to it ----
    function stop() {
      setReady(false);
      clearTimeout(retryT); clearTimeout(openT); clearTimeout(reviveT); reviveT = 0;
      const h = hubConn; hubConn = null;            // first forget it, so that closing it is not taken for the hub leaving
      if (h) { try { h.close(); } catch (e) {} }
      clients.forEach((c) => { try { c.conn.close(); } catch (e) {} });
      clients.clear();
      isHub = false;
      const q = peer; peer = null;
      if (q) { try { q.destroy(); } catch (e) {} }
    }
    function retry(ms) {
      stop();
      if (!alive) return;
      [...world.keys()].forEach((id) => { if (id !== me) dropPlayer(id); });
      clearTimeout(retryT);
      retryT = setTimeout(start, ms != null ? ms : 300 + Math.random() * 1500);
    }
    function start() {
      if (!alive) return;
      if (!admitted) { joinHub(); return; }
      const p = new Peer(hubId, PEER_OPTS);
      peer = p;
      p.on('open', () => {                       // nobody had the hub id: this page is the hub
        if (peer !== p) return;
        isHub = true;
        p.on('connection', hubAccept);
        setReady(true);
      });
      p.on('error', (e) => {
        if (peer !== p) return;
        if (e.type === 'unavailable-id' && isHub) { if (clients.size) revive(8000); else retry(300); }   // somebody else took over while this page slept
        else if (e.type === 'unavailable-id') { try { p.destroy(); } catch (x) {} peer = null; joinHub(); }
        else if (!isHub) retry(2000);
        else if (p.destroyed) retry(500);
        else if (LINK_LOST.includes(e.type)) revive(500);
      });
      p.on('disconnected', () => { if (peer === p && isHub && !reviveT) revive(500); });
    }
    // The hub lost the PeerJS server (a phone that slept, a new wifi): newcomers can't find it until it is back, but the players who are in stay in.
    function revive(ms) {
      clearTimeout(reviveT);
      reviveT = setTimeout(() => {
        reviveT = 0;
        if (!alive || !isHub || !peer || !peer.disconnected) return;
        if (peer.destroyed) { retry(0); return; }
        try { peer.reconnect(); } catch (e) {}
        revive(4000);
      }, ms);
    }
    function wakeUp() { if (alive && document.visibilityState === 'visible') { if (!peer) retry(0); else if (isHub && peer.disconnected) revive(0); } }
    function joinHub() {
      if (!alive) return;
      const p = new Peer(me, PEER_OPTS);
      peer = p;
      p.on('open', () => {
        if (peer !== p) return;
        const c = p.connect(hubId, { reliable: true });
        hubConn = c; hubBeat = 0;
        clearTimeout(openT); openT = setTimeout(() => { if (hubConn === c && !c.open) { blocked = true; retry(500); } }, OPEN_MS);
        c.on('open', () => { blocked = false; clearTimeout(openT); });
        c.on('data', clientFromHub);
        c.on('close', () => { if (hubConn !== c) return; if (!admitted && waiting) { failed = 'not_found'; alive = false; stop(); } else retry(); });   // the hub left: someone takes over
        c.on('error', () => { if (hubConn !== c) return; if (!c.open) blocked = true; retry(); });
      });
      p.on('error', (e) => {
        if (peer !== p) return;
        if (hubConn && hubConn.open && !p.destroyed) return;   // still talking to the hub, that is all that matters
        if (!admitted && e.type === 'peer-unavailable') { missing++; if (opts.missing) opts.missing(); retry(1500); return; }   // the other phone may be asleep: keep looking for a while
        retry(e.type === 'peer-unavailable' ? 200 + Math.random() * 800 : 2000);   // hub gone or not yet free
      });
    }

    // ---- still here? A device that vanishes (dead battery, closed browser) says nothing, so everyone sends a small sign of life ----
    let beatAt = Date.now();
    function lost(conn, heard) { const pc = conn.peerConnection; return (pc && pc.connectionState === 'failed') || (heard && Date.now() - heard > 14000); }   // heard is 0 for an older page that sends no signs
    const beatT = setInterval(() => {
      if (!alive) { clearInterval(beatT); return; }
      const slept = Date.now() - beatAt > 9000; beatAt = Date.now();
      if (slept) { hubBeat = hubBeat && beatAt; clients.forEach((c) => { c.beat = c.beat && beatAt; }); }   // it was this page that slept: give the others a moment
      if (isHub) {
        toAll({ type: 'h' });
        [...clients.values()].forEach((c) => { if (lost(c.conn, c.beat)) c.gone(); });
      } else if (hubConn && hubConn.open) {
        try { hubConn.send({ type: 'h' }); } catch (e) {}
        if (admitted && lost(hubConn, hubBeat)) retry();
      }
    }, 3000);

    // ---- this page's presence goes out a few times a second ----
    function sendLoop() {
      if (!alive) return;
      if (dirty && ready) {
        dirty = false;
        if (isHub) toAll({ type: 'p', peer: me, p: mine });
        else if (hubConn && hubConn.open) { try { hubConn.send({ type: 'p', p: mine }); } catch (e) { dirty = true; } }
      }
      sendT = setTimeout(sendLoop, SEND_MS);
    }

    const room = {
      name,
      presence(patch) {
        if (!alive) return Promise.reject(err('invalid_argument', 'left'));
        if (!isObj(patch)) return Promise.reject(err('invalid_argument', 'patch must be an object'));
        const next = Object.assign({}, mine);
        for (const [k, v] of Object.entries(patch)) { if (v === null) delete next[k]; else next[k] = v; }
        if (!fits(next, STATE_MAX)) return Promise.reject(err('invalid_argument', 'presence is over 4 KiB'));
        mine = JSON.parse(JSON.stringify(next)); dirty = true;
        setPlayer(me, mine);
        return Promise.resolve();
      },
      emit(topic, data) {
        if (!alive) return Promise.reject(err('invalid_argument', 'left'));
        if (typeof topic !== 'string' || !TOPIC_RE.test(topic)) return Promise.reject(err('invalid_argument', 'bad topic'));
        const d = data === undefined ? null : data;
        if (!fits(d, EVENT_MAX)) return Promise.reject(err('invalid_argument', 'data is over 4 KiB'));
        if (!ready) return Promise.resolve();      // like claude.ai: dropped while disconnected
        const copy = JSON.parse(JSON.stringify(d));
        if (isHub) { hear(me, topic, copy); toAll({ type: 'e', peer: me, topic, data: copy }); }
        else if (hubConn && hubConn.open) { try { hubConn.send({ type: 'e', topic, data: copy }); } catch (e) {} }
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
      connected: () => ready,
      onConnection(fn) {
        connFns.add(fn);
        Promise.resolve().then(() => { if (connFns.has(fn)) safely(fn, ready); });
        return () => { connFns.delete(fn); };
      },
      async leave() {
        if (!alive) return;
        alive = false; clearTimeout(sendT); rooms.delete(name);
        stop();
        peerFns.clear(); topicFns.clear(); connFns.clear();
      },
    };

    addEventListener('pagehide', () => { if (alive) stop(); });
    addEventListener('pageshow', wakeUp); addEventListener('online', wakeUp); document.addEventListener('visibilitychange', wakeUp);
    setPlayer(me, mine);
    start();
    sendLoop();
    return new Promise((resolve, reject) => {
      const t0 = Date.now();
      (function wait() {
        if (!alive) { clearTimeout(sendT); rooms.delete(name); return reject(err(failed || 'left')); }
        if (ready) return resolve(room);
        if (Date.now() - t0 > (waiting ? 180000 : joinTimeout || JOIN_TIMEOUT)) { room.leave(); return reject(err(blocked ? 'blocked' : missing ? 'not_found' : 'upstream_error', "couldn't reach the other players")); }
        setTimeout(wait, 100);
      })();
    });
  }

  const lobby = {
    join(name, opts) {
      if (typeof name !== 'string' || !ROOM_RE.test(name)) return Promise.reject(err('invalid_argument', 'bad room name'));
      if (!rooms.has(name)) {
        const p = openRoom(name, opts || {});
        rooms.set(name, p);
        p.catch(() => rooms.delete(name));
      }
      return rooms.get(name);
    },
    connected: () => true,
  };

  // fast-room.js can use this one together with the website one (room.js)
  (window.ROOM_TRANSPORTS = window.ROOM_TRANSPORTS || {}).peer = lobby;
  if (!window.claude) window.claude = { use: async (what) => (what === 'room' ? lobby : null) }; // on claude.ai the real one is used
})();
