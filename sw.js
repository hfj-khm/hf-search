// Offline cache for the HF search app. The version changes whenever a core file changes.
// The 312 Vol.4 page images live in their own cache (IMG), filled by the page in the background,
// so an app update does not download them again.
const CACHE = "hf-app-162376208d";
const IMG = "hf-vol4-v1";
const FILES = ["./", "index.html", "manifest.webmanifest", "icon-180.png", "icon-192.png", "icon-512.png", "lib/pdf.min.js", "lib/pdf.worker.min.js", "vol4/text.json", "cat/crosstex.pdf", "cat/palmero.pdf", "cat/ortho.pdf"];
self.addEventListener("install", e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting())); });
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith("hf-app-") && k !== CACHE).map(k => caches.delete(k))))
  .then(() => self.clients.claim()).then(() => self.clients.matchAll()).then(cs => cs.forEach(c => c.postMessage("ready")))); });
self.addEventListener("fetch", e => {
  const r = e.request; if (r.method !== "GET") return;
  const u = new URL(r.url);
  if (u.origin !== location.origin) return;
  if (r.mode === "navigate") { e.respondWith(caches.open(CACHE).then(c => c.match("index.html")).then(m => m || fetch(r))); return; }
  if (/\/vol4\/p-\d{3}\.jpg$/.test(u.pathname)) {
    e.respondWith(caches.open(IMG).then(c => c.match(u.pathname.replace(/^.*\/vol4\//, "vol4/"), {ignoreSearch: true}).then(m => m || c.match(r, {ignoreSearch: true})).then(m => m || fetch(r).then(res => {
      if (res.ok) c.put(r.url.split("?")[0], res.clone()); return res; }))));
    return;
  }
  e.respondWith(caches.open(CACHE).then(c => c.match(r, {ignoreSearch: true})).then(m => m || fetch(r)));
});
