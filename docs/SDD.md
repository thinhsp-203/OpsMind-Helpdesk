# Thiết kế phần mềm (SDD)

Phiên bản 1.2 — đồng bộ code ngày 31/10/2026 và bổ sung 6 sơ đồ thiết kế + từ điển 17 bảng CSDL khớp mã nguồn hiện hành (Mục 12). Tài liệu mô tả implementation hiện hành, không xác nhận deployment production hoặc kết quả kiểm thử. Lịch sử mô tả và các bản vá được giữ trong [snapshot SDD cũ](history/SDD_before_2026-10-31.md); các phát biểu trong snapshot có thể đã bị thay thế.

## 1. Phạm vi và ranh giới

OpsMind là ứng dụng FastAPI phục vụ đồng thời UI HTML/CSS/JavaScript và JSON API. Các router nằm trong `app/routers/`; nghiệp vụ lưu trữ tập trung trong `app/store.py`; xác thực/quyền trong `app/dependencies.py`; truy xuất trong `app/rag.py`; policy trợ lý trong `app/assistant_policy.py`. Đây là một ứng dụng triển khai chung, chưa có ranh giới microservice.

```mermaid
flowchart TD
  UI["Browser UI"] --> API["FastAPI routers"]
  API --> Auth["Auth và RBAC"]
  API --> Policy["Assistant policy và BM25"]
  API --> Store["Store và transaction"]
  Store --> DB["PostgreSQL hoặc SQLite"]
  Store --> Files["Attachment filesystem"]
  DB --> Workers["Email và Telegram outbox workers"]
  Workers --> Providers["Email provider và Telegram"]
```

Không có vector database. BM25, synonym map và relevance score là cơ chế retrieval, không phải xác suất câu trả lời đúng. Cấu hình LLM tùy chọn nằm trong `app/config.py`/`app/rag.py`; có API key có thể tự bật generation nếu không đặt `ENABLE_LLM_GENERATION`. Deployment cần cấu hình tường minh, không suy từ tên RAG rằng LLM đã được sử dụng.

## 2. Cấu hình và triển khai

- `DATABASE_URL` không rỗng chọn PostgreSQL; rỗng chọn SQLite qua `HELPDESK_DB_PATH`. Không tự chuyển sang SQLite khi PostgreSQL lỗi và không tự migration dữ liệu giữa hai backend.
- `HELPDESK_STORAGE_PATH` là gốc lưu attachment. Metadata attachment nằm trong DB; filesystem và DB không có transaction phân tán.
- Docker chạy UID/GID 10001, Uvicorn bind `0.0.0.0`, port `${PORT:-8000}`. Docker healthcheck hiện gọi port 8000; khi dùng port khác phải đối chiếu probe của nền tảng.
- Docker Compose có PostgreSQL 16, Mailpit và app. Chỉ có hai named volume: `postgres-data` và `helpdesk-runtime`; không có volume KB riêng. App publish tại `127.0.0.1:8000`.
- `render.yaml` là Blueprint đề xuất: web Docker Starter, Singapore, một instance, disk 1 GB mount `/app/runtime`, DB SQLite fallback trên disk, `DATABASE_URL` nhập riêng cho Neon/PostgreSQL. Blueprint tự sinh secret và bootstrap password; tắt demo, TTL JWT 120 phút.
- Blueprint không chứng minh cấu hình live. UID quyền ghi disk, durability qua redeploy, restore backup, PostgreSQL runtime và thông tin mail phải được nghiệm thu riêng. Không có HA, object storage, backup automation hoặc migration tổng quát được mô tả là đã hoàn tất.

## 3. Xác thực và phiên

User có ba role `user`, `agent`, `admin`. JWT được kiểm hạn, role, active, `pwd_at` và `session_epoch` với dữ liệu DB. Epoch đổi cùng transaction khi đổi/reset password, thay role/active; logout thu hồi có điều kiện theo epoch gửi lên. Không có refresh token, per-device session hoặc hủy request đã qua auth.

