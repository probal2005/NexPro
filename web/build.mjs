import { cp, mkdir, readFile, readdir, writeFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { execFileSync } from 'node:child_process';
import { dirname, join } from 'node:path';
import { compactProjectInput } from './browser-numbers.mjs';
import { schemas } from './project-demo/schemas.mjs';

await mkdir('dist/nexpro', { recursive: true });
await mkdir('dist/examples', { recursive: true });
const require = createRequire(import.meta.url);
const pyodide = dirname(require.resolve('pyodide'));
await mkdir('dist/pyodide', { recursive: true });
for (const file of ['pyodide.js', 'pyodide.js.map', 'pyodide.asm.js', 'pyodide.asm.wasm', 'pyodide-lock.json', 'python_stdlib.zip']) {
  await cp(join(pyodide, file), join('dist/pyodide', file));
}
await cp('web/third-party', 'dist/pyodide/notices', { recursive: true });
for (const name of ['styles.css', 'app.js', 'tool-preview.js', 'browser-numbers.mjs', 'tool-share.js', 'tool.html', 'public-tool.js', 'worker.js', 'playground.py', 'nexpro-icon.png', 'favicon.png']) {
  await cp(`web/${name}`, `dist/${name}`);
}
const versionFile = await readFile('nexpro/__version__.py', 'utf8');
const version = versionFile.match(/^VERSION = "([^"]+)"/m)?.[1];
if (!version) throw new Error('NexPro version not found');
const template = await readFile('web/index.html', 'utf8');
const demoTemplate = await readFile('web/project-demo/index.html', 'utf8');
await mkdir('dist/project-demo', { recursive: true });
for (const name of ['app.js', 'schemas.mjs', 'styles.css', 'results.js', 'results.css']) {
  await cp(`web/project-demo/${name}`, `dist/project-demo/${name}`);
}
const escape = text => text.replaceAll('&', '&amp;').replaceAll('<', '&lt;')
  .replaceAll('>', '&gt;').replaceAll('"', '&quot;');
const projectOptions = [];
const liveProjects = [{
  slug: 'bill-splitter',
  title: 'Bill Splitter',
  description: 'Divide a bill into shares that add up to the exact total.',
}];
const python = process.env.NEXPRO_PYTHON || 'python3';
const runNexPro = (file, args = [], input) => execFileSync(python,
  ['-m', 'nexpro.cli', 'run', file, ...args], {
    input, encoding: 'utf8', env: { ...process.env, PYTHONUTF8: '1' },
  });
