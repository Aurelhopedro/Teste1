const { chromium } = require('playwright');
const fs = require('fs');

(async () => {
  const files = fs.readdirSync('scenes').filter(f => f.endsWith('.html')).sort();
  const browser = await chromium.launch();
  const page = await browser.newPage({
    viewport: { width: 1280, height: 720 },
  });

  // Injetar CSS para pausar animacoes no momento certo do screenshot
  await page.addInitScript(() => {
    // Deixar animacoes correr 1.2s e depois pausar para screenshot limpo
  });

  for (const f of files) {
    const path = 'file://' + process.cwd() + '/scenes/' + f;
    await page.goto(path, { waitUntil: 'networkidle' });

    // Esperar animacoes CSS chegarem ao estado final
    await page.waitForTimeout(1500);

    // Parar todas as animacoes CSS no estado atual
    await page.evaluate(() => {
      document.querySelectorAll('*').forEach(el => {
        el.style.animationPlayState = 'paused';
      });
    });

    await page.waitForTimeout(100);

    const out = 'scenes/' + f.replace('.html', '.png');
    await page.screenshot({ path: out, fullPage: false });
    console.log('OK:', out);
  }

  await browser.close();
  console.log('Todos os slides renderizados.');
})();