Non-demo bắt buộc `SECRET_KEY` có ít nhất 32 ký tự, không rỗng/toàn khoảng trắng và không thuộc danh sách key mẫu yếu. Thiếu key làm startup thất bại. Chỉ demo được tự sinh key khi thiếu. Key production phải được giữ ổn định qua restart và giữa worker vì dùng cho JWT và HMAC token email.

Mật khẩu tối thiểu 12 ký tự theo policy và ngoại lệ demo tường minh; PBKDF2-HMAC-SHA256 với salt. Bootstrap admin và credential mẫu được kiểm riêng trong store. Rate limit lưu DB; đây không phải bảo đảm chống mọi tải độc hại.

## 4. Thực thi và health

Endpoint đồng bộ chạy trong threadpool FastAPI. Async KB upload offload xác thực và DB persistence. `/health` GET/HEAD kiểm DB bằng `SELECT 1` qua `run_in_threadpool`: thành công trả 200, lỗi `store.DatabaseError` trả 503 chung. `/config` không I/O và trả cờ demo. DB chậm vẫn làm chính health request chờ; offload không tạo timeout DB hoặc tăng capacity threadpool.

Worker email, notification và cleanup rate limit chạy trong lifespan mỗi process; thao tác đồng bộ được offload. Đây là worker trong process, không phải service worker Render riêng. Threadpool dùng chung, chưa có kết quả tải chứng minh throughput.

## 5. Trợ lý, retrieval và tri thức

Nguồn retrieval production là `knowledge_documents` có trạng thái `published` trong DB. File Markdown đóng gói chỉ là nguồn seed; loader không đọc filesystem để cứu khi DB rỗng/lỗi. Override `KNOWLEDGE_DIR` trong Python chỉ phục vụ fixture/offline evaluation.

Mỗi retrieval đọc snapshot published hiện hành. Cache chunk/tokenization theo nội dung đầy đủ, tối đa một snapshot/process; archive/edit/publish đổi khóa. Request đã đọc snapshot trước mutation có thể hoàn tất với dữ liệu cũ. Lỗi kho tri thức trả 503, không dùng cache cũ thay DB lỗi.

Policy trợ lý có phạm vi đầu tiên là mạng dây và máy in Offline. Incident context được lưu theo session, có revision để phát hiện cập nhật cạnh tranh. Đổi sự cố cần xác nhận; attempted, resolved và useful feedback là ba tín hiệu khác nhau. Chỉ bước thuộc catalogue approved, đúng dữ kiện và role mới được hướng dẫn. Catalogue thật `data/assistant_runbooks.json` hiện rỗng; không được coi published KB là phê duyệt bước trợ lý.

Nhánh policy có thể trả câu hỏi hoặc bàn giao trước retrieval. Retrieval có matches nhưng chưa qua catalogue bị chuyển sang `IN_SCOPE_NO_SOURCE`, không phát lại thủ tục không được duyệt. Khi policy áp dụng, response xóa nguồn/matches retrieval và dùng `incident_triage`: printer → hardware, network → network, còn lại general; priority tạm thời medium. Không dùng danh mục BitLocker hoặc ưu tiên heuristic của nguồn bị bác bỏ. Nhánh retrieval không qua policy cần được phân biệt khi mô tả triage.

Chi tiết trạng thái và tiêu chí: [ASSISTANT_SPEC_V1.md](ASSISTANT_SPEC_V1.md). Bằng chứng và giới hạn: [ASSISTANT_DIAGNOSTICS.md](ASSISTANT_DIAGNOSTICS.md).

## 6. Ticket, SLA và idempotency

User chỉ xem ticket của mình; staff xử lý theo RBAC. Trạng thái gồm new, in_progress, pending_waiting_user, resolved, closed, escalated; ma trận chuyển trạng thái và quyền cụ thể trong schemas/store/router. Không xem một sơ đồ happy-path là toàn bộ FSM. SLA dùng giờ lịch: low 48, medium 24, high 8, urgent 2; không tự tạo cảnh báo quá hạn.

