// Reading what people type: coordinates in any common form, and street addresses.
// Coordinates: 37.77, -122.42 | 37.77 N 122.42 W | 37°46'29"N 122°25'10"W | N37 46.5 W122 25.2 | a map link
export function coords(text){let t=text.trim().replace(/[\u2212\u2013]/g,'-').replace(/[\u00ba\u02da]/g,'°').replace(/[\u2032\u2019\u2018]/g,"'").replace(/[\u2033\u201d\u201c]|''/g,'"');let m;
 if(/^https?:|^geo:/i.test(t)){t=(()=>{try{return decodeURIComponent(t)}catch{return t}})();m=t.match(/!3d(-?\d+(?:\.\d+)?)!4d(-?\d+(?:\.\d+)?)/)||t.match(/mlat=(-?\d+(?:\.\d+)?).*?mlon=(-?\d+(?:\.\d+)?)/)||t.match(/#map=[\d.]+\/(-?\d+(?:\.\d+)?)\/(-?\d+(?:\.\d+)?)/)||t.match(/(?:@|geo:|[?&](?:q|query|ll|center)=)(-?\d+(?:\.\d+)?)[,+ ]+(-?\d+(?:\.\d+)?)/i);return m?ok(+m[1],+m[2]):null}
 t=t.replace(/\b(latitude|lat|longitude|long|lng|lon)\b\s*[:=]?/gi,' ').replace(/\b(north|south|east|west)\b/gi,w=>w[0]).replace(/\b(degrees?|deg)\b/gi,'°').replace(/[()\[\]]/g,' ').trim();
 if(/[^\d\s.,;°'"+\-nsew]/i.test(t))return null;
 const N='([+-]?\\d+(?:\\.\\d+)?)\\s*(?:°|\\s)?\\s*(?:(\\d+(?:\\.\\d+)?)\\s*(?:\'|\\s)?\\s*(?:(\\d+(?:\\.\\d+)?)\\s*"?)?)?',val=(d,a,b)=>{if(+a>=60||+b>=60)return NaN;return(Math.abs(d)+(+a||0)/60+(+b||0)/3600)*(/^-/.test(d)?-1:1)};
 // with compass letters, after or before the numbers
 if(m=t.match(RegExp('^'+N+'\\s*([nsew])[\\s,;]*'+N+'\\s*([nsew])$','i')))return two(val(m[1],m[2],m[3]),m[4],val(m[5],m[6],m[7]),m[8]);
 if(m=t.match(RegExp('^([nsew])\\s*'+N+'[\\s,;]*([nsew])\\s*'+N+'$','i')))return two(val(m[2],m[3],m[4]),m[1],val(m[6],m[7],m[8]),m[5]);
 if(m=t.match(/^([+-]?\d+(?:\.\d+)?)\s*°?\s*[,;\s]\s*([+-]?\d+(?:\.\d+)?)\s*°?$/))return ok(+m[1],+m[2]);
 if(m=t.match(/^([+-]?\d+)\s*°\s*(\d+(?:\.\d+)?)\s*'\s*(?:(\d+(?:\.\d+)?)\s*"\s*)?[\s,;]*([+-]?\d+)\s*°\s*(\d+(?:\.\d+)?)\s*'\s*(?:(\d+(?:\.\d+)?)\s*"\s*)?$/))return ok(val(m[1],m[2],m[3]),val(m[4],m[5],m[6]));
 return null}
const ok=(y,x)=>{if(Math.abs(y)>90&&Math.abs(x)<=90)[y,x]=[x,y];return Math.abs(y)<=90&&Math.abs(x)<=180?{y,x}:null};
const two=(a,h,b,k)=>{h=h.toLowerCase();k=k.toLowerCase();const A=/[ns]/.test(h),B=/[ns]/.test(k);if(A==B||isNaN(a)||isNaN(b))return null;const s=(v,q)=>/[sw]/.test(q)?-Math.abs(v):v;return A?chk(s(a,h),s(b,k)):chk(s(b,k),s(a,h))},chk=(y,x)=>Math.abs(y)<=90&&Math.abs(x)<=180?{y,x}:null;
// ---------- street addresses kept with the page: San Francisco and three of the towns
const PLACES=[['sf','san francisco sf california ca'],['florida','key west florida fl'],['alaska','sitka alaska ak'],['usa','kitty hawk north carolina nc']];
const W={street:'st',avenue:'ave',av:'ave',boulevard:'blvd',drive:'dr',road:'rd',lane:'ln',court:'ct',place:'pl',terrace:'ter',alley:'aly',highway:'hwy',circle:'cir',square:'sq',plaza:'plz',parkway:'pkwy',trail:'trl',north:'n',south:'s',east:'e',west:'w',saint:'st',first:'1st',second:'2nd',third:'3rd',fourth:'4th',fifth:'5th',sixth:'6th',seventh:'7th',eighth:'8th',ninth:'9th',tenth:'10th'},END=new Set('st ave blvd dr rd ln ct pl ter aly hwy cir sq plz pkwy trl way'.split(' '));
export const norm=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/['.]/g,'').split(/[^a-z0-9]+/).filter(Boolean).map(w=>W[w]??w).join(' ');
const files={};const load=(k,get)=>files[k]??=get('addr/'+k+'.json').then(r=>{if(!r.ok)throw Error(r.status);return r.json()}).then(d=>({n:d.n,s:d.s.map(([n,r])=>({n,k:norm(n),r}))})).catch(e=>{delete files[k];throw e});
const open=(st)=>{if(st.p)return st.p;let x=0,y=0;const p=[];for(let i=0;i<st.r.length;i+=3){x+=st.r[i+1];y+=st.r[i+2];p.push([String(st.r[i]),y/1e5,x/1e5])}return st.p=p};
// does it look like an address? a house number, or words that end in Street, Avenue and so on
export const isAddress=t=>{const n=norm(t.split(',')[0]).split(' ');return n.length>1&&(/^\d+[a-z]?$/.test(n[0])||n.slice(1).some(w=>END.has(w)))};
export async function address(text,get=fetch){const[head,...tail]=text.split(','),w=norm(head).split(' '),num=/^\d+[a-z]?$/.test(w[0])&&w.length>1?w.shift():'',street=w.join(' '),rest=norm(tail.join(' ')).split(' ').filter(x=>x&&!/^(usa|us|united|states|\d{5}|\d{4})$/.test(x)),out=[];
 await Promise.all(PLACES.map(async([k,names])=>{const N=(names+' '+norm(names)).split(' ');if(rest.some(x=>!N.includes(x)))return;const d=await load(k,get);
  for(const s of d.s){let sc=0;if(s.k==street)sc=4;else if(street.startsWith(s.k+' ')&&street.slice(s.k.length+1).split(' ').every(x=>N.includes(x)||/^\d{5}$/.test(x)))sc=4;else if(s.k.startsWith(street+' '))sc=3;else if(street.length>3&&s.k.startsWith(street))sc=2;if(!sc)continue;
   const p=open(s);let hit;if(num){hit=p.find(e=>e[0].toLowerCase()==num);const v=parseInt(num);if(!hit){const same=p.filter(e=>(parseInt(e[0])-v)%2==0),q=(same.length?same:p).reduce((a,e)=>Math.abs(parseInt(e[0])-v)<Math.abs(parseInt(a[0])-v)?e:a);if(Math.abs(parseInt(q[0])-v)>60)continue;out.push({n:q[0]+' '+s.n,a:'Closest to number '+num,c:d.n,y:q[1],x:q[2],s:sc-2.5,addr:1});continue}}
   else hit=p[p.length>>1];out.push({n:(num?hit[0]+' ':'')+s.n,a:num?'Address':'Street',c:d.n,y:hit[1],x:hit[2],s:sc,addr:1})}}));
 return out.sort((a,b)=>b.s-a.s||a.n.length-b.n.length).slice(0,5)}
// ---------- everywhere else: Photon, a free search of OpenStreetMap. Only asked when the person picks it.
export async function world(text,get=fetch){const r=await get('https://photon.komoot.io/api/?limit=6&lang=en&q='+encodeURIComponent(text),{referrerPolicy:'origin',signal:AbortSignal.timeout?.(12000)});if(!r.ok)throw Error(r.status);const seen=new Set;
 return(await r.json()).features.map(f=>{const p=f.properties,st=[p.housenumber,p.street].filter(Boolean).join(' '),n=p.name||st||p.city||p.country;return{n,a:[p.name?st:'',p.city!=n?p.city:'',p.state].filter(Boolean).join(', '),c:p.country||'',y:f.geometry.coordinates[1],x:f.geometry.coordinates[0],addr:/^(house|street|other|locality)$/.test(p.type)||!!p.housenumber}}).filter(p=>p.n&&!seen.has(p.n+p.a+p.y.toFixed(3))&&seen.add(p.n+p.a+p.y.toFixed(3)))}
