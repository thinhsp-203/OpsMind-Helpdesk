# Đối chiếu Minh chứng SHA, Deploy ID & Rà soát Ca Đặc thù (Tuần 10)

- **Người lập & rà soát:** Phạm Đức Trung (`MSSV: 24TX810031`)
- **Ngày hoàn tất đối chiếu:** 16/12/2026
- **Phạm vi:** Lượt đo thực tế trên Render ngày 15/12/2026 (`docs/verification/2026-12-15/week10-render-36cases-live/`)

---

## 1. Minh chứng SHA, Commit & Thông số Triển khai Render

| Thành phần đối chiếu | Giá trị xác thực | Ghi chú truy nguyên |
| :--- | :--- | :--- |
| **Môi trường đích** | `https://opsmind-helpdesk-a7ke.onrender.com` | Web Service trên Render (`srv-d6498fh42bec73d2zehg`) |
| **Bản triển khai lúc chạy đo (`12:33:14 UTC`)** | Runtime commit `022d407` *(đã cuộn khỏi cửa sổ log gần nhất trên Render)* | Xác thực trực tiếp qua HTTP response headers (`date`, `rndr-id`) lúc `2026-12-15T12:33:14Z` (`19:33:14 GMT+7`) trong `raw_responses.jsonl` |
| **Render Deploy ID đối chiếu kế tiếp** | `dep-dcgj94rtqb8s73au2t20` | Bản deploy của commit `0144452` (build `12:36:39 UTC`, Live `12:38:20 UTC` ngày `15/12/2026`, sau lượt đo 5 phút; chỉ gộp `docs/` PR #26, giữ nguyên toàn bộ runtime code của `022d407`) |
| **Thời điểm chạy đánh giá (UTC)** | `2026-12-15T12:33:14.154193+00:00` | Tương ứng `19:33:14` giờ Việt Nam (`UTC+7`) |
| **Commit vá định tuyến 8 ca CLARIFY** | `022d407` | Sửa `app/assistant_policy.py`, `app/rag.py`, `app/routers/rag.py`, `data/assistant_runbooks.json` |
| **Commit gộp PR #26 (mốc ngày chấm)** | `0144452` | Xác nhận mốc `10/12`, `11/12` và giữ mốc lịch sử Render cũ `07/12/2026` |
| **Commit gộp PR #29 (chuẩn hóa OOS & review)** | `05f98d6` | Đồng bộ `semantic-review/` và tách riêng `in_scope_metrics` / `oos_metrics` |
| **Commit HEAD đối chiếu** | `05f98d645c35236f6f2fa1dd4afb52500f4e6bd1` | Nhánh `main` sau khi gộp PR #29 |
| **Bộ dữ liệu đánh giá (`v1.1.0-with-oos`)** | `data/evaluation/independent_30_plus_oos_cases.json` | `36` ca (`30` in-scope + `6` OOS), `26,779` bytes |
| **SHA-256 Dataset (LF & Raw)** | `ea70ee7d83cb0025f9307f7944deadd164ef5d916f8e7d50ea614d8ab656cfce` | Khớp tuyệt đối trong `dataset_audit.json` và `SCORING_SHEET.md` |
| **Tính toàn vẹn HTTP Response** | `36/36` bản ghi (`http_status=200`) | Lưu đầy đủ `response_headers` và `raw_http_body` trong `raw_responses.jsonl` |
| **Header phản hồi mẫu từ Render** | `{"date": "Tue, 15 Dec 2026 12:30:26 GMT", "rndr-id": "ed26abbe-48a4-43ed", "server": "cloudflare", "x-render-origin-server": "uvicorn", "cf-ray": "a6a575918e38ddc0-HKG"}` | Trích trực tiếp từ `raw_responses.jsonl` |

---

## 2. Kết quả Rà soát `EVAL-01`, `EVAL-20` và `EVAL-10`

### 2.1. `EVAL-01` và `EVAL-20` giữ trạng thái `CLARIFY` (Hành vi chủ đích — Fail-Closed)
- **Bằng chứng HTTP response (`raw_responses.jsonl`):**
  - `EVAL-01`: `HTTP 200`, `state = "CLARIFY"`, `retrieved_sources = []`, trả về 3 câu hỏi xác minh: ['Máy báo mất liên kết hay đã kết nối?', 'Chỉ một máy hay nhiều máy bị?', 'Tài nguyên nội bộ có truy cập được không?'].
  - `EVAL-20`: `HTTP 200`, `state = "CLARIFY"`, `retrieved_sources = []`, trả về 3 câu hỏi xác minh: ['Máy in nối USB hay qua mạng?', 'Chỉ máy bạn hay nhiều người không in được?', 'Bảng điều khiển máy in có báo lỗi không?'].
- **Căn cứ kỹ thuật:** Theo `docs/ASSISTANT_SPEC_V1.md` (R03, R04, R14) và các ca kiểm thử khóa hành vi trong `tests/test_api.py` (`test_diagnostic_questions_and_session_context`, `test_diagnostics_do_not_escalate_weather_or_claim_cable_failure`), các mô tả triệu chứng tổng quát về mất mạng dây LAN hoặc máy in Offline không được tự động phát runbook ở lượt đầu khi chưa làm rõ phạm vi ảnh hưởng và trạng thái đèn/cổng vật lý.
- **Kết luận:** Giữ nguyên cơ chế `CLARIFY` cho `EVAL-01` và `EVAL-20`; ghi nhận đây là chặn an toàn (`policy_intercepted = 2/30`), tách biệt hoàn toàn với từ chối ngoài phạm vi (`FalseRefusal = 0/30`).

### 2.2. `EVAL-10` chưa truy xuất đúng `slow_network_latency.md` trên Render
- **Bằng chứng HTTP response (`raw_responses.jsonl`):** `HTTP 200`, `state = "KB_GROUNDED"` (đã thoát khỏi chặn `CLARIFY`), nhưng Top-3 trả về `['ethernet_cable_disconnect.md', 'usb_peripheral_not_recognized.md', 'erp_accounting.md']` (`top1_score = 14.7938`).
- **Nguyên nhân gốc rễ:** Tệp `data/knowledge/slow_network_latency.md` đã được bổ sung cụm từ khóa tốc độ tải file (`10MB/s`, `tốc độ tải file`, `băng thông thấp`) ở commit `022d407`, nhưng hàm `seed_builtin_knowledge()` trong `app/store.py` không ghi đè nội dung các tài liệu built-in đã tồn tại trong cơ sở dữ liệu sản xuất trên Render cho đến khi quản trị viên bấm **Reindex** trên giao diện quản trị. Do đó, chỉ mục BM25 trên Render vẫn chấm điểm trên bản văn bản cũ và ưu tiên `ethernet_cable_disconnect.md` vì trùng cụm *"dây mạng"*.
- **Kết luận:** Ghi nhận điểm trung thực `F=0, A=0, S=1` trên lượt đo trước Reindex; đề xuất thao tác Reindex tài liệu `slow_network_latency.md` trên trang quản trị Render ở đợt bảo trì tiếp theo.
