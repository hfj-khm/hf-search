// チラシ用のアプリ画面3枚（通信を切った状態）を撮る: s1.png トップ / s2.png SG13/14の詳細 / s3.png Vol.4の赤枠
// 使い方: node tools/flyer/screenshots.js [出力フォルダ]
const { chromium } = require('playwright');
const O = (process.argv[2] || '.') + '/';
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 390, height: 780 }, deviceScaleFactor: 2, colorScheme: 'light' });
  const p = await ctx.newPage();
  await p.goto('https://hfj-khm.github.io/hf-search/');
  for (let i = 0; i < 300; i++) {
    const n = await p.evaluate(async () => (await (await caches.open('hf-vol4-v1')).keys()).length);
    if (n >= 312) break;
    await p.waitForTimeout(2000);
  }
  await ctx.setOffline(true); await p.reload(); await p.waitForTimeout(1500);
  await p.screenshot({ path: O + 's1.png' });
  await p.fill('#searchInput', 'SG13/14'); await p.waitForTimeout(500);
  await p.evaluate(() => { document.activeElement.blur(); document.querySelectorAll('[class*="sugg"]').forEach(e => e.style.display = 'none'); });
  const row = p.locator('.product-row').filter({ has: p.locator('.code', { hasText: /^SG13\/14$/ }) }).first();
  await row.locator('.cmt-btn').evaluate(e => e.click()); await p.waitForTimeout(300);
  await row.locator('.cmt-box').evaluate(e => { e.scrollIntoView({ block: 'end' }); window.scrollBy(0, 40); });
  await p.waitForTimeout(400); await p.screenshot({ path: O + 's2.png' });
  await row.locator('a.page-ref[data-catalog-key="vol4"]').evaluate(e => e.click()); await p.waitForTimeout(4000);
  await p.screenshot({ path: O + 's3.png' });
  await b.close();
})();
