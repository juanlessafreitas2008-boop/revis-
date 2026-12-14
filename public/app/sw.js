/* Revisô: deixa o app instalável na tela inicial. Sempre busca na internet;
   sem conexão, mostra a última versão da tela do app que ficou guardada. */
const CACHE = "reviso-app-v1";
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", (e) => e.waitUntil(self.clients.claim()));
self.addEventListener("fetch", (e) => {
  if (e.request.mode !== "navigate") return;
  e.respondWith(
    fetch(e.request)
      .then((r) => {
        const c = r.clone();
        caches.open(CACHE).then((k) => k.put(e.request, c));
        return r;
      })
      .catch(() => caches.match(e.request).then((r) => r || caches.match("./"))),
  );
});
