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
    this.focusCount = 0;
    this.clicked = false;
    this.download = '';
    this.href = '';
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
  focus() { this.focusCount += 1; }
  click() { this.clicked = true; }
  reset() {}
  scrollIntoView() {}
}

async function createAppHarness({ storedToken = '', fetchImpl } = {}) {
  const fields = new Map([...html.matchAll(/\bid="([^"]+)"/g)]
    .map(match => [match[1], new Element('div', match[1])]));
  const alerts = [];
  const consoleErrors = [];
  const requests = [];
  const createdAnchors = [];
  const storage = new Map();
  if (storedToken) storage.set('helpdesk-token', storedToken);

  const context = {
    Headers, FormData, URLSearchParams, Intl, atob, AbortController,
    URL: {
      createObjectURL: () => 'blob:synthetic',
      revokeObjectURL() {},
    },
    console: {
      error: (...args) => consoleErrors.push(args),
      log() {},
    },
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
        if (tag === 'a') createdAnchors.push(el);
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
      if (url === '/health') return { ok: true, status: 200, json: async () => ({ status: 'ok' }) };
      return { ok: true, status: 200, json: async () => ({}) };
    },
  };
  context.window = context;
  vm.createContext(context);
  for (const script of scripts) {
    vm.runInContext(fs.readFileSync(script, 'utf8'), context, { filename: script });
    await new Promise(resolve => setImmediate(resolve));
  }
  for (let n = 0; n < 6; n++) await new Promise(resolve => setImmediate(resolve));
  return { context, fields, storage, alerts, consoleErrors, requests, createdAnchors };
}

test('1. Authenticated api("/tickets") 401 clears session, closes modals, restores username and sets sessionExpired', async () => {
  const token = `h.${Buffer.from(JSON.stringify({ sub: 'alice', role: 'user' })).toString('base64url')}.s`;
  const h = await createAppHarness({
    storedToken: token,
    fetchImpl: async (url) => {
      if (url === '/auth/me') {
        return { ok: true, status: 200, json: async () => ({ username: 'alice', role: 'user', activity: {} }) };
      }
      if (url.startsWith('/tickets')) {
        return { ok: false, status: 401, json: async () => ({ detail: 'Token expired' }) };
      }
      return null;
    },
  });

  // Ensure open modals and focusedTicketId are present before 401
  h.context.state.token = token;
  h.context.state.user = { username: 'alice', role: 'user' };
  h.context.state.focusedTicketId = 42;
  h.storage.set('helpdesk-token', token);
  const modalIds = [
    'knowledgeReaderModal',
    'knowledgeEditorModal',
    'knowledgeVersionsModal',
    'emergencyModal',
    'userProfileModal',
    'changePasswordModal',
    'forgotPasswordModal',
    'resetPasswordModal',
  ];
  for (const id of modalIds) {
    h.fields.get(id)?.classList.remove('hidden');
  }
  h.fields.get('ticketReceipt')?.classList.remove('hidden');

  await assert.rejects(
    () => h.context.api('/tickets'),
    (err) => {
      assert.equal(err.status, 401);
      assert.equal(err.sessionExpired, true);
      return true;
    },
  );

  assert.equal(h.context.state.token, '');
  assert.equal(h.context.state.user, null);
  assert.equal(h.context.state.focusedTicketId, null);
  assert.equal(h.storage.get('helpdesk-token'), undefined);
  assert.equal(h.fields.get('workspaceView').classList.contains('hidden'), true);
  assert.equal(h.fields.get('loginView').classList.contains('hidden'), false);
  assert.equal(h.fields.get('ticketReceipt').classList.contains('hidden'), true);
  for (const id of modalIds) {
    assert.equal(h.fields.get(id).classList.contains('hidden'), true, `${id} must close on 401`);
  }
  assert.equal(h.fields.get('username').value, 'alice');
  assert.equal(h.fields.get('password').value, '');
  assert.ok(h.fields.get('password').focusCount >= 1);
  assert.match(h.fields.get('loginMessage').textContent, /hết hạn|thu hồi|expired|revoked/i);
  assert.equal(h.fields.get('loginMessage').classList.contains('success-message'), false);
  assert.deepEqual(h.alerts, []);
  assert.deepEqual(h.consoleErrors, []);
});

test('2. Concurrent 401s only trigger handleSessionExpired once and do not wipe #loginMessage', async () => {
  const token = `h.${Buffer.from(JSON.stringify({ sub: 'bob', role: 'agent' })).toString('base64url')}.s`;
  const h = await createAppHarness({
    fetchImpl: async (url) => {
      if (url === '/tickets' || url === '/knowledge') {
        return { ok: false, status: 401, json: async () => ({ detail: 'Session revoked' }) };
      }
      return null;
    },
  });
  h.context.state.token = token;
  h.context.state.user = { username: 'bob', role: 'agent' };
  h.storage.set('helpdesk-token', token);
  const focusBefore = h.fields.get('password').focusCount;

  const results = await Promise.allSettled([
    h.context.api('/tickets'),
    h.context.api('/knowledge'),
  ]);
  assert.equal(results[0].status, 'rejected');
  assert.equal(results[1].status, 'rejected');
  assert.equal(results[0].reason.status, 401);
  assert.equal(results[1].reason.status, 401);
  assert.equal(results[0].reason.sessionExpired, true);

  assert.equal(h.fields.get('password').focusCount - focusBefore, 1, 'handleSessionExpired must run once');
  assert.match(h.fields.get('loginMessage').textContent, /hết hạn|thu hồi|expired|revoked/i);
  assert.equal(h.fields.get('username').value, 'bob');
  assert.deepEqual(h.alerts, []);
  assert.deepEqual(h.consoleErrors, []);
});

