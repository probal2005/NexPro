import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { extname, resolve } from 'node:path';
import { chromium } from 'playwright';

const browser = await chromium.launch({ executablePath: process.env.NEXPRO_BROWSER_BIN || undefined });
try {
  const page = await browser.newPage();
  const origin = 'http://127.0.0.1:8123';
  const types = { '.html': 'text/html; charset=UTF-8', '.css': 'text/css',
                  '.js': 'text/javascript', '.png': 'image/png' };
  await page.route(origin + '/**', async route => {
    const name = new URL(route.request().url()).pathname.slice(1);
    if (!/^[a-z0-9-]+\.(html|css|js|png)$/.test(name)) return route.fulfill({status: 404});
    const body = await readFile(resolve('dist/examples/css-course', name));
    await route.fulfill({body, contentType: types[extname(name)]});
  });
  const open = async name => {
    await page.goto(`${origin}/${name}.html`);
    await page.getByRole('heading', { level: 1 }).waitFor();
  };
  const names = ['index', 'profile', 'documentation', 'portfolio', 'registration', 'team', 'tribute',
                 'layout', 'contact', 'browser', 'newsletter', 'cafe', 'magazine', 'logo'];
  for (const width of [375, 768, 1280]) {
    await page.setViewportSize({width, height: 820});
    for (const name of names) {
      await open(name);
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true, `${name} at ${width}px`);
    }
    await open('cafe');
    const dimensions = await page.locator('.cafe').evaluate(element => getComputedStyle(element).gridTemplateColumns.split(' ').length);
    assert.equal(dimensions, width === 375 ? 1 : 2);
  }
  await open('index');
  assert.equal(await page.locator('a.project').count(), names.length - 1);
  await page.locator('a.project').first().hover();
  await page.waitForFunction(() => getComputedStyle(document.querySelector('a.project')).transform !== 'none');
  await page.getByRole('link', { name: /Developer Profile Card/ }).click();
  await page.getByRole('heading', { name: 'Developer Profile Card' }).waitFor();
  assert.ok(await page.locator('.profile img').evaluate(image => image.complete && image.naturalWidth > 0));
  await open('documentation');
  assert.equal(await page.locator('#specificity-winner').evaluate(node => getComputedStyle(node).color), 'rgb(139, 52, 30)');
  assert.equal(await page.locator('.sample > p').nth(1).evaluate(node => getComputedStyle(node).color), 'rgb(25, 76, 113)');
  await open('magazine');
  assert.match(await page.locator('.magazine article h2').first().evaluate(node => getComputedStyle(node, '::before').content), /counter\(story\)/);
  assert.ok(await page.locator('[lang="bn"]').getByRole('heading').isVisible());
  await open('registration');
  await page.keyboard.press('Tab');
  assert.notEqual(await page.locator(':focus').evaluate(node => getComputedStyle(node).outlineStyle), 'none');
  await page.getByLabel('Name').fill('Mira');
  await page.getByLabel('Email').fill('mira@example.test');
  await page.getByRole('button', {name:'Register', exact:true}).click();
  await page.getByText('Input accepted for this demo.').waitFor();
  await open('logo');
  assert.equal(await page.locator('.logo img').evaluate(node => getComputedStyle(node).animationName), 'arrive');
  await page.emulateMedia({ reducedMotion: 'reduce' });
  assert.equal(await page.locator('.logo img').evaluate(node => getComputedStyle(node).animationName), 'none');
  console.log('CSS course passed 14 pages at three viewport widths, plus cascade, nested rules, forms, counters and reduced motion.');
} finally {
  await browser.close();
}
