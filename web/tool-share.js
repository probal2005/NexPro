const limit = 12000;
const marker = '#tool=';
const object = value => value !== null && typeof value === 'object' && !Array.isArray(value);
const sourcePath = value => typeof value === 'string' && value.endsWith('.pa') &&
  !value.includes('\\') && !value.includes(':') && !value.includes('\0') &&
  value.split('/').every(part => part && part !== '.' && part !== '..');

export function validateBundle(bundle) {
  const { source, modules, project } = bundle ?? {};
  if (typeof source !== 'string' || !object(modules)) throw invalidLink();
  for (const [name, content] of Object.entries(modules)) {
    if (!sourcePath(name) || name === (project?.entry ?? 'playground.pa') || typeof content !== 'string') {
      throw invalidLink();
    }
  }
  if (project === undefined) return { source, modules };
  if (!object(project) || !sourcePath(project.entry) || !object(project.packages) ||
      !Array.isArray(project.cases) || project.cases.length > 30) throw invalidLink();
  for (const [scope, links] of Object.entries(project.packages)) {
    if (scope !== '' && !/^@pkg\/\d+$/.test(scope)) throw invalidLink();
    if (!object(links) || Object.values(links).some(path => !sourcePath(path) || !Object.hasOwn(modules, path))) {
      throw invalidLink();
    }
  }
  const cases = project.cases.map(value => {
    if (!object(value)) throw invalidLink();
    const { name, input, expected } = value;
    if (typeof name !== 'string' || !name.trim() || typeof input !== 'string' || typeof expected !== 'string') {
      throw invalidLink();
    }
    return { name, input, expected };
  });
  return { source, modules, project: { entry: project.entry, packages: project.packages, cases } };
}

export function shareUrl(source, modules, standalone = false, project) {
  const bytes = new TextEncoder().encode(JSON.stringify({ source, modules, project }));
  if (bytes.length > limit) throw new Error('This project is too large for a share link. Use the bundle file instead.');
  const encoded = btoa(String.fromCharCode(...bytes))
    .replaceAll('+', '-').replaceAll('/', '_').replace(/=+$/, '');
  const url = new URL(standalone ? 'tool.html' : './', location.href);
  url.hash = marker + encoded;
  return url.href;
}

export function sharedTool() {
  if (!location.hash.startsWith(marker)) return;
  const encoded = location.hash.slice(marker.length);
  if (encoded.length > limit * 4 / 3 || !/^[A-Za-z0-9_-]+$/.test(encoded)) throw invalidLink();
  try {
    const bytes = Uint8Array.from(atob(encoded.replaceAll('-', '+').replaceAll('_', '/')), c => c.charCodeAt(0));
    return validateBundle(JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(bytes)));
  } catch {
    throw invalidLink();
  }
}

function invalidLink() {
  return new Error('This NexPro project bundle or link is invalid.');
}
