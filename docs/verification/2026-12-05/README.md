# Hồ sơ kiểm thử E2E trình duyệt thật (Local) & Kiểm tra Read-Only Render Live — 05/12/2026 (`TD-03`)

Thư mục này lưu trọn bộ bằng chứng đóng hạng mục **`TD-03`** (kiểm thử End-to-End tự động trên trình duyệt thật qua Chrome DevTools Protocol đối với cả 3 vai trò `user`, `agent`, `admin`, kèm kiểm tra thực tế `401` session-expired UX và Nhật ký kiểm toán tài khoản của **`TD-04`**) và kiểm tra an toàn **chỉ đọc (strict read-only)** trên Render Live (`https://opsmind-helpdesk-a7ke.onrender.com`).

## 1. Kiểm thử E2E trình duyệt thật cục bộ (Isolated SQLite + `DEMO_MODE=true`)

- **Trình duyệt & giao thức:** Google Chrome (`chrome.exe`, `--headless=new --no-sandbox`, viewport `1440×900`) kết nối qua Chrome DevTools Protocol (`websockets`).
- **Máy chủ kiểm thử:** `uvicorn app.main:app` chạy trên `127.0.0.1` với CSDL SQLite cô lập trong thư mục tạm (`DEMO_MODE=true`, `ALLOW_DEMO_CREDENTIALS=true`, `EMAIL_PROVIDER=console`, `ENABLE_LLM_GENERATION=false`), tự dọn dẹp sau khi chạy.
- **Kết quả tổng hợp (`e2e-results.json`):**
  - **14/14 bước đạt (`PASS`)**, `147` phản hồi mạng được ghi nhận.
  - **`console_errors = 0`**, **`page_errors = 0`**, **`http_5xx = 0`**, **`unexpected_dialogs = 0`**.

| Bước | Vai trò | Kịch bản kiểm thử | Kết quả & Bằng chứng |
|---|---|---|---|
| **U1** | `user` | Đăng nhập `#loginForm` → kiểm tra `#workspaceView[data-role="user"]` & `#greeting` | `PASS` (`Xin chào, user`) |
| **U2** | `user` | Tra cứu RAG (`"Tôi không kết nối được VPN FortiClient"`) + luồng chẩn đoán máy in → chọn `unknown` → đạt `HANDOFF_PREVIEW` | `PASS` · [`01_user_dashboard_rag.png`](screenshots/01_user_dashboard_rag.png) |
| **U3** | `user` | Từ chối an toàn ngoài phạm vi (`"Hôm nay thời tiết thế nào?"`) → có thông báo ngoài phạm vi, không hiện nút handoff | `PASS` (`0` nút handoff) |
| **U4** | `user` | Ticket Handoff từ chat (`"Tôi cần xin cấp phần mềm ERP"`) → nhận `HD-0001` → đính kèm ảnh PNG tổng hợp (`sample_error.png`) & tệp UTF-8 (`sample_diag.txt`) → tải xuống HTTP `200` | `PASS` · [`02_user_ticket_handoff_attachment.png`](screenshots/02_user_ticket_handoff_attachment.png) |
| **U5** | `user` | Modal báo sự cố bảo mật khẩn cấp P1 (`#openEmergencyModalBtn`) → tạo `HD-0002` | `PASS` · [`03_user_emergency_p1_modal.png`](screenshots/03_user_emergency_p1_modal.png) |
| **U6** | `user` | Cập nhật hồ sơ (`#userProfileForm`, gồm email + xác nhận mật khẩu) & chuyển đổi ngôn ngữ `VI ↔ EN` (`document.documentElement.lang === "en"` → `"vi"`) | `PASS` (`My requests`) |
| **A1** | `agent` | Đăng xuất `user`, đăng nhập `agent`, lọc `#queueFilter = unassigned`, định vị `HD-0001` | `PASS` |
| **A2** | `agent` | Phân công cho `agent`, gửi phản hồi xử lý, chuyển trạng thái FSM `new → in_progress → resolved` (`Đã giải quyết`) | `PASS` · [`04_agent_queue_resolved.png`](screenshots/04_agent_queue_resolved.png) |
| **A3** | `agent` | Mở mục `Kho tri thức`, bấm `Xem hướng dẫn`, kiểm tra `#knowledgeReaderModal` hiển thị Markdown và đóng modal | `PASS` |
| **U7** | `user` | Đăng nhập lại `user`, gửi đánh giá CSAT `5/5` sao cho `HD-0001` (`Đã giải quyết`) | `PASS` · [`05_user_csat_rating.png`](screenshots/05_user_csat_rating.png) |
| **D1** | `admin` | Quản lý người dùng: tạo `e2e_staff`, đổi vai trò `user → agent`, khóa tài khoản (`is_active=false`); kiểm tra `#accountAuditLogList` hiển thị `account_created`, `role_changed`, `active_status_changed` | `PASS` · [`06_admin_users_audit_log.png`](screenshots/06_admin_users_audit_log.png) |
| **D2** | `admin` | Thu hồi `session_epoch` của `admin` trong SQLite cô lập, bấm `#refreshNotificationsBtn` → ghi nhận `HTTP 401`, **0 `window.alert`**, **0 `console.error`**, xóa `helpdesk-token`, hiển thị `#loginView` kèm thông báo hết hạn phiên rõ ràng | `PASS` · [`07_td04_session_expired_401.png`](screenshots/07_td04_session_expired_401.png) |
| **D3** | `admin` | Đăng nhập lại `admin`, tạo runbook Markdown tổng hợp ở trạng thái `pending_review`, bấm `✓ Duyệt & Xuất bản` → cập nhật thành `Đã xuất bản` | `PASS` · [`08_admin_kb_published.png`](screenshots/08_admin_kb_published.png) |
| **D4** | `admin` | Kiểm tra `#statTotal`, `#statSelfService`, `#statRating` ở `Tổng quan` và `#serviceStateLabel`, `#telegramStatusBadge`, `#emailStatusBadge`, `#notificationHistoryList` ở `Kênh thông báo` | `PASS` · [`09_admin_dashboard_notifications.png`](screenshots/09_admin_dashboard_notifications.png) |

