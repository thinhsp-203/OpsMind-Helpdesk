# Minh chứng đo đọc ticket có xác thực trên Render — 07/12/2026 (hậu Issue #17)

Thư mục này ghi nhận phép đo hiệu năng đọc ticket có xác thực (`GET /tickets/10` và `GET /tickets`) trực tiếp trên dịch vụ Render Live sau khi triển khai bản sửa lỗi truy vấn N+1 của **Issue #17** (`2584ffb`, chạy ở commit `e9a7a85`), kèm nhật ký từng request (`requests.jsonl`), thống kê p50/p95 (`results.json`), dấu vân tay triển khai trước/sau lượt đo (`deployment.json`) và mã băm toàn vẹn (`MANIFEST_SHA256.json`).

## 1. Xác nhận phiên bản triển khai & Dấu vân tay Render Live

- **URL:** `https://opsmind-helpdesk-a7ke.onrender.com` (gói `Free / Ohio`, `x-render-origin-server: uvicorn`, qua CDN `cloudflare` với `cf-cache-status: DYNAMIC`).
- **Deploy ID & Commit Live đo được:** `dep-dcb2sq49v7es738ecaq0` — commit **`e9a7a85e245404d760840aaf11aefaf3543083f4`** (`fix(eval,kb): freeze 30 cases with EVAL-01 LAN basis and complete peer review for all 30 runbooks`, `2026-12-07T10:56:23+07:00`).
- **Thời điểm đo:** `2026-12-07T04:57:22Z` đến `2026-12-07T05:01:40Z` (`11:57:22` – `12:01:40` GMT+7 ngày `07/12/2026`; `captured_at_utc: 2026-12-07T05:01:43.256335+00:00`).
- **Tính ổn định trước và sau lượt đo (`stable_during_run = true`):**
  - `deployment_rechecked_after_measurement = true`, `deployment_stable_during_run = true`.
  - Cả trước lượt đo (`04:57:23–04:57:24 GMT`) và sau lượt đo (`05:01:38–05:01:39 GMT`), `GET /` và `GET /static/app.js` đều giữ nguyên `Last-Modified: Mon, 07 Dec 2026 04:56:28 GMT` (`11:56:28` GMT+7 ngày `07/12/2026`) và cùng `ETag` (`W/"6db866ec132bff97bb0747dfb5d27762"` cho `/`, `W/"92d18a21d3d652ae26c7933a2c229af4"` cho `/static/app.js`).
- **Tổng hợp dấu vân tay HTTP & Git (`deployment.json`):**
  - `GET /` (`index.html`): `53,221` byte (remote SHA-256 `250d151fa163fa56883ba1ad806e8d8481a81da9034b321a25f5073c33bcb9db`), `remote_git_blob_lf = 8355ae3d35b7168f25fcb63ec3841901c6ee0ca0`, `matches_local_lf_sha256 = true`, **`matches_local_git_blob = true`** so với `HEAD` cục bộ (`e9a7a85`).
  - `GET /static/app.js`: `112,156` byte (remote SHA-256 `42af7df678ebd1d6dbab3cdd7ea6f862244b1e5853977684bb5736c28e3dc16d`), `remote_git_blob_lf = 20846902ef39e46c3f5b905cca8c52b7e8bfdd3e`, `matches_local_lf_sha256 = true`, **`matches_local_git_blob = true`** so với `HEAD` cục bộ (`e9a7a85`).
  - `GET /openapi.json`: title `Helpdesk RAG`, version `1.0.0`, `path_count = 52`, `rag_ask_has_post_pr13_docstring = true`.
  - `GET /health` & `GET /config`: HTTP `200`, ổn định qua toàn bộ 30 vòng đo tuần tự.
  - `GET /knowledge`: `total_documents = 32`, `builtin_count = 30`, `builtin_reviewers = ["trung"]`, `all_reviewers = ["trung"]` (`proves_e7869e3_or_newer_builtin_reviewer_trung = true`).
  - `GET /version`: HTTP `404` (`has_version_in_openapi = false`, đúng thiết kế vì Render không công khai endpoint `/version`).
  - Trạng thái Git cục bộ tại thời điểm đo (`local_git_state`): nhánh `thesis_supporting_documents_archive`, `head_sha = e9a7a85e245404d760840aaf11aefaf3543083f4`, `matches_origin_main = true`, `working_tree_status_lines = []` (cây làm việc sạch hoàn toàn).
