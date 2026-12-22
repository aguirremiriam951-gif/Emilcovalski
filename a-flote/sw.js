const V='aflote-1',F=['./','./index.html','./manifest.webmanifest','./icono.png'];
self.addEventListener('install',e=>e.waitUntil(caches.open(V).then(c=>Promise.all(F.map(f=>c.add(f).catch(()=>{})))).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('aflote')&&x!==V).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
// primero lo guardado (rapido y sin senal); de fondo se actualiza
self.addEventListener('fetch',e=>{if(e.request.method!=='GET'||new URL(e.request.url).origin!==location.origin)return;
 e.respondWith(caches.open(V).then(async c=>{const h=await c.match(e.request,{ignoreSearch:true});const n=fetch(e.request).then(r=>{if(r.ok)c.put(e.request,r.clone());return r});if(h){e.waitUntil(n.catch(()=>{}));return h}return n.catch(()=>e.request.mode==='navigate'?c.match('./index.html'):Response.error())}))});
