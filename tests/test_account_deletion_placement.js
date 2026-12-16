const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");

const page = fs.readFileSync("app/static/index.html", "utf8");
const script = fs.readFileSync("app/static/app.js", "utf8");
const i18nSource = fs.readFileSync("app/static/i18n.js", "utf8");

assert.doesNotMatch(page, /id="deleteAccountBtn"/);
assert.match(page, /id="profileDeleteAccountBtn"/);
assert.match(script, /byId\("profileDeleteAccountBtn"\)\?\.addEventListener\("click", deleteAccount\)/);
assert.doesNotMatch(script, /helpdeskI18n\.t\b/);

function makeElement(tag = "div") {
  const classes = new Set();
  const attributes = new Map();
  return {
    tagName: tag.toUpperCase(),
    nodeType: 1,
    value: "",
    textContent: "",
    title: "",
    dataset: {},
    children: [],
    classList: {
      add: (...names) => names.forEach((n) => classes.add(n)),
      remove: (...names) => names.forEach((n) => classes.delete(n)),
      contains: (n) => classes.has(n),
      toggle: (n, force = !classes.has(n)) => {
        if (force) classes.add(n);
        else classes.delete(n);
        return force;
      },
    },
    replaceChildren(...children) {
      this.children = children;
    },
    setAttribute(name, value) {
      attributes.set(name, String(value));
    },
    getAttribute(name) {
      return attributes.get(name) ?? null;
    },
    hasAttribute(name) {
      return attributes.has(name);
    },
    addEventListener() {},
    querySelectorAll: () => [],
    focus() {},
  };
}

function createHarness({ locale, confirmResult = true, fetchImpl }) {
  const elements = new Map();
  const getEl = (id) => {
    if (!elements.has(id)) elements.set(id, makeElement());
    return elements.get(id);
  };
  const storage = new Map([["helpdesk-token", "tok-123"]]);
  const confirms = [];
  const alerts = [];
  const fetches = [];
  const languageButton = makeElement("button");

  const document = {
    body: makeElement("body"),
    documentElement: {},
    title: "",
    getElementById: (id) => (id === "languageToggle" ? languageButton : getEl(id)),
    querySelectorAll: () => [],
    querySelector: () => null,
    createElement: (tag) => makeElement(tag),
    createTreeWalker: () => ({ nextNode: () => null }),
  };

  const context = {
    Headers,
    document,
    Event: class {
      constructor(type) {
        this.type = type;
      }
    },
    MutationObserver: class {
      observe() {}
    },
    Node: { ELEMENT_NODE: 1, TEXT_NODE: 3 },
    NodeFilter: { SHOW_TEXT: 4 },
    localStorage: {
      getItem: (key) => storage.get(key) ?? null,
      setItem: (key, value) => storage.set(key, String(value)),
      removeItem: (key) => storage.delete(key),
    },
    dispatchEvent() {},
    setTimeout: () => 1,
    clearTimeout() {},
    confirm: (msg) => {
      confirms.push(msg);
      return confirmResult;
    },
    alert: (msg) => {
      alerts.push(msg);
    },
    fetch: async (url, options = {}) => {
      fetches.push({ url, options });
      return fetchImpl(url, options);
    },
    closeUserProfileModal() {},
    closeUserDropdown() {},
    closeChangePasswordModal() {},
    closeForgotPasswordModal() {},
    closeResetPasswordModal() {},
    closeEmergencyModal() {},
  };
  context.window = context;
  vm.createContext(context);
  vm.runInContext(i18nSource, context);
  context.window.helpdeskI18n.setLanguage(locale);

  const sliceEnd = script.indexOf("function openChangePasswordModal(");
  assert(sliceEnd > 0, "Expected openChangePasswordModal boundary in app.js");
  vm.runInContext(script.slice(0, sliceEnd), context);

  let signOutCount = 0;
  const origSignOut = context.signOut;
  context.signOut = () => {
    signOutCount += 1;
    return origSignOut();
  };
  context.state.user = { username: "alice", role: "user" };
  getEl("slaAlertBanner").classList.remove("hidden");

  return {
    context,
    elements,
    getEl,
    confirms,
    alerts,
    fetches,
    getSignOutCount: () => signOutCount,
  };
}