- **Quan hệ mã nguồn giữa `e9a7a85` và `2584ffb` (Issue #17):**
  - `git diff --stat 2584ffb..e9a7a85` chỉ cập nhật `data/evaluation/DATASET_CARD.md`, `data/evaluation/independent_30_cases.json` (khóa bộ 30 ca đánh giá bởi Phạm Đức Trung) và `27` tệp `data/knowledge/*.md` (bổ sung mục `## Phê duyệt chuyên môn`).
  - **Toàn bộ mã nguồn runtime trong `app/` trên bản Live `e9a7a85` (`dep-dcb2sq49v7es738ecaq0`) trùng khớp 100% với commit `2584ffb`** — nơi chứa bản sửa lỗi truy vấn N+1 của Issue #17 trong `app/store.py` (`_tickets_with_relations()`).
- **Lưu ý minh bạch về lịch sử triển khai sau lượt đo:**
  - `dep-dcb2sq49v7es738ecaq0` (`e9a7a85`) là **bản Deploy Live thực tế được đo trong lượt benchmark này**, thực hiện trước đợt đẩy bản vá `app/store.py` (R5 — suy dẫn `reviewer` cho built-in KB từ Markdown thay vì gán cứng `'trung'`) lên `origin/main`.
  - Sau khi đẩy bản vá R5, Render tự động triển khai bản mới hơn cho thay đổi ở `app/store.py`, nhưng bản **`dep-dcb2sq49v7es738ecaq0`** (`e9a7a85`) vẫn được lưu giữ nguyên vẹn trong lịch sử Render Dashboard với trạng thái **`Deploy succeeded`**.

## 2. Phương pháp đo

- **Công cụ:** `scripts/benchmark_render_tickets.py` (chỉ đọc `GET` sau `POST /auth/login`; không tạo, sửa hay xóa ticket hoặc dữ liệu hệ thống).
- **Lệnh thực thi:**
  ```powershell
  .\.venv\Scripts\python.exe -m scripts.benchmark_render_tickets `
    --base-url https://opsmind-helpdesk-a7ke.onrender.com `
    --username thinh `
    --live-commit e9a7a85e245404d760840aaf11aefaf3543083f4 `
    --deploy-id dep-dcb2sq49v7es738ecaq0 `
    --output-dir docs/verification/2026-12-07/render-benchmark
  ```
- **Tài khoản kiểm thử:** `thinh` (`role = admin`, mật khẩu truyền qua biến môi trường `OPSMIND_BENCHMARK_PASSWORD` trong bộ nhớ tiến trình, không ghi vào tệp). Số ticket hiển thị với tài khoản: `10`, ticket đơn kiểm thử: `id = 10`.
- **Tổng số request ghi nhận trong `requests.jsonl`:** **158 request** (`0` lỗi 4xx/5xx ngoài `GET /version -> 404` chủ đích):
  - `cold_start_probe` (`1` request `GET /`): **`1,632.69 ms`** (HTTP `200`, `53,221` byte, `< 3,000.0 ms` nên `cold_start_detected = false` — service đang ở trạng thái warm khi bắt đầu đo, tách riêng khỏi thống kê warm).
  - `fingerprint` + `auth` (`6` request): `GET /static/app.js` (`200`), `GET /openapi.json` (`200`), `GET /version` (`404` chủ đích), `POST /auth/login` (`200`), `GET /auth/me` (`200`), `GET /knowledge` (`200`).
  - `warmup` (`9` request): `1` preflight `GET /tickets` + `2` vòng warm-up đủ 4 endpoint (`/config`, `/health`, `/tickets/10`, `/tickets`), `ok_count = 9`, loại khỏi thống kê warm.
  - `sequential` (`120` request = `30` mẫu/endpoint, chạy tuần tự `c = 1`, `httpx.Client` dùng HTTP keep-alive connection pooling, không tự retry, timeout `60.0s`).
  - `concurrent4` (`20` request, `concurrency = 4` trên `GET /tickets/10`).
  - `post_check` (`2` request `GET /`, `GET /static/app.js` xác nhận không redeploy giữa chừng).

## 3. Kết quả đo thực tế (`07/12/2026`, `n = 30` tuần tự + `n = 20` đồng thời)

Tất cả các chỉ số dưới đây được trích trực tiếp từ [`results.json`](results.json) (độ trễ end-to-end phía client, p95 tính theo nearest rank):

| Pha | Endpoint | Mẫu | HTTP 200 (`ok_count`) | Lỗi (`error_count`) | Min (ms) | p50 / Median (ms) | Mean (ms) | p95 (ms) | Max (ms) | Payload (byte) | Ước lượng Server+DB (`p50 - /config p50`) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Tuần tự (`c=1`) | `GET /config` *(đối chứng, không DB)* | 30 | 30 | 0 | 299.47 | **535.93** | 557.80 | **740.03** | 1,014.55 | 19 | 0.00 ms |
| Tuần tự (`c=1`) | `GET /health` *(1 lease DB)* | 30 | 30 | 0 | 1,176.88 | **1,369.18** | 1,368.05 | **1,447.32** | 1,536.38 | 40 | +833.25 ms |
| Tuần tự (`c=1`) | `GET /tickets/10` *(đọc 1 ticket, 2 lease DB, 6 SQL)* | 30 | 30 | 0 | 2,319.13 | **2,598.56** | 2,566.29 | **2,765.11** | 2,786.58 | 805 | +2,062.63 ms |
| Tuần tự (`c=1`) | `GET /tickets` *(10 ticket, 2 lease DB, 6 SQL batch)* | 30 | 30 | 0 | 2,395.92 | **2,493.53** | 2,483.24 | **2,559.37** | 2,593.63 | 8,929 | +1,957.60 ms |
| Đồng thời (`c=4`) | `GET /tickets/10` | 20 | 20 | 0 | 2,411.38 | **2,692.34** | 2,843.58 | **3,919.40** | 4,257.17 | 805 | +2,156.41 ms |

## 4. Đối chiếu với mốc cơ sở `04/12/2026` & Phân tích hiệu quả sửa N+1 (Issue #17)

Mốc cơ sở `04/12/2026` được ghi nhận trong [`docs/verification/2026-12-04/README.md`](../../2026-12-04/README.md) và [`docs/verification/2026-12-04/results.json`](../../2026-12-04/results.json) (trên runtime trước `2584ffb`, cùng công cụ `scripts/benchmark_render_tickets.py`, cùng tài khoản `thinh`, cùng `10` ticket hiển thị):

| Pha & Endpoint | Chỉ số | Mốc `04/12/2026` (trước Issue #17) | Mốc `07/12/2026` (`e9a7a85` / `2584ffb`) | Chênh lệch tuyệt đối | Thay đổi (%) |
|---|---|---:|---:|---:|---:|
| Tuần tự `GET /config` | p50 / Median | 267.06 ms | 535.93 ms | +268.87 ms | +100.7% *(RTT mạng nền)* |
| Tuần tự `GET /health` | p50 / Median | 1,098.45 ms | 1,369.18 ms | +270.73 ms | +24.6% |
| Tuần tự `GET /health` | Server+DB excess | +831.39 ms | +833.25 ms | +1.86 ms | +0.2% *(không đổi)* |
| Tuần tự `GET /tickets/10` | p50 / Median | 2,320.10 ms | 2,598.56 ms | +278.46 ms | +12.0% |
| Tuần tự `GET /tickets/10` | Server+DB excess | +2,053.04 ms | +2,062.63 ms | +9.59 ms | +0.5% *(không đổi)* |
| **Tuần tự `GET /tickets` (10 ticket)** | **p50 / Median** | **6,067.62 ms** | **2,493.53 ms** | **-3,574.09 ms** | **-58.9%** |
| **Tuần tự `GET /tickets` (10 ticket)** | **p95** | **6,450.95 ms** | **2,559.37 ms** | **-3,891.58 ms** | **-60.3%** |
| **Tuần tự `GET /tickets` (10 ticket)** | **Server+DB excess** | **+5,800.56 ms** | **+1,957.60 ms** | **-3,842.96 ms** | **-66.3%** |
| Đồng thời `c=4` `GET /tickets/10` | p50 / Median | 2,621.16 ms | 2,692.34 ms | +71.18 ms | +2.7% |

### Giải thích kỹ thuật

1. **Triệt tiêu hoàn toàn truy vấn N+1 trong `list_tickets()` (`2584ffb`):**
   - Trước đây (`04/12/2026`), `list_tickets()` gọi `_ticket_dict()` cho từng dòng ticket, phát sinh `10 × 2 = 20` câu truy vấn riêng lẻ cho `comments` và `ticket_attachments` (tổng cộng **`24` lệnh SQL** cho 10 ticket: `2 check_connection + 1 user + 1 tickets + 10×2`).
   - Sau khi hợp nhất qua `_tickets_with_relations()` trong `app/store.py` (`2584ffb`), `list_tickets()` nạp toàn bộ `comments` và `ticket_attachments` chỉ bằng **2 câu truy vấn batch** (`WHERE ticket_id = ANY(?::int[])` trên PostgreSQL), rút tổng số lệnh SQL xuống còn **`6` lệnh** (`2 check_connection + 1 user + 1 tickets + 1 comments batch + 1 attachments batch`).
2. **Đưa `GET /tickets` về ngang hàng với `GET /tickets/10`:**
   - Nhờ số round-trip SQL giữa Render Ohio và Neon PostgreSQL giảm từ `24` xuống `6` (bằng đúng số round-trip của `GET /tickets/10`), **độ trễ end-to-end p50 của `GET /tickets` giảm từ `6,067.62 ms` xuống `2,493.53 ms` (`-58.9%`)** và phần **Server+DB excess giảm từ `+5,800.56 ms` xuống `+1,957.60 ms` (`-66.3%`)** — ngang mức `GET /tickets/10` (`2,598.56 ms`, excess `+2,062.63 ms`).
   - Kết quả này đạt được ngay cả khi độ trễ mạng nền (`/config` p50) trong phiên đo ngày `07/12` cao hơn phiên `04/12` (`535.93 ms` so với `267.06 ms`), được phản ánh nhất quán ở mức Server+DB excess gần như bất biến của `/health` (`+831.39 ms -> +833.25 ms`) và `/tickets/10` (`+2,053.04 ms -> +2,062.63 ms`).
3. **Giới hạn hiện tại được xác nhận rõ ràng:**
   - Phần chi phí còn lại (`~1,958–2,063 ms` Server+DB excess cho cả `GET /tickets` và `GET /tickets/10`) đến từ `2` lần mượn kết nối tuần tự (`get_current_user` + route handler) cùng `check=ConnectionPool.check_connection` (`SELECT 1` mỗi lease) qua kết nối cross-region Render Ohio ↔ Neon Postgres. Hồ sơ không phóng đại hay che giấu chi phí này.

## 5. Placeholder ảnh chụp Render Dashboard (`Deploy ID: dep-dcb2sq49v7es738ecaq0`, commit `e9a7a85`)

> **Trạng thái ảnh chụp Render Dashboard (chờ bổ sung thủ công):**
>
> - **Mục tiêu cần đính kèm:** Ảnh chụp màn hình Render Dashboard (`opsmind-helpdesk-a7ke`) hiển thị bản triển khai **`Deploy ID: dep-dcb2sq49v7es738ecaq0`** ứng với commit **`e9a7a85`** (`fix(eval,kb): freeze 30 cases with EVAL-01 LAN basis and complete peer review for all 30 runbooks`, trạng thái **`Deploy succeeded`**, dấu thời gian khớp `Last-Modified: Mon, 07 Dec 2026 04:56:28 GMT` / `11:56:28` GMT+7).
> - **Placeholder:** `[Chờ Thịnh hoặc Huy đính kèm ảnh chụp màn hình Render Dashboard tại đây]`
> - **Ghi chú:** Do bản vá `app/store.py` (R5) được đẩy lên `origin/main` sau khi phép đo M2 kết thúc, bản `dep-dcb2sq49v7es738ecaq0` (`e9a7a85`) vẫn nằm nguyên trong danh sách lịch sử Deploy trên Render Dashboard để đối chiếu trực tiếp. Không tạo ảnh giả hoặc sửa ghép ảnh.

## 6. Hồ sơ kèm theo trong thư mục `2026-12-07/render-benchmark/`

Danh mục dưới đây khớp 1:1 với toàn bộ 4 tệp trong [`MANIFEST_SHA256.json`](MANIFEST_SHA256.json):

- [`README.md`](README.md) — báo cáo tổng hợp dấu vân tay `e9a7a85` (`dep-dcb2sq49v7es738ecaq0`), kết quả đo `158` request và đối chiếu Issue #17 với mốc `04/12/2026`.
- [`deployment.json`](deployment.json) — dấu vân tay HTTP trước/sau lượt đo (`/` và `/static/app.js`), Git blob LF SHA-1/SHA-256, `/openapi.json`, `/knowledge`, `local_git_state` tại `e9a7a85` và `commit_identification`.
- [`requests.jsonl`](requests.jsonl) — toàn bộ `158` bản ghi request theo pha (`cold_start_probe`, `fingerprint`, `auth`, `warmup`, `sequential`, `concurrent4`, `post_check`).
- [`results.json`](results.json) — thống kê Min, p50/Median, Mean, p95, Max, `ok_count`/`error_count`, payload và Server+DB excess tính trực tiếp từ `requests.jsonl`.
- [`MANIFEST_SHA256.json`](MANIFEST_SHA256.json) — mã băm SHA-256 và dung lượng byte trên đĩa cho tất cả 4 tệp hồ sơ trên.