Các writer trạng thái, assignment, comment, edit, archive và CSAT dùng transaction/lock thích hợp. SQLite dùng BEGIN IMMEDIATE, PostgreSQL khóa row. `expected_status` phát hiện status khác snapshot; không phải revision cho mọi field và không phát hiện A→B→A. Assignment bị chặn khi resolved/closed; rating chỉ một lần theo owner và completed state. Audit cùng transaction.

`POST /tickets` nhận `request_key` tùy chọn 16–64 ký tự. Khóa theo `(requester, request_key)`; payload được ghi bất biến, replay cùng payload trả ticket cũ, khác payload trả 409. Claim, ticket, audit và outbox cùng transaction. Không gửi key thì không có bảo đảm chống tạo trùng theo request.

`GET /ticket-requests/{request_key}` chỉ tra cứu cho chính người gửi. UI assistant giữ key và lookup trước khi retry mất response; chỉ 404 mới tạo lại. Đây là idempotency tạo ticket, khác at-least-once delivery của notification. Biên nhận ticket không xác nhận IT đã đọc hoặc nhận việc.

## 7. KB authoring và version

List/get/reindex/delete dùng DB. Tài liệu có draft, pending_review, approved, published, archived theo quyền router/store; user chỉ xem published. Admin kiểm duyệt; Agent gửi duyệt theo policy. Multipart import chuẩn UTF-8/H1, tối đa 256 KiB và JSON editor đều ghi document + version trong cùng transaction. Không ghi file Markdown runtime.

Update/review/restore khóa document, tăng version sau khóa; unique `(document_id, version_number)` bảo vệ trùng. Partial updates được serialize, không có optimistic revision cho KB. Builtin bị chặn xóa theo policy. Lỗi mất response sau commit không chứng minh write thất bại; cần đối chiếu slug/version trước retry.

## 8. Thông báo và email

```mermaid
sequenceDiagram
  participant API
  participant DB
  participant Worker
  participant Provider
  API->>DB: Ticket + audit + outbox trong transaction
  DB-->>API: Commit
  API-->>API: Wake worker, trả ticket
  Worker->>DB: Claim job với lease/token
  Worker->>Provider: Gửi ngoài transaction DB
  Provider-->>Worker: Accepted hoặc lỗi
  Worker->>DB: Ack có fencing token
```

Ticket mới và chuyển cấp hợp lệ tạo một delivery Telegram/event. Không có email ticket, tự tăng priority hay SLA alert. Schema còn chấp nhận giá trị Discord lịch sử nhưng enqueue/claim hiện chỉ Telegram. Provider accepted không phải delivered-to-reader hoặc IT acknowledgment.

Notification claim dùng lease 120s, tối đa 3 lần mỗi chu kỳ, retry sau 5s/10s, poll 5s và batch tối đa 10. Admin có API retry trạng thái cho phép. Crash sau send trước DB ack có thể gửi trùng: at-least-once, không exactly-once.

Credential email có queue `email_deliveries` riêng. Tạo user/invitation hoặc forgot-password ghi job và hash token trong transaction. Raw token derive HMAC-SHA256 từ secret, UUID job, kind, username, epoch; không lưu raw token/body/password. Trước gửi kiểm active/email/epoch/token expiry và config fingerprint. Claim/lease/retry tương tự, provider accepted hoặc demo mocked là terminal. Không gia hạn TTL khi retry.

Reset token được kiểm/consume cùng transaction cập nhật password, epoch và thu hồi token còn lại; token một lần, TTL 15 phút. Thay email/active/password thu hồi link theo policy; không thể recall email đã in-flight. Diagnostics mail test là one-shot. Cấu hình provider rỗng có auto-detection, không chứng minh mail thật hoạt động.

## 9. Mô hình dữ liệu

Tên bảng/cột dưới đây là tên implementation. Schema và migration tương thích nằm trong `store.initialize_store`, `notification_outbox.initialize`, `email_outbox.initialize`.

