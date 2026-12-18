const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const source = fs.readFileSync("app/static/app.js", "utf8");
const start = source.indexOf("const SLA_UI_SOON_WINDOW_MS");
const end = source.indexOf("const auditEventLabels", start);
assert(start >= 0 && end > start, "Expected SLA_UI_SOON_WINDOW_MS..auditEventLabels slice in app.js");

const fields = new Map();
const field = (id) => {
  if (!fields.has(id)) {
    const classes = new Set();
    const listeners = new Map();
    fields.set(id, {
      value: "",
      textContent: "",
      listeners,
      classList: {
        add: (...names) => names.forEach((n) => classes.add(n)),
        remove: (...names) => names.forEach((n) => classes.delete(n)),
        contains: (n) => classes.has(n),
        toggle(name, force = !classes.has(name)) {
          if (force) classes.add(name);
          else classes.delete(name);
          return force;
        },
      },
      addEventListener: (type, handler) => listeners.set(type, handler),
      replaceChildren() {},
    });
  }
  return fields.get(id);
};

const clearedTimers = [];
const context = {
  byId: field,
  state: { user: { role: "admin", username: "admin" } },
  helpdeskI18n: { translate: (text) => text },
  clearTimeout: (id) => clearedTimers.push(id),
};
context.window = context;
vm.createContext(context);
vm.runInContext(source.slice(start, end), context);

const now = Date.parse("2026-10-10T00:00:00Z");
const rows = [
  { id: 1, status: "new", assignee: null, sla_deadline: "2026-10-10T01:00:00Z" },
  { id: 2, status: "in_progress", assignee: "agent", sla_deadline: "2026-10-09T23:00:00Z" },
  { id: 3, status: "closed", assignee: "agent", sla_deadline: "2026-10-09T22:00:00Z" },
  { id: 4, status: "new", assignee: "other", sla_deadline: "invalid" },
  { id: 5, status: "resolved", assignee: null, sla_deadline: "2026-10-10T01:00:00Z" },
];
const ids = (mode) => Array.from(context.filterQueueTickets(rows, mode, "agent", now), (r) => r.id);
assert.deepEqual(ids("unassigned"), [1]);
assert.deepEqual(ids("mine"), [2]);
assert.deepEqual(ids("soon"), [1]);
assert.deepEqual(ids("overdue"), [2]);
assert.deepEqual(ids(""), [1, 2, 3, 4, 5]);
console.log("Queue filters passed: ownership, active status, SLA and invalid dates.");

// Verify updateSlaAlertBanner behavior across counts, roles, and invalid dates.
const banner = field("slaAlertBanner");
const detail = field("slaAlertDetail");
const overdueBtn = field("slaFilterOverdueBtn");
const soonBtn = field("slaFilterSoonBtn");

// 1. Zero active overdue/soon counts -> banner hidden.
context.updateSlaAlertBanner(
  [
    { id: 10, status: "resolved", sla_deadline: "2026-10-09T22:00:00Z" },
    { id: 11, status: "closed", sla_deadline: "2026-10-10T00:30:00Z" },
    { id: 12, status: "new", sla_deadline: "2026-10-10T04:00:00Z" },
    { id: 13, status: "new", sla_deadline: "invalid" },
    { id: 14, status: "new", sla_deadline: null },
  ],
  now,
);
assert.equal(banner.classList.contains("hidden"), true);

// 2. Overdue-only -> banner visible + .is-overdue, soonBtn hidden.
context.updateSlaAlertBanner(
  [{ id: 20, status: "in_progress", sla_deadline: "2026-10-09T23:30:00Z" }],
  now,
);
assert.equal(banner.classList.contains("hidden"), false);
assert.equal(banner.classList.contains("is-overdue"), true);
assert.equal(detail.textContent, "1 ticket đã quá hạn SLA");
assert.equal(overdueBtn.classList.contains("hidden"), false);
assert.equal(soonBtn.classList.contains("hidden"), true);

// 3. Soon-only (within 2h SLA_UI_SOON_WINDOW_MS) -> banner visible, not .is-overdue, overdueBtn hidden.
context.updateSlaAlertBanner(
  [
    { id: 21, status: "new", sla_deadline: "2026-10-10T02:00:00Z" },
    { id: 22, status: "new", sla_deadline: "2026-10-10T02:00:01Z" },
  ],
  now,
);
assert.equal(banner.classList.contains("hidden"), false);
assert.equal(banner.classList.contains("is-overdue"), false);
assert.equal(detail.textContent, "1 ticket sắp hết hạn trong 2 giờ");
assert.equal(overdueBtn.classList.contains("hidden"), true);
assert.equal(soonBtn.classList.contains("hidden"), false);

// 4. Mixed overdue + soon + invalid dates -> both buttons visible.
context.updateSlaAlertBanner(rows, now);
assert.equal(banner.classList.contains("hidden"), false);
assert.equal(banner.classList.contains("is-overdue"), true);
assert.equal(detail.textContent, "1 ticket đã quá hạn SLA • 1 ticket sắp hết hạn trong 2 giờ");
assert.equal(overdueBtn.classList.contains("hidden"), false);
assert.equal(soonBtn.classList.contains("hidden"), false);

