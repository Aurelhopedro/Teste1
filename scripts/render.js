const { chromium } = require('playwright');
const fs = require('fs');

(async () => {
  const files = fs.readdirSync('scenes').filter(f => f.endsWith('.html')).sort();

  const browser = await chromium.launch({
    args: ['--force-device-scale-factor=1']
  });

  const context = await browser.newContext({
    viewport: { width: 1280, height: 720 },
    deviceScaleFactor: 1,
  });

  const page = await context.newPage();

  for (const f of files) {
    const path = 'file://' + process.cwd() + '/scenes/' + f;
    await page.goto(path, { waitUntil: 'networkidle' });
    await page.waitForTimeout(1500);

    // Parar animacoes no estado atual
    await page.evaluate(() => {
      document.querySelectorAll('*').forEach(el => {
        el.style.animationPlayState = 'paused';
      });
      // Garantir que body nao tem scroll e esta a 1280x720
      document.body.style.overflow = 'hidden';
      document.body.style.width = '1280px';
      document.body.style.height = '720px';
    });

    await page.waitForTimeout(100);

    const out = 'scenes/' + f.replace('.html', '.png');

    // Capturar exatamente o clip 1280x720 — sem barras pretas
    await page.screenshot({
      path: out,
      clip: { x: 0, y: 0, width: 1280, height: 720 },
    });

    console.log('OK:', out);
  }

  await browser.close();
  console.log('Todos os slides renderizados.');
})();
