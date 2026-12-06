import { execFileSync } from 'node:child_process';
import assert from 'node:assert/strict';
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { extname } from 'node:path';
import { chromium } from 'playwright';
import { compactProjectInput, parseProjectOutput } from '../browser-numbers.mjs';

const combined = '{"label":"9007199254740993","total_cents":9007199254740993,"other":[-9007199254740993,12,0.5]}';
const parsed = parseProjectOutput(combined);
assert.deepEqual(parsed.value, {
  label: '9007199254740993', total_cents: '9007199254740993', other: ['-9007199254740993', 12, 0.5],
});
assert.equal(parsed.json, combined);
assert.equal(compactProjectInput(' { "spaces here" : 9007199254740993 } '), '{"spaces here":9007199254740993}');

const types = {
  '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript',
  '.css': 'text/css', '.json': 'application/json', '.wasm': 'application/wasm',
  '.zip': 'application/zip', '.png': 'image/png',
};
const server = createServer(async (request, response) => {
  const { pathname } = new URL(request.url, 'http://localhost');
  const file = pathname.endsWith('/') ? pathname + 'index.html' : pathname;
  try {
    const content = await readFile(new URL('../../dist' + file, import.meta.url));
    response.writeHead(200, { 'Content-Type': types[extname(file)] ?? 'text/plain' });
    response.end(content);
  } catch {
    response.writeHead(404).end();
  }
});

