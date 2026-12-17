const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");

const button = {
  attributes: {},
  addEventListener(event, listener) {
    this.listener = listener;
  },
  setAttribute(name, value) {
    this.attributes[name] = value;
  },
  textContent: "",
  title: "",
};
const document = {
  body: {
    nodeType: 1,
    hasAttribute: () => false,
    querySelectorAll: () => [],
  },
  documentElement: {},
  createTreeWalker: () => ({ nextNode: () => null }),
  getElementById: () => button,
  title: "",
};
const storage = new Map();
const window = { dispatchEvent() {} };
const context = {
  document,
  Event: class {
    constructor(type) {
      this.type = type;
    }
  },
  localStorage: {
    getItem: (key) => storage.get(key) || null,
    setItem: (key, value) => storage.set(key, value),
  },
  MutationObserver: class {
    observe() {}
  },
  Node: { ELEMENT_NODE: 1, TEXT_NODE: 3 },
  NodeFilter: { SHOW_TEXT: 4 },
  window,
};
vm.runInNewContext(fs.readFileSync("app/static/i18n.js", "utf8"), context);

const i18n = window.helpdeskI18n;
assert.equal(i18n.locale(), "vi-VN");
assert.equal(i18n.translate("Đăng nhập"), "Đăng nhập");
assert.equal(i18n.translate("Chờ người gửi"), "Chờ người gửi");

i18n.setLanguage("en");
assert.equal(document.documentElement.lang, "en");
assert.equal(i18n.locale(), "en-US");
assert.equal(storage.get("helpdesk-language"), "en");
assert.equal(i18n.translate("Đăng nhập"), "Sign in");
assert.equal(i18n.translate("Comments & activity (4)"), "Comments & activity (4)");
assert.equal(i18n.translate("Trao đổi & xử lý (4)"), "Comments & activity (4)");
assert.equal(i18n.translate("Chờ người gửi"), "Awaiting requester");
assert.equal(i18n.translate("SLA · Quá hạn 3h 20p"), "SLA · Overdue by 3h 20m");
assert.equal(i18n.translate("Không tìm thấy ticket."), "Ticket not found.");
assert.equal(i18n.translate("Người dùng · Nhân viên"), "Người dùng · Requester");
assert.equal(i18n.translate("thinh · Chưa có email · Chưa có phòng ban"), "thinh · No email · No department");

const page = fs.readFileSync("app/static/index.html", "utf8");
i18n.setLanguage("en");
const staticText = [
  ...page.matchAll(/>([^<>]+)</g),
  ...page.matchAll(/(?:placeholder|aria-label|title|aria-description)="([^"]+)"/g),
].map((match) => match[1].replaceAll("&amp;", "&").trim())
  .filter((text) => /[\u00C0-\u024F\u1E00-\u1EFF]/.test(text));
const untranslated = staticText.filter((text) => i18n.translate(text) === text);
assert.deepEqual(untranslated, []);

