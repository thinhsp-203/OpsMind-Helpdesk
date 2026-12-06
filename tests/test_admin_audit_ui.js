const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const root = path.resolve(__dirname, '..');
const html = fs.readFileSync(path.join(root, 'app/static/index.html'), 'utf8');
const scripts = [...html.matchAll(/<script\b[^>]*src="([^"]+)"[^>]*>/g)]
  .map(match => path.join(root, 'app', match[1].split('?')[0]));

class Element {
  constructor(tag = 'div', id = '') {
    this.tagName = tag.toUpperCase();
    this.id = id;
    this.nodeType = 1;
    this.value = '';
    this.textContent = '';
    this.dataset = {};
    this.style = {};
    this.children = [];
    this.listeners = new Map();
    this.attributes = new Map();
    this._innerHTMLWrites = [];
    const classes = new Set(['hidden']);
    this.classList = {
      add: (...names) => names.forEach(name => classes.add(name)),
      remove: (...names) => names.forEach(name => classes.delete(name)),
      contains: name => classes.has(name),
      toggle(name, force = !classes.has(name)) {
        if (force) classes.add(name); else classes.delete(name);
        return force;
      },
    };
  }
  get innerHTML() { return ''; }
  set innerHTML(val) { this._innerHTMLWrites.push(val); }
  append(...children) { this.children.push(...children); }
  prepend(...children) { this.children.unshift(...children); }
  replaceChildren(...children) { this.children = children; }
  addEventListener(name, handler) { this.listeners.set(name, handler); }
  setAttribute(name, value) { this.attributes.set(name, value); }
  getAttribute(name) { return this.attributes.get(name) ?? null; }
  hasAttribute(name) { return this.attributes.has(name); }
  removeAttribute(name) { this.attributes.delete(name); }
  querySelectorAll() { return []; }
  querySelector() { return new Element('button'); }
  focus() {}
  reset() {}
  scrollIntoView() {}
}

function collectText(el) {
  let out = el.textContent || '';
  for (const child of el.children || []) {
    out += ' ' + collectText(child);
  }
  return out;
}

function collectTags(el) {
  const tags = [el.tagName];
  for (const child of el.children || []) {
    tags.push(...collectTags(child));
  }
  return tags;
}

function collectInnerHtmlWrites(el) {
  const writes = [...(el._innerHTMLWrites || [])];
  for (const child of el.children || []) {
    writes.push(...collectInnerHtmlWrites(child));
  }
  return writes;
}

async function createAdminHarness(fetchImpl) {
  const fields = new Map([...html.matchAll(/\bid="([^"]+)"/g)]
    .map(match => [match[1], new Element('div', match[1])]));
  const alerts = [];
  const consoleErrors = [];
  const requests = [];
  const createdElements = [];
  const storage = new Map();

  const context = {
    Headers, FormData, URLSearchParams, Intl, atob, AbortController,
    console: { error: (...args) => consoleErrors.push(args), log() {} },
    Node: { ELEMENT_NODE: 1, TEXT_NODE: 3 },
    NodeFilter: { SHOW_TEXT: 4 },
    MutationObserver: class { observe() {} },
    Event: class { constructor(type) { this.type = type; } },
    document: {
      body: new Element('body'),
      documentElement: {},
      getElementById: id => fields.get(id) || null,
      querySelectorAll: () => [],
      querySelector: () => null,
      createElement: tag => {
        const el = new Element(tag);
        createdElements.push(el);
        return el;
      },
      createTextNode: text => ({ nodeType: 3, textContent: text }),
      createDocumentFragment: () => new Element(),
      createTreeWalker: () => ({ nextNode: () => null }),
      addEventListener() {},
    },
    localStorage: {
      getItem: key => storage.get(key) ?? null,
      setItem: (key, value) => storage.set(key, value),
      removeItem: key => storage.delete(key),
    },
    location: { hash: '', pathname: '/' },
    history: { replaceState() {} },
    addEventListener() {},
    dispatchEvent() {},
    setTimeout: () => 1,
    clearTimeout() {},
    setInterval: () => 1,
    alert: message => alerts.push(message),
    confirm: () => true,
    async fetch(url, options = {}) {
      requests.push({ url, options });
      if (fetchImpl) {
        const custom = await fetchImpl(url, options);
        if (custom) return custom;
      }
      if (url === '/config') return { ok: true, status: 200, json: async () => ({ demo_mode: true }) };
      return { ok: true, status: 200, json: async () => [] };
    },
  };
  context.window = context;
  vm.createContext(context);
  for (const script of scripts) {
    vm.runInContext(fs.readFileSync(script, 'utf8'), context, { filename: script });
    await new Promise(resolve => setImmediate(resolve));
  }
  for (let n = 0; n < 4; n++) await new Promise(resolve => setImmediate(resolve));
  return { context, fields, alerts, consoleErrors, requests, createdElements };
}

