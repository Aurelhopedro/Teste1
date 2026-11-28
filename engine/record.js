const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');

(async () => {
  const files = fs.readdirSync('cenas')
    .filter(f => f.endsWith('.html'))
    .sort();

  if (!files.length) { console.error('Sem HTML!'); process.exit(1); }

  const browser = await chromium.launch();

  for (const f of files) {
    const name = f.replace('.html', '');
    const wavPath = path.resolve('cenas', name + '.wav');
    const mp4Path = path.resolve('cenas', name + '.mp4');
    const tmpDir  = path.resolve('cenas', 'tmp_' + name);

    if (fs.existsSync(tmpDir)) fs.rmSync(tmpDir, { recursive: true });
    fs.mkdirSync(tmpDir, { recursive: true });

    let durSecs = 4.0;
    try {
      const out = execSync(`ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "${wavPath}"`);
      durSecs = parseFloat(out.toString().trim());
    } catch(e) {}

    const totalMs = Math.ceil(durSecs * 1000) + 1200;
    console.log(`Gravar ${name} (${durSecs.toFixed(1)}s)...`);

    const context = await browser.newContext({
      viewport: { width: 1280, height: 720 },
      recordVideo: { dir: tmpDir, size: { width: 1280, height: 720 } }
    });

    const page = await context.newPage();
    await page.goto('file://' + path.resolve('cenas', f));
    await page.waitForTimeout(totalMs);

    const videoPath = await page.video().path();
    await context.close();

    execSync(`ffmpeg -y -i "${videoPath}" -c:v libx264 -preset fast -crf 20 -pix_fmt yuv420p "${mp4Path}" 2>/dev/null`);
    fs.rmSync(tmpDir, { recursive: true });
    console.log(`  OK: ${mp4Path}`);
  }

  await browser.close();
  console.log('Gravacao concluida.');
})();
