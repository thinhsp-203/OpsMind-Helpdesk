const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const root = path.resolve(__dirname, '..');
const appSource = fs.readFileSync(path.join(root, 'app/static/app.js'), 'utf8');
const i18nSource = fs.readFileSync(path.join(root, 'app/static/i18n.js'), 'utf8');

class Element {
  constructor(tag = 'div') {
    this.tagName = tag.toUpperCase();
    this.nodeType = 1;
    this.className = '';
    this.textContent = '';
    this.value = '';
    this.type = '';
    this.required = false;
    this.disabled = false;
    this.maxLength = 0;
    this.tabIndex = 0;
    this.dataset = {};
    this.children = [];
    this.listeners = new Map();
    this.attributes = new Map();
    const classes = new Set();
    this.classList = {
      add: (...names) => names.forEach((n) => classes.add(n)),
      remove: (...names) => names.forEach((n) => classes.delete(n)),
      contains: (n) => classes.has(n),
      toggle: (n, force = !classes.has(n)) => {
        if (force) classes.add(n);
        else classes.delete(n);
        return force;
      },
    };
  }
  append(...items) {
    this.children.push(...items);
  }
  replaceChildren(...items) {
    this.children = items;
  }
  setAttribute(name, value) {
    this.attributes.set(name, String(value));
  }
  getAttribute(name) {
    return this.attributes.get(name) ?? null;
  }
  hasAttribute(name) {
    return this.attributes.has(name);
  }
  removeAttribute(name) {
    this.attributes.delete(name);
  }
  addEventListener(name, fn) {
    this.listeners.set(name, fn);
  }
  focus() {}
  scrollIntoView() {}
  getBoundingClientRect() {
    return { top: 0, bottom: 0, left: 0, right: 0, width: 300, height: 40 };
  }
  querySelector(selector) {
    return this.querySelectorAll(selector)[0] || null;
  }
  querySelectorAll(selector) {
    const out = [];
    const matchToken = (el, token) => {
      if (!el || el.nodeType !== 1) return false;
      const attrMatch = token.match(/^([^\[]+)\[([^=\]]+)="([^"]+)"\]$/);
      if (attrMatch) {
        const [, tagPart, attrName, attrVal] = attrMatch;
        if (el.tagName.toLowerCase() !== tagPart.toLowerCase()) return false;
        return String(el[attrName] ?? el.attributes.get(attrName) ?? '') === attrVal;
      }
      if (token.startsWith('.')) {
        return (el.className || '').split(/\s+/).includes(token.slice(1));
      }
      if (token.startsWith('#')) {
        return el.id === token.slice(1);
      }
      return el.tagName.toLowerCase() === token.toLowerCase();
    };
    const walk = (node) => {
      for (const child of node.children || []) {
        if (child.nodeType === 1) {
          if (selector.includes(' ')) {
            const [ancestorSel, descSel] = selector.trim().split(/\s+/, 2);
            if (matchToken(child, ancestorSel)) {
              out.push(...child.querySelectorAll(descSel));
            }
          } else if (matchToken(child, selector.trim())) {
            out.push(child);
          }
          walk(child);
        }
      }
    };
    walk(this);
    return out;
  }
}

function collectText(node) {
  if (!node) return '';
  if (node.nodeType === 3) return node.textContent || '';
  if (node.children && node.children.length) {
    return (node.textContent || '') + node.children.map(collectText).join('');
  }
  return node.textContent || '';
}

