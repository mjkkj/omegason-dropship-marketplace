// Kiểm tra báo cáo trước khi publish: lỗi console, ảnh vỡ, tràn ngang, ảnh chụp.
// Dùng: node check_page.js <site_dir/index.html> <shots_dir>
// Playwright có sẵn trong môi trường cloud (require('playwright')); không cài lại.
const {chromium} = require('playwright');
const fs = require('fs');
(async () => {
  const [file, shots = 'shots'] = process.argv.slice(2);
  fs.mkdirSync(shots, {recursive: true});
  const b = await chromium.launch();
  for (const [w, tag] of [[1280, 'desktop'], [400, 'mobile']]) {
    for (const scheme of ['light', 'dark']) {
      const p = await b.newPage({viewport: {width: w, height: 900}, colorScheme: scheme});
      const errs = [];
      p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
      p.on('pageerror', e => errs.push(e.message));
      await p.goto('file://' + require('path').resolve(file), {waitUntil: 'load'});
      await p.evaluate(async () => { for (const i of document.images) i.loading = 'eager';
        window.scrollTo(0, document.body.scrollHeight); await new Promise(r => setTimeout(r, 1500)); window.scrollTo(0, 0); });
      const bad = await p.evaluate(() => [...document.images]
        .filter(i => i.getAttribute('src') && (!i.complete || i.naturalWidth === 0)).map(i => i.getAttribute('src')));
      const sw = await p.evaluate(() => document.documentElement.scrollWidth);
      console.log(`${tag}/${scheme}: errors=${JSON.stringify(errs)} broken=${bad.length} ${bad.slice(0, 5)} scrollWidth=${sw} (viewport ${w})`);
      if (scheme === 'light' || tag === 'desktop') {
        const ids = await p.evaluate(() => [...document.querySelectorAll('section[id]')].map(s => '#' + s.id));
        let k = 0;
        await p.screenshot({path: `${shots}/${tag}_${scheme}_${k++}.png`});
        for (const id of ids.slice(0, tag === 'mobile' ? 3 : 12)) {
          await p.evaluate(s => document.querySelector(s).scrollIntoView(), id);
          await p.waitForTimeout(150);
          await p.screenshot({path: `${shots}/${tag}_${scheme}_${k++}.png`});
        }
      }
      await p.close();
    }
  }
  await b.close();
})();