test('3. 401 on POST /auth/login does not trigger session-expired notice', async () => {
  const h = await createAppHarness({
    fetchImpl: async (url) => {
      if (url === '/auth/login') {
        return { ok: false, status: 401, json: async () => ({ detail: 'Tên đăng nhập hoặc mật khẩu không đúng.' }) };
      }
      return null;
    },
  });
  // Even if state.token happened to be set, public auth path must not trigger session expiry
  h.context.state.token = 'stale-token';
  h.fields.get('username').value = 'user';
  h.fields.get('password').value = 'wrong-password';

  await assert.rejects(
    () => h.context.api('/auth/login', { method: 'POST', body: JSON.stringify({ username: 'user', password: 'bad' }) }),
    (err) => {
      assert.equal(err.status, 401);
      assert.notEqual(err.sessionExpired, true);
      assert.match(err.message, /Tên đăng nhập hoặc mật khẩu không đúng/);
      return true;
    },
  );
  assert.doesNotMatch(h.fields.get('loginMessage').textContent, /hết hạn|thu hồi|expired|revoked/i);
});

test('4. Boot api("/auth/me") returning 401 preserves session-expired #loginMessage', async () => {
  const token = `h.${Buffer.from(JSON.stringify({ sub: 'charlie', role: 'user' })).toString('base64url')}.s`;
  const h = await createAppHarness({
    storedToken: token,
    fetchImpl: async (url) => {
      if (url === '/auth/me') {
        return { ok: false, status: 401, json: async () => ({ detail: 'Session expired' }) };
      }
      return null;
    },
  });

  assert.equal(h.context.state.token, '');
  assert.equal(h.storage.get('helpdesk-token'), undefined);
  assert.equal(h.fields.get('loginView').classList.contains('hidden'), false);
  assert.equal(h.fields.get('workspaceView').classList.contains('hidden'), true);
  assert.match(h.fields.get('loginMessage').textContent, /hết hạn|thu hồi|expired|revoked/i);
  assert.deepEqual(h.alerts, []);
  assert.deepEqual(h.consoleErrors, []);
});

test('5. Bilingual i18n.js translation check for 401 session-expired notice (VI <-> EN)', () => {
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
  const viMsg = 'Phiên đăng nhập đã hết hạn hoặc đã bị thu hồi. Vui lòng đăng nhập lại.';
  assert.equal(i18n.translate(viMsg), viMsg);
  i18n.setLanguage('en');
  const enMsg = i18n.translate(viMsg);
  assert.notEqual(enMsg, viMsg);
  assert.match(enMsg, /session.*expired|revoked/i);
  i18n.setLanguage('vi');
  assert.equal(i18n.translate(enMsg), viMsg);
});

test('6. downloadAttachment and exportReport returning 401 trigger handleSessionExpired without alertUser', async () => {
  const token = `h.${Buffer.from(JSON.stringify({ sub: 'admin', role: 'admin' })).toString('base64url')}.s`;
  const h = await createAppHarness({
    fetchImpl: async (url) => {
      if (url.startsWith('/tickets/1/attachments/') || url === '/analytics/export') {
        return {
          ok: false,
          status: 401,
          json: async () => ({ detail: 'Token expired' }),
          blob: async () => ({ text: async () => JSON.stringify({ detail: 'Token expired' }) }),
        };
      }
      return null;
    },
  });

  // downloadAttachment 401
  h.context.state.token = token;
  h.context.state.user = { username: 'admin', role: 'admin' };
  await vm.runInContext(
    'downloadAttachment({ preventDefault() {}, currentTarget: { href: "/tickets/1/attachments/att-1", textContent: "📎 log.txt" } })',
    h.context,
  );
  assert.equal(h.context.state.token, '');
  assert.match(h.fields.get('loginMessage').textContent, /hết hạn|thu hồi|expired|revoked/i);
  assert.deepEqual(h.alerts, []);

  // exportReport 401
  h.context.state.token = token;
  h.context.state.user = { username: 'admin', role: 'admin' };
  h.fields.get('loginMessage').textContent = '';
  await vm.runInContext('exportReport()', h.context);
  assert.equal(h.context.state.token, '');
  assert.match(h.fields.get('loginMessage').textContent, /hết hạn|thu hồi|expired|revoked/i);
  assert.deepEqual(h.alerts, []);
  assert.deepEqual(h.consoleErrors, []);
});
