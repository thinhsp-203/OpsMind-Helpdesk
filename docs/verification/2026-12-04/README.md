# Minh chứng đo đọc ticket có xác thực trên Render — 04/12/2026

Thư mục này bổ sung hạng mục còn thiếu ở Mục 3.4 và Kế hoạch ngày `04/12/2026` trong Báo cáo tiến độ Tuần 7: **đo trực tiếp thao tác đọc ticket có xác thực (`GET /tickets/10` và `GET /tickets`) trên Render**, kèm dữ liệu từng request (`requests.jsonl`), thống kê p50/p95 (`results.json`), dấu vân tay triển khai trước/sau lượt đo (`deployment.json`) và mã băm toàn vẹn (`MANIFEST_SHA256.json`).

## 1. Xác nhận phiên bản triển khai trên Render trước và sau lượt đo

- **URL:** `https://opsmind-helpdesk-a7ke.onrender.com` (gói `Free / Ohio` theo ảnh Render Dashboard `docs/verification/2026-12-03/render-public/` ở PR #24).
- **Thời điểm đo:** `2026-12-04T01:46:28Z` đến `2026-12-04T01:52:14Z` (`08:46:28` – `08:52:14` GMT+7 ngày `04/12/2026`).
- **Tính ổn định trước/sau phép đo:** `deployment_rechecked_after_measurement = true`, `stable_during_run = true`. Cả trước và sau lượt đo, `GET /` và `GET /static/app.js` đều trả cùng `ETag`, cùng SHA-256 và cùng `Last-Modified: Thu, 03 Dec 2026 04:31:14 GMT` (`11:31:14` GMT+7 ngày `03/12/2026`).
- **Liên kết phiên bản với lịch sử `origin/main`:**
  - `GET /version` trả `404` và Render không gắn header commit SHA/deploy ID công khai, nên `dashboard_confirmed_commit` được giữ `null` thay vì suy đoán.
  - Dấu vân tay HTTP quan sát được cho thấy:
    1. `Last-Modified` là `Thu, 03 Dec 2026 04:31:14 GMT` (`11:31:14` GMT+7) — **11 giây sau** timestamp commit `166c569e5189c6fe03ced439415274e31708e959` (`2026-12-03T11:31:03+07:00`, `docs(verification): populate content for TRUNG_PROMPT_LOG.txt`, bản Live trên Render tại thời điểm đo `04/12/2026`, trước commit đồng bộ `63b90dd` trên `origin/main`). Điều này cho thấy Render đã tự triển khai lại sau khi `166c569` được đẩy lên `main` (thay thế bản `c5c0c64` lúc `10:42:45` GMT+7 trong ảnh Dashboard sáng `03/12/2026`).
    2. `GET /knowledge` trả `builtin_reviewers = ["trung"]` (`30` tài liệu built-in, tổng `32` tài liệu), xác nhận runtime ở mức `>= e7869e3` (đã bao gồm PR #18 `3c41319` tối ưu connection pool PostgreSQL).
    3. `git diff --stat e7869e3..166c569` chỉ thay đổi các tệp tài liệu trong `docs/verification/2026-11-27/` và `docs/verification/2026-12-03/trung-prompt-log/TRUNG_PROMPT_LOG.txt`; **không có thay đổi mã nguồn runtime nào trong `app/`, `requirements.txt`, `Dockerfile` hoặc `render.yaml`**.
  - **Cần bổ sung thủ công (từ Render Dashboard):** Nhóm trưởng hoặc Thịnh chụp/ghi thêm `Deploy ID` tương ứng bản Live `166c569` trên Render Dashboard để khóa đầy đủ truy vết deploy ID (tương tự `MC07` của ngày `03/12/2026`).

## 2. Phương pháp đo

- **Công cụ:** `scripts/benchmark_render_tickets.py` (chỉ đọc `GET` sau `POST /auth/login`; không tạo/sửa/xóa ticket hay dữ liệu hệ thống).
- **Tài khoản kiểm thử:** `thinh` (`role = admin`, mật khẩu truyền runtime, không lưu trong hồ sơ).
- **Tổng số request ghi nhận trong `requests.jsonl`:** **158 request** (`0` lỗi 4xx/5xx ngoài `GET /version -> 404` chủ đích):
  - `cold_start_probe` (`1` request `GET /`): **`37,923.62 ms`** (HTTP `200`, xác nhận container Render Free vừa wake-up từ trạng thái ngủ — giữ riêng, không trộn vào mẫu warm).
  - `fingerprint` + `auth` (`6` request): thu chữ ký `/static/app.js`, `/openapi.json`, `/version`, `POST /auth/login`, `GET /auth/me`, `GET /knowledge`.
  - `warmup` (`9` request): `1` preflight `GET /tickets` + `2` vòng warm-up đủ 4 endpoint (`/config`, `/health`, `/tickets/10`, `/tickets`) — loại khỏi thống kê warm.
  - `sequential` (`120` request = `30` mẫu/endpoint, xen kẽ, `concurrency = 1`, `httpx.Client` dùng HTTP keep-alive, không tự retry).
  - `concurrent4` (`20` request, `concurrency = 4` trên `GET /tickets/10`).
  - `post_check` (`2` request `GET /`, `GET /static/app.js` xác nhận không redeploy giữa chừng).
- **Khác biệt phương pháp truyền tải so với `measure_public.py` (03/12/2026):** `measure_public.py` mở kết nối HTTPS mới cho mỗi request (`urllib`), nên `/config` p50 `400.81 ms`; `benchmark_render_tickets.py` dùng `httpx.Client` keep-alive (gần hành vi trình duyệt thực tế), nên `/config` p50 `267.06 ms`. Cả hai đều đo độ trễ end-to-end phía client, p95 dùng nearest rank.

## 3. Kết quả đo thực tế (`04/12/2026`, `n = 30` tuần tự + `n = 20` đồng thời)

| Pha | Endpoint | Mẫu | HTTP 200 | Lỗi | Min (ms) | p50 / Median (ms) | Mean (ms) | p95 (ms) | Max (ms) | Ước lượng Server+DB (`p50 - /config p50`) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Tuần tự (`c=1`) | `GET /config` *(đối chứng, không DB)* | 30 | 30 | 0 | 254.86 | **267.06** | 293.42 | **353.90** | 569.37 | 0.00 ms |
| Tuần tự (`c=1`) | `GET /health` *(1 lease DB)* | 30 | 30 | 0 | 1,062.15 | **1,098.45** | 1,105.56 | **1,165.23** | 1,228.44 | +831.39 ms |
| Tuần tự (`c=1`) | `GET /tickets/10` *(đọc 1 ticket, 2 lease DB, 6 SQL)* | 30 | 30 | 0 | 2,277.83 | **2,320.10** | 2,338.91 | **2,399.89** | 2,718.32 | +2,053.04 ms |
| Tuần tự (`c=1`) | `GET /tickets` *(10 ticket, 2 lease DB, 24 SQL)* | 30 | 30 | 0 | 5,910.77 | **6,067.62** | 6,065.28 | **6,450.95** | 6,522.13 | +5,800.56 ms |
| Đồng thời (`c=4`) | `GET /tickets/10` | 20 | 20 | 0 | 2,278.17 | **2,621.16** | 2,582.23 | **3,095.32** | 3,153.01 | +2,354.10 ms |

## 4. Đối chiếu trung thực với thí nghiệm cục bộ (`623 ms -> 16 ms`) và các mốc trước

| Mốc đo | Commit / Deploy | `/config` p50 | `/health` p50 | `GET /tickets/{id}` p50 | `GET /tickets` p50 | Ghi chú điều kiện |
|---|---|---:|---:|---:|---:|---|
| Local mô phỏng (`14/11`) | `profile_api.py` (local PG 16.9 + giả lập `+120 ms` connect) | `0 ms` | `250 -> 45 ms` | **`623.13 -> 15.58 ms`** | Không đo | In-process `TestClient`, SQL local `< 1 ms` |
| Render trước pool (`12/11`) | `a128aa7` (`dep-dbqplvbrjlhs73a3nvog`) | `277 / 319 ms` | `2,235 / 2,260 ms` | Chưa tách riêng | Chưa có bản đã đăng nhập | Chưa có `psycopg_pool` |
| Render công khai (`03/12`, PR #24) | `90ccb36` (`dep-dc6l6a3rjlhs73a6bo60`) | `400.81 ms` *(new conn)* | `1,246.55 ms` *(new conn)* | Chưa đo | Chưa đo | `urllib`, không keep-alive |
| **Render có xác thực (`04/12`, hồ sơ này)** | **`>= e7869e3` (`Last-Modified` khớp `166c569`)** | **`267.06 ms`** | **`1,098.45 ms`** | **`2,320.10 ms`** (`c=1`) / **`2,621.16 ms`** (`c=4`) | **`6,067.62 ms`** | `httpx` keep-alive, `n=30` tuần tự + `n=20` `c=4` |

### Kết luận kỹ thuật & Giới hạn

1. **Pool có tác dụng thật trên Render:** `/health` giảm từ `~2,235–2,260 ms` (trước pool `a128aa7`) xuống `1,098.45 ms` (~giảm 51%), chứng tỏ chi phí handshake TCP/TLS/SCRAM lặp lại tới Neon đã được loại bỏ.
2. **Mức `~16 ms` cục bộ KHÔNG đạt trên Render và không được gán cho production:** `GET /tickets/10` vẫn tốn `2,320.10 ms` (p95 `2,399.89 ms`) và `GET /tickets` tốn `6,067.62 ms` (p95 `6,450.95 ms`) do 4 nguyên nhân có thể chứng minh từ mã nguồn:
   - Mạng khách → Render Ohio (Free): ~`267 ms` RTT (`/config`).
   - Độ trễ mạng mỗi round-trip SQL giữa Render **Ohio** và Neon Postgres (nếu khác region, mỗi round-trip ~`220–280 ms`; `/health` excess `+831.39 ms` cho `check_connection` + `SELECT 1` + commit).
   - `app/postgres.py:29` cấu hình `check=ConnectionPool.check_connection` (thêm 1 `SELECT 1` mỗi lease) và các route ticket (`app/dependencies.py:175,219`, `app/routers/tickets.py`) mở **2 lease tuần tự** (`current_user` + query ticket), khiến `GET /tickets/10` chạy 6 lệnh SQL.
   - Truy vấn **N+1** trong `_ticket_dict()` (`app/store.py:1097-1115, 1230`): `GET /tickets` với 10 ticket phát sinh `24` lệnh SQL (`2 check_connection + 1 user + 1 tickets + 10×2 comments/attachments`).
3. **Phạm vi không bao gồm:** Đây không phải kiểm thử tải lớn (50 RPS) hay nghiệm thu p95 của `POST /rag/ask`.

## 5. Hồ sơ kèm theo trong thư mục `2026-12-04/`

Danh mục dưới đây khớp 1:1 với toàn bộ các tệp trong [`MANIFEST_SHA256.json`](MANIFEST_SHA256.json) và thư mục trên đĩa:

- [`README.md`](README.md) — hồ sơ tổng hợp kết quả đo Render (`158` request), phương pháp đo và đối chiếu kỹ thuật ngày `04/12/2026`.
- [`requests.jsonl`](requests.jsonl) — 158 bản ghi thời điểm UTC, pha, đường dẫn, HTTP status, độ trễ (ms) và kích thước payload.
- [`results.json`](results.json) — thống kê tổng hợp tính trực tiếp từ `requests.jsonl`.
- [`deployment.json`](deployment.json) — dấu vân tay HTTP, static blob SHA-1/SHA-256, kiểm tra trước/sau lượt đo.
- [`static-analysis-report.md`](static-analysis-report.md) — kết quả kiểm tra tĩnh (Ruff/Bandit `S`, `compileall`, `node --check`, `node --test`, trùng lặp mã và chỉ số Git tại `63b90dd`).
- [`secret-scan-report.md`](secret-scan-report.md) — kết quả quét 10 luật bí mật trên toàn bộ workspace (`scripts/scan_secrets.py`, 0 bí mật thật).
- [`pytest-coverage-2026-12-04.txt`](pytest-coverage-2026-12-04.txt) — log chạy thật `pytest --cov=app --cov-report=term-missing`.
- [`rag-evaluation-2026-12-04.txt`](rag-evaluation-2026-12-04.txt) — log chạy thật `python -m scripts.evaluate_rag` (Dev 30 câu + Holdout 60 câu khóa SHA-256).
- [`github-actions-runs.json`](github-actions-runs.json) — dữ liệu lịch sử `108` lượt chạy GitHub Actions trích xuất từ GitHub API ngày `04/12/2026`.
- `independent-30-precheck/` — kết quả kiểm tra cấu trúc, mã băm và 8 cảnh báo trước khi khóa bộ 30 ca (`data/evaluation/independent_30_cases.json`):
  - [`independent-30-precheck/AUDIT_SUMMARY.md`](independent-30-precheck/AUDIT_SUMMARY.md)
  - [`independent-30-precheck/dataset_audit.json`](independent-30-precheck/dataset_audit.json)
- `thinh-prompt-log/` — nhật ký prompt có thể kiểm chứng của Nguyễn Tấn Thịnh (nguồn, phạm vi, bản đã che và khoảng trống):
  - [`thinh-prompt-log/README.md`](thinh-prompt-log/README.md)
  - [`thinh-prompt-log/THINH_AI_USAGE_LOG_RUBRIC_TC2_3.md`](thinh-prompt-log/THINH_AI_USAGE_LOG_RUBRIC_TC2_3.md)
  - [`thinh-prompt-log/THINH_CODEX_PROMPTS_2026-11-02_TO_2026-11-12.md`](thinh-prompt-log/THINH_CODEX_PROMPTS_2026-11-02_TO_2026-11-12.md)
  - [`thinh-prompt-log/CODEX_INDEX_2026-11-02_TO_2026-11-12.json`](thinh-prompt-log/CODEX_INDEX_2026-11-02_TO_2026-11-12.json)
  - [`thinh-prompt-log/THINH_ANTIGRAVITY_PROMPTS_2026-11-28_TO_2026-12-04.md`](thinh-prompt-log/THINH_ANTIGRAVITY_PROMPTS_2026-11-28_TO_2026-12-04.md)
- [`MANIFEST_SHA256.json`](MANIFEST_SHA256.json) — mã băm SHA-256 và dung lượng byte toàn vẹn cho tất cả 16 tệp trên.
