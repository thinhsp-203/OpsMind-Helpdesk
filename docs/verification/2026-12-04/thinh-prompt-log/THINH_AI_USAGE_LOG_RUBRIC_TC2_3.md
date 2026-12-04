# Nhật Ký Sử Dụng AI & Prompt — Nguyễn Tấn Thịnh (Chuẩn Rubric TC2.3 Mức 5)

- **Sinh viên thực hiện:** Nguyễn Tấn Thịnh (`MSSV: 24TX810029`, GitHub: `thinhsp-203`)
- **Đề tài:** OpsMind Helpdesk — Hệ thống Helpdesk hỗ trợ xử lý sự cố CNTT sử dụng RAG
- **Kho mã nguồn:** `https://github.com/thinhsp-203/OpsMind-Helpdesk` (đối chiếu `origin/main` đến commit `166c569`, ngày `04/12/2026`)
- **Chuẩn đối chiếu:** *Rubric Chấm Điểm Đồ Án Môn Học CNPM v2* (`Khoa CNTT – Ngành CNPM, HCMUTE`), tiêu chí **TC2.3 (5 điểm)**, **Mục 6 (Xác định đạo văn)** và quy tắc chặn **G3 / G4**.
- **Tệp nguyên văn prompt đính kèm (đã che thông tin nhạy cảm):**
  - [`THINH_CODEX_PROMPTS_2026-11-02_TO_2026-11-12.md`](THINH_CODEX_PROMPTS_2026-11-02_TO_2026-11-12.md) (`55` bản ghi `role=user`, `118+` thao tác che) + [`CODEX_INDEX_2026-11-02_TO_2026-11-12.json`](CODEX_INDEX_2026-11-02_TO_2026-11-12.json)
  - [`THINH_ANTIGRAVITY_PROMPTS_2026-11-28_TO_2026-12-04.md`](THINH_ANTIGRAVITY_PROMPTS_2026-11-28_TO_2026-12-04.md) (`8` lượt yêu cầu trực tiếp)
  - Các nguyên văn lưu sẵn trong [`docs/AI_USAGE_LOG.md`](../../../AI_USAGE_LOG.md) (`05/10/2026`, `14/11/2026`, `16/11/2026`)

> **Cam kết tuân thủ quy tắc chặn G4 & V4 (Mục 6–7 Rubric):** Toàn bộ commit SHA, tệp nguồn, lỗi AI phát hiện và các bản ghi prompt nguyên văn trong tài liệu này đều được đối chiếu trực tiếp từ `git log` và bản lưu log phiên thật. Những phiên làm việc cũ không còn tệp xuất nguyên văn được ghi rõ là **chưa trích xuất được nguyên văn** — tuyệt đối không bịa lại prompt từ trí nhớ để tránh mâu thuẫn với lịch sử Git (G4) hoặc làm giả minh chứng (V4).

---

## 1. Bảng tự đối chiếu với 4 điều kiện TC2.3 Mức 5 (4,5 – 5,0 / 5 điểm)

| Điều kiện TC2.3 (Mức 5 – Xuất sắc) | Trạng thái hồ sơ của Thịnh | Vị trí minh chứng cụ thể |
|---|---|---|
| **1. Có AI Usage Log đầy đủ, đối chiếu được với lịch sử commit:** công cụ, phạm vi, prompt chính, phần mã do AI sinh, phần sinh viên sửa | **Đã chuẩn hóa & tách rõ phần có nguyên văn vs khoảng trống** (`115` commit `thinhsp-203` + `2` `Copilot App`) | Mục 2 bên dưới + `THINH_CODEX_PROMPTS...md` (`55` bản ghi) + `THINH_ANTIGRAVITY_PROMPTS...md` (`8` lượt) + `docs/AI_USAGE_LOG.md` |
| **2. Giải thích đúng 100% các vị trí mã do AI sinh khi hội đồng chọn ngẫu nhiên ≥ 5 vị trí** (theo 4 câu hỏi Bước 6.2) | **Đã lập khung tự ôn cho 6 mô-đun cốt lõi của Thịnh** *(kiểm chứng trực tiếp khi vấn đáp bảo vệ)* | Mục 5 bên dưới (`app/postgres.py`, `app/store.py`, `app/rag.py`, `app/routers/rag.py`, `app/notifications.py`, `app/dependencies.py`) |
| **3. Nêu được ≥ 5 lỗi/ảo giác của AI đã tự phát hiện, kèm phân tích nguyên nhân và commit sửa lỗi** | **Đạt — 8 lỗi thực tế** đều gắn commit SHA, phân tích nguyên nhân kỹ thuật và test hồi quy | Mục 3 bên dưới (`ceea3e1`, `712a7c8`/`52348e8`, `64bd8ce`/`0246352`, `5c6c840`/`71adc73`, `d610a71`, `f2363b2`/`1f46c8b`/`9d5896b`, `a9ba417`, `7acbede`+`2026-12-04`) |
| **4. Có quy trình kiểm soát đầu ra AI thành hệ thống:** checklist review, đối chiếu tài liệu chính thức, kiểm tra giấy phép mã nguồn và dữ liệu nhạy cảm trong prompt | **Đạt — đầy đủ 4 trụ cột** kèm bảng kiểm giấy phép 11 gói trực tiếp & kiểm tra rò rỉ `0` secret | Mục 4 bên dưới + `CONTRIBUTING.md` + `.github/workflows/ci.yml` + `MANIFEST_SHA256.json` |