| Bảng | Khóa và liên kết chính |
|---|---|
| users | username PK; password_hash, role, active, password_changed_at, session_epoch |
| tickets | id PK; requester/assignee → users; trạng thái, SLA, timestamps, rating |
| comments / audit_logs | ticket_id → tickets; author/actor → users |
| ticket_attachments | id PK; ticket_id; stored_name, content_type, size_bytes; bytes trên disk |
| chat_sessions / chat_messages | session id; user_id → users; messages.session_id → sessions |
| assistant_incidents | session_id PK/FK → chat_sessions; context JSON dạng text, gồm revision |
| ticket_requests | PK requester + request_key; ticket_id → tickets |
| ticket_request_payloads | PK/FK requester + request_key → ticket_requests; payload bất biến |
| knowledge_documents | id PK; slug unique; content, status, author, reviewer, is_builtin |
| knowledge_versions | document_id → knowledge_documents; version_number, change_summary, author |
| password_reset_tokens | username → users; token_hash unique, expires_at, used (0/1), created_at |
| rate_limit_attempts | id PK; key, attempt_time |
| account_audit_logs | id PK; actor, target_user, action, details, timestamp |
| notification_outbox | event/ticket/channel, snapshot, state, attempts, lease, target fingerprint |
| email_deliveries | user/recipient/kind, token hash, state, attempts, lease, config fingerprint |

ERD rút gọn cho dữ liệu trợ lý và KB; các field không liệt kê không có nghĩa là không tồn tại:

```mermaid
erDiagram
  USERS ||--o{ TICKETS : requests
  USERS ||--o{ CHAT_SESSIONS : owns
  CHAT_SESSIONS ||--o{ CHAT_MESSAGES : contains
  CHAT_SESSIONS ||--o| ASSISTANT_INCIDENTS : persists
  USERS ||--o{ TICKET_REQUESTS : scopes
  TICKETS o|--o{ TICKET_REQUESTS : resolves
  TICKET_REQUESTS ||--o| TICKET_REQUEST_PAYLOADS : records
  KNOWLEDGE_DOCUMENTS ||--o{ KNOWLEDGE_VERSIONS : versions
```

## 10. API và giới hạn kiểm chứng

API contract đầy đủ lấy từ router và OpenAPI ứng dụng (`/openapi.json`). Các nhóm chính: `/auth`, `/tickets`, `/ticket-requests`, `/knowledge`, `/rag`, `/analytics`, `/admin`, `/health`, `/config`. Không duy trì một bảng endpoint rút gọn như thể đó là toàn bộ hợp đồng.

Attachment chỉ PNG/JPG/TXT/LOG tối đa 10 MiB, download có xác thực và nosniff; chưa có antivirus/quota tổng/retention automation. Chưa giải quyết mọi race last-active-admin, bootstrap đồng thời hoặc atomicity file/DB. Không có bằng chứng production HA, throughput, backup restore hay nghiệm thu độc lập chỉ từ việc unit test pass.

## 11. Quyết định ngày 31/10/2026

Người dùng đã chốt: SDD là mô tả implementation hiện hành; lịch sử tách riêng; non-demo thiếu secret phải fail startup; health giữ DB check nhưng offload khỏi event loop. Không thay kiến trúc triển khai hoặc tự deploy Render. Không thêm ADR cho thay đổi nhỏ dễ đảo ngược; không tạo glossary khi chưa có thuật ngữ nghiệp vụ mới cần thống nhất.

---

## 12. Bộ sơ đồ thiết kế chi tiết & Từ điển 17 bảng CSDL (04/12/2026 — TC2.1, cập nhật đồng bộ)

Đối chiếu trực tiếp mã nguồn hiện hành: `app/store.py` (15 bảng), `app/email_outbox.py` (1 bảng), `app/notification_outbox.py` (1 bảng), `app/routers/*.py`, `Dockerfile`, `docker-compose.yml`, `render.yaml`.

### 12.1. Sơ đồ Ngữ cảnh Hệ thống (System Context)

