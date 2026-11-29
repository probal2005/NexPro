/* NexPro browser runtime. Apache-2.0. */
(() => {
  'use strict';

  const events = ['click', 'input', 'change', 'submit', 'play', 'pause', 'timeupdate', 'ended', 'loadedmetadata'];
  const tasks = new WeakMap();

  function select(selector) {
    return typeof selector === 'string' && /^#[A-Za-z_][A-Za-z0-9_-]*$/.test(selector)
      ? document.querySelector(selector) : null;
  }

  function showErrors(form, errors = {}) {
    if (!(form instanceof HTMLFormElement)) return;
    for (const slot of form.querySelectorAll('[data-nx-error-for]')) {
      const field = form.elements.namedItem(slot.dataset.nxErrorFor);
      if (!field) continue;
      const message = Object.hasOwn(errors, slot.dataset.nxErrorFor) ? errors[slot.dataset.nxErrorFor] : '';
      slot.textContent = typeof message === 'string' ? message : '';
      if (field instanceof HTMLElement) {
        field.toggleAttribute('aria-invalid', Boolean(slot.textContent));
        if (slot.textContent) field.setAttribute('aria-invalid', 'true');
      }
    }
  }

  function formValues(form) {
    const values = Object.create(null);
    for (const [key, value] of new FormData(form)) {
      if (typeof value !== 'string') throw new Error('File input needs a dedicated upload endpoint.');
      if (Object.hasOwn(values, key)) {
        if (!Array.isArray(values[key])) values[key] = [values[key]];
        values[key].push(value);
      } else {
        values[key] = value;
      }
    }
    return values;
  }

  async function request(action, target, source) {
    if (action.method !== 'GET' && action.method !== 'POST') return;
    const url = new URL(action.url, document.baseURI);
    if (!['http:', 'https:'].includes(url.protocol) || url.origin !== location.origin) {
      throw new Error('The endpoint must be on this site.');
    }
    tasks.get(target)?.abort();
    const controller = new AbortController();
    tasks.set(target, controller);
    const deadline = setTimeout(() => controller.abort('timeout'), 10000);
    target.setAttribute('aria-busy', 'true');
    const form = source instanceof HTMLFormElement ? source : source.form;
    try {
      const options = { method: action.method, credentials: 'same-origin', redirect: 'error', signal: controller.signal };
      if (action.method === 'POST') {
        options.headers = { 'Content-Type': 'application/json' };
        options.body = JSON.stringify(form ? formValues(form) : {});
      }
      const response = await fetch(url, options);
      const payload = await response.json();
      if (tasks.get(target) !== controller) return;
      const errors = payload && typeof payload.errors === 'object' && payload.errors || {};
      showErrors(form, errors);
      const value = payload && Object.hasOwn(payload, action.field) ? payload[action.field] : undefined;
      if (typeof value === 'string' || typeof value === 'number' || typeof value === 'boolean') {
        target.textContent = String(value);
      } else {
        target.textContent = response.ok ? 'Request complete.' : 'The request was rejected.';
      }
    } catch {
      if (tasks.get(target) === controller) target.textContent = 'Could not complete the request.';
    } finally {
      clearTimeout(deadline);
      if (tasks.get(target) === controller) {
        tasks.delete(target);
        target.removeAttribute('aria-busy');
      }
    }
  }

  async function apply(action, source) {
    if (!action || typeof action !== 'object') return;
    const target = select(action.target);
    if (!target) return;
    switch (action.op) {
      case 'text':
        if (typeof action.value === 'string') target.textContent = action.value;
        break;
      case 'copy_value': {
        const original = select(action.value);
        if (original && typeof original.value === 'string') target.textContent = original.value;
        break;
      }
      case 'toggle_hidden':
        target.hidden = !target.hidden;
        break;
      case 'json':
        await request(action, target, source);
        break;
      case 'play':
      case 'pause':
      case 'seek':
        if (!(target instanceof HTMLMediaElement)) break;
        if (action.op === 'play') await target.play();
        else if (action.op === 'pause') target.pause();
        else if (typeof action.value === 'number' && Number.isFinite(action.value) && action.value >= 0) {
          target.currentTime = action.value;
        }
        break;
      case 'media_status': {
        const media = select(action.value);
        if (!(media instanceof HTMLMediaElement)) break;
        const state = media.ended ? 'Ended' : media.paused ? 'Paused' : 'Playing';
        const duration = Number.isFinite(media.duration) ? ` / ${media.duration.toFixed(1)} s` : '';
        target.textContent = `${state} · ${media.currentTime.toFixed(1)} s${duration}`;
        break;
      }
    }
  }

  for (const event of events) {
    const attribute = `data-nx-${event}`;
    for (const element of document.querySelectorAll(`[${attribute}]`)) {
      let actions;
      try {
        actions = JSON.parse(element.getAttribute(attribute));
      } catch {
        continue;
      }
      if (!Array.isArray(actions)) continue;
      element.addEventListener(event, async received => {
        if (event === 'submit') received.preventDefault();
        for (const action of actions.slice(0, 16)) {
          try {
            await apply(action, element);
          } catch {
            const target = select(action?.target);
            if (target && !(target instanceof HTMLMediaElement)) target.textContent = 'Could not complete the action.';
          }
        }
      });
    }
  }
})();