---

## 2. Nhật ký sử dụng AI đối chiếu lịch sử Commit của Nguyễn Tấn Thịnh (`05/10` – `04/12/2026`)

| STT | Giai đoạn (VN) | Công cụ AI | Phạm vi & Commit / PR đối chiếu | Prompt chính (trích dẫn nguyên văn thật hoặc trạng thái bản lưu) | Phần mã / tài liệu do AI hỗ trợ sinh | Phần sinh viên Thịnh tự rà soát, chỉnh sửa & kiểm chứng |
|---:|---|---|---|---|---|---|
| 1 | `05/10/2026` | GitHub Copilot (`Copilot App`) | Khung prototype FastAPI, SQLite/PostgreSQL, i18n VI/EN, 9 runbook, `CONTRIBUTING.md`, `SRS`/`SDD` (`3d5a4d0`, PR #1 `16b0112`, `b22d051`, PR #2 `b3ccba6`) | Nguyên văn đã lưu trong `docs/AI_USAGE_LOG.md`: *“Hoàn thiện hết lại cho tôi. Hiện chạy rồi đấy nhưng sơ sài.”* *(Các lượt prompt chi tiết khác của ngày 05/10 chưa còn bản xuất)* | Khung API FastAPI, `app/store.py`, bộ dịch `app/static/i18n.js`, 9 runbook Markdown, bộ test khởi tạo | Chuyển lưu trữ từ in-memory sang SQLite/PostgreSQL; siết phân quyền User/IT theo chủ sở hữu ticket; sửa render DOM chống XSS (`textContent` thay `innerHTML`); đánh dấu rõ số liệu chưa đo trong tài liệu |
| 2 | `06/10/2026` | AI hỗ trợ lập trình *(chưa còn tên phiên/raw log)* | Tổng hợp LLM tùy chọn (`app/rag.py`), mở rộng KB 9 → 30 runbook (`0df9323`, PR #3 `c57eb0d`, `bcf664c`, `04097db`, PR #5 `834f6c4`) | `[Chưa còn tệp xuất nguyên văn prompt tháng 10 — ghi nhận trung thực theo G4]` | Hàm `synthesize_answer_with_llm`, cấu hình fallback tĩnh, bản nháp 21 runbook bổ sung | Sửa CI PostgreSQL từ `localhost` sang `127.0.0.1`; bổ sung stop-words và tinh chỉnh đồng nghĩa BM25 khi 30 tài liệu cạnh tranh điểm; kiểm thử 44/44 `pytest` pass |
| 3 | `14–15/10/2026` | AI hỗ trợ lập trình *(chưa còn raw log)* | Render/Neon, Notification Hub, Password Reset, vá bảo mật `HD-21..29`, tách `rag_holdout.csv` (`52348e8`, `712a7c8`, `ceea3e1`, `63f8921`, `59de8f8`, `64bd8ce`, `0246352`) | `[Chưa còn tệp xuất nguyên văn prompt tháng 10]` | Route webhook Telegram/Discord, luồng quên mật khẩu, UI dashboard 2 cột, nháp thống kê | Phát hiện & vá hàng loạt lỗi AI sinh: thêm `HEAD` cho `/` và `/health` (`712a7c8`), `prepare_threshold=None` cho Neon PgBouncer (`52348e8`), `_is_safe_url()` chống SSRF (`ceea3e1`), xóa số hardcode `54.3%` & khóa `DEMO_MODE=false` (`64bd8ce`, `0246352`) |
| 4 | `19–23/10/2026` | AI hỗ trợ lập trình *(chưa còn raw log)* | Email HTTPS (Resend/Brevo), tách `app/routers/*`, vá `SEC-01..09`, 25 slice kiểm toán `AUD-01..24`, gỡ Discord, xóa tài khoản, Việt hóa 30 runbook, Auto-Triage (`13cd63c`–`66983a8`, `13501ea`–`6dcb8a8`, `811fe81`, `913fd6b`–`8140c8b`, `308f7f7`) | `[Chưa còn tệp xuất nguyên văn prompt tháng 10]` | Đề xuất module gửi mail HTTPS API, tách router/schema, khung test kiểm toán `AUD-01..24`, giao diện Navi Auto-Triage | Kiểm tra thực tế Render Free chặn SMTP nên chọn HTTPS API; viết test bảo vệ không lộ `DATABASE_URL` (`5c6c840` AUD-22), giới hạn lệnh nguy hiểm trong runbook (`71adc73` AUD-18), durable email outbox (`8140c8b` AUD-16), xóa & ẩn danh dữ liệu không mất lịch sử ticket |
| 5 | `26–31/10/2026` | AI hỗ trợ lập trình + skill `grilling` / `tdd` (`ASSISTANT_SPEC_V1.md`) | Đặc tả trợ lý `Q1–Q17`, `app/assistant_policy.py`, sửa UI chat trợ lý (`46ee94a`–`0dd9def`, `5f12186`–`95fde26`) | Bằng chứng phương pháp trong `docs/ASSISTANT_SPEC_V1.md:182,187-188` (dùng skill `grilling` & `tdd` ngày `28/10`); `[Chưa có tệp xuất nguyên văn cuộc trò chuyện 28/10]` | Khung `app/assistant_policy.py` và đặc tả `ASSISTANT_SPEC_V1.md` | Khóa hành vi fail-closed (`approved_steps()` trả `HANDOFF_PREVIEW` khi chưa có runbook được duyệt thật), chuẩn hóa `.gitattributes` LF (`92ab195`), bắt buộc `SECRET_KEY` ở non-demo (`95fde26`) |
| 6 | `02–12/11/2026` | **Codex** (thread `01a19b84-e5f7-7083-ab7c-32e9cb1b5c4a`) | Khôi phục `diagnose()`, Issue #12 (mixed IT/OOS), P2 attachment/runbook (`8fd6604`), Issue #14 xóa tài khoản (`d610a71`), PR #11 (`67a525e`), PR #13 (`a128aa7`) | **Có nguyên văn đầy đủ `55` bản ghi `role=user`** tại [`THINH_CODEX_PROMPTS_2026-11-02_TO_2026-11-12.md`](THINH_CODEX_PROMPTS_2026-11-02_TO_2026-11-12.md) — các prompt tiêu biểu: `U003` (tiếp thu nhận xét GVHD Tuần 4), `U009` (`Check lỗi còn tồn đọng [$triage]`), `U012`/`U029`/`U039` (`[$diagnosing-bugs]`), `U013`/`U038`/`U040` (`[$code-review]`), `U018` (`Push nhánh và mở draft PR cho Issue #12, chưa merge hoặc deploy`), `U033` (tái hiện lỗi 500 `Xoá tài khoản người dùng`), `U053` (tiếp thu nhận xét GVHD Tuần 5) | Chẩn đoán lỗi, viết test tái hiện trước sửa, đề xuất bản vá `diagnose()`, `email_deliveries`, scope gate Issue #12 | Trực tiếp yêu cầu review độc lập (`$code-review`), chỉ định rõ chưa merge/deploy trước khi kiểm thử trên cây tích hợp (`U018`), kiểm chứng lỗi bảng `email_outbox` → `email_deliveries` trên PostgreSQL (`d610a71`), giữ nguyên ca H03 sai thay vì che kết quả |
| 7 | `14–16/11/2026` | **Codex** (`$diagnosing-bugs`) | Chẩn đoán độ trễ DB, thêm `app/postgres.py` (`psycopg-pool==3.3.3`), nâng `opentelemetry-api`, sửa test đổi URL bằng `make_conninfo()` (`7acbede`, `a9ba417`, PR #18 `3c41319`) | **Có nguyên văn skill trigger** trong `docs/AI_USAGE_LOG.md`: `[$diagnosing-bugs]` (14/11 và 16/11) | Module `app/postgres.py`, benchmark cục bộ `profile_api.py`, `tests/test_postgres_pool.py` | Tách bạch thí nghiệm cục bộ (`623.13 -> 15.58 ms`) với thực tế Render (không gán số local thành kết quả production); rà soát code review phát hiện lỗi ghép chuỗi URL trong test và sửa bằng `psycopg.conninfo.make_conninfo()` (`a9ba417`); vá advisory `opentelemetry-api` |
| 8 | `20–25/11/2026` | Codex / AI hỗ trợ *(chưa xuất riêng log 18–25/11)* | Công bố minh chứng 12/11, PR #18–#21 (`d16a4fe`, `61427df`, `1f46c8b`, `9d5896b`, `f711427`), nhánh hiệu chỉnh tuần 6 (`5d2a0c4`) | `[Chưa có tệp xuất nguyên văn riêng cho 18–25/11; có hồ sơ đầu ra thực nghiệm tại workspace Codex 2026-11-20]` | Bản vá `diagnose()` kwargs, `context_used` & policy precedence, chỉ mục `docs/README.md` | Chạy `pip-audit` phát hiện & vá OpenTelemetry (`d16a4fe`), kiểm thử vai trò tester (PR #21), bảo đảm policy luôn ưu tiên trước heuristic OOS (`9d5896b`) |
| 9 | `28/11 – 04/12/2026` | **Antigravity** (phiên `5bf47fff-b1b6-4eb5-9376-4c53b20105db`, gồm đợt Teamwork) | Kiểm kê minh chứng luận văn, đo đọc ticket có xác thực trên Render (`docs/verification/2026-11-30/`, `2026-12-04/`), công cụ audit 30 ca (`scripts/evaluate_independent_30.py`), cập nhật `RUNBOOK_DUYET_CHUYEN_MON.md` & `AI_USAGE_LOG.md` | **Có nguyên văn đầy đủ `8` lượt yêu cầu** tại [`THINH_ANTIGRAVITY_PROMPTS_2026-11-28_TO_2026-12-04.md`](THINH_ANTIGRAVITY_PROMPTS_2026-11-28_TO_2026-12-04.md) (`A001`–`A008`, gồm yêu cầu chuẩn hóa theo Rubric TC2.3 ngày `04/12`) | Script đo Render `benchmark_render_tickets.py`, script audit 30 ca `evaluate_independent_30.py`, tổng hợp nhật ký & rà soát lỗ hổng Tuần 7 | Khóa nguyên tắc cấm điền dữ liệu giả (`A004`: chừa phần Trung tự làm, để Huy tự thêm ảnh, giữ `null` người duyệt thật); phát hiện lỗi hardcode SHA cũ trong script đo và sửa sang kiểm tra động trước/sau lượt đo; phát hiện & che sạch đường dẫn/mật khẩu (`Leaks: []`) |

---

## 3. Danh mục 8 lỗi / ảo giác của AI đã tự phát hiện, phân tích nguyên nhân & commit sửa (Yêu cầu ≥ 5 của TC2.3 Mức 5)

| STT | Lỗi / Ảo giác của AI phát hiện được | Phân tích nguyên nhân kỹ thuật | Cách khắc phục & Kiểm chứng | Commit / Minh chứng |
|---:|---|---|---|---|
| **1** | **Lỗ hổng SSRF trong Notification Webhook:** AI sinh hàm gửi HTTP thẳng tới URL webhook người dùng cấu hình mà không kiểm tra địa chỉ IP phân giải. | Thiếu lớp thẩm tra DNS/IP khiến kẻ tấn công có thể trỏ webhook tới mạng nội bộ RFC1918 (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`), `127.0.0.1` hoặc Cloud Metadata (`169.254.169.254`). | Xây dựng `_is_safe_url()` trong `app/notifications.py`, chặn toàn bộ dải IP private/loopback/link-local, khóa domain whitelist và bổ sung test tự động trong `tests/test_notifications.py`. | [`ceea3e1`](https://github.com/thinhsp-203/OpsMind-Helpdesk/commit/ceea3e1) (`14/10/2026`) |
| **2** | **Health check Render lỗi HTTP 405 & lỗi PgBouncer prepared statement:** AI khai báo route mặc định chỉ hỗ trợ `GET` và kết nối `psycopg` mặc định bật prepared statements. | Render liveness probe gửi `HEAD /` nên nhận `405 Method Not Allowed`; Neon transaction pooler (PgBouncer) tái phân phối backend connection giữa các giao dịch làm xung đột prepared statement. | Đổi `/`, `/health`, `/config` sang `@app.api_route(methods=["GET", "HEAD"])` và cấu hình `prepare_threshold=None` khi mở kết nối PostgreSQL. | [`712a7c8`](https://github.com/thinhsp-203/OpsMind-Helpdesk/commit/712a7c8), [`52348e8`](https://github.com/thinhsp-203/OpsMind-Helpdesk/commit/52348e8) (`14/10/2026`) |
| **3** | **Số liệu ảo `54.3%` hardcode trong giao diện/tài liệu & `DEMO_MODE` mở mặc định:** Bản sinh tự động của AI chèn sẵn tỷ lệ tự phục vụ `54.3%` không có nguồn đo và mặc định bật chế độ demo. | AI thường sinh số liệu minh họa (placeholder metrics) và cấu hình dễ chạy local nhưng vi phạm nguyên tắc liêm chính số liệu và an toàn mặc định trên production. | Xóa toàn bộ số hardcode `54.3%`, chuyển sang tính động từ feedback thật (hiển thị trạng thái chưa đủ dữ liệu khi mẫu = 0), khóa mặc định `DEMO_MODE=false` và bắt buộc `SECRET_KEY`. | [`64bd8ce`](https://github.com/thinhsp-203/OpsMind-Helpdesk/commit/64bd8ce), [`0246352`](https://github.com/thinhsp-203/OpsMind-Helpdesk/commit/0246352) (`15/10/2026`) |
| **4** | **Lộ mật khẩu `DATABASE_URL` trong script kiểm tra & bước quản trị nguy hiểm trong Runbook (`AUD-22`, `AUD-18`):** `scripts/verify_neon.py` in chuỗi kết nối thô và tự chạy khởi tạo khi import; vài runbook chứa lệnh vượt quyền người dùng cuối. | Script tiện ích sinh nhanh thường in biến môi trường để debug và thực thi side-effect ở top-level; nội dung runbook sinh từ mẫu chung không phân tách quyền End-User vs IT Admin. | Chuẩn hóa `sanitize_database_url()` che mật khẩu (`:***@`), mặc định chế độ chỉ đọc (`SELECT`), tách các bước nguy hiểm sang phạm vi IT Admin và thêm `tests/test_aud22_neon_secret_leak.py`, `tests/test_aud18_runbook_safety.py`. | [`5c6c840`](https://github.com/thinhsp-203/OpsMind-Helpdesk/commit/5c6c840), [`71adc73`](https://github.com/thinhsp-203/OpsMind-Helpdesk/commit/71adc73) (`22/10/2026`) |
| **5** | **Xóa tài khoản gây lỗi HTTP 500 trên PostgreSQL (`email_outbox` vs `email_deliveries`, Issue #14):** Truy vấn xóa tài khoản gọi sai tên bảng `email_outbox` không tồn tại trong schema. | Trong PostgreSQL, một câu SQL lỗi (dù bị `try/except` bắt ở tầng ứng dụng) sẽ đưa toàn bộ transaction vào trạng thái `aborted`, khiến mọi câu lệnh kế tiếp trong cùng transaction thất bại hoàn toàn. | Tái hiện đúng lỗi trên DB thật, sửa sang đúng bảng `email_deliveries` theo schema thực tế, viết regression test khóa chặt và lưu báo cáo kỹ thuật `docs/ACCOUNT_DELETE_FIX_2026-11-03.md`. | [`d610a71`](https://github.com/thinhsp-203/OpsMind-Helpdesk/commit/d610a71) (`07/11/2026`) |
| **6** | **`TypeError` gọi `diagnose(payload=payload)` sai chữ ký & heuristic OOS đè lên policy chẩn đoán:** Sau khi hợp nhất nhánh, `/rag/ask` bị 500 và mất ngữ cảnh nối tiếp `context_used`. | Refactor nhiều nhánh khiến chữ ký hàm `diagnose()` không còn khớp caller trong `app/routers/rag.py`, đồng thời bộ lọc heuristic OOS chạy trước khi kiểm tra phiên chẩn đoán đang mở. | Chuẩn hóa tham số truyền (`action`, `answers`, `step_results`, `role`), khôi phục theo dõi `revision`, đặt thứ tự ưu tiên policy trước heuristic OOS và chạy pass toàn bộ test API + hồi quy. | [`f2363b2`](https://github.com/thinhsp-203/OpsMind-Helpdesk/commit/f2363b2) (`02/11`), [`1f46c8b`](https://github.com/thinhsp-203/OpsMind-Helpdesk/commit/1f46c8b), [`9d5896b`](https://github.com/thinhsp-203/OpsMind-Helpdesk/commit/9d5896b) (PR #21 [`f711427`](https://github.com/thinhsp-203/OpsMind-Helpdesk/commit/f711427), `20/11`) |
| **7** | **Lỗi ghép chuỗi tham số URL PostgreSQL trong test đổi pool config (P2):** Code test sinh ra dùng nối chuỗi `?connect_timeout=...` trực tiếp lên `DATABASE_URL`. | Nếu `DATABASE_URL` đã có sẵn query string (như `?sslmode=require` của Neon), việc nối thêm `?` thứ hai làm hỏng cú pháp URI kết nối. | Áp dụng API chính thức `psycopg.conninfo.make_conninfo()` của thư viện Psycopg 3 và mở rộng test phủ cả hai trường hợp URL có và không có query string. | [`a9ba417`](https://github.com/thinhsp-203/OpsMind-Helpdesk/commit/a9ba417) (`16/11/2026`, thuộc PR #18 [`3c41319`](https://github.com/thinhsp-203/OpsMind-Helpdesk/commit/3c41319)) |
| **8** | **Chống ngộ nhận số đo cục bộ (`16 ms`) cho production & phát hiện hardcode SHA trong script đo:** Thí nghiệm local giảm `623 -> 16 ms` dễ bị diễn giải nhầm là kết quả trên Render; bản đầu `scripts/benchmark_render_tickets.py` hardcode SHA `e7869e3` và đường dẫn máy cục bộ. | Môi trường local bỏ qua HTTP RTT (`~267 ms`), độ trễ SQL Render Ohio ↔ Neon (`~220–280 ms/round-trip`), `check_connection`, 2 DB lease tuần tự và lỗi N+1 query (`24` SQL trên `GET /tickets`); hardcode SHA làm sai lệch nguồn gốc nếu đo lại trên deploy mới. | Tách rõ kết quả local với phép đo 158 request thực tế trên Render (`GET /tickets/10` p50 `2,320.10 ms`, `GET /tickets` p50 `6,067.62 ms`), sửa script thu thập dấu vân tay động trước/sau lượt đo (`stable_during_run=true`) và che sạch đường dẫn cục bộ. | [`7acbede`](https://github.com/thinhsp-203/OpsMind-Helpdesk/commit/7acbede) (`14/11`), [`docs/verification/2026-12-04/`](../README.md) (`04/12/2026`) |

---

## 4. Quy trình kiểm soát đầu ra AI thành hệ thống (4 trụ cột theo TC2.3 Mức 5)

### 4.1. Checklist Review & Kiểm chứng tự động trước khi gộp PR (`CONTRIBUTING.md`)
Mọi mã nguồn hoặc tài liệu có sự hỗ trợ của AI đều bắt buộc vượt qua quy trình 5 bước trước khi mở/gộp PR:
1. **Tái hiện lỗi trước khi sửa (TDD):** Viết test thất bại trên hành vi lỗi (hoặc đối chiếu yêu cầu) rồi mới áp dụng bản vá.
2. **Phân tích tĩnh & cú pháp:** `ruff check app tests scripts`, `python -m compileall -q app tests scripts`, `node --check app/static/app.js`, `node --check app/static/i18n.js`.
3. **Kiểm thử tự động đa tầng:** `node tests/test_*.js` (15 bộ kiểm thử frontend), `pytest --cov=app` (API, RBAC, concurrency, session lifecycle, PostgreSQL integration trong CI), `python -m scripts.evaluate_rag` (kiểm tra khóa SHA-256 dataset hồi quy).
4. **Đánh giá trung thực số liệu:** Mọi số đo phải kèm lệnh chạy, môi trường, cỡ mẫu, tệp log thô (`requests.jsonl`/`results.json`) và `MANIFEST_SHA256.json`; tuyệt đối không dùng số đo local thay cho kết quả Render.
5. **Review qua Pull Request:** Tạo nhánh riêng, không đẩy thẳng lên `main`, có bước `$code-review` độc lập (như trong lịch sử Codex `U013`, `U021`, `U038`, `U040`, `U043`).

### 4.2. Đối chiếu tài liệu kỹ thuật chính thức (không tin mặc định đề xuất của AI)
- **Psycopg 3 & `psycopg_pool`:** Đối chiếu tài liệu chính thức Psycopg 3 cho `prepare_threshold=None` (tương thích PgBouncer), `ConnectionPool.check_connection`, và `psycopg.conninfo.make_conninfo()` (`a9ba417`).
- **FastAPI / Starlette / HTTP:** Đối chiếu cơ chế `HEAD` routing (`712a7c8`) và dependency injection theo vòng đời request (`app/dependencies.py`).
- **Bảo mật OWASP:** Đối chiếu quy tắc chống SSRF (`_is_safe_url()`), chống XSS (`textContent`), chống User Enumeration và thu hồi phiên bằng `session_epoch`.
- **Tri thức IT Helpdesk:** Đối chiếu tài liệu kỹ thuật chính thức của Microsoft Learn, Fortinet, Cisco khi biên soạn/rà soát 30 runbook trong `data/knowledge/`.

### 4.3. Kiểm tra giấy phép mã nguồn & chuỗi cung ứng phụ thuộc (`requirements.in` / `requirements.txt`)
- Mọi phụ thuộc đều được khóa phiên bản kèm SHA-256 (`--require-hashes`) và quét lỗ hổng tự động bằng **`pip-audit==2.10.1`** trên cả Ubuntu và Windows trong `.github/workflows/ci.yml` (từng tự phát hiện và vá advisory `opentelemetry-api` tại `d16a4fe` / PR #19 `23fd7e3`).
- Kiểm tra giấy phép toàn bộ **11 gói trực tiếp** khai báo trong `requirements.in` (xác minh từ metadata gói ngày `04/12/2026`):

| Gói (`requirements.in`) | Phiên bản khóa | Giấy phép (OSI) | Đánh giá tương thích cho đồ án |
|---|---|---|---|
| `fastapi` | `0.156.8` | MIT | Hợp lệ (Permissive) |
| `starlette` | `1.9.0` | BSD-3-Clause | Hợp lệ (Permissive) |
| `uvicorn[standard]` | `0.30.6` | BSD-3-Clause | Hợp lệ (Permissive) |
| `PyJWT` | `2.15.1` | MIT | Hợp lệ (Permissive) |
| `python-multipart` | `0.0.32` | Apache-2.0 | Hợp lệ (Permissive) |
| `pytest` | `9.1.1` | MIT | Hợp lệ (Dev/Test) |
| `httpx` | `0.27.2` | BSD-3-Clause | Hợp lệ (Permissive) |
| `pytest-cov` | `5.0.0` | MIT | Hợp lệ (Dev/Test) |
| `ruff` | `0.11.13` | MIT | Hợp lệ (Dev/Lint) |
| `psycopg[binary]` | `3.2.10` | LGPLv3 | Hợp lệ (dùng như thư viện động, không sửa mã nguồn lõi Psycopg) |
| `psycopg-pool` | `3.3.3` | LGPLv3 | Hợp lệ (tương tự `psycopg`) |

### 4.4. Kiểm soát dữ liệu nhạy cảm trong Prompt & Repository
- **Bài học thực tế từ Tuần 4:** Sau khi GVHD phát hiện cặp tài khoản/mật khẩu xuất hiện cuối Báo cáo Tuần 4, nhóm đã đổi mật khẩu hai tài khoản (`docs/verification/2026-11-27/`), thu hồi phiên qua `session_epoch`, và thiết lập quy tắc cấm tuyệt đối đưa mật khẩu, JWT, `DATABASE_URL` hoặc API key vào báo cáo/prompt công khai.
- **Kiểm tra tự động trong mã nguồn:** `tests/test_secret_config.py`, `tests/test_aud22_neon_secret_leak.py`, và hàm `_sanitized_command()` trong `scripts/benchmark_render_tickets.py` tự động che `--password ***`.
- **Quy trình che (Redaction) trước khi công khai Prompt Log:** Toàn bộ tệp trong `docs/verification/2026-12-04/thinh-prompt-log/` đã trải qua bước che tự động (`118+` lượt che trong bản Codex + che mật khẩu `[REDACTED_PASSWORD]`, tên người dùng Windows `<USER>`, mã workspace Render `<RENDER_WORKSPACE_ID>`) và chạy script quét xác nhận **`0` chuỗi rò rỉ** trước khi lập `MANIFEST_SHA256.json`.

---

## 5. Khung tự ôn vấn đáp 6 vị trí mã nguồn cốt lõi của Thịnh (theo 4 câu hỏi Bước 6.2 — Mục 6 Rubric)

*(Chuẩn bị để trả lời trong tối đa 3 phút/vị trí cho 4 câu hỏi bắt buộc của hội đồng: **(1) Làm gì**, **(2) Vì sao có mặt**, **(3) Dữ liệu/tham số/thư viện từ đâu**, **(4) Nếu bỏ đi thì ảnh hưởng gì**.)*

### Vị trí 1 — `app/postgres.py` (Connection Pool `psycopg_pool`)
1. **Làm gì:** Quản lý `ConnectionPool` cấp tiến trình (`min_size=1, max_size=4, max_idle=60, max_lifetime=600, check=ConnectionPool.check_connection`), cấp kết nối theo kiểu lease bằng context manager; mỗi lease tự giữ transaction riêng.
2. **Vì sao có mặt:** Giải quyết Issue #17 khi đo Render ngày 12/11 cho thấy `/health` mất `2,235–2,260 ms` do mỗi request mở kết nối TCP/TLS/SCRAM mới tới Neon Postgres.
3. **Dữ liệu/tham số/thư viện từ đâu:** Thư viện `psycopg-pool==3.3.3` (`requirements.in`); `url` lấy từ biến môi trường `DATABASE_URL`; `prepare_threshold=None` từ tài liệu Neon/PgBouncer transaction pooling; `connect_timeout=5`, `timeout=10` tránh treo worker.
4. **Nếu bỏ đi thì ảnh hưởng gì:** Mỗi truy vấn phải thiết lập lại TCP+TLS+SCRAM tới Neon; độ trễ `/health` trên Render quay lại gấp đôi (`~2.24 s` thay vì `~1.10 s`) và thao tác đọc/ghi ticket tăng mạnh thời gian chờ.

### Vị trí 2 — `app/store.py` (`delete_user_and_anonymize` & `_set_user_password` / `session_epoch`)
1. **Làm gì:** Xóa tài khoản vĩnh viễn đồng thời tái gán ticket/comment/audit sang tài khoản ẩn danh `"Người dùng đã xóa"` (bảo toàn lịch sử vận hành), xóa bản ghi ở `email_deliveries`/`sessions`/`password_reset_tokens`; còn `_set_user_password` tăng `session_epoch` và cập nhật `password_changed_at` trong cùng giao dịch.
2. **Vì sao có mặt:** Đáp ứng quyền xóa dữ liệu cá nhân không làm hỏng toàn vẹn khóa ngoại/báo cáo IT và thu hồi ngay lập tức mọi JWT cũ khi đổi/đặt lại mật khẩu (xử lý sự cố lộ credential Tuần 4).
3. **Dữ liệu/tham số/thư viện từ đâu:** Nhận `username` từ JWT đã xác thực (`app/routers/auth.py`), dùng chuẩn giao dịch SQLite/PostgreSQL qua lớp trừu tượng kết nối trong `app/store.py`.
4. **Nếu bỏ đi thì ảnh hưởng gì:** Xóa user sẽ làm hỏng khóa ngoại hoặc mất dữ liệu thống kê ticket; bỏ `session_epoch` khiến JWT đã đánh cắp vẫn còn hiệu lực suốt TTL `120` phút sau khi đổi mật khẩu.

### Vị trí 3 — `app/rag.py` (`retrieve_relevant_context`, `is_out_of_scope`, `synthesize_answer_with_llm`)
1. **Làm gì:** Đánh chỉ mục BM25 trên 30 runbook đã xuất bản kèm từ điển đồng nghĩa/stop-words (`data/rag_dictionary.json`), lọc truy vấn ngoài phạm vi (`is_out_of_scope`), trả top-k đoạn trích mỗi tài liệu 1 đoạn tốt nhất và tổng hợp câu trả lời bằng LLM tùy chọn với fallback tĩnh an toàn.
2. **Vì sao có mặt:** Cung cấp truy xuất có trích dẫn nguồn, tránh ảo giác và vẫn hoạt động ổn định offline/khi không có LLM API key.
3. **Dữ liệu/tham số/thư viện từ đâu:** Kho tri thức từ `store.list_knowledge_documents(status="published")` (nguồn gốc `data/knowledge/*.md`), từ điển từ `data/rag_dictionary.json`, tham số LLM từ `app/config.py` (`ENABLE_LLM_GENERATION`, `LLM_API_KEY`).
4. **Nếu bỏ đi thì ảnh hưởng gì:** Mất hoàn toàn khả năng tự phục vụ tra cứu tri thức RAG; bỏ `is_out_of_scope` khiến câu hỏi ngoài phạm vi CNTT (thời tiết, nấu ăn) vẫn nhận trả lời ghép gượng từ runbook.

### Vị trí 4 — `app/routers/rag.py` & `app/assistant_policy.py` (`diagnose`, `approved_steps`, fail-closed `HANDOFF_PREVIEW`)
1. **Làm gì:** Điều phối luồng hỏi-đáp trợ lý: kiểm tra phiên chẩn đoán đang hoạt động (`policy`), giữ ngữ cảnh nối tiếp có giới hạn (`context_used`), chỉ phát hướng dẫn từng bước (`GUIDE`) khi runbook trong `data/assistant_runbooks.json` có `status == "approved"` đủ trường duyệt thật; nếu chưa duyệt thì fail-closed sang `HANDOFF_PREVIEW` tạo ticket cho IT.
2. **Vì sao có mặt:** Thực thi đặc tả `ASSISTANT_SPEC_V1.md` (`Q1–Q17`), ngăn trợ lý tự bịa các bước sửa lỗi rủi ro khi chưa có chuyên gia phê duyệt.
3. **Dữ liệu/tham số/thư viện từ đâu:** Đọc catalogue từ `data/assistant_runbooks.json`, dữ kiện người dùng (`action`, `answers`, `step_results`, `role`) từ payload API và trạng thái phiên trong CSDL.
4. **Nếu bỏ đi thì ảnh hưởng gì:** Trợ lý không kiểm soát được trạng thái đa lượt, có nguy cơ đưa hướng dẫn vượt quyền cho người dùng cuối và làm trượt bộ test hồi quy `test_unapproved_guide_and_invalid_fact_fail_closed`.

### Vị trí 5 — `app/notifications.py` (`_is_safe_url`)
1. **Làm gì:** Kiểm tra scheme (`https`), hostname thuộc whitelist cho phép (`api.telegram.org`) và phân giải IP chặn toàn bộ dải private/loopback/reserved/link-local trước khi gửi webhook thông báo sự cố.
2. **Vì sao có mặt:** Ngăn lỗ hổng SSRF khi Admin cấu hình kênh thông báo (phát hiện từ mã AI sinh ban đầu tại `ceea3e1`, sau đó gỡ Discord tại `308f7f7`).
3. **Dữ liệu/tham số/thư viện từ đâu:** Thư viện chuẩn Python `urllib.parse`, `socket`, `ipaddress`; cấu hình kênh từ CSDL/biến môi trường.
4. **Nếu bỏ đi thì ảnh hưởng gì:** Kẻ tấn công có quyền cấu hình webhook có thể ép server Render quét dịch vụ nội bộ hoặc truy cập metadata đám mây.

### Vị trí 6 — `app/dependencies.py` (`get_current_user`, `require_roles`)
1. **Làm gì:** Giải mã JWT Bearer token, đối chiếu `session_epoch` và trạng thái `is_active`/`is_deleted` từ CSDL trên mọi request cần xác thực, đồng thời áp đặt phân quyền RBAC (`user`, `agent`, `admin`).
2. **Vì sao có mặt:** Bảo vệ toàn bộ API ticket/KB/admin khỏi truy cập trái phép và đảm bảo thu hồi phiên tức thì sau đổi mật khẩu/xóa tài khoản.
3. **Dữ liệu/tham số/thư viện từ đâu:** Thư viện `PyJWT==2.15.1`, khóa bí mật `SECRET_KEY` từ `app/config.py`, bản ghi user từ `store.get_user_credentials()`.
4. **Nếu bỏ đi thì ảnh hưởng gì:** Mất hoàn toàn lớp xác thực & phân quyền, người dùng thường có thể xem/đổi trạng thái ticket của người khác và token cũ không thể bị thu hồi.

---

## 6. Công khai minh bạch các khoảng trống còn lại

Để tuyệt đối tuân thủ **Nguyên tắc 3** và **Quy tắc chặn G4/V4**, hồ sơ ghi nhận rõ:
- **Đã có nguyên văn prompt kiểm chứng được của Thịnh:** `55` bản ghi Codex (`02–12/11/2026`), `2` skill trigger `$diagnosing-bugs` (`14/11`, `16/11`), `1` trích dẫn `05/10/2026`, và `8` lượt Antigravity (`28/11–04/12/2026`).
- **Khoảng trống chưa có bản xuất nguyên văn:** Các phiên tháng 10 (`05–31/10/2026`) và giai đoạn `18–25/11/2026` không có file xuất log trong workspace hiện tại. Nếu còn lưu trên tài khoản ChatGPT/Copilot/Codex cá nhân, Thịnh xuất bổ sung và đưa vào thư mục này; nếu nền tảng không còn giữ lịch sử, giữ nguyên trạng thái khai báo minh bạch — **không tạo giả**.