const roundtripPairs = [
  ["1 ticket đã quá hạn SLA", "1 SLA-overdue ticket"],
  ["3 ticket đã quá hạn SLA", "3 SLA-overdue tickets"],
  ["1 ticket sắp hết hạn trong 2 giờ", "1 ticket due within 2 hours"],
  ["2 ticket sắp hết hạn trong 2 giờ", "2 tickets due within 2 hours"],
  [
    "1 ticket đã quá hạn SLA • 1 ticket sắp hết hạn trong 2 giờ",
    "1 SLA-overdue ticket • 1 ticket due within 2 hours",
  ],
  [
    "1 ticket đã quá hạn SLA • 2 ticket sắp hết hạn trong 2 giờ",
    "1 SLA-overdue ticket • 2 tickets due within 2 hours",
  ],
  [
    "4 ticket đã quá hạn SLA • 1 ticket sắp hết hạn trong 2 giờ",
    "4 SLA-overdue tickets • 1 ticket due within 2 hours",
  ],
  [
    "4 ticket đã quá hạn SLA • 2 ticket sắp hết hạn trong 2 giờ",
    "4 SLA-overdue tickets • 2 tickets due within 2 hours",
  ],
  ["0 bản ghi", "0 records"],
  ["1 bản ghi", "1 record"],
  ["5 bản ghi", "5 records"],
  ["1.5 giờ", "1.5 hours"],
  ["2 giờ", "2 hours"],
  [
    "Tự động gửi thông báo khi tạo ticket, chuyển cấp và cảnh báo định kỳ khi ticket sắp hết hạn (≤ 30 phút) hoặc quá hạn SLA.",
    "Automatically send notifications on ticket creation, escalation, and periodic alerts when tickets are due soon (≤ 30 minutes) or overdue.",
  ],
  ["Lịch sử phiên bản: VPN Guide", "Version history: VPN Guide"],
  ["Lịch sử (v3)", "History (v3)"],
  ["Chỉnh sửa: VPN Guide", "Edit: VPN Guide"],
  ["Tệp: vpn_guide.md", "File: vpn_guide.md"],
  ["Tác giả: admin", "Author: admin"],
  ["Duyệt bởi: lead", "Reviewed by: lead"],
  ["Thẻ: vpn, network", "Tags: vpn, network"],
  ["Thay đổi: Không có tóm tắt", "Changes: No summary"],
  ["Thay đổi: Bổ sung bước 3", "Changes: Bổ sung bước 3"],
  ["Bạn có chắc muốn khôi phục về phiên bản #2?", "Are you sure you want to restore version #2?"],
  ["Đã khôi phục về phiên bản #2.", "Restored to version #2."],
  ["Telegram Bot • Đích: -100123 • 10:00", "Telegram Bot • Target: -100123 • 10:00"],
  ["Họ tên thinh", "Full name thinh"],
  ["Phòng ban thinh", "Department thinh"],
  ["Điện thoại thinh", "Phone thinh"],
  ["Mật khẩu mới thinh", "New password thinh"],
  ["CỔNG HỖ TRỢ NỘI BỘ", "INTERNAL IT SUPPORT"],
  ["Đã giải quyết và đã đóng", "Resolved and closed"],
  ["Bỏ qua (không đủ điều kiện gửi)", "Skipped (no eligible recipient)"],
  ["Đang chờ gửi", "Pending delivery"],
  ["Ticket #12 — Giao việc (Email)", "Ticket #12 — Assignment (Email)"],
  ["Ticket #12 — Cảnh báo khẩn cấp P1", "Ticket #12 — P1 critical alert"],
  ["Ticket #12 — Nhắc tiếp nhận P1", "Ticket #12 — P1 acknowledgement reminder"],
  ["✓ Đã tiếp nhận", "✓ Acknowledge P1"],
  ["Xác nhận tiếp nhận P1", "P1 acknowledged"],
  ["Chờ IT xác nhận tiếp nhận P1", "Awaiting IT P1 acknowledgement"],
  ["✓ Đã tiếp nhận P1: agent", "✓ P1 acknowledged: agent"],
  ["Tiếp nhận lúc: 16:30", "Acknowledged at: 16:30"],
  ["Có bản sửa chờ duyệt", "Pending edit review"],
  ["✕ Từ chối bản sửa", "✕ Reject revision"],
  [
    "Tạo ticket ưu tiên P1 (gửi cảnh báo Telegram và email Admin theo cấu hình kênh); chưa có xác nhận nhân viên tiếp nhận.",
    "Create a P1 ticket (sends Telegram and Admin email alerts based on channel configuration); staff acknowledgement is not confirmed.",
  ],
];

for (const [vi, en] of roundtripPairs) {
  i18n.setLanguage("en");
  assert.equal(i18n.translate(vi), en, `VI->EN mismatch for ${vi}`);
  i18n.setLanguage("vi");
  assert.equal(i18n.translate(en), vi, `EN->VI mismatch for ${en}`);
}

i18n.setLanguage("vi");
assert.equal(document.documentElement.lang, "vi");
assert.equal(i18n.locale(), "vi-VN");
assert.equal(i18n.translate("Sign in"), "Đăng nhập");
assert.equal(i18n.translate("Awaiting requester"), "Chờ người gửi");
assert.equal(i18n.translate("SLA · Overdue by 3h 20m"), "SLA · Quá hạn 3h 20p");
assert.equal(i18n.translate("Ticket not found."), "Không tìm thấy ticket.");
assert.equal(i18n.translate("Người dùng · Requester"), "Người dùng · Nhân viên");
