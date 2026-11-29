/* 一般英会話リスニング：ページ・アイコン・マニフェストを端末に保存し、電波がなくても開けるようにする（音声はアプリ側で保存）
   11/30a から、ページは保存したものを先に開く（起動のたびに読み直さない）。新しい版はアプリが「更新しますか？」とたずねてから保存し直す */
const SHELL = 'geshell-v1';
const ASSET = 'geasset-v1';
self.addEventListener('install', e => {
  self.skipWaiting();
  e.waitUntil((async () => {   // ページを保存しておく（はじめて開いたとき。すでに保存してあれば何もしない）。次からは電波がなくても開ける
    try {
      const c = await caches.open(SHELL), key = new URL('./index.html', self.registration.scope).href;
      if (await c.match(key)) return;
      let r = null;
      try { r = await fetch(key, { cache: 'only-if-cached', mode: 'same-origin' }); } catch (err) { r = null; }
      if (!r || !r.ok) r = await fetch(key, { cache: 'force-cache' });
      if (r && r.ok) await c.put(key, r);
    } catch (err) {}
  })());
});
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return;
  if (url.searchParams.has('appv')) return;              // 新しい版の確認・更新はそのまま通す
  if (/\/(icon-[\w-]+\.png|apple-touch-icon\.png|manifest\.webmanifest)$/.test(url.pathname)) {   // アイコン・マニフェスト：保存したものを使い、なければ読む
    e.respondWith((async () => {
      const c = await caches.open(ASSET);
      const hit = await c.match(req);
      if (hit) return hit;
      const r = await fetch(req);
      if (r.ok) c.put(req, r.clone());
      return r;
    })());
    return;
  }
  const isPage = req.mode === 'navigate' || /\/(index\.html)?$/.test(url.pathname);
  if (!isPage) return;                                   // 音声ファイルなどは触らない
  e.respondWith((async () => {
    const cache = await caches.open(SHELL);
    const key = new URL('./index.html', self.registration.scope).href;
    const hit = await cache.match(key);
    if (hit) return hit;                                 // 保存したページを開く（通信しない）
    const res = await fetch(req);                        // はじめて開くときだけ読む
    if (res.ok) await cache.put(key, res.clone());
    return res;
  })());
});