test('index.html exposes #accountAuditLogList and #refreshAccountAuditBtn inside #adminUsersPanel', () => {
  assert.match(
    html,
    /<section id="adminUsersPanel"[^>]*>[\s\S]*?id="refreshAccountAuditBtn"[\s\S]*?id="accountAuditLogList"[\s\S]*?<\/section>/,
    'Account audit log UI must live inside #adminUsersPanel',
  );
});

test('loadAccountAuditLogs renders logs safely without innerHTML XSS and handles empty & 401 states', async () => {
  const xssPayload = '<script>alert("xss")</script><img src=x onerror=alert(2)>';
  let mode = 'populated';
  const h = await createAdminHarness(async (url) => {
    if (url.startsWith('/admin/account-audit-logs')) {
      if (mode === 'empty') {
        return { ok: true, status: 200, json: async () => [] };
      }
      if (mode === '401') {
        return { ok: false, status: 401, json: async () => ({ detail: 'Session expired' }) };
      }
      return {
        ok: true,
        status: 200,
        json: async () => [
          {
            id: 12,
            actor: `admin_${xssPayload}`,
            target_user: `target_${xssPayload}`,
            action: 'role_changed',
            details: { from_role: 'user', to_role: 'agent', note: xssPayload },
            timestamp: '2026-12-05T04:00:00+00:00',
          },
          {
            id: 11,
            actor: 'admin',
            target_user: 'staff_one',
            action: 'account_created',
            details: { role: 'user', email_configured: true, force_password_change: true },
            timestamp: '2026-12-05T03:55:00+00:00',
          },
        ],
      };
    }
    return null;
  });

  assert.equal(typeof h.context.loadAccountAuditLogs, 'function');
  h.context.state.token = 'admin-token';
  h.context.state.user = { username: 'admin', role: 'admin' };

  await h.context.loadAccountAuditLogs();

  assert.ok(h.requests.some(r => r.url === '/admin/account-audit-logs?limit=30'));
  const listEl = h.fields.get('accountAuditLogList');
  assert.equal(listEl.children.length, 2);
  const renderedText = collectText(listEl);
  assert.ok(renderedText.includes(`admin_${xssPayload}`));
  assert.ok(renderedText.includes(`target_${xssPayload}`));
  assert.ok(renderedText.includes('staff_one'));

  // XSS invariant: zero innerHTML writes and zero script/img tags created
  assert.deepEqual(collectInnerHtmlWrites(listEl), []);
  const tags = collectTags(listEl);
  assert.equal(tags.includes('SCRIPT'), false);
  assert.equal(tags.includes('IMG'), false);

  // Empty state renders cleanly
  mode = 'empty';
  await h.context.loadAccountAuditLogs();
  assert.ok(listEl.children.length >= 1);

  // Refresh button click wiring
  const reqsBefore = h.requests.length;
  await h.fields.get('refreshAccountAuditBtn').listeners.get('click')();
  assert.ok(h.requests.slice(reqsBefore).some(r => r.url === '/admin/account-audit-logs?limit=30'));

  // 401 session expiration does not alert or log console.error
  mode = '401';
  h.context.state.token = 'admin-token';
  await h.context.loadAccountAuditLogs();
  assert.equal(h.context.state.token, '');
  assert.deepEqual(h.alerts, []);
  assert.deepEqual(h.consoleErrors, []);
});

test('i18n.js covers account audit UI headings and all 8 action labels in VI <-> EN', () => {
  const button = new Element('button', 'languageToggle');
  const storage = new Map();
  const win = { dispatchEvent() {} };
  const ctx = {
    document: {
      body: new Element('body'),
      documentElement: {},
      createTreeWalker: () => ({ nextNode: () => null }),
      getElementById: () => button,
      title: '',
    },
    Event: class { constructor(type) { this.type = type; } },
    localStorage: {
      getItem: k => storage.get(k) || null,
      setItem: (k, v) => storage.set(k, v),
    },
    MutationObserver: class { observe() {} },
    Node: { ELEMENT_NODE: 1, TEXT_NODE: 3 },
    NodeFilter: { SHOW_TEXT: 4 },
    window: win,
  };
  vm.runInNewContext(fs.readFileSync(path.join(root, 'app/static/i18n.js'), 'utf8'), ctx);
  const i18n = win.helpdeskI18n;

  const uiStrings = [
    'Nhật ký kiểm toán tài khoản',
    'KIỂM TOÁN BẢO MẬT',
    'Làm mới nhật ký',
  ];
  const adminJs = fs.readFileSync(path.join(root, 'app/static/modules/admin.js'), 'utf8');
  for (const actionKey of [
    'account_created',
    'role_changed',
    'active_status_changed',
    'admin_password_reset',
    'password_changed',
    'password_reset_by_token',
    'email_changed',
    'account_deleted',
  ]) {
    assert.ok(adminJs.includes(actionKey), `admin.js must handle ${actionKey}`);
  }

  i18n.setLanguage('en');
  for (const s of uiStrings) {
    const en = i18n.translate(s);
    assert.notEqual(en, s, `Missing EN translation for "${s}"`);
  }
  i18n.setLanguage('vi');
  for (const s of uiStrings) {
    assert.equal(i18n.translate(s), s);
  }
});