function createHarness() {
  const storage = new Map();
  const elements = new Map([
    ['ragResult', new Element('div')],
    ['ragQuestion', new Element('textarea')],
    ['ragForm', new Element('form')],
    ['newChatBtn', new Element('button')],
    ['assistantPanel', new Element('section')],
    ['assistantChatScroll', new Element('div')],
    ['assistantGapSummary', new Element('p')],
    ['chatHistoryList', new Element('div')],
    ['languageToggle', new Element('button')],
  ]);
  const submitBtn = new Element('button');
  submitBtn.type = 'submit';
  elements.get('ragForm').append(submitBtn);

  const apiCalls = [];
  let sessionLookupPayload = null;
  let askResponder = async () => ({
    session_id: 'sess-1',
    revision: 1,
    answer: 'Cần IT kiểm tra tiếp.',
    sources: [],
    matches: [],
    grounded: false,
    state: 'HANDOFF_PREVIEW',
    incident_topic: 'printer',
    assistant_message_id: 101,
    triage: {
      category: 'hardware',
      navi_category: 'Máy in & Photo',
      priority: 'high',
      priority_label: 'P2 · Cao',
      resolution_scope: 'ESCALATE_IT',
      category_reason: 'Danh mục tạm thời theo phạm vi sự cố; cần IT xác minh.',
      priority_reason: 'Sự cố gián đoạn kết nối/in ấn; cần IT xác nhận ưu tiên cao.',
    },
    facts: {
      connection: { value: 'network', source: 'user', at: '2026-12-18T03:00:00+00:00' },
      scope: { value: 'single', source: 'user', at: '2026-12-18T03:00:00+00:00' },
      panel: { value: 'unknown', source: 'user', at: '2026-12-18T03:00:00+00:00' },
    },
    handoff: {
      title: 'Không kết nối máy in được',
      description:
        'Không kết nối máy in được\nTác động/độ khẩn cấp: chưa xác minh.\nDữ kiện connection: network (người dùng, 2026-12-18T03:00:00+00:00)\nChưa xác minh: panel',
      unknowns: ['panel'],
    },
    handoff_title: 'Không kết nối máy in được',
    handoff_question: 'Không kết nối máy in được',
  });

  const document = {
    body: new Element('body'),
    documentElement: {},
    title: '',
    createTreeWalker: () => ({ nextNode: () => null }),
    getElementById: (id) => elements.get(id) || null,
    querySelector: () => null,
    querySelectorAll: () => [],
    createElement: (tag) => new Element(tag),
    createTextNode: (text) => ({ nodeType: 3, textContent: String(text) }),
  };

  const context = {
    document,
    crypto: { randomUUID: () => 'ui-test-uuid-0001' },
    Intl,
    Event: class {
      constructor(type) {
        this.type = type;
      }
    },
    localStorage: {
      getItem: (k) => storage.get(k) ?? null,
      setItem: (k, v) => storage.set(k, v),
      removeItem: (k) => storage.delete(k),
    },
    MutationObserver: class {
      observe() {}
    },
    Node: { ELEMENT_NODE: 1, TEXT_NODE: 3 },
    NodeFilter: { SHOW_TEXT: 4 },
    dispatchEvent() {},
    state: {
      token: 'synthetic-token',
      user: { username: 'user', role: 'user' },
      chatSessionId: 'sess-1',
      diagnosticTurn: 1,
      incidentRevision: 1,
      ragBusy: false,
      assistantTicketBusy: false,
      focusedTicketId: null,
    },
    categoryLabels: { hardware: 'Phần cứng', network: 'Mạng & VPN', security: 'Tài khoản & bảo mật', general: 'Khác' },
    priorityLabels: { low: 'P4 · Thấp', medium: 'P3 · Thông thường', high: 'P2 · Cao', urgent: 'P1 · Khẩn cấp' },
    statusLabels: { new: 'Mới' },
    byId: (id) => elements.get(id) || null,
    setWorkspaceView() {},
    clearTicketFilters() {},
    async loadTickets() {},
    async refreshWorkspace() {},
    alertUser(msg) {
      throw new Error(`Unexpected alertUser: ${msg}`);
    },
    renderRunbook: (text) => {
      const el = new Element('div');
      el.textContent = text;
      return el;
    },
    buildHandoffDescription: (q) => q,
    async api(url, options = {}) {
      apiCalls.push({ url, options });
      if (url === '/rag/ask') {
        return askResponder(JSON.parse(options.body));
      }
      if (url === '/rag/sessions') {
        return sessionLookupPayload
          ? [{ id: sessionLookupPayload.id, first_question: 'Không kết nối máy in được', last_message_at: '2026-12-18T03:00:00Z' }]
          : [];
      }
      if (url.startsWith('/rag/sessions/')) {
        return sessionLookupPayload;
      }
      if (url === '/tickets') {
        return { ticket: { id: 88, title: 'Không kết nối máy in được', category: 'hardware', priority: 'high', status: 'new' } };
      }
      return {};
    },
  };
  context.window = context;
  vm.createContext(context);
  vm.runInContext(i18nSource, context);

  // Load node(), askKnowledge(), renderDiagnosticControls(), appendAssistantTicketReceipt(),
  // createAssistantTicket(), addTicketHandoff(), showRagResult(), loadRagSessions().
  const nodeSlice = appSource.slice(appSource.indexOf('function node('), appSource.indexOf('function setMessage('));
  const askToShowSlice = appSource.slice(appSource.indexOf('async function askKnowledge('), appSource.indexOf('// Knowledge Base methods'));
  const sessionsSlice = appSource.slice(appSource.indexOf('async function loadRagSessions('), appSource.indexOf('async function exportReport('));

  vm.runInContext(nodeSlice, context);
  vm.runInContext(askToShowSlice, context);
  vm.runInContext(sessionsSlice, context);

  return {
    context,
    elements,
    apiCalls,
    setAskResponder(fn) {
      askResponder = fn;
    },
    setSessionLookupPayload(payload) {
      sessionLookupPayload = payload;
    },
  };
}

