const V='study-guide-8bd7e90d07',F=["fonts.css", "manifest.webmanifest", "icon-180.png", "icon-192.png", "icon-512.png", "yatra-one-latin-400-normal.woff2", "yatra-one-devanagari-400-normal.woff2", "mukta-latin-400-normal.woff2", "mukta-devanagari-400-normal.woff2", "mukta-latin-600-normal.woff2", "mukta-devanagari-600-normal.woff2", "mukta-latin-700-normal.woff2", "mukta-devanagari-700-normal.woff2", "tiro-devanagari-hindi-latin-400-normal.woff2", "tiro-devanagari-hindi-devanagari-400-normal.woff2"];
/* A new version downloads quietly. Which version is served is written down, so closing the app never switches it. Only a yes does. */
const M='ek-khidki-meta',cur=async()=>{const r=await(await caches.open(M)).match('/active'),p=r&&await r.text();return p&&await caches.has(p)?p:V},
 use=async()=>(await caches.open(M)).put('/active',new Response(V)),
 tidy=async()=>{const k=await cur();for(const x of await caches.keys())if(x.startsWith('study-guide-')&&x!=V&&x!=k)await caches.delete(x)};
addEventListener('install',e=>e.waitUntil((async()=>{const c=await caches.open(V),r=await fetch('./?v='+V,{cache:'reload'});if(!r.ok||!(await r.clone().text()).includes(V))throw Error('not ready');await c.put('./',r);await c.addAll(F.map(f=>new Request(f,{cache:'reload'})))})()));
addEventListener('message',e=>{const p=e.ports[0];if(e.data=='v')p?.postMessage(V);if(e.data=='go')e.waitUntil(use().then(tidy).then(()=>skipWaiting()).then(()=>p?.postMessage('ok')))});
addEventListener('activate',e=>e.waitUntil((async()=>{if(!await(await caches.open(M)).match('/active'))await use();await tidy();await clients.claim()})()));
addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!='GET'||u.origin!=location.origin||u.pathname.endsWith('/news.json'))return;
 e.respondWith(cur().then(k=>caches.open(k)).then(c=>e.request.mode=='navigate'?c.match('./'):c.match(e.request)).then(r=>r||fetch(e.request)))});
