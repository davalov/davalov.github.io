const FRESH=/(\/|index\.html|files\.json|pravki\.js)$/;
self.addEventListener('install',e=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil((async()=>{await caches.delete('sov-v1');await self.clients.claim()})()));
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET'||new URL(r.url).origin!==location.origin)return;e.respondWith(serve(r))});
function key(r){let u=new URL(r.url);u.search='';u.hash='';if(u.pathname.endsWith('/'))u=new URL('index.html',u);return u.href}
async function serve(r){
  if(r.cache==='no-store'&&!r.headers.get('range')){try{return await fetch(r)}catch(e){return new Response('',{status:504})}}
  const k=key(r);
  if(FRESH.test(new URL(k).pathname)){
    try{const ctl=new AbortController();const tm=setTimeout(()=>ctl.abort(),4000);const n=await fetch(r.url,{cache:'no-store',signal:ctl.signal});clearTimeout(tm);if(n.ok)return n}catch(e){}
    const c=await caches.match(k);return c||new Response('',{status:504});
  }
  const hit=await caches.match(k);
  if(!hit){try{return await fetch(r)}catch(e){return new Response('',{status:504})}}
  const rg=r.headers.get('range');
  if(!rg)return hit;
  const b=await hit.blob();const m=/bytes=(\d*)-(\d*)/.exec(rg);let s=m&&m[1]?+m[1]:0,en=m&&m[2]?+m[2]:b.size-1;if(en>=b.size)en=b.size-1;
  return new Response(b.slice(s,en+1),{status:206,headers:{'Content-Type':hit.headers.get('Content-Type')||'video/mp4','Content-Range':'bytes '+s+'-'+en+'/'+b.size,'Content-Length':String(en-s+1),'Accept-Ranges':'bytes'}});
}