```mermaid
flowchart LR
  User["Nhân viên nội bộ (End-User)"] -->|"Tra cứu sự cố, tạo/theo dõi ticket, CSAT"| OpsMind["OpsMind Helpdesk\n(FastAPI Web UI + JSON API)"]
  Agent["Kỹ thuật viên CNTT (Agent)"] -->|"Xử lý hàng đợi SLA, phản hồi, soạn runbook"| OpsMind
  Admin["Quản trị viên (Admin)"] -->|"Quản trị user, duyệt KB, xem analytics & outbox"| OpsMind

  OpsMind -->|"SQL (psycopg_pool / SQLite)"| DB["PostgreSQL (Neon) hoặc SQLite"]
  OpsMind -->|"Lưu tệp đính kèm <= 10 MiB"| FS["Attachment Filesystem\n(HELPDESK_STORAGE_PATH)"]
  OpsMind -->|"HTTPS 443 (Resend / Brevo / Webhook / SMTP)"| Email["Dịch vụ gửi Email\n(Email Outbox Worker)"]
  OpsMind -->|"HTTPS 443 (api.telegram.org, chống SSRF)"| TG["Telegram Bot API\n(Notification Outbox Worker)"]
  OpsMind -.->|"Tùy chọn nếu bật ENABLE_LLM_GENERATION"| LLM["Nhà cung cấp LLM\n(OpenAI / Groq / Gemini — Fallback tĩnh)"]
```

### 12.2. Sơ đồ Thành phần Kiến trúc (Component Diagram)

```mermaid
flowchart TD
  subgraph Client["Trình duyệt Web (app/static/)"]
    HTML["index.html + styles.css + assistant.css"]
    APPJS["app.js + i18n.js"]
    MODS["modules/: knowledge.js, notifications.js, admin.js, markdown.js"]
    HTML --> APPJS --> MODS
  end

  subgraph FastAPI["Ứng dụng FastAPI (app/main.py)"]
    R_AUTH["routers/auth.py (/auth/*)"]
    R_TKT["routers/tickets.py (/tickets*, /staff, /ticket-requests/*)"]
    R_KB["routers/knowledge.py (/knowledge/*)"]
    R_RAG["routers/rag.py (/rag/*)"]
    R_ADM["routers/admin.py (/admin/*)"]
    R_ANA["routers/analytics.py (/analytics/*)"]
    DEPS["dependencies.py (JWT + session_epoch + RBAC)"]
    SCHEMAS["schemas.py (Pydantic v2 Validation)"]
  end

  subgraph Core["Tầng Nghiệp vụ & Truy xuất"]
    POLICY["assistant_policy.py (FSM chẩn đoán fail-closed)"]
    RAG["rag.py (BM25 + Synonym/OOS + LLM fallback)"]
    STORE["store.py (Transaction, FSM Ticket, RBAC, Audit)"]
    PG["postgres.py (psycopg_pool min=1 max=4)"]
    EOUT["email_outbox.py + email_sender.py"]
    NOUT["notification_outbox.py + notifications.py"]
  end

  subgraph Storage["Dữ liệu & Tài nguyên tĩnh"]
    DB["PostgreSQL / SQLite (17 bảng)"]
    KB_FILES["data/knowledge/*.md (30 runbook)\ndata/rag_dictionary.json\ndata/assistant_runbooks.json"]
    ATT["HELPDESK_STORAGE_PATH (Attachment files)"]
  end

  Client -->|"HTTP/HTTPS JSON + Bearer JWT"| FastAPI
  R_AUTH & R_TKT & R_KB & R_RAG & R_ADM & R_ANA --> DEPS
  R_AUTH & R_TKT & R_KB & R_RAG & R_ADM & R_ANA --> SCHEMAS
  R_RAG --> POLICY & RAG
  R_AUTH & R_TKT & R_KB & R_ADM & R_ANA --> STORE
  POLICY --> KB_FILES
  RAG --> STORE & KB_FILES
  STORE --> PG --> DB
  STORE --> ATT
  STORE --> EOUT & NOUT
  EOUT & NOUT --> DB
```

### 12.3. Sơ đồ ERD Đầy đủ (17 bảng CSDL)