(async () => {
  const expected = {
    vi: {
      confirm:
        "Bạn có chắc chắn muốn xóa vĩnh viễn tài khoản của mình? Toàn bộ phiên đăng nhập sẽ bị thu hồi. Các ticket và trao đổi cũ sẽ được lưu dưới dạng ẩn danh.",
      success: "Tài khoản của bạn đã được xóa vĩnh viễn và thông tin cá nhân đã được ẩn danh.",
      err500: "Yêu cầu thất bại (500).",
      errFallback: "Không thể xóa tài khoản vào lúc này.",
    },
    en: {
      confirm:
        "Are you sure you want to permanently delete your account? All sessions will be revoked. Past tickets and comments will be anonymized.",
      success: "Your account has been permanently deleted and personal data anonymized.",
      err500: "Request failed (500).",
      errFallback: "Failed to delete account at this time.",
    },
  };

  for (const locale of ["vi", "en"]) {
    // 1. Cancel confirmation -> no API call, no alert, no signOut.
    const cancelHarness = createHarness({
      locale,
      confirmResult: false,
      fetchImpl: async () => {
        throw new Error("fetch should not be called when confirm is cancelled");
      },
    });
    await cancelHarness.context.deleteAccount();
    assert.deepEqual(cancelHarness.confirms, [expected[locale].confirm]);
    assert.equal(cancelHarness.fetches.length, 0);
    assert.equal(cancelHarness.alerts.length, 0);
    assert.equal(cancelHarness.getSignOutCount(), 0);
    assert.equal(cancelHarness.context.state.token, "tok-123");

    // 2. Success with server message AND with empty-message fallback.
    for (const payload of [{ message: expected.vi.success }, {}]) {
      const okHarness = createHarness({
        locale,
        confirmResult: true,
        fetchImpl: async () => ({
          ok: true,
          status: 200,
          json: async () => payload,
        }),
      });
      await okHarness.context.deleteAccount();
      assert.deepEqual(okHarness.confirms, [expected[locale].confirm]);
      assert.equal(okHarness.fetches.length, 1);
      assert.equal(okHarness.fetches[0].url, "/auth/me");
      assert.equal(okHarness.fetches[0].options.method, "DELETE");
      assert.equal(okHarness.fetches[0].options.headers.get("Authorization"), "Bearer tok-123");
      assert.deepEqual(okHarness.alerts, [expected[locale].success]);
      assert.equal(okHarness.getSignOutCount(), 1);
      assert.equal(okHarness.context.state.token, "");
      assert.equal(okHarness.getEl("slaAlertBanner").classList.contains("hidden"), true);
    }

    // 3. HTTP 500 error without detail -> translated status error, no signOut.
    const httpErrHarness = createHarness({
      locale,
      confirmResult: true,
      fetchImpl: async () => ({
        ok: false,
        status: 500,
        json: async () => ({}),
      }),
    });
    await httpErrHarness.context.deleteAccount();
    assert.deepEqual(httpErrHarness.alerts, [expected[locale].err500]);
    assert.equal(httpErrHarness.getSignOutCount(), 0);
    assert.equal(httpErrHarness.context.state.token, "tok-123");

    // 4. Empty error message fallback -> translated fallback, no signOut.
    const emptyErrHarness = createHarness({
      locale,
      confirmResult: true,
      fetchImpl: async () => {
        throw new Error("");
      },
    });
    await emptyErrHarness.context.deleteAccount();
    assert.deepEqual(emptyErrHarness.alerts, [expected[locale].errFallback]);
    assert.equal(emptyErrHarness.getSignOutCount(), 0);
    assert.equal(emptyErrHarness.context.state.token, "tok-123");
  }

  console.log("Permanent account deletion placement and deleteAccount() i18n (vi/en) PASS");
})().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