let browser;
try {
  let base = process.env.NEXPRO_BASE_URL;
  if (!base) {
    await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
    base = `http://127.0.0.1:${server.address().port}/`;
  }
  const origin = new URL(base).origin;
  browser = await chromium.launch({ executablePath: process.env.NEXPRO_BROWSER_BIN || undefined });
  const context = await browser.newContext({ viewport: { width: 390, height: 844 } });
  const external = [];
  await context.route('**/*', route => {
    if (new URL(route.request().url()).origin === origin) return route.continue();
    external.push(route.request().url());
    return route.abort();
  });
  const page = await context.newPage();

  await page.goto(base);
  await page.getByText('Ready', { exact: true }).waitFor();
  await page.getByText('Inputs & files', { exact: true }).click();
  await page.locator('#module-files').setInputFiles({
    name: 'form.pa', mimeType: 'text/plain',
    buffer: Buffer.from('function evaluate()\n  age = number_field("Age", 20)\n  result("Saved age", age)\nend'),
  });
  await page.locator('#source').fill('import "form.pa" as form\nform.evaluate()');
  await page.getByRole('button', { name: 'Preview tool' }).click();
  const age = page.getByLabel('Age', { exact: true });
  await age.fill('31');
  await page.getByRole('button', { name: 'Calculate', exact: true }).click();
  await page.locator('#tool-results dd').getByText('31', { exact: true }).waitFor();
  await age.fill('9007199254740993');
  await page.getByRole('button', { name: 'Calculate', exact: true }).click();
  await page.getByText('Use a whole number between -9007199254740991 and 9007199254740991.').waitFor();

  await page.goto(new URL('projects/reconciliation/', base).href);
  await page.getByText('Result updated.', { exact: true }).waitFor();
  const ledger = page.getByLabel('Ledger amount (cents)');
  const bank = page.getByLabel('Bank amount (cents)');
  await ledger.nth(0).fill('9007199254740993');
  assert.equal(await ledger.first().evaluate(input => input.validity.customError), true);
  await ledger.nth(0).fill('9007199254740991');
  await ledger.nth(1).fill('2');
  await ledger.nth(2).fill('0');
  for (const field of await bank.all()) await field.fill('0');
  await page.getByRole('button', { name: 'Run project' }).click();
  await page.getByText('Result updated.', { exact: true }).waitFor();
  assert.match(await page.locator('#raw-result').textContent(), /"balance_difference_cents":\s*-9007199254740993/);
  await page.locator('#summary').getByText('-9007199254740993¢', { exact: true }).waitFor();
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);

  await page.goto(new URL('tool.html?example=inventory', base).href);
  await page.getByLabel('Stock CSV').setInputFiles({
    name: 'stock.csv', mimeType: 'text/csv',
    buffer: Buffer.from('sku,stock,minimum,target\nPAPER,1,2,5\n'),
  });
  await page.getByRole('button', { name: 'Calculate', exact: true }).click();
  const [download] = await Promise.all([
    page.waitForEvent('download'),
    page.getByRole('button', { name: 'Download reorder.csv' }).click(),
  ]);
  assert.match(await readFile(await download.path(), 'utf8'), /PAPER,4/);
  const bundle = JSON.parse(execFileSync(
    process.env.NEXPRO_PYTHON || 'python',
    ['-c', "import os; from nexpro.cli import main; os.chdir('examples/project-workflow/invoice-tool'); main(['bundle'])"],
    { encoding: 'utf8' },
  ));
  await page.goto(base);
  await page.getByText('Inputs & files', { exact: true }).click();
  await page.getByLabel('Open project bundle').setInputFiles({
    name: 'invoice.json', mimeType: 'application/json', buffer: Buffer.from(JSON.stringify(bundle)),
  });
  await page.getByText('Project loaded.', { exact: true }).waitFor();
  const source = page.locator('#source');
  await source.fill(bundle.source.replace('pkg/rules', 'missing.pa'));
  await page.getByRole('button', { name: 'More', exact: true }).click();
  await page.getByRole('button', { name: 'Check syntax and types' }).click();
  await page.getByText('Program failed', { exact: true }).waitFor();
  const problem = await page.locator('#result').textContent();
  assert.match(problem, /File   : main\.pa/);
  assert.match(problem, /Line   : 1/);
  assert.match(problem, /Check the module filename/);
  await source.fill('let quantity: integer = "four"');
  const menu = page.getByRole('button', { name: 'More', exact: true });
  if (!await page.locator('#action-panel').isVisible()) await menu.click();
  await page.getByRole('button', { name: 'Check syntax and types' }).click();
  await page.locator('#result').getByText(/expects integer, got string/).waitFor();
  await source.fill(bundle.source);
  await page.getByRole('button', { name: 'Run code' }).click();
  await page.getByText('Run complete', { exact: true }).waitFor();
  assert.match(await page.locator('#result').textContent(), /Net cents: 2700/);
  await page.locator('#program-input').fill('PRIVATE-DATA');
  await page.getByRole('button', { name: 'More', exact: true }).click();
  await page.getByRole('button', { name: 'Share code', exact: true }).click();
  await page.locator('#share-url').waitFor();
  const shared = await page.locator('#share-url').inputValue();
  assert.doesNotMatch(Buffer.from(new URL(shared).hash.slice(6), 'base64url').toString(), /PRIVATE-DATA/);
  await page.goto(shared);
  await page.reload();
  assert.equal(await page.locator('#program-input').inputValue(), bundle.project.cases[0].input);
  await page.getByRole('button', { name: 'More', exact: true }).click();
  await page.getByRole('button', { name: 'Run project tests' }).click();
  await page.getByText('Tests complete', { exact: true }).waitFor();
  assert.match(await page.locator('#result').textContent(), /2 passed, 0 failed/);
  await source.fill(bundle.source.replace('total = 0', 'total = 1 / 0'));
  await page.getByRole('button', { name: 'More', exact: true }).click();
  await page.getByRole('button', { name: 'Run project tests' }).click();
  await page.getByText('Program failed', { exact: true }).waitFor();
  assert.match(await page.locator('#result').textContent(), /FAIL mixed_rows[\s\S]*Expected:[\s\S]*Actual:[\s\S]*main\.pa:[0-9]+[\s\S]*Recent statements/);
  await source.fill(bundle.source);
  await page.getByRole('button', { name: 'More', exact: true }).click();
  await page.getByRole('button', { name: 'Share tool', exact: true }).click();
  await page.locator('#share-url').waitFor();
  await page.goto(await page.locator('#share-url').inputValue());
  await page.getByRole('button', { name: 'Start tool', exact: true }).click();
  await page.getByLabel('Invoice CSV').setInputFiles({
    name: 'invoices.csv', mimeType: 'text/csv',
    buffer: Buffer.from('number,amount_cents\nINV-8,2000\nINV-9,bad\n'),
  });
  await page.getByRole('button', { name: 'Calculate', exact: true }).click();
  await page.locator('#tool-results dd').getByText('1800', { exact: true }).waitFor();
  await page.goto(new URL('tool.html?example=inventory-reconciliation', base).href);
  await page.getByLabel('Expected stock CSV').setInputFiles({
    name: 'expected.csv', mimeType: 'text/csv', buffer: Buffer.from('sku,quantity\nA,2\nB,5\nC,3\n'),
  });
  await page.getByLabel('Counted stock CSV').setInputFiles({
    name: 'counted.csv', mimeType: 'text/csv', buffer: Buffer.from('sku,quantity\nA,2\nB,7\nD,4\nE,-1\nA,8\nF\n'),
  });
  await page.getByRole('button', { name: 'Calculate', exact: true }).click();
  for (const label of ['Quantity differences', 'Missing from count', 'Unexpected SKUs']) {
    await page.locator('#tool-results dt').getByText(label, { exact: true }).waitFor();
  }
  await page.getByText('quantity: Expected a nonnegative integer.', { exact: true }).waitFor();
  await page.getByText('Wrong number of columns.', { exact: true }).waitFor();
  await page.goto(new URL('examples/advanced-runtime/dashboard.html', base).href);
  await page.getByText('9,007,199,254,740,993', { exact: true }).waitFor();
  await page.locator('[lang="bn-BD"]').getByText('৯,০০,৭১,৯৯,২৫,৪৭,৪০,৯৯৩', { exact: true }).waitFor();
  await page.goto(new URL('examples/advanced-runtime/doc-generator.html', base).href);
  await page.getByRole('heading', { name: 'Execution modes' }).waitFor();
  await page.goto(new URL('examples/advanced-runtime/tracker.html', base).href);
  assert.equal(await page.locator('tbody tr').count(), 8);
  await page.getByText('103,802,702', { exact: true }).waitFor();
  for (const [slug, key, value] of [
    ['savings-goal', 'months', 3], ['recipe-scaling', 'servings', 6],
    ['transit-fare-cap', 'total_cents', 1200], ['attendance-risk', 'classes_needed', 4],
    ['solar-bill-credit', 'bill_cents', 400], ['event-venue-budget', 'cheapest', 'Studio'],
    ['payment-settlement', 'differences', 2], ['grant-spending', 'over_budget_categories', 1],
    ['recall-traceback', 'total_units', 20], ['food-donation', 'unallocated_units', 4],
    ['meter-anomaly', 'issue_count', 3], ['production-yield', 'batch_count', 2],
  ]) {
    await page.goto(new URL(`projects/${slug}/`, base).href);
    await page.getByText('Result updated.', { exact: true }).waitFor();
    assert.deepEqual(JSON.parse(await page.locator('#raw-result').textContent())[key], value, slug);
  }
  await page.goto(new URL('projects/savings-goal/', base).href);
  await page.getByText('Result updated.', { exact: true }).waitFor();
  await page.getByLabel('Monthly deposit').fill('-1');
  await page.getByRole('button', { name: 'Run project' }).click();
  await page.getByText('The project could not run with these inputs.', { exact: true }).waitFor();
  assert.match(await page.locator('#summary').textContent(), /nonnegative/);
  await page.getByLabel('Monthly deposit').fill('200');
  await page.getByRole('button', { name: 'Run project' }).click();
  await page.getByText('Result updated.', { exact: true }).waitFor();
  assert.equal(JSON.parse(await page.locator('#raw-result').textContent()).months, 2);
  for (const [slug, expected] of [
    ['conference-schedule', 'Speaker conflicts'], ['bilingual-notices', 'সবার জন্য পাঠের দিন'],
    ['course-prerequisites', 'Dependency cycle'], ['museum-catalog', 'Astrolabe'],
    ['energy-audit-dashboard', 'Monthly energy use in kWh'], ['community-signup', 'This group fits.'],
  ]) {
    await page.goto(new URL(`projects/${slug}/preview.html`, base).href);
    await page.getByText(expected, { exact: true }).first().waitFor();
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), slug);
    await page.getByRole('link', { name: 'Open editable form' }).click();
    await page.getByText('Result updated.', { exact: true }).waitFor();
  }
  await page.getByLabel('Group size').fill('9');
  await page.getByRole('button', { name: 'Run project' }).click();
  await page.waitForFunction(() => JSON.parse(document.querySelector('#raw-result').textContent).fits === false);
  for (const [slug, key, value] of [
    ['repair-ticket-api', 'status', 'closed'], ['library-renewal-api', 'due', '2026-12-22'],
    ['parcel-tracking-api', 'status', 'delivered'], ['room-availability-api', 'available', [{ room: 'Cedar', seats: 12 }]],
    ['api-quota-planner', 'rejected', 1], ['delivery-event-ledger', 'conflicts', 1],
  ]) {
    await page.goto(new URL(`projects/${slug}/`, base).href);
    await page.getByText('Result updated.', { exact: true }).waitFor();
    assert.deepEqual(JSON.parse(await page.locator('#raw-result').textContent())[key], value, slug);
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), slug);
    const serverSource = await page.getByRole('link', { name: 'Download server.pa' }).getAttribute('href');
    assert.match(await (await page.request.get(new URL(serverSource, base).href)).text(), /http\.serve\(app, 0\)/);
  }
  await page.goto(new URL('projects/api-quota-planner/', base).href);
  await page.getByText('Result updated.', { exact: true }).waitFor();
  await page.getByLabel('Requests allowed per minute').fill('0');
  await page.getByRole('button', { name: 'Run project' }).click();
  await page.getByText('The project could not run with these inputs.', { exact: true }).waitFor();
  assert.match(await page.locator('#summary').textContent(), /limit from 1 to 100/);
  await page.getByLabel('Requests allowed per minute').fill('3');
  await page.getByRole('button', { name: 'Run project' }).click();
  await page.getByText('Result updated.', { exact: true }).waitFor();
  assert.equal(JSON.parse(await page.locator('#raw-result').textContent()).rejected, 0);
  for (const [slug, key, value] of [
    ['cohort-retention', 'cohort_count', 2], ['classification-scorecard', 'accuracy_bps', 6000],
    ['paired-trial', 'median_delta', 0], ['survey-crosstab', 'total_weight', 8],
    ['numeric-data-profile', 'valid', 2], ['latency-percentiles', 'above_target', 1],
  ]) {
    await page.goto(new URL(`projects/${slug}/`, base).href);
    await page.getByText('Result updated.', { exact: true }).waitFor();
    assert.deepEqual(JSON.parse(await page.locator('#raw-result').textContent())[key], value, slug);
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), slug);
  }
  await page.getByLabel('Latency target (ms)').fill('-1');
  await page.getByRole('button', { name: 'Run project' }).click();
  await page.getByText('The project could not run with these inputs.', { exact: true }).waitFor();
  assert.match(await page.locator('#summary').textContent(), /nonnegative whole target/);
  await page.getByLabel('Latency target (ms)').fill('390');
  await page.getByRole('button', { name: 'Run project' }).click();
  await page.getByText('Result updated.', { exact: true }).waitFor();
  assert.equal(JSON.parse(await page.locator('#raw-result').textContent()).above_target, 0);
  assert.deepEqual(external, []);
  console.log('Browser smoke passed: imported form, exact integers, mobile report, CSV download, project diagnostics, test failures, sharing, and two-file CSV validation.');
} finally {
  await browser?.close();
  server.close();
}
