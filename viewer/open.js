// Open games: a player who chooses to can show their game to everyone. Such games stand in one shared room, the lobby, with a place and a number of
// players but never the game ID. Somebody who wants in asks there; after a yes the ID is sent locked, so that only the one who asked can read it.
const LOBBY='oe-lobby',W=2500,EC={name:'ECDH',namedCurve:'P-256'},b64=b=>btoa(String.fromCharCode(...new Uint8Array(b))),raw=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0)),text=(v,n)=>typeof v=='string'&&v.length<=n;
const pair=()=>crypto.subtle.generateKey(EC,false,['deriveKey']),pub=async k=>b64(await crypto.subtle.exportKey('raw',k.publicKey)),lock=async(k,p)=>crypto.subtle.deriveKey({name:'ECDH',public:await crypto.subtle.importKey('raw',raw(p),EC,false,[])},k.privateKey,{name:'AES-GCM',length:256},false,['encrypt','decrypt']);
const mine=r=>r.peers().find(p=>p.isMe)?.peer;
// info(): what the list shows. code(): the game ID. ask(id, answer): somebody wants in. gone(id): they left again.
export function openList({join,info,code,ask,gone}){let on=false,r=null,t=0;const wait=new Map;
 async function start(){try{const q=await join(LOBBY);if(!on){q.leave();return}r=q;const show=()=>r?.presence({o:info()}).catch(()=>{});show();t=setInterval(show,4000);
   r.on('ask',m=>{const d=m.data;if(m.isMe||!d||d.to!==mine(r)||!text(d.k,120)||wait.has(m.peer)||wait.size>=5)return;wait.set(m.peer,1);const lobby=r;
    ask(m.peer,async yes=>{wait.delete(m.peer);try{if(!yes){lobby.emit('no',{to:m.peer});return}const k=await pair(),iv=crypto.getRandomValues(new Uint8Array(12)),c=await crypto.subtle.encrypt({name:'AES-GCM',iv},await lock(k,d.k),new TextEncoder().encode(code()));lobby.emit('yes',{to:m.peer,k:await pub(k),iv:b64(iv),c:b64(c)})}catch(e){console.warn('open game',e.message)}})});
   r.onPeers(({peers})=>{const L=new Set(peers.map(p=>p.peer));for(const id of[...wait.keys()])if(!L.has(id)){wait.delete(id);gone(id)}})}
  catch{if(on)t=setTimeout(start,8000)}}
 return{get on(){return on},set(v){if(v==on)return;on=v;clearInterval(t);clearTimeout(t);if(v)start();else{for(const id of wait.keys())gone(id);wait.clear();const q=r;r=null;q?.leave()}}}}
// looks once; the answer has the games, a way to ask, and a way to stop
export async function findOpen(join,ok){const r=await join(LOBBY);await new Promise(y=>setTimeout(y,W));const L=[];for(const p of r.peers()){const o=p.presence?.o;if(!p.isMe&&ok(o))L.push({...o,id:p.peer})}
 return{list:L,stop:()=>r.leave(),async ask(g,said){const k=await pair(),me=mine(r);said(me);return new Promise(async(y,n)=>{const no=c=>{end();n(Object.assign(Error(c),{code:c}))},off=[r.on('no',m=>{if(m.peer===g.id&&m.data?.to===me)no('refused')}),r.on('yes',async m=>{const d=m.data;if(m.peer!==g.id||d?.to!==me||!text(d.k,120)||!text(d.iv,24)||!text(d.c,80))return;try{const c=new TextDecoder().decode(await crypto.subtle.decrypt({name:'AES-GCM',iv:raw(d.iv)},await lock(k,d.k),raw(d.c)));end();y(c)}catch{no('not_found')}}),r.onPeers(({peers})=>{if(!peers.some(p=>p.peer===g.id))no('not_found')})],T=setTimeout(()=>no('not_found'),120000),end=()=>{clearTimeout(T);off.forEach(f=>f())};
  try{await r.emit('ask',{to:g.id,k:await pub(k)})}catch{no('not_found')}})}}}