```mermaid
erDiagram
  users ||--o{ tickets : "requester / assignee"
  users ||--o{ comments : "author"
  users ||--o{ audit_logs : "actor"
  users ||--o{ ticket_attachments : "uploaded_by"
  users ||--o{ ticket_requests : "requester"
  users ||--o{ chat_sessions : "user_id"
  users ||--o{ password_reset_tokens : "username"
  users ||--o{ email_deliveries : "username"

  tickets ||--o{ comments : "ticket_id"
  tickets ||--o{ audit_logs : "ticket_id"
  tickets ||--o{ ticket_attachments : "ticket_id"
  tickets ||--o{ ticket_requests : "ticket_id"
  tickets ||--o{ notification_outbox : "ticket_id"

  ticket_requests ||--o| ticket_request_payloads : "(requester, request_key)"
  chat_sessions ||--o{ chat_messages : "session_id"
  chat_sessions ||--o| assistant_incidents : "session_id"
  knowledge_documents ||--o{ knowledge_versions : "document_id"

  users {
    TEXT username PK
    TEXT password_hash
    TEXT role "user|agent|admin"
    TEXT email
    INTEGER is_active
    TEXT password_changed_at
    TEXT session_epoch
    INTEGER force_password_change
  }
  tickets {
    INTEGER id PK
    TEXT title
    TEXT category
    TEXT priority "low|medium|high|urgent"
    TEXT requester FK
    TEXT assignee FK
    TEXT status "6 trang thai FSM"
    TEXT sla_deadline
    TEXT archived_at
  }
  ticket_requests {
    TEXT requester PK
    TEXT request_key PK
    INTEGER ticket_id FK
  }
  ticket_request_payloads {
    TEXT requester PK
    TEXT request_key PK
    TEXT payload
  }
  comments {
    INTEGER id PK
    INTEGER ticket_id FK
    TEXT author FK
    TEXT comment
  }
  audit_logs {
    INTEGER id PK
    INTEGER ticket_id FK
    TEXT actor FK
    TEXT event
    TEXT from_status
    TEXT to_status
  }
  ticket_attachments {
    TEXT id PK
    INTEGER ticket_id FK
    TEXT stored_name UK
    TEXT content_type
    INTEGER size_bytes
  }
  chat_sessions {
    TEXT id PK
    TEXT user_id FK
  }
  assistant_incidents {
    TEXT session_id PK
    TEXT context
  }
  chat_messages {
    INTEGER id PK
    TEXT session_id FK
    TEXT role "user|assistant"
    TEXT sources
    TEXT feedback "up|down|NULL"
  }
  knowledge_documents {
    INTEGER id PK
    TEXT slug UK
    TEXT category
    TEXT status "draft|pending_review|approved|published|archived"
    TEXT reviewer
    INTEGER is_builtin
  }
  knowledge_versions {
    INTEGER id PK
    INTEGER document_id FK
    INTEGER version_number
    TEXT author
  }
  password_reset_tokens {
    INTEGER id PK
    TEXT username FK
    TEXT token_hash UK
    TEXT expires_at
    INTEGER used
  }
  email_deliveries {
    TEXT id PK
    TEXT username FK
    TEXT kind "reset|invitation"
    TEXT session_epoch
    TEXT status
  }
  notification_outbox {
    TEXT id PK
    TEXT event_id
    INTEGER ticket_id FK
    TEXT event_type "created|escalated|sla_due_soon|sla_overdue"
    TEXT channel "telegram|discord"
    TEXT status
  }
  rate_limit_attempts {
    INTEGER id PK
    TEXT key
    REAL attempt_time
  }
  account_audit_logs {
    INTEGER id PK
    TEXT actor
    TEXT target_user
    TEXT action
    TEXT details
    TEXT timestamp
  }
```

### 12.4. Sơ đồ Tuần tự (Sequence) — RAG / Policy / Handoff & Đặt lại Mật khẩu (`session_epoch`)

