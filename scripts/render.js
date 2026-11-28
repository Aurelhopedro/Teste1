const { chromium } = require('playwright');
const fs = require('fs');

(async () => {
  const files = fs.readdirSync('scenes').filter(f => f.endsWith('.html')).sort();
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });

  for (const f of files) {
    await page.goto('file://' + process.cwd() + '/scenes/' + f);
    await page.waitForTimeout(500);
    const out = 'scenes/' + f.replace('.html', '.png');
    await page.screenshot({ path: out });
    console.log('OK:', out);
  }

  await browser.close();
})();
