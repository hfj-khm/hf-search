// オフライン動作の確認。312ページの保存を待ち、通信を切って検索・Vol.4・Orthoカタログを開く。
// 使い方: node tools/test_offline.js [URL]   （既定は公開中のアドレス）
// 手元で試すとき: python3 -m http.server 8766 を別に動かし、node tools/test_offline.js http://localhost:8766/
const { chromium } = require('playwright');
const URL = process.argv[2] || 'https://hfj-khm.github.io/hf-search/';
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 390, height: 844 } });
  const host = new globalThis.URL(URL).hostname, ext = new Set(), errs = [];
  ctx.on('request', r => { const h = new globalThis.URL(r.url()).hostname; if (h !== host) ext.add(h); });
  const p = await ctx.newPage();
  p.on('pageerror', e => errs.push(e.message));
  await p.goto(URL);
  const t0 = Date.now(); let n = 0;
  while (Date.now() - t0 < 600000) {
    n = await p.evaluate(async () => (await (await caches.open('hf-vol4-v1')).keys()).length);
    if (n >= 312) break;
    await p.waitForTimeout(2000);
  }
  console.log('保存済みページ画像', n, '/ 312（' + Math.round((Date.now() - t0) / 1000) + '秒）');
  await ctx.setOffline(true);
  await p.reload();
  await p.fill('#searchInput', 'グレーシー'); await p.waitForTimeout(800);
  const vol4 = p.locator('a.page-ref[data-catalog-key="vol4"]');
  console.log('Vol.4のページ番号リンク', await vol4.count());
  await vol4.first().evaluate(e => e.click()); await p.waitForTimeout(4000);
  await p.screenshot({ path: 'offline_vol4.png' });
  await p.keyboard.press('Escape');
  await p.fill('#searchInput', '678-'); await p.waitForTimeout(800);
  const ortho = p.locator('a.page-ref[data-catalog-key="ortho"]');
  console.log('Orthoのページ番号リンク', await ortho.count());
  if (await ortho.count()) { await ortho.first().evaluate(e => e.click()); await p.waitForTimeout(5000); await p.screenshot({ path: 'offline_ortho.png' }); }
  console.log('外部への通信', [...ext]);
  console.log('エラー', errs);
  await b.close();
})();