```mermaid
sequenceDiagram
  actor U as Nhân viên (Browser UI)
  participant API as FastAPI (routers/rag.py)
  participant Auth as dependencies.py
  participant Pol as assistant_policy.py
  participant RAG as rag.py (BM25 + LLM)
  participant DB as store.py / DB
  participant NOut as notification_outbox.py

  U->>API: POST /rag/ask (Bearer JWT, question, session_id)
  API->>Auth: get_current_user() -> kiểm tra JWT + session_epoch
  Auth->>DB: get_user_credentials(username)
  DB-->>Auth: User hợp lệ
  API->>Pol: diagnose(question, action, answers, step_results, role)
  alt Thuộc phiên chẩn đoán Policy (mạng dây / máy in)
    Pol->>Pol: Kiểm tra data/assistant_runbooks.json (status == "approved")
    Pol-->>API: CLARIFY / GUIDE / HANDOFF_PREVIEW (fail-closed nếu chưa duyệt)
  else Tra cứu RAG chuẩn
    API->>RAG: retrieve_relevant_context(question, top_k=3)
    RAG->>DB: list_knowledge_documents(status="published")
    DB-->>RAG: 30 runbook đã xuất bản
    RAG-->>API: answer, sources, has_sources, triage_suggestion
  end
  API->>DB: Lưu chat_messages + assistant_incidents
  API-->>U: JSON response (answer, sources, handoff_preview)

  opt Người dùng bấm "Gửi phiếu cho IT" (Idempotent Handoff)
    U->>API: POST /tickets (request_key)
    API->>DB: Tạo ticket + SLA + audit_logs + ticket_requests
    API->>NOut: enqueue(ticket, event_type="created") trong cùng transaction
    API-->>U: 201 Created (TicketResponse)
  end
```

```mermaid
sequenceDiagram
  actor U as Người dùng / Admin
  participant AuthR as routers/auth.py
  participant Store as store.py
  participant EOut as email_outbox.py
  participant Mail as Resend / Brevo HTTPS

  U->>AuthR: POST /auth/forgot-password
  AuthR->>Store: Kiểm tra rate_limit_attempts (cửa sổ 15 phút)
  AuthR->>EOut: request_password_email(username, "reset")
  EOut->>Store: Hủy link cũ + ghi password_reset_tokens (SHA-256) + email_deliveries
  AuthR-->>U: 200 OK (Uniform Success Message — chống User Enumeration)
  EOut->>Mail: Worker gửi link #reset-token=... qua HTTPS 443

  U->>AuthR: POST /auth/reset-password (token, new_password >= 12 ký tự)
  AuthR->>Store: Xác thực token_hash + expires_at + used=0
  Store->>Store: _set_user_password(): PBKDF2-SHA256 (180k) + đổi session_epoch
  Store-->>AuthR: Commit nguyên tử
  AuthR-->>U: 200 OK (Mọi JWT cũ lập tức nhận HTTP 401)
```

### 12.5. Sơ đồ Trạng thái Vòng đời Ticket (FSM khớp `app/store.py#L35-L42`)

```mermaid
stateDiagram-v2
  [*] --> new : Tạo ticket (POST /tickets)
  new --> in_progress : Agent/Admin tiếp nhận
  in_progress --> pending_waiting_user : Chờ phản hồi nhân viên
  pending_waiting_user --> in_progress : Nhân viên phản hồi
  in_progress --> escalated : Chuyển cấp (enqueue Telegram outbox)
  escalated --> in_progress : Tiếp nhận lại
  in_progress --> resolved : Đã giải quyết (mở CSAT 1-5)
  resolved --> in_progress : Mở lại
  resolved --> closed : Đóng ticket (chỉ đọc)
  closed --> [*]
```

### 12.6. Sơ đồ Triển khai (Deployment Diagram — Render Free/Ohio + Neon + GitHub Actions)

```mermaid
flowchart TB
  Browser["Browser (HTTPS)"] --> Proxy["Cloudflare / Render Proxy\nopsmind-helpdesk-a7ke.onrender.com"]
  subgraph Render["Render Web Service — Free / Ohio (srv-db4a69h42hec73al2a1g)"]
    Docker["Docker Container (UID/GID 10001)\nPython 3.11 + Uvicorn 0.0.0.0:$PORT"]
    Pool["psycopg_pool (min=1, max=4, prepare_threshold=None)"]
    Storage["HELPDESK_STORAGE_PATH"]
    Docker --> Pool & Storage
  end
  Proxy --> Docker
  Pool -->|"TLS + SCRAM-SHA-256"| Neon["Neon Serverless PostgreSQL (sslmode=require)"]
  Docker -->|"HTTPS 443 (Email Outbox)"| MailAPI["Brevo / Resend HTTPS API"]
  Docker -->|"HTTPS 443 (Notification Outbox)"| TG["Telegram Bot API"]
```