(async () => {
  // 1. Verify .diagnostic-questions DOM structure and formatted multi-line submission through askKnowledge.
  const h = createHarness();
  const clarifyHost = new Element('div');
  const questions = [
    { key: 'connection', text: 'Máy in nối USB hay qua mạng?', options: ['usb', 'network', 'unknown'] },
    { key: 'scope', text: 'Chỉ máy bạn hay nhiều người không in được?', options: ['single', 'multiple', 'unknown'] },
    { key: 'panel', text: 'Bảng điều khiển máy in có báo lỗi không?', options: ['error', 'no_error', 'unknown'] },
  ];
  h.context.renderDiagnosticControls(clarifyHost, { state: 'CLARIFY', questions });

  const form = clarifyHost.querySelector('.diagnostic-questions');
  assert.ok(form && form.tagName === 'FORM', 'Must render form.diagnostic-questions');
  const fieldWraps = form.querySelectorAll('.diagnostic-question-field');
  assert.equal(fieldWraps.length, 3, 'Must render 3 .diagnostic-question-field wrappers');
  fieldWraps.forEach((wrap, idx) => {
    assert.equal(wrap.tagName, 'LABEL');
    const lbl = wrap.querySelector('.diagnostic-question-label');
    const sel = wrap.querySelector('select');
    assert.ok(lbl, 'Each field must have .diagnostic-question-label');
    assert.equal(lbl.textContent, questions[idx].text);
    assert.ok(sel, 'Each field must have select.diagnostic-select');
    assert.ok(sel.className.includes('diagnostic-select'));
    assert.equal(sel.dataset.questionKey, questions[idx].key);
    assert.equal(sel.required, true);
  });
  const submitBtn = form.querySelector('.diagnostic-submit');
  assert.ok(submitBtn && submitBtn.tagName === 'BUTTON' && submitBtn.type === 'submit');
  assert.equal(submitBtn.textContent, 'Gửi dữ kiện kiểm tra');

  const selects = form.querySelectorAll('.diagnostic-select');
  selects[0].value = 'network';
  selects[1].value = 'single';
  selects[2].value = 'unknown';

  let prevented = false;
  form.listeners.get('submit')({
    preventDefault() {
      prevented = true;
    },
  });
  assert.equal(prevented, true);
  await new Promise((r) => setImmediate(r));

  const askCall = h.apiCalls.find((c) => c.url === '/rag/ask');
  assert.ok(askCall, 'Submitting diagnostic form must call POST /rag/ask');
  const sentBody = JSON.parse(askCall.options.body);
  assert.deepEqual(sentBody.fact_answers, { connection: 'network', scope: 'single', panel: 'unknown' });
  const expectedSummary =
    'Dữ kiện kiểm tra:\n'
    + '- Máy in nối USB hay qua mạng?: Qua mạng\n'
    + '- Chỉ máy bạn hay nhiều người không in được?: Chỉ máy tôi\n'
    + '- Bảng điều khiển máy in có báo lỗi không?: Không biết / Không kiểm tra được';
  assert.equal(sentBody.question, expectedSummary);

  const ragResult = h.elements.get('ragResult');
  const bubble = ragResult.querySelector('.question-bubble');
  assert.ok(bubble, 'askKnowledge must render .question-bubble');
  assert.equal(bubble.textContent, expectedSummary);

  // 2. Verify clean Tiêu đề, separated .triage-diagnostic-meta, and #ragResult .assistant-ticket-preview button order.
  const previewTitle = ragResult.querySelector('.triage-preview-title');
  assert.ok(previewTitle);
  const titleText = collectText(previewTitle);
  assert.equal(titleText, 'Tiêu đề: Không kết nối máy in được');
  assert.ok(!titleText.includes('Tác động/độ khẩn cấp'));
  assert.ok(!titleText.includes('Dữ kiện'));
  assert.ok(!/\d{4}-\d{2}-\d{2}T/.test(titleText));

  const diagMeta = ragResult.querySelector('.triage-diagnostic-meta');
  assert.ok(diagMeta, 'Must render .triage-diagnostic-meta separately from title');
  const metaItems = diagMeta.querySelectorAll('.triage-meta-item').map((el) => el.textContent);
  assert.deepEqual(metaItems, [
    'Kết nối: Qua mạng',
    'Phạm vi: Chỉ máy tôi',
    'Bảng điều khiển: Không biết / Không kiểm tra được',
    'Chưa xác minh: Bảng điều khiển',
  ]);
  metaItems.forEach((item) => {
    assert.ok(!/\d{4}-\d{2}-\d{2}T/.test(item), `Meta chip must not contain ISO timestamp: ${item}`);
  });

  const directBtn = ragResult.querySelector('.btn-direct-handoff');
  assert.ok(directBtn);
  directBtn.listeners.get('click')();
  const previewButtons = ragResult.querySelectorAll('.assistant-ticket-preview button');
  assert.ok(previewButtons.length >= 1, 'Preview must render buttons inside #ragResult .assistant-ticket-preview');
  assert.equal(
    previewButtons[0].textContent,
    'Xác nhận gửi ticket',
    'Confirm button must be first button inside #ragResult .assistant-ticket-preview'
  );
  const titleInput = ragResult.querySelector('.assistant-ticket-preview input');
  const descTextarea = ragResult.querySelector('.assistant-ticket-preview textarea');
  assert.equal(titleInput.value, 'Không kết nối máy in được');
  assert.ok(descTextarea.value.includes('Dữ kiện connection: network'));

  // 3. Verify clean title normalization edge cases (multi-line, < 5 chars, > 160 chars).
  const edgeContainer1 = new Element('div');
  h.context.addTicketHandoff(
    edgeContainer1,
    '  Dòng đầu   lỗi  \nDòng hai có 2026-12-18T00:00:00Z',
    false,
    { category: 'hardware', navi_category: 'Máy in & Photo', priority: 'high', priority_label: 'P2 · Cao', resolution_scope: 'ESCALATE_IT' },
    { policyState: 'HANDOFF_PREVIEW', handoff: { description: 'Tác động/độ khẩn cấp: chưa xác minh.' } }
  );
  assert.equal(collectText(edgeContainer1.querySelector('.triage-preview-title')), 'Tiêu đề: Dòng đầu lỗi');

  const edgeContainer2 = new Element('div');
  h.context.addTicketHandoff(
    edgeContainer2,
    'In',
    false,
    { category: 'hardware', navi_category: 'Máy in & Photo', priority: 'medium', priority_label: 'P3 · Thông thường', resolution_scope: 'ESCALATE_IT' },
    { policyState: 'HANDOFF_PREVIEW', handoff: { title: 'In', description: 'Tác động/độ khẩn cấp: chưa xác minh.' } }
  );
  assert.equal(collectText(edgeContainer2.querySelector('.triage-preview-title')), 'Tiêu đề: Hỗ trợ: In');

  const edgeContainer3 = new Element('div');
  h.context.addTicketHandoff(
    edgeContainer3,
    'X'.repeat(200),
    false,
    { category: 'hardware', navi_category: 'Máy in & Photo', priority: 'medium', priority_label: 'P3 · Thông thường', resolution_scope: 'ESCALATE_IT' },
    { policyState: 'HANDOFF_PREVIEW', handoff: { title: 'X'.repeat(200), description: 'desc' } }
  );
  assert.equal(collectText(edgeContainer3.querySelector('.triage-preview-title')), `Tiêu đề: ${'X'.repeat(160)}`);

  // 4. Verify CHECK_RESULT controls DOM & formatted step-result submission.
  const checkHost = new Element('div');
  let capturedCheckOptions = null;
  const origAsk = h.context.askKnowledge;
  h.context.askKnowledge = (_, opts) => {
    capturedCheckOptions = opts;
  };
  h.context.renderDiagnosticControls(checkHost, {
    state: 'CHECK_RESULT',
    steps: [{ id: 'observe' }],
    attempted_steps: [{ id: 'observe', result: 'attempted_failure' }],
  });
  const stepControls = checkHost.querySelector('.diagnostic-step-controls');
  const stepActions = checkHost.querySelector('.diagnostic-step-actions');
  assert.ok(stepControls, 'CHECK_RESULT must render .diagnostic-step-controls');
  assert.ok(stepActions, 'CHECK_RESULT must render .diagnostic-step-actions');
  assert.ok(stepControls.querySelector('.diagnostic-question-field .diagnostic-select') || stepControls.querySelector('.diagnostic-select'));
  const actionButtons = stepActions.querySelectorAll('button');
  assert.equal(actionButtons.length, 2);
  actionButtons[0].listeners.get('click')();
  assert.equal(capturedCheckOptions.action, 'confirm_resolved');
  assert.deepEqual(JSON.parse(JSON.stringify(capturedCheckOptions.stepResults)), { observe: 'attempted_failure' });
  assert.equal(
    capturedCheckOptions.question,
    'Xác nhận chức năng hiện đã hoạt động\n- Kết quả bước observe: Đã thử, chưa đạt'
  );
  h.context.askKnowledge = origAsk;

  // 5. Verify loadRagSessions reload renders clean handoff.title (never raw handoff.description) & separated metadata.
  h.setSessionLookupPayload({
    id: 'sess-reload-1',
    messages: [
      { role: 'user', content: 'Không kết nối máy in được', sources: [] },
      { role: 'assistant', content: 'Cần IT kiểm tra tiếp.', sources: [] },
    ],
    diagnostic: {
      revision: 2,
      state: 'HANDOFF_PREVIEW',
      pending_topic: null,
      triage: {
        category: 'hardware',
        navi_category: 'Máy in & Photo',
        priority: 'high',
        priority_label: 'P2 · Cao',
        resolution_scope: 'ESCALATE_IT',
      },
      facts: {
        connection: { value: 'network', source: 'user', at: '2026-12-18T03:00:00+00:00' },
        scope: { value: 'single', source: 'user', at: '2026-12-18T03:00:00+00:00' },
        panel: { value: 'unknown', source: 'user', at: '2026-12-18T03:00:00+00:00' },
      },
      handoff: {
        title: 'Không kết nối máy in được',
        description:
          'Không kết nối máy in được\nTác động/độ khẩn cấp: chưa xác minh.\nDữ kiện connection: network (người dùng, 2026-12-18T03:00:00+00:00)',
        unknowns: ['panel'],
      },
    },
  });
  await h.context.loadRagSessions();
  const historyBtn = h.elements.get('chatHistoryList').querySelector('.chat-history-item');
  assert.ok(historyBtn);
  await historyBtn.listeners.get('click')();
  const reloadedTitle = collectText(ragResult.querySelector('.triage-preview-title'));
  assert.equal(reloadedTitle, 'Tiêu đề: Không kết nối máy in được');
  assert.ok(!reloadedTitle.includes('Tác động/độ khẩn cấp'));
  assert.ok(!/\d{4}-\d{2}-\d{2}T/.test(reloadedTitle));
  assert.equal(
    ragResult.querySelectorAll('.triage-meta-item').map((el) => el.textContent).includes('Kết nối: Qua mạng'),
    true
  );

  // 6. Verify VI <-> EN i18n parity for all diagnostic, triage, submission, and preview strings.
  const i18n = h.context.window.helpdeskI18n;
  const requiredExactPhrases = [
    'P1 · Khẩn cấp',
    'P2 · Cao',
    'P3 · Thông thường',
    'P4 · Thấp',
    'Máy in & Photo',
    'Mạng (LAN/Wi-Fi Nội bộ/Khách)',
    'Tài khoản & bảo mật',
    'VPN & NAS',
    'Office (2016/19/21/365)',
    'Windows',
    'Teams',
    'Máy in nối USB hay qua mạng?',
    'Chỉ máy bạn hay nhiều người không in được?',
    'Bảng điều khiển máy in có báo lỗi không?',
    'Máy báo mất liên kết hay đã kết nối?',
    'Chỉ một máy hay nhiều máy bị?',
    'Tài nguyên nội bộ có truy cập được không?',
    'Chọn kết quả quan sát',
    'Không biết / Không kiểm tra được',
    'Chỉ máy tôi',
    'Nhiều máy / nhiều người',
    'Mất liên kết',
    'Đã kết nối',
    'Truy cập được',
    'Không truy cập được',
    'USB',
    'Qua mạng',
    'Có lỗi trên bảng điều khiển',
    'Không có lỗi',
    'Gửi dữ kiện kiểm tra',
    'Chưa thực hiện',
    'Đã thử, đúng dấu hiệu mong đợi',
    'Đã thử, chưa đạt',
    'Dữ kiện kiểm tra:',
    'Dữ kiện đã chọn:',
    'Chưa xác minh:',
    'Tiêu đề:',
    'Danh mục:',
    'Mức ưu tiên:',
    'Tiêu đề ticket',
    'Mô tả & dữ kiện bàn giao',
    'Xác nhận gửi ticket',
    'Kết nối',
    'Phạm vi',
    'Bảng điều khiển',
    'Liên kết',
    'Nội bộ',
  ];

  const invariantNames = new Set(['USB', 'VPN & NAS', 'Office (2016/19/21/365)', 'Windows', 'Teams']);
  i18n.setLanguage('en');
  for (const viText of requiredExactPhrases) {
    const enText = i18n.translate(viText);
    if (!invariantNames.has(viText)) {
      assert.notEqual(enText, viText, `Missing EN translation for: ${viText}`);
    }
    i18n.setLanguage('vi');
    assert.equal(i18n.translate(enText), viText, `Round-trip EN->VI mismatch for: ${viText}`);
    i18n.setLanguage('en');
  }

  // Regex rules parity check
  const ruleSamples = [
    [
      'Dữ kiện kiểm tra:\n- Máy in nối USB hay qua mạng?: Qua mạng\n- Chỉ máy bạn hay nhiều người không in được?: Chỉ máy tôi',
      'Diagnostic facts:\n- Is the printer connected via USB or network?: Over network\n- Is only your computer affected or multiple users?: Only my computer',
    ],
    [
      '- Kết quả bước observe: Đã thử, chưa đạt',
      '- Step observe result: Tried, did not resolve',
    ],
    [
      '- Bước observe: Đã thử, chưa đạt',
      '- Step observe: Tried, did not resolve',
    ],
    [
      'Kết nối: Qua mạng',
      'Connection: Over network',
    ],
    [
      'Chưa xác minh: Bảng điều khiển',
      'Unverified: Control panel',
    ],
  ];
  for (const [viSample, expectedEn] of ruleSamples) {
    i18n.setLanguage('en');
    assert.equal(i18n.translate(viSample), expectedEn);
    i18n.setLanguage('vi');
    assert.equal(i18n.translate(expectedEn), viSample);
  }

  console.log('Diagnostic UI, submission formatting, preview metadata separation, session reload, and i18n parity PASS');
})().catch((err) => {
  console.error(err);
  process.exitCode = 1;
});
