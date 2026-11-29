import assert from 'node:assert/strict';
import { once } from 'node:events';
import { spawn, execFileSync } from 'node:child_process';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { createInterface } from 'node:readline';
import { chromium } from 'playwright';

const python = process.env.NEXPRO_PYTHON || 'python3';
const root = resolve('examples/web-platform');
const source = join(root, 'studio.pa');
const temporary = await mkdtemp(join(tmpdir(), 'nexpro-web-api-'));
const compiled = join(temporary, 'studio.py');
const flags = ['--allow-network', '--io-root', root];

async function exercise(browser, args) {
  const process = spawn(python, [...args, ...flags], { stdio: ['ignore', 'pipe', 'pipe'] });
  let stderr = '';
  process.stderr.setEncoding('utf8').on('data', data => { stderr += data; });
  const lines = createInterface({ input: process.stdout });
  const closed = once(process, 'close');
  const listening = once(lines, 'line');
  const page = await browser.newPage({ viewport: { width: 400, height: 850 } });
  let timer;
  try {
    const base = await Promise.race([
      listening.then(([line]) => {
        const url = line.match(/http:\/\/127\.0\.0\.1:[0-9]+/)?.[0];
        assert.ok(url, line);
        return url;
      }),
      closed.then(([code]) => { throw new Error(`Server exited (${code}): ${stderr}`); }),
      new Promise((_, reject) => { timer = setTimeout(() => reject(new Error(stderr || 'Server startup timed out.')), 12000); }),
    ]);
    clearTimeout(timer);
    await page.goto(base);
    await page.getByRole('heading', { name: 'NexPro Workshop Studio' }).waitFor();
    await page.getByLabel('Name', { exact: true }).fill('<b>Mira</b>');
    await page.getByLabel('Seats').fill('8');
    await page.getByRole('button', { name: 'Register', exact: true }).click();
    await page.locator('#seats-error').getByText('Maximum allowed value or length is 4.').waitFor();
    assert.equal(await page.locator('#seats').getAttribute('aria-invalid'), 'true');
    await page.getByLabel('Seats').fill('2');
    await page.getByRole('button', { name: 'Register', exact: true }).click();
    await page.locator('#registration-result').getByText('Registration accepted for <b>Mira</b>.').waitFor();
    assert.equal(await page.locator('#registration-result b').count(), 0);
    assert.equal(await page.locator('#seats').getAttribute('aria-invalid'), null);
    await page.getByRole('button', { name: 'Load catalog' }).click();
    await page.locator('#catalog-result').getByText('The catalog has two items.').waitFor();
    assert.equal(await page.locator('iframe').getAttribute('sandbox'), '');

    for (const kind of ['audio', 'video']) {
      await page.waitForFunction(id => document.getElementById(id).readyState >= 1, kind);
      await page.getByRole('button', { name: 'Play ' + kind, exact: true }).click();
      await page.waitForFunction(id => document.getElementById(id).currentTime > 0, kind);
      await page.getByRole('button', { name: 'Pause ' + kind, exact: true }).click();
      await page.waitForFunction(id => document.getElementById(id).paused, kind);
      await page.getByRole('button', { name: 'Restart ' + kind, exact: true }).click();
      await page.waitForFunction(id => document.getElementById(id).currentTime === 0, kind);
    }
    const partial = await page.request.get(base + '/media/tone.wav', { headers: { Range: 'bytes=0-3' } });
    assert.equal(partial.status(), 206);
    assert.equal((await partial.body()).toString('ascii'), 'RIFF');
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > innerWidth);
    assert.equal(overflow, false);
  } finally {
    clearTimeout(timer);
    await page.close();
    process.kill();
    await closed;
    lines.close();
  }
}

let browser;
try {
  execFileSync(python, ['-m', 'nexpro.cli', 'compile', source, '-o', compiled], { stdio: 'inherit' });
  browser = await chromium.launch({ executablePath: process.env.NEXPRO_BROWSER_BIN || undefined });
  await exercise(browser, ['-m', 'nexpro.cli', 'run', source]);
  await exercise(browser, ['-I', '-S', compiled]);
  console.log('Web API passed form validation, DOM updates, browser API requests, media controls, and byte ranges in both execution modes.');
} finally {
  if (browser) await browser.close();
  await rm(temporary, { recursive: true, force: true });
}
