# Tóm tắt kiểm chứng hiệu năng Render sau tối ưu connection pool — 30/11/2026 (R2)

## 1. Đồng bộ kho mã nguồn & xác minh commit đang chạy trên Render

- **Đồng bộ worktree (`thesis_supporting_documents_archive`):**
  - Trạng thái ban đầu của worktree là `7469366abd2f64b251ff4651ce1865a65830423f` (31/10/2026).
  - Trong sandbox hạn chế mạng/quyền `.git`, `git fetch origin` và `git ls-remote origin` lỗi (`Permission denied` trên `FETCH_HEAD` / `Could not resolve host: github.com`). Khi chạy ngoài sandbox có mạng, `git fetch origin` thành công (`exit 0`) và cập nhật `origin/main` từ `829abfa` (20/11/2026) lên **`e7869e334101bfc94006771b07bfdb51491f8263`** (30/11/2026 14:03:05 +07:00, gồm thêm PR #21 `f711427` và 4 commit ngày 30/11/2026 của `Binpham29`).
  - Lệnh `git merge --ff-only origin/main` đã fast-forward sạch từ `7469366` lên **`e7869e3`**, bao gồm đầy đủ tối ưu connection pool của em Thịnh (PR #18 `3c41319`: `7acbede` + `a9ba417`, `app/postgres.py`, `app/store.py`, `app/main.py`, `docs/DIAGNOSE_DB_LATENCY_2026-11-14.md`).

- **Xác minh commit thực tế trên Render (`https://opsmind-helpdesk-a7ke.onrender.com/`):**
  - **Giới hạn minh bạch:** Ứng dụng không có endpoint `/version` (`GET /version` trả `404`, `has_version_in_openapi: false`) và không gắn header chứa commit SHA hoặc Render `deployId` trên HTTP công khai.
  - **Bằng chứng xác nhận chạy đúng commit `e7869e334101bfc94006771b07bfdb51491f8263`:**
    1. `GET /knowledge` trả `reviewer = "trung"` cho toàn bộ 30 tài liệu KB mặc định (`is_builtin = true`) — thay đổi này mới chỉ xuất hiện ở commit `e7869e3` (`app/store.py`: `UPDATE knowledge_documents SET reviewer = 'trung' WHERE is_builtin = 1 AND reviewer = 'admin'`).
    2. Header `Last-Modified` của `GET /` và `GET /static/app.js` là `Mon, 30 Nov 2026 07:03:14 GMT`, khớp 9 giây sau timestamp commit `e7869e3` (`2026-11-30T07:03:05Z`).
    3. `GET /openapi.json` tại `POST /rag/ask` chứa docstring sau PR #13 (`has_sources`, `answer_verification=not_verified`).
    4. SHA-256 (chuẩn hóa LF) và Git blob SHA-1 của `GET /` (`fa0e5a1f...`, blob `ef0ca255d7040693f5c8b20566e13769648d16dd`) và `GET /static/app.js` (`704fe017...`, blob `e78ecf04ef84cdd2ffe2cf95d80438a5806e7c65`) khớp hoàn toàn với `origin/main` (`e7869e3`).
    5. `e7869e3` là nhánh nối tiếp trực tiếp của PR #18 (`3c41319` — tối ưu pool PostgreSQL), PR #19 (`23fd7e3`), PR #20 (`829abfa`, từng ghi nhận deploy `dep-dbvvjhou01pc73b7afag`), và PR #21 (`f711427`). Độ trễ `/health` giảm một nửa so với mốc trước pool `a128aa7` (`dep-dbqplvbrjlhs73a3nvog`) xác nhận pool đang hoạt động trên production.

## 2. Giao thức đo thực nghiệm (chỉ đọc, an toàn)

- Script tái lập: `scripts/benchmark_render_tickets.py`
- Tài khoản: `thinh` (`role: admin`, mật khẩu truyền qua biến môi trường runtime `OPSMIND_BENCHMARK_PASSWORD`, không lưu vào tệp; không ghi token/header `Authorization`).
- Phạm vi chỉ đọc: không tạo/sửa/xóa ticket, bình luận, tệp đính kèm, mật khẩu và không gửi tải `POST /rag/ask`.
- Tách pha đo rõ ràng (`112` request trong `requests.jsonl`, `0` lỗi 5xx):
  - `cold_start_probe` (`1` request `GET /`): `1,196.49 ms` (HTTP `200`, dịch vụ đã thức sẵn tại thời điểm chạy script lúc `07:45:44Z`; lưu ý ở lượt thăm dò trước đó lúc `07:33Z`, cold start sau khi container Render ngủ là `43,508.5 ms`).
  - `fingerprint` + `auth` (`6` request): thu chữ ký tĩnh, OpenAPI, `/version` (`404`), `POST /auth/login` (`4,548.33 ms`), `GET /auth/me`, `GET /knowledge`.
  - `warmup` (`5` request: `/tickets` preflight + 1 vòng `/config`, `/health`, `/tickets/10`, `/tickets`): loại khỏi thống kê warm.
  - `sequential` (`N = 20` vòng xen kẽ, `concurrency = 1`): `80` request.
  - `concurrent4` (`N = 20` request song song `concurrency = 4` trên `GET /tickets/10`): `20` request.

## 3. Kết quả đo trực tiếp trên Render (`e7869e3`)

### 3.1. Pha tuần tự (`concurrency = 1`, `N = 20` mỗi endpoint)

| Endpoint | OK / Tổng | Min (ms) | Median (ms) | Mean (ms) | p95 nearest-rank (ms) | Max (ms) | Payload (bytes) | Ước lượng phần Server+DB (`endpoint_median - config_median`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `GET /config` (đối chứng mạng, không DB) | 20 / 20 | 262.77 | **303.36** | 297.38 | 340.50 | 351.02 | 19 | 0.00 ms |
| `GET /health` (1 lease DB: `check_connection` + `SELECT 1`) | 20 / 20 | 1094.18 | **1116.11** | 1146.21 | 1405.05 | 1433.06 | 40 | +812.75 ms |
| `GET /tickets/10` (1 ticket, 2 lease DB, 6 câu SQL) | 20 / 20 | 2347.11 | **2372.03** | 2414.69 | 2659.05 | 2693.66 | 805 | +2068.67 ms |
| `GET /tickets` (danh sách 10 ticket, 2 lease DB, 24 câu SQL) | 20 / 20 | 6092.63 | **6137.62** | 6179.55 | 6408.87 | 6554.88 | 8929 | +5834.26 ms |

### 3.2. Pha đồng thời `concurrency = 4` (`N = 20` trên `GET /tickets/10`)

- Kết quả: **20 / 20** HTTP `200`, Min **`2,325.92 ms`**, Median **`2,398.95 ms`**, Mean **`2,606.10 ms`**, p95 **`3,204.28 ms`**, Max **`3,894.45 ms`**, `server_db_excess_ms = +2,095.59 ms` (so với median `/config` tuần tự).
- Quan sát tái sử dụng pool: 4 request song song đầu tiên mất `2,628.83–3,894.45 ms` vì pool (`min_size=1, max_size=4`) mở thêm 3 kết nối mới cho 3 worker còn lại; 16 request kế tiếp dùng lại 4 kết nối sẵn trong pool và ổn định ở mức `2,325.92–3,040.23 ms`.

## 4. Bảng đối chiếu 3 cột: Local mô phỏng vs Render trước pool vs Render sau pool

| Chỉ số / Hạng mục | 1. Local mô phỏng `profile_api.py` (`docs/DIAGNOSE_DB_LATENCY_2026-11-14.md`) | 2. Render trước pool (`a128aa7`, `2026-11-12` / `2026-11-14`) | 3. Render sau pool (`e7869e3`, `2026-11-30`, gồm PR #18) |
|---|---|---|---|
| **Môi trường & điều kiện đo** | In-process `TestClient`, PostgreSQL 16.9 local (`127.0.0.1`), giả lập `+120 ms` trong `connect()`, `N = 1` sau login | Render Singapore (`dep-dbqplvbrjlhs73a3nvog`), Neon PG, HTTP công khai | Render Singapore (`e7869e3`), Neon PG, HTTP công khai (`N = 20` warm tuần tự + `N = 20` `c=4`) |
| **HTTP RTT nền (`GET /config`)** | `0 ms` (in-process) | Median `277 / 319 ms` (`cases.jsonl`: `312 ms`) | Median **`303.36 ms`** (mean `297.38 ms`, p95 `340.50 ms`) |
| **Kiểm tra DB (`GET /health`)** | Trước sửa `250 ms` → Sau sửa `45 ms` (`1` lượt) | Median `2,235 / 2,260 ms` (`cases.jsonl`: `2,228 ms`, excess ~`1,958 / 1,941 ms`) | Median **`1,116.11 ms`** (excess `+812.75 ms`, **giảm ~50%**) |
| **Đọc 1 ticket (`GET /tickets/{id}`)** | **`623.13 ms → 15.58 ms`** (`GET /tickets/1`; lượt trước đó `449.42 → 10.13 ms`) | Chưa tách riêng đo đọc 1 ticket (`GET /tickets` 401: `807 ms`; các thao tác ghi ticket: `4,399–13,264 ms`) | `GET /tickets/10`: Median **`2,372.03 ms`** (`c=1`), **`2,398.95 ms`** (`c=4`, p95 `3,204.28 ms`) |
| **Đọc danh sách ticket (`GET /tickets`)** | Không đo trong vòng lặp `623 → 16 ms` | Không có số đo danh sách đã đăng nhập trong bộ `2026-11-12` | `GET /tickets` (10 ticket): Median **`6,137.62 ms`** (p95 `6,408.87 ms`) |

## 5. Giải thích nguyên nhân kỹ thuật: vì sao Render không xuống ~16 ms

1. **Khác biệt mô hình cục bộ vs production:** `profile_api.py` chạy in-process (`TestClient`, `0 ms` HTTP RTT) trên PostgreSQL local (`< 1 ms` mỗi truy vấn SQL) và chỉ chèn `120 ms` vào `psycopg.connect()`. Khi pool loại bỏ thao tác `connect()`, 6 câu SQL trên máy local chỉ tốn `< 1 ms` mỗi câu nên tổng thời gian còn `15.58 ms`.
2. **Độ trễ mạng HTTP công khai (~303 ms):** Mọi request từ client tới Cloudflare/Render đều chịu ~`303.36 ms` RTT (thể hiện qua `GET /config` không chạm DB).
3. **Chi phí mỗi round-trip SQL Render ↔ Neon (~220–280 ms/truy vấn):** Khác với local PG `< 1 ms`, mỗi round-trip SQL giữa container Render và Neon Postgres trên production vẫn tốn vài trăm ms (tổng excess trên `/health` là `+812.75 ms` cho `check_connection` + `SELECT 1` + commit). Connection pool của PR #18 đã **xóa chi phí TCP/TLS/SCRAM handshake lặp lại** (giúp `/health` giảm một nửa từ `~2.24 s` xuống `~1.12 s`), nhưng **không thể xóa độ trễ round-trip của từng câu SQL**.
4. **`ConnectionPool.check_connection` + 2 DB lease cho mỗi request đọc ticket:**
   - Trong `app/postgres.py:29`, pool dùng `check=ConnectionPool.check_connection`, phát sinh thêm 1 `SELECT 1` mỗi lần mượn lease.
   - Trong `app/routers/tickets.py:59-79, 115-118` và `app/dependencies.py:175, 219`, cả `GET /tickets/{id}` và `GET /tickets` đều mở **2 lease tuần tự**: Lease #1 (`current_user` → `store.get_user_credentials`) và Lease #2 (`get_ticket` hoặc `list_tickets`).
   - Do đó `GET /tickets/10` thực thi **6 lệnh SQL** (`2 check_connection + 1 user + 1 ticket + 1 comments + 1 attachments`), mất ~`2.07 s` server/DB + ~`0.30 s` HTTP RTT ≈ **`2.37 s`**.
5. **Truy vấn N+1 trong `_ticket_dict()` (`app/store.py:1097-1115, 1230`):**
   - `list_tickets` lấy danh sách ticket rồi lặp `[ _ticket_dict(connection, row) for row in rows ]`, mỗi ticket bắn thêm **2 câu SQL** (`comments` và `ticket_attachments`).
   - Với `10` ticket hiển thị cho tài khoản `admin` (`thinh`), `GET /tickets` thực thi **`24` lệnh SQL** (`2 check_connection + 1 user + 1 tickets + 10×2 comments/attachments`), làm thời gian server/DB đội lên `+5,834.26 ms` (tổng **`6,137.62 ms`**).
- **Hướng tối ưu tiếp theo cho Issue #17 (ghi nhận kiến trúc, không sửa `app/` trong M1):** gom truy vấn N+1 trong `list_tickets` bằng `JOIN`/`ANY(...)`, xem xét gộp bước kiểm tra session + đọc ticket hoặc giảm `check_connection` không cần thiết trên kết nối mới dùng gần đây.