### 12.7. Từ điển dữ liệu tổng hợp (17 bảng CSDL)

| STT | Tên bảng | Tệp định nghĩa | Khóa chính | Vai trò & Ràng buộc chính |
|---:|---|---|---|---|
| 1 | `users` | `app/store.py` | `username` | Tài khoản `user`/`agent`/`admin`, PBKDF2-SHA256 (`180,000` vòng, `≥ 12` ký tự), `session_epoch`, `password_changed_at`, `force_password_change`. |
| 2 | `tickets` | `app/store.py` | `id` | Sự cố CNTT, ưu tiên `low`/`medium`/`high`/`urgent` (48h/24h/8h/2h), 6 trạng thái FSM, `sla_deadline`, `p1_acknowledged_by`, `p1_acknowledged_at`, `archived_at`. |
| 3 | `ticket_requests` | `app/store.py` | `(requester, request_key)` | Khóa idempotency chống tạo ticket trùng khi mạng lỗi/bấm lặp. |
| 4 | `ticket_request_payloads` | `app/store.py` | `(requester, request_key)` | Lưu payload bất biến đối chiếu idempotency (khác payload → HTTP 409). |
| 5 | `comments` | `app/store.py` | `id` | Trao đổi 2 chiều trên ticket (`ON DELETE CASCADE`). |
| 6 | `audit_logs` | `app/store.py` | `id` | Nhật ký kiểm toán thay đổi trạng thái/phân công/CSAT của ticket. |
| 7 | `ticket_attachments` | `app/store.py` | `id` (UUID) | Metadata tệp đính kèm (`stored_name` unique, `size_bytes ≤ 10 MiB`). |
| 8 | `chat_sessions` | `app/store.py` | `id` (UUID) | Phiên hội thoại trợ lý gắn với `user_id`. |
| 9 | `assistant_incidents` | `app/store.py` | `session_id` | Ngữ cảnh JSON chẩn đoán đa lượt Policy FSM có `revision`. |
| 10 | `chat_messages` | `app/store.py` | `id` | Tin nhắn `user`/`assistant`, nguồn trích dẫn JSON, feedback `up`/`down`. |
| 11 | `knowledge_documents` | `app/store.py` | `id` (`slug` UK) | Kho tri thức (30 runbook built-in + custom), 5 trạng thái kiểm duyệt. |
| 12 | `knowledge_versions` | `app/store.py` | `id` | Lịch sử phiên bản KB cho phép khôi phục (`restore/{version_number}`). |
| 13 | `password_reset_tokens` | `app/store.py` | `id` (`token_hash` UK) | Mã băm SHA-256 token khôi phục dùng một lần, TTL 15 phút. |
| 14 | `rate_limit_attempts` | `app/store.py` | `id` | Lưu mốc giới hạn tốc độ trượt (sliding window) bền vững trong DB. |
| 15 | `email_deliveries` | `app/email_outbox.py` | `id` | Hàng đợi Outbox email `reset`/`invitation`, có lease, retry, `fingerprint`. |
| 16 | `notification_outbox` | `app/notification_outbox.py` | `id` (`event_id, channel, recipient` UK) | Hàng đợi Outbox đa kênh (`telegram`/`email`), tách biệt khỏi `email_deliveries`: `created`, `escalated`, `sla_due_soon`, `sla_overdue`, `assigned` (email giao việc), `p1_critical` (Telegram 🚨 + email Admin), `p1_ack_reminder` (nhắc P1 chưa tiếp nhận sau 15 phút); lưu `recipient` là username (không lưu địa chỉ email/mô tả ticket), hỗ trợ trạng thái `skipped`. |
| 17 | `account_audit_logs` | `app/store.py` | `id` | Nhật ký kiểm toán tài khoản (tạo/cập nhật/khóa/reset mật khẩu/ẩn danh khi xóa user; không gắn FK để giữ lịch sử sau xóa). |
