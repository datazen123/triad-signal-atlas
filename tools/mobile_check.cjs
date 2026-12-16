// Mobile check for the built page: node tools/mobile_check.cjs [path-to-html] [--shots dir]
// Loads the page at 390x844 and 360x800 in light and dark colour schemes and reports
// horizontal overflow, console errors and tap targets smaller than 24px (and 44px, for information).
// Google Fonts requests are answered with empty CSS so the check runs offline. Exit code 1 on failure.
const path = require('path');
const { chromium } = require('playwright');
const file = path.resolve(process.argv[2] && !process.argv[2].startsWith('--') ? process.argv[2] : 'site/index.html');
const shotDir = process.argv.includes('--shots') ? process.argv[process.argv.indexOf('--shots') + 1] : null;
const VIEWS = [{ width: 390, height: 844 }, { width: 360, height: 800 }];
const SCHEMES = ['light', 'dark'];

(async () => {
  const browser = await chromium.launch();
  let failed = false;
  const results = [];
  for (const vp of VIEWS) for (const scheme of SCHEMES) {
    const ctx = await browser.newContext({ viewport: vp, deviceScaleFactor: 2, isMobile: true, hasTouch: true, colorScheme: scheme });
    await ctx.route(/fonts\.(googleapis|gstatic)\.com/, r => r.fulfill({ status: 200, contentType: 'text/css', body: '' }));
    const page = await ctx.newPage();
    const errors = [];
    page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
    page.on('pageerror', e => errors.push('pageerror: ' + e.message));
    await page.goto('file://' + file, { waitUntil: 'load' });
    // Scroll the whole page so lazy parts render, then open a channel row and the first bridge story.
    const H = await page.evaluate(() => document.body.scrollHeight);
    for (let y = 0; y < H; y += vp.height) { await page.evaluate(v => window.scrollTo(0, v), y); await page.waitForTimeout(60); }
    await page.evaluate(() => { const r = document.querySelector('#channels .ch'); if (r) r.click(); window.scrollTo(0, 0); });
    await page.waitForTimeout(2500); // let the dome spawn a few prompts
    const r = await page.evaluate(() => {
      const vw = document.documentElement.clientWidth;
      const scrollable = el => { for (let p = el.parentElement; p; p = p.parentElement) { const s = getComputedStyle(p); if (/(auto|scroll|hidden)/.test(s.overflowX) && p !== document.body && p !== document.documentElement) return true; } return false; };
      const visible = el => { const b = el.getBoundingClientRect(), s = getComputedStyle(el); return b.width > 0 && b.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && !el.closest('[hidden]'); };
      const wide = [...document.querySelectorAll('body *')].filter(el => visible(el) && el.getBoundingClientRect().right > vw + 1 && !scrollable(el) && !el.closest('#card,.dome'))
        .slice(0, 8).map(el => `${el.tagName.toLowerCase()}${el.id ? '#' + el.id : ''}.${[...el.classList].join('.')} right=${Math.round(el.getBoundingClientRect().right)}`);
      // WCAG 2.5.8: inline links inside running text are exempt. SVG ring edges are exempt too: their hit area is a
      // 34-unit transparent stroke that getBoundingClientRect does not count, and the dyad tabs are an equivalent control.
      const inline = el => (el.tagName === 'A' && el.closest('p,li') && !el.closest('nav,.links,.foot-links')) || el.closest('svg');
      const targets = [...document.querySelectorAll('a[href],button,[role=button],[role=tab],input,select,textarea,summary')].filter(visible).filter(el => !inline(el));
      const size = el => { const b = el.getBoundingClientRect(); return [Math.round(b.width), Math.round(b.height)]; };
      const lab = el => ((el.getAttribute('aria-label') || el.textContent || el.value || el.tagName).trim().replace(/\s+/g, ' ').slice(0, 28));
      const under24 = targets.filter(el => { const [w, h] = size(el); return w < 24 || h < 24; }).map(el => `${lab(el)} ${size(el).join('x')}`);
      const under44 = targets.filter(el => { const [w, h] = size(el); return w < 44 || h < 44; }).length;
      return { scrollWidth: document.documentElement.scrollWidth, clientWidth: vw, wide, targets: targets.length, under24, under44 };
    });
    const ok = r.scrollWidth <= r.clientWidth && !r.wide.length && !errors.length && !r.under24.length;
    if (!ok) failed = true;
    results.push({ viewport: `${vp.width}x${vp.height}`, scheme, ok, overflowPx: r.scrollWidth - r.clientWidth, wide: r.wide, consoleErrors: errors,
      tapTargets: r.targets, under24: r.under24, under44: r.under44 });
    if (shotDir) await page.screenshot({ path: path.join(shotDir, `atlas-${vp.width}-${scheme}.png`) });
    await ctx.close();
  }
  await browser.close();
  console.log(JSON.stringify(results, null, 1));
  process.exit(failed ? 1 : 0);
})();
