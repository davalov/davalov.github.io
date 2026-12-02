const CN='sov-v1';
self.addEventListener('install',e=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil((async()=>{for(const k of await caches.keys())if(k!==CN)await caches.delete(k);await self.clients.claim()})()));
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET'||new URL(r.url).origin!==location.origin)return;e.respondWith(serve(r))});
async function serve(r){
  const c=await caches.open(CN);let u=new URL(r.url);u.search='';u.hash='';
  if(u.pathname.endsWith('/'))u=new URL('index.html',u);
  const hit=await c.match(u.href);
  if(!hit){try{return await fetch(r)}catch(e){return new Response('',{status:504})}}
  const rg=r.headers.get('range');
  if(!rg)return hit;
  const b=await hit.blob();const m=/bytes=(\d*)-(\d*)/.exec(rg);let s=m&&m[1]?+m[1]:0,en=m&&m[2]?+m[2]:b.size-1;if(en>=b.size)en=b.size-1;
  return new Response(b.slice(s,en+1),{status:206,headers:{'Content-Type':hit.headers.get('Content-Type')||'video/mp4','Content-Range':'bytes '+s+'-'+en+'/'+b.size,'Content-Length':String(en-s+1),'Accept-Ranges':'bytes'}});
}