const webPortfolio = new Set([
  'conference-schedule', 'bilingual-notices', 'course-prerequisites',
  'museum-catalog', 'energy-audit-dashboard', 'community-signup',
]);
for (const project of await readdir('projects', { withFileTypes: true })) {
  if (!project.isDirectory() || project.name === 'bill-splitter') continue;
  const folder = `projects/${project.name}`;
  const readme = await readFile(`${folder}/README.md`, 'utf8');
  const title = readme.match(/^# (.+)$/m)?.[1].trim();
  const sample = readme.match(/^```json\s*\n([\s\S]*?)\n```/m)?.[1];
  if (!title || !sample) throw new Error(`Project name or sample missing in ${folder}/README.md`);
  const modules = {};
  const files = await readdir(folder);
  for (const name of files) {
    if (name.endsWith('.pa') && name !== 'main.pa' && name !== 'server.pa' && !name.startsWith('test_')) {
      modules[name] = await readFile(`${folder}/${name}`, 'utf8');
    }
  }
  const liveDemo = Object.hasOwn(schemas, project.name) || project.name === 'order-dispatch';
  const program = {
    source: await readFile(`${folder}/main.pa`, 'utf8'),
    input: compactProjectInput(sample),
    modules,
    liveDemo,
  };
  await mkdir(`dist/${folder}`, { recursive: true });
  await writeFile(`dist/${folder}/example.json`, JSON.stringify(program));
  const description = readme.split(/\r?\n/).find(line => line.includes('[Read the NexPro code]'))
    ?.split('[Read the NexPro code]')[0].trim() ?? '';
  if (liveDemo) {
    liveProjects.push({ slug: project.name, title, description });
  }
  if (webPortfolio.has(project.name)) {
    const report = JSON.parse(runNexPro(`${folder}/main.pa`, [], program.input + '\n'));
    const input = JSON.stringify({ project: project.name, title, description, report }) + '\n';
    await writeFile(`dist/${folder}/preview.html`, runNexPro('examples/web-portfolio/render.pa', [], input));
  }
  if (Object.hasOwn(schemas, project.name)) {
    const downloads = Object.keys(modules);
    if (files.includes('server.pa')) downloads.push('server.pa');
    const moduleDownloads = downloads.map(name =>
      `<a href="/projects/${encodeURIComponent(project.name)}/${encodeURIComponent(name)}" download>Download ${escape(name)}</a>`
    ).join('\n      ');
    const page = demoTemplate
      .replace('<!-- NEXPRO_MODULE_DOWNLOADS -->', () => moduleDownloads)
      .replace('<!-- NEXPRO_PROJECT_PREVIEW -->', webPortfolio.has(project.name)
        ? '<a href="preview.html">Open sample web report</a>' : '')
      .replaceAll('__PROJECT_SLUG__', () => escape(project.name))
      .replaceAll('__PROJECT_TITLE__', () => escape(title))
      .replaceAll('__PROJECT_DESCRIPTION__', () => escape(description));
    await writeFile(`dist/${folder}/index.html`, page);
    await cp(`${folder}/main.pa`, `dist/${folder}/main.pa`);
    for (const name of downloads) await cp(`${folder}/${name}`, `dist/${folder}/${name}`);
  }
  projectOptions.push(`<option value="project:${escape(project.name)}">${escape(title)}</option>`);
}
liveProjects.push({
  href: '/tool.html?example=inventory-reconciliation',
  title: 'Inventory Reconciliation',
  description: 'Compare expected and counted stock from two CSV files.',
});
const webExamples = 'dist/examples/web-platform';
await mkdir(`${webExamples}/assets`, { recursive: true });
runNexPro('examples/web-platform/site.pa', ['--io-root', webExamples]);
const reconciliation = runNexPro('examples/supplier-reconciliation/main.pa', [],
  await readFile('examples/supplier-reconciliation/sample.json'));
await writeFile(`${webExamples}/report.html`, runNexPro('examples/web-platform/report.pa', [], reconciliation));
await writeFile(`${webExamples}/reference.html`, runNexPro('examples/web-platform/reference.pa'));
await cp('examples/web-platform/site.css', `${webExamples}/assets/site.css`);
await cp('web/favicon.png', `${webExamples}/assets/icon.png`);
const cssExamples = 'dist/examples/css-course';
await mkdir(cssExamples, { recursive: true });
runNexPro('examples/css-course/site.pa', ['--io-root', cssExamples]);
await cp('web/favicon.png', `${cssExamples}/icon.png`);
const advancedExamples = 'dist/examples/advanced-runtime';
await mkdir(advancedExamples, { recursive: true });
for (const name of ['tracker', 'dashboard', 'doc-generator']) {
  const args = name === 'tracker' ? ['--io-root', 'examples/advanced-runtime'] : [];
  await writeFile(`${advancedExamples}/${name}.html`, runNexPro(`examples/advanced-runtime/${name}.pa`, args));
}
await cp('examples/advanced-runtime/reports.css', `${advancedExamples}/reports.css`);
liveProjects.push(
  { href: '/examples/advanced-runtime/tracker.html', title: 'COVID-19 Historical Tracker', description: 'Inspect an archived, reproducible COVID-19 data snapshot.' },
  { href: '/examples/advanced-runtime/dashboard.html', title: 'Regional Reports Dashboard', description: 'Compare exact English and Bengali number and date formatting.' },
  { href: '/examples/advanced-runtime/doc-generator.html', title: 'Plugin Documentation', description: 'Read a page assembled by NexPro interface-based plugins.' },
  { href: '/examples/css-course/', title: 'NexPro CSS Course Projects', description: 'Explore fourteen pages styled with CSS generated by NexPro.' },
  { href: '/examples/web-platform/', title: 'NexPro Field Guide', description: 'Read a multi-page website generated from a NexPro program.' },
  { href: '/examples/web-platform/reference.html', title: 'HTML Reference Practice', description: 'Explore formatting, column groups, and short forms quizzes.' },
  { href: '/examples/web-platform/report.html', title: 'Supplier Reconciliation Report', description: 'Review accepted, rejected, and unmatched rows in a responsive HTML table.' },
);
await mkdir('dist/examples/web-portfolio', { recursive: true });
await writeFile('dist/examples/web-portfolio/reports.css', runNexPro('examples/web-portfolio/style.pa'));
const projectLinks = liveProjects.map(({ slug, href, title, description }) => (
  `<li><a href="${href ?? `/projects/${encodeURIComponent(slug)}/`}">` +
  `<strong>${escape(title)}</strong><span>${escape(description)}</span></a></li>`
));
await writeFile('dist/index.html', template.replaceAll('__NEXPRO_VERSION__', version)
  .replace('<!-- NEXPRO_PROJECT_OPTIONS -->', () => projectOptions.join('\n            '))
  .replace('<!-- NEXPRO_PROJECT_LINKS -->', () => projectLinks.join('\n        ')));

for (const name of await readdir('nexpro')) {
  if (name.endsWith('.py') || name === 'browser-runtime.js') await cp(`nexpro/${name}`, `dist/nexpro/${name}`);
}
for (const name of [
  'hello', 'variables', 'precedence', 'functions', 'scope', 'temperature', 'greeting',
  'grades', 'multiplication_table', 'sum_1_to_10', 'lists', 'scores', 'input', 'imports', 'math_utils', 'score_series', 'score_filter', 'scorecard', 'student_report', 'clean_names', 'namespaces', 'namespace_math', 'namespace_report', 'ranked_scores', 'json_report', 'tool_bill', 'tool_quote', 'tool_inventory', 'invoice_total', 'recover_csv', 'dispatch_summary', 'structured_inventory', 'named_invoice', 'invoice_record', 'typed_invoice', 'validated_invoice', 'atomic_invoice', 'nested_invoice', 'record_fields', 'csv_invoice_records', 'inventory_csv',
]) {
  await cp(`examples/${name}.pa`, `dist/examples/${name}.pa`);
}

for (const project of ['bill-splitter', 'order-dispatch']) {
  const demo = `projects/${project}`;
  await mkdir(`dist/${demo}`, { recursive: true });
  for (const name of ['index.html', 'app.js', 'styles.css', 'main.pa']) {
    await cp(`${demo}/${name}`, `dist/${demo}/${name}`);
  }
}
await cp('projects/bill-splitter/main.pa', 'dist/examples/bill_splitter.pa');
