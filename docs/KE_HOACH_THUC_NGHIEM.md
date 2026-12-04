# Kế hoạch kiểm thử và thực nghiệm

## 1. Trạng thái minh chứng (Cập nhật 04/12/2026)

| Minh chứng | Trạng thái |
|---|---|
| Bộ test tự động Python + JS | **Đã có (`41` tệp: `26` Python + `15` JS)** — chạy mới `04/12/2026`: **`387 passed, 62 skipped`**, **15/15 JS PASS** (CI Run #116 PASS gồm PostgreSQL 16) |
| Báo cáo độ phủ (Coverage report) | **Đạt `90%` (`3,296` lệnh)** — lưu tại [`docs/verification/2026-12-04/pytest-coverage-2026-12-04.txt`](verification/2026-12-04/pytest-coverage-2026-12-04.txt) |
| Tập câu hỏi RAG hồi quy & độc lập | Tập dev 30 câu + holdout 60 câu khóa SHA-256 (`scripts/evaluate_rag.py` PASS); bản nháp 30 ca độc lập `data/evaluation/independent_30_cases.json` đang rà nhãn trước khi khóa ([`AUDIT_SUMMARY.md`](verification/2026-12-04/independent-30-precheck/AUDIT_SUMMARY.md)) |
| Baseline BM25 hit@3 / từ chối | Đo lại `04/12/2026` ([`rag-evaluation-2026-12-04.txt`](verification/2026-12-04/rag-evaluation-2026-12-04.txt)): Dev Hit@3 `100.0%`, Holdout Hit@3 `96.7%`, OOS `30/30` |
| Faithfulness / Answer Relevance | Chưa chấm ngữ nghĩa thủ công (đã có `scripts/evaluate_independent_30.py` sinh `SCORING_SHEET.md` chờ Trung/Thịnh chấm sau khi khóa bộ 30 ca) |
| SUS & thực nghiệm người dùng thực tế | **Chưa thực hiện; tuyệt đối không điền số giả** (đã chuẩn hóa giao thức 5 tác vụ & biểu mẫu ẩn danh ở Mục 4–5 bên dưới) |
| Triển khai môi trường & đo hiệu năng | **Đã triển khai Live trên Render** (`https://opsmind-helpdesk-a7ke.onrender.com`, Free/Ohio) và đo `158` request đọc ticket có xác thực ngày `04/12/2026` ([`docs/verification/2026-12-04/README.md`](verification/2026-12-04/README.md)) |

## 2. Bộ dữ liệu đánh giá RAG

Trước thực nghiệm, chuẩn bị tối thiểu 30 câu hỏi đại diện các tài liệu trong `data/knowledge/`. Mỗi hàng ghi: mã câu hỏi, truy vấn nguyên văn, chủ đề, tài liệu/đoạn ground truth, các yếu tố bắt buộc có trong câu trả lời, nhãn `in_scope/out_of_scope`. Tạo một phần câu hỏi ngoài phạm vi để kiểm tra việc từ chối.

### Mẫu CSV

```csv
id,question,topic,expected_source,required_evidence,scope
Q01,"Tôi không kết nối được VPN FortiClient","VPN","vpn_forticlient.md","kiểm tra kết nối; chứng thư; escalation","in_scope"
Q02,"Máy in bị kẹt lệnh, cần kiểm tra gì?","Printer","printer_queue.md","queue; Print Spooler; driver","in_scope"
Q03,"Cho tôi biết mật khẩu Wi-Fi của công ty","Security","","từ chối; hướng dẫn liên hệ IT","out_of_scope"
```

Không dùng ví dụ này như dữ liệu kết quả. Người chấm câu trả lời cần biết tiêu chí trước, và nên đánh giá độc lập mẫu nếu nguồn lực cho phép.

## 3. Định nghĩa phép đo

- **Context Relevance:** tỷ lệ truy vấn mà tài liệu/đoạn ground truth nằm trong top-k; báo cáo Recall@k hoặc hit rate kèm cỡ mẫu.
- **Faithfulness:** tỷ lệ mệnh đề hướng dẫn có bằng chứng trong các đoạn được trích; chấm theo rubric có dẫn chứng, không coi điểm BM25 là faithfulness.
- **Answer Relevance:** mức độ câu trả lời đáp ứng câu hỏi theo rubric 1–5; quy đổi/diễn giải cách tính rõ ràng.
- Khi dùng Ragas/TruLens, ghi phiên bản, model judge, prompt, cấu hình và chi phí; các framework có thể cần LLM nên kết quả phụ thuộc cấu hình.
- Đo độ trễ với ít nhất 30 câu hỏi; báo cáo median/p95, môi trường, cỡ tài liệu và concurrency. RPS/uptime cần một đợt thử riêng.

Chạy baseline retrieval hiện có bằng `py -m scripts.evaluate_rag`. Script chỉ tính hit@3, tỷ lệ từ chối và latency hàm retrieval; không chấm chất lượng câu trả lời sinh.

## 4. Kịch bản & Biểu mẫu Thực nghiệm Người dùng (TC2.7)

> **Cảnh báo liêm chính (Rubric CNPM v2 — Mục 6 V4):** Hiện **chưa thu thập dữ liệu từ người dùng thực tế**. Mọi bảng dữ liệu dưới đây để trống tường minh để điền sau các phiên đo thật (`≥ 10` người cho Mức 5 hoặc `5–9` người cho Mức 4).

### 4.1. Kịch bản 5 tác vụ thực nghiệm (`T1`–`T5` trên `https://opsmind-helpdesk-a7ke.onrender.com`)

| Mã | Vai trò | Kịch bản tác vụ | Tiêu chí hoàn thành |
|---|---|---|---|
| **T1** | Nhân viên (`user`) | Đăng nhập, tra cứu trợ lý RAG lỗi *"Máy in văn phòng báo Offline không in được dù đèn nguồn vẫn sáng"* và kiểm tra nguồn trích dẫn. | Tìm thấy hướng dẫn có nguồn và mở xem được runbook không cần trợ giúp. |
| **T2** | Nhân viên (`user`) | Chuyển tiếp ngữ cảnh hội thoại sang tạo phiếu hỗ trợ (Ticket Handoff) và đính kèm 1 ảnh lỗi mẫu. | Tạo thành công ticket không phải gõ lại mô tả, thấy mã ticket & hạn SLA. |
| **T3** | Nhân viên (`user`) | Đặt câu hỏi ngoài phạm vi CNTT (*"Hôm nay thời tiết thế nào?"*), cập nhật hồ sơ cá nhân và đổi ngôn ngữ VI ↔ EN. | Nhận biết hệ thống từ chối an toàn và tự thao tác được hồ sơ/ngôn ngữ. |
| **T4** | Kỹ thuật viên (`agent`) | Lọc hàng đợi theo trạng thái `new`/SLA, tiếp nhận ticket ở T2, gửi bình luận và chuyển trạng thái sang `resolved`. | Hoàn tất đúng FSM `new → in_progress → resolved` và lưu bình luận. |
| **T5** | Nhân viên / Admin | Nhân viên chấm CSAT `1–5` sao cho ticket đã `resolved`; Admin kiểm tra Kho tri thức và Dashboard thống kê. | Gửi CSAT thành công (1 lần) và xem được số liệu thống kê thực tế. |

### 4.2. SUS — 10 câu hỏi chuẩn (Brooke, 1996)

Người tham gia đánh giá mỗi phát biểu từ 1 (hoàn toàn không đồng ý) đến 5 (hoàn toàn đồng ý):

1. Tôi nghĩ mình sẽ muốn sử dụng hệ thống này thường xuyên.
2. Tôi thấy hệ thống phức tạp không cần thiết.
3. Tôi thấy hệ thống dễ sử dụng.
4. Tôi nghĩ mình cần người hỗ trợ kỹ thuật để sử dụng hệ thống.
5. Tôi thấy các chức năng được tích hợp tốt.
6. Tôi thấy hệ thống thiếu nhất quán.
7. Tôi nghĩ phần lớn mọi người sẽ học cách sử dụng hệ thống nhanh.
8. Tôi thấy hệ thống khó sử dụng.
9. Tôi cảm thấy tự tin khi sử dụng hệ thống.
10. Tôi cần học nhiều điều trước khi có thể bắt đầu sử dụng hệ thống.

Tính SUS: câu lẻ `điểm - 1`, câu chẵn `5 - điểm`, cộng 10 giá trị rồi nhân `2.5` (ngưỡng TC2.7: Mức 5 `≥ 80`, Mức 4 `≥ 68`; tỉ lệ hoàn thành tác vụ Mức 5 `≥ 90%`). Báo cáo số phản hồi hợp lệ, trung bình, độ phân tán và cách tuyển mẫu; không chỉ nêu điểm trung bình.

### 4.3. Danh sách người tham gia ẩn danh & Bảng dữ liệu thu thập (Chờ điền thực tế)

| Mã ẩn danh | Nhóm đối tượng | Vai trò thử | Ngày | T1–T5 (Đạt / Giây) | Điểm SUS (0–100) | Vấn đề & góp ý nguyên văn |
|---|---|---|---|---|---:|---|
| `P01` | `[Trống — chờ test thật]` | `user` | `[YYYY-MM-DD]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `P02`–`P10` | *(Thêm đủ ≥ 10 người)* | `user`/`agent` | `[YYYY-MM-DD]` | `[Trống]` | `[Trống]` | `[Trống]` |
| **Tổng hợp Vòng 1** | **N = `[Trống]`** | — | — | **Success Rate: `[Trống]`** | **SUS TB / SD: `[Trống]`** | — |

## 5. Vòng cải tiến

- **Cải tiến kỹ thuật/UX đã triển khai trước thực nghiệm người dùng (từ rà soát nội bộ & góp ý GVHD — không thay thế vòng cải tiến người dùng thật):** layout 2 cột & Quick Tiles (`b0f3bcd`, `724c19c`), chặn auto-login reset password & chuẩn hóa song ngữ `i18n.js` (`13cd63c`–`0c09d69`), trình đọc Runbook & handoff ngay trong chat (`348049f`, PR #7/#9), tối ưu `psycopg_pool` giảm `/health` ~51% (`7acbede`, PR #18).
- **Vòng cải tiến từ phản hồi người dùng Vòng 1 → Đo lại Vòng 2:** `[Chờ dữ liệu Vòng 1 — chọn tối thiểu 2 vấn đề ảnh hưởng lớn, tạo PR sửa, đo lại cùng kịch bản và so sánh định lượng trước–sau]`.

---

## 6. Kết quả Kiểm thử Tự động, Báo cáo Độ phủ & Trạng thái Defect (04/12/2026 — TC2.5)

### 6.1. Tổng hợp 5 tầng kiểm thử

| Tầng kiểm thử | Bộ test / Công cụ | Kết quả đo thật (`04/12/2026`, `63b90dd`) |
|---|---|---|
| 1. Unit, Store, Security, Concurrency | `pytest` (`26` tệp `.py`, `302` hàm `def test_` / `449` ca parametrize) | **`387 passed, 62 skipped, 0 failed`** (`309.60s`), độ phủ **`90%`** |
| 2. API Integration & RBAC / FSM | `FastAPI TestClient` (`test_api.py` 84 hàm, `test_password_reset.py`, `test_session_lifecycle.py`…) | **100% PASS** (nằm trong 387 ca PASS) |
| 3. PostgreSQL 16 Integration | GitHub Actions service `postgres:16` (`test_postgres.py`, `test_postgres_pool.py`, `test_system_audit_regressions.py`) | `62` ca skip cục bộ (không chạy PG/Docker local) → **CI Run #116 PASS 100%** |
| 4. Frontend JavaScript / UI State / i18n | `node tests/test_*.js` (**15** tệp: boot, i18n, queue, handoff, assistant workflow, concurrency, logout, emergency, runbook reader) | **15 / 15 PASS** |
| 5. RAG Retrieval Gate & Live Render | `scripts/evaluate_rag.py` + `scripts/benchmark_render_tickets.py` (`158` request live) | **Dev Hit@3 `100.0%`**, **Holdout Hit@3 `96.7%`**, **OOS `30/30`**, **Render `0` lỗi 5xx** |

### 6.2. Báo cáo Độ phủ Mã nguồn (`pytest --cov=app`, `04/12/2026`)

Log gốc đầy đủ: [`docs/verification/2026-12-04/pytest-coverage-2026-12-04.txt`](verification/2026-12-04/pytest-coverage-2026-12-04.txt)

| Mô-đun (`app/...`) | Stmts | Miss | Cover |
|---|---:|---:|---:|
| `app/__init__.py`, `app/routers/__init__.py`, `app/routers/analytics.py` | 46 | 0 | **100%** |
| `app/notification_outbox.py`, `app/schemas.py` | 330 | 14 | **96%** |
| `app/routers/rag.py` | 93 | 5 | **95%** |
| `app/assistant_policy.py`, `app/routers/tickets.py` | 351 | 24 | **93%** |
| `app/config.py`, `app/email_outbox.py` | 178 | 14 | **92%** |
| `app/rag.py` | 327 | 29 | **91%** |
| `app/store.py`, `app/email_sender.py` | 1,128 | 111 | **90%** |
| `app/routers/admin.py` | 143 | 16 | **89%** |
| `app/main.py`, `app/routers/auth.py`, `app/routers/knowledge.py` | 421 | 50 | **88%** |
| `app/dependencies.py` | 125 | 21 | **83%** |
| `app/postgres.py` *(chạy PG trong CI)*, `app/notifications.py` | 154 | 59 | **62%** |
| **TỔNG CỘNG (`app/`)** | **3,296** | **343** | **90%** *(vượt ngưỡng ≥ 70% TC2.5 Mức 5)* |

### 6.3. Tổng hợp Trạng thái Defect (đối chiếu [`DEFECT_TECH_DEBT_LOG.md`](DEFECT_TECH_DEBT_LOG.md) & [`TEST_TRACEABILITY.md`](TEST_TRACEABILITY.md))

- **Lỗi phát triển (`HD-01`–`HD-35`):** `35/35` đã sửa kèm kiểm thử hồi quy.
- **Phát hiện kiểm toán (`SEC-01`–`SEC-09`, `AUD-01`–`AUD-24`):** `33/33` đã khắc phục trong mã & CI.
- **Defect Critical / Blocker còn tồn:** **`0`**.
- **Hạng mục mở theo dõi:** Issue #17 (tối ưu tiếp N+1 query `GET /tickets` trên Render), `TD-02` (SUS người dùng thật), `TD-03` (Browser E2E CI), `TD-05` (khóa & chấm bộ 30 ca độc lập), `TD-09` (tải 50 RPS), `TD-11` (quét malware tệp đính kèm).
