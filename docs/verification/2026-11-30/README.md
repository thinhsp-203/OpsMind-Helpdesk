# Minh chứng kiểm tra hiệu năng Render — 30/11/2026 (R2)

Thư mục này lưu bằng chứng đo thực nghiệm hiệu năng đọc ticket trực tiếp trên dịch vụ Render production `https://opsmind-helpdesk-a7ke.onrender.com/` sau khi đồng bộ worktree về `origin/main` (`7469366` → `e7869e3`). Xem phân tích chi tiết và bảng đối chiếu 3 cột tại [SUMMARY.md](SUMMARY.md).

## Danh sách tệp trong hồ sơ

- [deployment.json](deployment.json): dấu vân tay triển khai thực tế tại thời điểm đo (`GET /`, `GET /static/app.js` SHA-256 & Git blob, `GET /openapi.json`, `GET /version` = `404`, `GET /knowledge` xác nhận `reviewer = "trung"` của commit `e7869e334101bfc94006771b07bfdb51491f8263`, cùng `Last-Modified: Mon, 30 Nov 2026 07:03:14 GMT` và tham chiếu chéo mốc `a128aa7` / `829abfa`).
- [requests.jsonl](requests.jsonl): nhật ký thô từng request HTTP (`112` dòng gồm `cold_start_probe`, `fingerprint`, `auth`, `warmup`, `sequential` `N=20`, và `concurrent4` `N=20`; không chứa mật khẩu, JWT hay header `Authorization`).
- [results.json](results.json): thống kê tổng hợp tính trực tiếp từ `requests.jsonl` (`count`, `ok_count`, `error_count`, `status_breakdown`, `min_ms`, `median_ms`, `mean_ms`, `p95_ms` nearest-rank, `max_ms`, `payload_bytes`, `server_db_excess_ms`) và thông tin môi trường/đồng bộ.
- [SUMMARY.md](SUMMARY.md): báo cáo tóm tắt (tiếng Việt), bảng kết quả `N=20` & `concurrency=4`, bảng đối chiếu 3 cột với thí nghiệm local (`623.13 → 15.58 ms`) và Render trước pool (`a128aa7`), cùng giải thích nguyên nhân gốc rễ.

## Lệnh tái lập

Từ thư mục gốc repository (PowerShell), truyền mật khẩu tài khoản kiểm thử `thinh` qua biến môi trường runtime:

```powershell
$env:OPSMIND_BENCHMARK_PASSWORD = "<runtime-password>"
py scripts/benchmark_render_tickets.py --iterations 20 --warmup 1 --concurrency 4 --concurrent-requests 20 --output-dir docs/verification/2026-11-30
```

## Giới hạn & lưu ý minh bạch

- Phép đo hoàn toàn **chỉ đọc** (`POST /auth/login` + các endpoint `GET`), không thay đổi dữ liệu production và không tạo tải `POST /rag/ask`.
- Render không cung cấp endpoint `/version` (`404`) hoặc `deployId` trên header HTTP công khai; danh tính commit `e7869e3` được xác chứng bằng hành vi `GET /knowledge` (`reviewer="trung"`), `Last-Modified` (`07:03:14 GMT`), OpenAPI docstring và Git blob tài nguyên tĩnh.
- Số liệu trên phản ánh độ trễ đầu-cuối từ client tới Render Singapore + Neon Postgres tại thời điểm `2026-11-30T07:45–07:49Z` với tập 10 ticket đang hoạt động dưới quyền `admin` (`thinh`), không thay thế cho phép đo tải `POST /rag/ask` (NFR-01).