// 5. User role or missing user -> banner always hidden.
context.state.user = { role: "user", username: "employee" };
context.updateSlaAlertBanner(rows, now);
assert.equal(banner.classList.contains("hidden"), true);
context.state.user = null;
context.updateSlaAlertBanner(rows, now);
assert.equal(banner.classList.contains("hidden"), true);
context.state.user = { role: "admin", username: "admin" };

// Exercise the actual loader with responses arriving out of order and SLA banner + filter clicks.
let renders = [];
let errors = [];
const requests = [];
const requestUrls = [];
Object.assign(context, {
  URLSearchParams,
  node: () => ({}),
  showEmpty: (...args) => errors.push(args),
  renderTickets: (tickets) => renders.push(tickets),
  api: (url) => {
    requestUrls.push(url);
    return new Promise((resolve) => requests.push(resolve));
  },
});
vm.runInContext(
  source.slice(source.indexOf("function hasTicketFilters()"), source.indexOf("function showEmpty(")),
  context,
);
const listenersStart = source.indexOf('byId("clearFiltersBtn").addEventListener(');
const listenersEnd = source.indexOf('byId("queueFilter").addEventListener(', listenersStart);
assert(listenersStart >= 0 && listenersEnd > listenersStart, "Expected SLA filter listener block in app.js");
vm.runInContext(`let searchTimer = 99;\n${source.slice(listenersStart, listenersEnd)}`, context);

(async () => {
  field("ticketSearch").value = "old";
  const old = context.loadTickets();
  field("ticketSearch").value = "new";
  const latest = context.loadTickets();
  requests[1]([{ id: 2 }]);
  await latest;
  requests[0]([{ id: 1 }]);
  await old;
  assert.equal(renders.length, 1);
  assert.equal(renders[0][0].id, 2);
  assert.equal(banner.classList.contains("hidden"), true);
  assert.equal(context.hasTicketFilters(), true);
  context.clearTicketFilters();
  assert.equal(context.hasTicketFilters(), false);
  field("fromDateFilter").value = "2026-10-11";
  field("toDateFilter").value = "2026-10-10";
  await context.loadTickets();
  assert.equal(requests.length, 2);
  assert.equal(errors[0][0], "Khoảng ngày chưa hợp lệ");

  // Reset dates and verify SLA banner updates from loadTickets() and SLA filter buttons clear stale filters.
  field("fromDateFilter").value = "";
  field("toDateFilter").value = "";
  const liveOverdue = { id: 101, status: "in_progress", assignee: "agent", sla_deadline: new Date(Date.now() - 30 * 60 * 1000).toISOString() };
  const liveSoon = { id: 102, status: "new", assignee: null, sla_deadline: new Date(Date.now() + 60 * 60 * 1000).toISOString() };
  const liveResolved = { id: 103, status: "resolved", assignee: "agent", sla_deadline: new Date(Date.now() - 60 * 60 * 1000).toISOString() };

  // Seed stale filters and focusedTicketId before clicking #slaFilterOverdueBtn.
  field("statusFilter").value = "resolved";
  field("ticketSearch").value = "printer";
  field("categoryFilter").value = "hardware";
  field("fromDateFilter").value = "2026-10-01";
  field("toDateFilter").value = "2026-10-05";
  context.state.focusedTicketId = 77;
  overdueBtn.listeners.get("click")();
  assert(clearedTimers.includes(99));
  assert.equal(context.state.focusedTicketId, null);
  assert.equal(field("statusFilter").value, "");
  assert.equal(field("ticketSearch").value, "");
  assert.equal(field("categoryFilter").value, "");
  assert.equal(field("fromDateFilter").value, "");
  assert.equal(field("toDateFilter").value, "");
  assert.equal(field("queueFilter").value, "overdue");
  assert.equal(requestUrls[requestUrls.length - 1], "/tickets?");
  requests[2]([liveOverdue, liveSoon, liveResolved]);
  await new Promise((resolve) => setImmediate(resolve));
  assert.equal(banner.classList.contains("hidden"), false);
  assert.equal(banner.classList.contains("is-overdue"), true);
  assert.deepEqual(renders[renders.length - 1].map((t) => t.id), [101]);

  // Seed stale filters before clicking #slaFilterSoonBtn.
  field("statusFilter").value = "new";
  field("ticketSearch").value = "vpn";
  context.state.focusedTicketId = 88;
  soonBtn.listeners.get("click")();
  assert.equal(context.state.focusedTicketId, null);
  assert.equal(field("statusFilter").value, "");
  assert.equal(field("ticketSearch").value, "");
  assert.equal(field("queueFilter").value, "soon");
  assert.equal(requestUrls[requestUrls.length - 1], "/tickets?");
  requests[3]([liveOverdue, liveSoon, liveResolved]);
  await new Promise((resolve) => setImmediate(resolve));
  assert.deepEqual(renders[renders.length - 1].map((t) => t.id), [102]);

  console.log("Queue loading passed: stale responses, reset, invalid date range, SLA banner and filter buttons.");
})().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
