const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const dir = __dirname, out = path.join(dir, '..');
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  for (const s of ['1-alto-rendimiento', '2-cerebro', '3-conciencia', '4-inconsciente']) {
    await p.goto('file://' + path.join(dir, s + '.html'), { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: path.join(out, `Anuncio-${s}.png`) });
  }
  await b.close();
})();
