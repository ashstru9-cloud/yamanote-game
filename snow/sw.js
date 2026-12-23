// 雪坡离线缓存。只删 snowfield- 开头的旧缓存，不动同站其他游戏。
const V='snowfield-v11',F=['./','index.html','manifest.json','icon.png','assets/redrock_vista.jpg','assets/tianji_depth.jpg','assets/tianji_vista.jpg'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>Promise.all(F.map(u=>fetch(u,{cache:'reload'}).then(r=>c.put(u,r))))));self.skipWaiting()});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('snowfield-')&&x!==V).map(x=>caches.delete(x)))));self.clients.claim()});
self.addEventListener('fetch',e=>{const req=e.request;if(req.method!=='GET')return;
  e.respondWith(new Promise(res=>{let done=false;const fromCache=()=>caches.match(req,{ignoreSearch:true}).then(r=>r||caches.match('index.html'));
    const t=setTimeout(()=>{if(!done){done=true;fromCache().then(res)}},8000);
    fetch(req,{cache:'no-store'}).then(r=>{if(r&&r.ok){const c=r.clone();caches.open(V).then(x=>x.put(req,c))}if(!done){done=true;clearTimeout(t);res(r)}})
      .catch(()=>{if(!done){done=true;clearTimeout(t);fromCache().then(res)}})}))});