## 2. Kiểm tra Read-Only trên Render Live (`https://opsmind-helpdesk-a7ke.onrender.com`)

- **Nguyên tắc không ghi dữ liệu vào Neon DB (Strict Zero-Write):**
  - Không gọi `POST /tickets`, `POST /admin/users`, `POST /tickets/*/attachments`, `POST /knowledge`, `POST /rag/feedback`.
  - **Chủ đích bỏ qua `POST /rag/ask` trên Render Live** vì `app/routers/rag.py:158` gọi `store.save_chat_exchange(...)` ghi bản ghi vào bảng `chat_sessions` / `chat_messages` trên Neon DB (toàn bộ luồng `POST /rag/ask` đã được kiểm thử đầy đủ trong E2E cục bộ ở Mục 1).
- **Kết quả quan sát thực tế (`render-readonly.json`):**
  - `GET /` → HTTP `200` (`734.91 ms`, `52,525` bytes, `Last-Modified: Thu, 03 Dec 2026 04:31:14 GMT`)
  - `GET /static/app.js` → HTTP `200` (`296.3 ms`, `108,608` bytes)
  - `GET /config` → HTTP `200` (`298.38 ms`, `{"demo_mode": false}`)
  - `GET /health` → HTTP `200` (`1047.14 ms`, `{"status": "ok", "service": "helpdesk-rag"}`)
  - `GET /openapi.json` → HTTP `200` (`664.31 ms`, `51` paths)
  - **Chrome Headless tải trang công khai `https://opsmind-helpdesk-a7ke.onrender.com/`:** tiêu đề `"Bàn hỗ trợ CNTT | Helpdesk RAG"`, `lang="vi"`, khối tài khoản demo ẩn đúng theo `demo_mode=false`, `console_errors=[]`, `page_errors=[]`, `http_5xx=[]`, `unexpected_dialogs=[]`.
  - **Kiểm tra có xác thực trên Render:** Đã bỏ qua một cách minh bạch (không đoán/thử mật khẩu) vì `/config` trả `demo_mode=false` và biến môi trường `OPSMIND_BENCHMARK_PASSWORD` chưa được cấp trong phiên chạy này. Baseline độ trễ `GET /tickets` trên Render trước khi sửa Issue #17 đã được đo độc lập ngày `04/12/2026` trong [`../2026-12-04/README.md`](../2026-12-04/README.md) (`p50 = 6,067.62 ms`).
  - **Đối chiếu độ trễ `GET /tickets` sau tối ưu Issue #17 trên Render:** Sẽ được đo lại **chỉ sau khi người dùng phê duyệt push lên `origin/main` và Render triển khai bản mới**.

## 3. Hướng dẫn tái lập (`TD-03`)

```powershell
# 1. Chạy bài test E2E trình duyệt thật tự động (tạo SQLite & ảnh chụp trong tmp_path, không làm bẩn repo)
.\.venv\Scripts\python.exe -m pytest tests/test_e2e_browser.py -v

# 2. Chạy script tái tạo đầy đủ hồ sơ kiểm thử cục bộ + manifest SHA-256
.\.venv\Scripts\python.exe -m scripts.e2e_browser_verify --mode local --output-dir docs/verification/2026-12-05

# 3. Chạy kiểm tra read-only trên Render Live (tùy chọn truyền OPSMIND_BENCHMARK_PASSWORD nếu muốn đo GET có xác thực)
.\.venv\Scripts\python.exe -m scripts.e2e_browser_verify --mode render --output-dir docs/verification/2026-12-05
```

## 4. Danh mục tệp bằng chứng

Khớp 1:1 với [`MANIFEST_SHA256.json`](MANIFEST_SHA256.json):

- [`README.md`](README.md) — báo cáo tổng hợp E2E trình duyệt thật cục bộ, kiểm tra read-only Render Live và lệnh tái lập.
- [`e2e-results.json`](e2e-results.json) — kết quả chi tiết 14 bước E2E và bộ đếm `console_errors`, `page_errors`, `http_5xx`, `unexpected_dialogs`.
- [`render-readonly.json`](render-readonly.json) — kết quả kiểm tra read-only trên `https://opsmind-helpdesk-a7ke.onrender.com`.
- [`screenshots/01_user_dashboard_rag.png`](screenshots/01_user_dashboard_rag.png)
- [`screenshots/02_user_ticket_handoff_attachment.png`](screenshots/02_user_ticket_handoff_attachment.png)
- [`screenshots/03_user_emergency_p1_modal.png`](screenshots/03_user_emergency_p1_modal.png)
- [`screenshots/04_agent_queue_resolved.png`](screenshots/04_agent_queue_resolved.png)
- [`screenshots/05_user_csat_rating.png`](screenshots/05_user_csat_rating.png)
- [`screenshots/06_admin_users_audit_log.png`](screenshots/06_admin_users_audit_log.png)
- [`screenshots/07_td04_session_expired_401.png`](screenshots/07_td04_session_expired_401.png)
- [`screenshots/08_admin_kb_published.png`](screenshots/08_admin_kb_published.png)
- [`screenshots/09_admin_dashboard_notifications.png`](screenshots/09_admin_dashboard_notifications.png)
- [`MANIFEST_SHA256.json`](MANIFEST_SHA256.json) — mã băm SHA-256 và dung lượng byte của toàn bộ tệp bằng chứng trong thư mục.
