# Báo Cáo Bổ Sung Tuần 7 — Hoàn Thiện 4 Hạng Mục Góp Ý (07/12/2026)

- **Đề tài:** Xây dựng Hệ thống Service Desk Nội bộ Tích hợp RAG Hỗ trợ Tự phục vụ Sự cố CNTT (`OpsMind-Helpdesk`)
- **Kho mã nguồn:** https://github.com/thinhsp-203/OpsMind-Helpdesk
- **Môi trường triển khai Live:** https://opsmind-helpdesk-a7ke.onrender.com
- **Ngày tổng hợp:** `07/12/2026` *(đối chiếu trên nền `d97eae5` + `e9a7a85` + `2584ffb` + gộp PR #24 tại `1a3bfd0` + bản sửa R4/R5 và hồ sơ `docs/verification/2026-12-07/`)*
- **Tài liệu liên kết:** [Chỉ mục hồ sơ 07/12/2026](../verification/2026-12-07/README.md) | [Nhật ký sử dụng AI](../AI_USAGE_LOG.md) | [Runbook duyệt chuyên môn](../RUNBOOK_DUYET_CHUYEN_MON.md) | [Mục lục tài liệu](../README.md)

> **Nguyên tắc liêm chính học thuật (Rubric V4):** Mọi số liệu hiệu năng, mã băm SHA-256 và kết quả truy xuất trong báo cáo này đều trích xuất trực tiếp từ đầu ra chạy thật của kịch bản kiểm thử trong kho mã nguồn. Các cột chấm ngữ nghĩa thủ công của người thật (`SCORING_SHEET.md`), phiếu phê duyệt trợ lý có cấu trúc (`NET-*`, `PRINT-*` trong `data/assistant_runbooks.json`), ảnh chụp Render Dashboard của bản đo `e9a7a85` và các khoảng trống log lịch sử chưa thu thập được **giữ nguyên trạng thái trống / chờ con người thực hiện**, tuyệt đối không điền thay hoặc suy diễn.

---

## 1. Tóm tắt ánh xạ 4 hạng mục góp ý Tuần 7 của giảng viên

| Hạng mục góp ý Tuần 7 | Trạng thái kỹ thuật & hồ sơ | Bằng chứng nội bộ (Relative Link) | Liên kết trực tiếp trên GitHub `main` |
|---|---|---|---|
| **(1) Đo đọc ticket có xác thực trên Render đúng SHA Live** *(Thịnh, Huy hỗ trợ hồ sơ)* | **Đã hoàn tất đo thực nghiệm trên `e9a7a85` (`dep-dcb2sq49v7es738ecaq0`)**; còn **1 placeholder ảnh Dashboard** chờ Thịnh/Huy đính kèm | [`2026-12-07/render-benchmark/README.md`](../verification/2026-12-07/render-benchmark/README.md), [`results.json`](../verification/2026-12-07/render-benchmark/results.json), [`deployment.json`](../verification/2026-12-07/render-benchmark/deployment.json) | [render-benchmark (`main`)](https://github.com/thinhsp-203/OpsMind-Helpdesk/tree/main/docs/verification/2026-12-07/render-benchmark) |
| **(2) Nhật ký sử dụng AI & Prompt toàn đội** *(Huy, Trung, Thịnh)* | **Đã gộp PR #24 (`1a3bfd0`) vào `main`**, giữ nguyên `TRUNG_PROMPT_LOG.txt` (`166c569`), bổ sung `trung_prompt.md` (`d97eae5`) và `A009`–`A023` của Thịnh (`04/12 chiều–07/12`), đồng bộ `AI_USAGE_LOG.md` & `docs/README.md`; còn các khoảng trống lịch sử giữ `(C)` | [`2026-12-07/thinh-prompt-log/README.md`](../verification/2026-12-07/thinh-prompt-log/README.md), [`2026-12-07/trung_prompt.md`](../verification/2026-12-07/trung_prompt.md), [`2026-12-03/README.md`](../verification/2026-12-03/README.md), [`AI_USAGE_LOG.md`](../AI_USAGE_LOG.md) | [thinh-prompt-log 07/12 (`main`)](https://github.com/thinhsp-203/OpsMind-Helpdesk/tree/main/docs/verification/2026-12-07/thinh-prompt-log) · [trung_prompt.md (`main`)](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/main/docs/verification/2026-12-07/trung_prompt.md) · [2026-12-03 (`main`)](https://github.com/thinhsp-203/OpsMind-Helpdesk/tree/main/docs/verification/2026-12-03) · [PR #24](https://github.com/thinhsp-203/OpsMind-Helpdesk/pull/24) |
| **(3) Khóa bộ 30 ca độc lập & chạy đánh giá + bảng chấm** *(Trung khóa & chấm Render, Thịnh chạy chẩn đoán & Local)* | **Trung đã khóa `1.0.0-frozen` (`e9a7a85`, `EVAL-01` LAN) và chấm đủ `30/30` ca kèm lý do trên Render (`38928c5`–`b2afbea`)**; Thịnh bổ sung thêm lượt chẩn đoán Policy (`independent-30-render-diagnostic/`) và Local BM25 (`independent-30-local/`, Hit@3 `96.7%`) | [`independent_30_cases.json`](../../data/evaluation/independent_30_cases.json), [`DATASET_CARD.md`](../../data/evaluation/DATASET_CARD.md), [`independent-30-render/SCORING_SHEET.md`](../verification/2026-12-07/independent-30-render/SCORING_SHEET.md), [`independent-30-render-diagnostic/SCORING_SHEET.md`](../verification/2026-12-07/independent-30-render-diagnostic/SCORING_SHEET.md), [`independent-30-local/SCORING_SHEET.md`](../verification/2026-12-07/independent-30-local/SCORING_SHEET.md) | [independent_30_cases.json (`main`)](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/main/data/evaluation/independent_30_cases.json) · [independent-30-render đã chấm (`main`)](https://github.com/thinhsp-203/OpsMind-Helpdesk/tree/main/docs/verification/2026-12-07/independent-30-render) · [independent-30-render-diagnostic (`main`)](https://github.com/thinhsp-203/OpsMind-Helpdesk/tree/main/docs/verification/2026-12-07/independent-30-render-diagnostic) · [independent-30-local (`main`)](https://github.com/thinhsp-203/OpsMind-Helpdesk/tree/main/docs/verification/2026-12-07/independent-30-local) |
| **(4) Duyệt chuyên môn Runbook & đồng bộ UI** *(Trung duyệt 30/30 KB kèm nhận xét riêng, đồng bộ `app/store.py` & hồ sơ)* | **Trung đã ký duyệt `30/30` tệp `data/knowledge/*.md` kèm nhận xét riêng (`5039473`, `e9a7a85`, `38928c5`)**; đã vá `app/store.py` suy diễn `reviewer` từ Markdown + 4 test hồi quy; giữ `data/assistant_runbooks.json` `pending_specialist_review` (`0` approved) | [`RUNBOOK_DUYET_CHUYEN_MON.md`](../RUNBOOK_DUYET_CHUYEN_MON.md), [`app/store.py`](../../app/store.py), [`tests/test_store.py`](../../tests/test_store.py), [`data/assistant_runbooks.json`](../../data/assistant_runbooks.json) | [RUNBOOK_DUYET_CHUYEN_MON.md (`main`)](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/main/docs/RUNBOOK_DUYET_CHUYEN_MON.md) · [app/store.py (`main`)](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/main/app/store.py) |

---

## 2. Chi tiết thực hiện từng hạng mục

### 2.1. Hạng mục 1 — Đo đọc ticket có xác thực trên Render Live (hậu Issue #17)

1. **Bối cảnh sửa lỗi hiệu năng trước khi đo:**
   - Tại mốc cơ sở ngày `04/12/2026` ([`docs/verification/2026-12-04/README.md`](../verification/2026-12-04/README.md)), phép đo có xác thực trên Render ghi nhận `GET /tickets` (10 ticket) tốn **`6,067.62 ms`** (p95 `6,450.95 ms`, Server+DB excess `+5,800.56 ms`) do truy vấn N+1 trong `_ticket_dict()` phát sinh `24` câu SQL cho 10 ticket.
   - Commit [`2584ffb`](https://github.com/thinhsp-203/OpsMind-Helpdesk/commit/2584ffb183a1dd8bcbc2c83a64fb853b2bd137e7) (`06/12/2026`) đã hợp nhất hàm `_tickets_with_relations()` trong [`app/store.py`](../../app/store.py) để nạp `comments` và `ticket_attachments` bằng 2 truy vấn batch (`WHERE ticket_id = ANY(?::int[])`), rút số lệnh SQL của `GET /tickets` từ `24` xuống **`6`** (bằng với `GET /tickets/10`).
2. **Xác nhận phiên bản Live & Dấu vân tay trước/sau lượt đo (`07/12/2026`):**
   - Thực thi [`scripts/benchmark_render_tickets.py`](../../scripts/benchmark_render_tickets.py) trên bản Render Live **`e9a7a85`** (`dep-dcb2sq49v7es738ecaq0`, `Last-Modified: Mon, 07 Dec 2026 04:56:28 GMT`) trước khi đẩy các bản vá tài liệu/code R5.
   - `git diff --stat 2584ffb..e9a7a85` chỉ gồm tài liệu đánh giá và 27 tệp `data/knowledge/*.md`; **toàn bộ mã runtime `app/` trên `e9a7a85` trùng khớp 100% với `2584ffb`**.
   - [`deployment.json`](../verification/2026-12-07/render-benchmark/deployment.json) xác nhận `stable_during_run = true`, `matches_local_git_blob = true` cho cả `GET /` (`53,221` byte) và `GET /static/app.js` (`112,156` byte), `GET /knowledge` trả `30` built-in runbook với `builtin_reviewers = ["trung"]`, `local_git_state.head_sha == e9a7a85`, `matches_origin_main = true`, `working_tree_status_lines = []`.
3. **Kết quả đo (`158` request, `0` lỗi ngoài `GET /version -> 404` chủ đích):**

| Pha & Endpoint | Số mẫu (`ok_count` / `error_count`) | Mốc `04/12/2026` (p50) | Mốc `07/12/2026` (`e9a7a85`, p50) | p95 `07/12/2026` | Server+DB excess `07/12` | So sánh `07/12` vs `04/12` |
|---|---|---:|---:|---:|---:|---|
| `cold_start_probe` (`GET /`) | `1` (`1/0`) | `37,923.62 ms` *(cold)* | `1,632.69 ms` *(warm)* | — | — | Service warm (`< 3,000 ms`) |
| Tuần tự `GET /config` | `30` (`30/0`) | `267.06 ms` | **`535.93 ms`** | `740.03 ms` | `0.00 ms` | `+268.87 ms` *(RTT mạng nền phiên `07/12`)* |
| Tuần tự `GET /health` | `30` (`30/0`) | `1,098.45 ms` | **`1,369.18 ms`** | `1,447.32 ms` | `+833.25 ms` | Excess gần như không đổi (`+831.39 -> +833.25 ms`) |
| Tuần tự `GET /tickets/10` | `30` (`30/0`) | `2,320.10 ms` | **`2,598.56 ms`** | `2,765.11 ms` | `+2,062.63 ms` | Excess gần như không đổi (`+2,053.04 -> +2,062.63 ms`) |
| **Tuần tự `GET /tickets` (10 ticket)** | **`30` (`30/0`)** | **`6,067.62 ms`** | **`2,493.53 ms`** | **`2,559.37 ms`** | **`+1,957.60 ms`** | **Median giảm `-3,574.09 ms` (`-58.9%`)**, p95 giảm `-60.3%`, excess giảm **`-66.3%`** |
| Đồng thời `c=4` `GET /tickets/10` | `20` (`20/0`) | `2,621.16 ms` | **`2,692.34 ms`** | `3,919.40 ms` | `+2,156.41 ms` | `+71.18 ms` (`+2.7%`) |

4. **Lưu ý minh bạch về triển khai Render sau phép đo:**
   - Đợt đẩy cuối cùng của Tuần 7 bổ sung sửa đổi mã Python trong [`app/store.py`](../../app/store.py) (Hạng mục 4) nên **không** dùng `[skip render]`; Render sẽ tự động triển khai bản mới cho mã `app/store.py` sau khi push lên `origin/main`.
   - Bản **`dep-dcb2sq49v7es738ecaq0`** (commit `e9a7a85`) là bản Live thực tế đã được đo trong phiên này và vẫn được lưu nguyên vẹn trong lịch sử Render Dashboard (`Deploy succeeded`) để đối chiếu với placeholder ảnh chụp trong [`render-benchmark/README.md`](../verification/2026-12-07/render-benchmark/README.md).

---

### 2.2. Hạng mục 2 — Nhật ký sử dụng AI & Prompt toàn đội

1. **Hợp nhất PR #24 của Trần Quốc Huy vào `main` (`1a3bfd0`):**
   - Trước đó, nhánh `origin/docs/week7-render-prompt-evidence` (`1ba953d` + `bcfbe54`) chứa bộ minh chứng `docs/verification/2026-12-03/` gồm phép đo Render công khai `90ccb36`, `2` ảnh Render Dashboard (`render-public/`) và nhật ký prompt hồi cứu [`HUY_PROMPT_LOG.txt`](../verification/2026-12-03/huy-prompt-log/HUY_PROMPT_LOG.txt) (`200` mục chữ từ `238` lượt trong `6` chat Codex `08/10–03/12/2026`, che thông tin nhạy cảm ở `12` mục).
   - Nhánh này đã được gộp sạch vào `main` qua merge commit `1a3bfd0` (`git merge --no-ff`), giúp **PR #24 tự động chuyển trạng thái Merged** và đồng bộ toàn bộ `11` tệp dưới [`docs/verification/2026-12-03/`](../verification/2026-12-03/README.md) lên nhánh chính mà không thay đổi mã băm gốc của Huy.
2. **Bảo toàn nguyên vẹn nhật ký của Phạm Đức Trung:**
   - Tệp [`docs/verification/2026-12-03/trung-prompt-log/TRUNG_PROMPT_LOG.txt`](../verification/2026-12-03/trung-prompt-log/TRUNG_PROMPT_LOG.txt) (`166c569`, gồm `5` mục tóm tắt `PROMPT-01`–`PROMPT-05`) được giữ nguyên 100%, không chỉnh sửa thay.
3. **Bổ sung tiếp nối nhật ký Antigravity của Nguyễn Tấn Thịnh (`04/12 chiều – 07/12/2026`):**
   - Thư mục [`docs/verification/2026-12-07/thinh-prompt-log/`](../verification/2026-12-07/thinh-prompt-log/README.md) trích xuất nguyên văn `15` lượt người dùng (`A009`–`A023`, `idx = 290..708`) từ phiên Antigravity `5bf47fff-b1b6-4eb5-9376-4c53b20105db`, nối tiếp trực tiếp sau `A008` (`04/12 08:53:59` trong `2026-12-04/`).
   - Mọi mật khẩu runtime trong `A023` đã được thay bằng `[REDACTED_PASSWORD]`, không làm thay đổi bất kỳ tệp nào thuộc `16` tệp trong [`docs/verification/2026-12-04/MANIFEST_SHA256.json`](../verification/2026-12-04/MANIFEST_SHA256.json).
4. **Đồng bộ kiểm kê toàn dự án:**
   - [`docs/AI_USAGE_LOG.md`](../AI_USAGE_LOG.md) và [`docs/README.md`](../README.md) đã được cập nhật đồng bộ đến mốc `07/12/2026`: chuyển PR #24 khỏi danh sách nhánh chưa gộp (chỉ còn `4` nhánh từ xa cũ `5a5032a`, `2fda8ee`, `39225b0`, `5d2a0c4`), phản ánh đầy đủ các commit `ace4d03`, `ec7dfb2`, `2584ffb`, `e9a7a85`, `1a3bfd0` và vẫn giữ nguyên trạng thái `(C)` cho các phiên cũ chưa có file export (không bịa lại prompt).

---

### 2.3. Hạng mục 3 — Bộ 30 ca đánh giá độc lập (`1.0.0-frozen`) & Kết quả chạy

1. **Khóa bộ dữ liệu bởi Phạm Đức Trung tại `e9a7a85`:**
   - [`data/evaluation/independent_30_cases.json`](../../data/evaluation/independent_30_cases.json) đã được nâng lên phiên bản **`1.0.0-frozen`** (`frozen_date = "07/12/2026"`):
     - **Dung lượng & SHA-256 (UTF-8 LF / chuẩn Git):** **`24,994` byte** — `b6b63bf0181b6aab90533348ac9503b06830c38dd187b1f4082bbd267ebf475e`.
     - **Dung lượng & SHA-256 (Raw checkout):** **`25,574` byte** — `e0f0298d67192b0db52a3280ad6c85e55778d36a59c82ef65bb91fa1d82957c5`.
     - **Chuẩn hóa `EVAL-01`:** Xác nhận căn cứ là sự cố dây mạng **LAN** ([`ethernet_cable_disconnect.md`](../../data/knowledge/ethernet_cable_disconnect.md)), khớp `user_query`, `expected_keywords` và `ground_truth_steps`; [`data/evaluation/DATASET_CARD.md`](../../data/evaluation/DATASET_CARD.md) đã khóa tương ứng (`18/30` runbook KB được phủ, `0` ca out-of-scope).
2. **Nâng cấp kịch bản đánh giá [`scripts/evaluate_independent_30.py`](../../scripts/evaluate_independent_30.py) & kiểm thử [`tests/test_evaluate_independent_30.py`](../../tests/test_evaluate_independent_30.py):**
   - Đọc động metadata `1.0.0-frozen` (`frozen_date`, `18/30 KB runbooks`) thay cho chuỗi `1.0.0-draft` / `17/30` cũ.
   - Phân tách chính xác cơ chế `assistant_policy` khi chạy `remote_live_rag`: ghi nhận `policy_state`, `incident_topic`, `policy_intercepted` và chỉ đánh dấu `false_refusal = True` khi hệ thống thực sự trả `out_of_scope` hoặc rỗng ngoài policy (không tính lỗi HTTP là từ chối sai).
   - Xuất song song cả `cases_results.jsonl`/`raw_responses.jsonl` và `summary.json`/`results.json` kèm `MANIFEST_SHA256.json`.
3. **Kết quả 2 lượt chạy thực tế trên bộ `1.0.0-frozen`:**

| Chế độ chạy | Thư mục hồ sơ | Hit@1 | Hit@3 | MRR@3 | Policy Intercepted | False Refusal | Keyword Coverage | Độ trễ (Median / p95) |
|---|---|---:|---:|---:|---:|---:|---:|---|
| **Local Offline (`local_offline_precheck`)** | [`independent-30-local/`](../verification/2026-12-07/independent-30-local/summary.json) | **`25/30` (`83.3%`)** | **`29/30` (`96.7%`)** | **`0.8944`** | `0/30` | `0/30` | `0.4033` | `37.33 ms` / `56.41 ms` |
| **Render Live — Bản đã chấm 30/30 của Trung** | [`independent-30-render/`](../verification/2026-12-07/independent-30-render/SCORING_SHEET.md) | `0/30` *(chấm đủ 30/30 ca: `F=0, A=0, S=1`)* | `0/30` | `0.0000` | — *(ghi nhận hỏi bổ sung triệu chứng)* | `30/30` *(chưa tách tầng policy)* | `0.0000` | *(chạy trên Render `07/12`)* |
| **Render Live — Chẩn đoán Policy (`POST /rag/ask`)** | [`independent-30-render-diagnostic/`](../verification/2026-12-07/independent-30-render-diagnostic/summary.json) | `0/30` *(bị policy chặn fail-closed)* | `0/30` *(bị policy chặn fail-closed)* | `0.0000` | **`30/30`** (`CLARIFY`: `8`, `IN_SCOPE_NO_SOURCE`: `22`) | **`0/30`** | `0.0000` | `5,512.86 ms` / `6,025.97 ms` *(E2E HTTP)* |

4. **Giải thích minh bạch sự khác biệt giữa Local Offline và Render Live:**
   - Ở chế độ `local_offline_precheck`, script gọi trực tiếp tầng truy xuất BM25 (`retrieve_relevant_context`) nên đo đúng chất lượng tìm kiếm của `30` runbook (`Hit@3 = 96.7%`, chỉ trượt `EVAL-10` -> `slow_network_latency.md`).
   - Ở chế độ `remote_live_rag` qua `POST /rag/ask`, do [`data/assistant_runbooks.json`](../../data/assistant_runbooks.json) đang giữ `"runbooks": []` (`pending_specialist_review`), tầng [`app/assistant_policy.py`](../../app/assistant_policy.py) và [`app/routers/rag.py`](../../app/routers/rag.py) định tuyến fail-closed toàn bộ `30/30` câu hỏi trong phạm vi (`8` ca `CLARIFY` cho `network`/`printer`, `22` ca `IN_SCOPE_NO_SOURCE` cho `other_it`) với `override_rag=True`, xóa `sources=[]` và giữ `grounded=False`. Đây là **hành vi an toàn đúng thiết kế**, không phải lỗi truy xuất BM25. Đồng thời ghi nhận minh bạch: lượt chạy Live tạo `30` phiên `chat_sessions`/`chat_messages` đơn lượt cho tài khoản `thinh` trên Neon PostgreSQL (không làm thay đổi ticket hoặc KB).
   - **Trạng thái chấm thủ công:** Phạm Đức Trung đã hoàn tất chấm đủ **`30/30` ca kèm 30 câu lý do riêng** trong [`independent-30-render/SCORING_SHEET.md`](../verification/2026-12-07/independent-30-render/SCORING_SHEET.md) (`38928c5`, `206e16a`, `70b5ec1`, `b2afbea`). Riêng các cột chấm thủ công trên [`independent-30-local/SCORING_SHEET.md`](../verification/2026-12-07/independent-30-local/SCORING_SHEET.md) và [`independent-30-render-diagnostic/SCORING_SHEET.md`](../verification/2026-12-07/independent-30-render-diagnostic/SCORING_SHEET.md) giữ `[Trống]` để bảo toàn nguyên tắc không tự chấm thay người thật.

---

### 2.4. Hạng mục 4 — Duyệt chuyên môn Runbook & đồng bộ UI / backend (`app/store.py`)

1. **Hoàn tất rà soát `30/30` tệp KB Markdown (`5039473` + `e9a7a85`):**
   - `3` runbook mạng (`slow_network_latency.md`, `vpn_forticlient.md`, `wifi_network.md`) đã được **Phạm Đức Trung** ký mục `## Phê duyệt chuyên môn` từ ngày `30/11/2026` (`5039473`).
   - `27` runbook còn lại trong `data/knowledge/*.md` đã được **Phạm Đức Trung (`MSSV: 24TX810031`)** bổ sung mục `## Phê duyệt chuyên môn` tại `e9a7a85` (`07/12/2026`, kèm `Nhận xét chuyên môn` kiểm tra triệu chứng, self-service, escalation, câu lệnh, tham số và an toàn).
2. **Khắc phục lỗi gán cứng `'trung'` trong [`app/store.py`](../../app/store.py) (R5):**
   - Trước đây (`e7869e3`), `seed_builtin_knowledge()` gán cứng `reviewer = 'trung'` khi chèn mọi tài liệu built-in và chạy `UPDATE knowledge_documents SET reviewer = 'trung' WHERE is_builtin = 1 AND reviewer = 'admin'`, khiến UI luôn hiển thị `"Duyệt bởi: trung"` ngay cả khi tệp Markdown chưa hề có phê duyệt.
   - Bản vá R5 bổ sung `_extract_builtin_reviewer(content)` để đọc đúng tên người duyệt từ mục `## Phê duyệt chuyên môn` (bỏ qua giá trị trống hoặc placeholder `[...]`, `null`, `none`, `chưa duyệt`, `-`, `n/a`, `tbd`; chuẩn hóa `"Phạm Đức Trung"` thành `"trung"`), gán `reviewer = None` và `approved_at = None` nếu tệp chưa được duyệt, và **gỡ bỏ lệnh `UPDATE` ghi đè các hàng sẵn có** khi khởi động.
   - Bổ sung **3 kiểm thử hồi quy mới** trong [`tests/test_store.py`](../../tests/test_store.py) xác nhận: (i) runbook chưa duyệt/placeholder được seed với `reviewer is None`, (ii) hàng có sẵn (`reviewer = 'admin'` hoặc `None`) không bị ghi đè khi restart, và (iii) toàn bộ `30/30` tệp `data/knowledge/*.md` hiện tại đều trích xuất được `'trung'`.
3. **Đồng bộ [`docs/RUNBOOK_DUYET_CHUYEN_MON.md`](../RUNBOOK_DUYET_CHUYEN_MON.md) & phân tách quyền thực thi trợ lý:**
   - Cập nhật Mục 3 liệt kê chính xác nguyên văn các trường phê duyệt `07/12/2026` của `27` tệp tại `e9a7a85`.
   - Giữ nguyên [`data/assistant_runbooks.json`](../../data/assistant_runbooks.json) ở trạng thái `pending_specialist_review` (`"runbooks": []`, `0` approved) và Mục 4 (hai phiếu `NET-*`, `PRINT-*`) ở trạng thái `[Để trống — chờ người duyệt chuyên môn thật điền]` nhằm phân tách rạch ròi giữa **duyệt nội dung KB Markdown (đã đủ `30/30`)** với **phê duyệt thực thi bước có cấu trúc của trợ lý hội thoại**.

---

## 3. Phân tách rõ phần đã hoàn thành trên `main` và phần chờ thao tác con người

### Phần A: Đã hoàn thành & có sẵn trên `main` *(Trung & Huy KHÔNG cần upload trùng)*

Các đầu việc dưới đây đã có mặt (hoặc sẽ có mặt ngay khi push đợt Tuần 7 này lên `origin/main`); **Phạm Đức Trung và Trần Quốc Huy không cần tải lên lại hoặc mở PR trùng lặp**:

1. **Minh chứng của Trần Quốc Huy (PR #24 — đã gộp vào `main` qua `1a3bfd0`):**
   - PR #24 (`1ba953d`, `bcfbe54`): https://github.com/thinhsp-203/OpsMind-Helpdesk/pull/24 (trạng thái **Merged** qua `1a3bfd0`).
   - Toàn bộ thư mục `docs/verification/2026-12-03/` (gồm phép đo Render công khai `90ccb36`, 2 ảnh Dashboard `render-public/` và `HUY_PROMPT_LOG.txt` `200/238` lượt): https://github.com/thinhsp-203/OpsMind-Helpdesk/tree/main/docs/verification/2026-12-03
   - Ảnh xác nhận đổi mật khẩu `huy` và `user` (PR #23 `c5c0c64`): https://github.com/thinhsp-203/OpsMind-Helpdesk/tree/main/docs/verification/2026-11-27
2. **Minh chứng của Phạm Đức Trung (`e9a7a85` & `166c569` — đã có trên `main`):**
   - `TRUNG_PROMPT_LOG.txt` (`166c569`, giữ nguyên vẹn): https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/main/docs/verification/2026-12-03/trung-prompt-log/TRUNG_PROMPT_LOG.txt
   - Bộ 30 ca độc lập đã khóa `1.0.0-frozen` (`e9a7a85`, `lf_bytes = 24994`, `lf_sha256 = b6b63bf0181b6aab90533348ac9503b06830c38dd187b1f4082bbd267ebf475e`): https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/main/data/evaluation/independent_30_cases.json
   - `DATASET_CARD.md` đã điền đủ phiên bản & SHA-256 (`e9a7a85`): https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/main/data/evaluation/DATASET_CARD.md
   - `30/30` tệp KB Markdown đã có `## Phê duyệt chuyên môn` (`5039473` + `e9a7a85`): https://github.com/thinhsp-203/OpsMind-Helpdesk/tree/main/data/knowledge
3. **Minh chứng & sửa lỗi kỹ thuật bổ sung ngày `07/12/2026` (trên `main`):**
   - Chỉ mục hồ sơ `2026-12-07/`: https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/main/docs/verification/2026-12-07/README.md
   - Benchmark Render có xác thực trên `e9a7a85` (`dep-dcb2sq49v7es738ecaq0`, hậu Issue #17 `2584ffb`): https://github.com/thinhsp-203/OpsMind-Helpdesk/tree/main/docs/verification/2026-12-07/render-benchmark
   - Kết quả chạy bộ 30 ca `1.0.0-frozen`: Bản Render Live **đã chấm `30/30` ca của Trung** (https://github.com/thinhsp-203/OpsMind-Helpdesk/tree/main/docs/verification/2026-12-07/independent-30-render), bản chẩn đoán Policy Render (https://github.com/thinhsp-203/OpsMind-Helpdesk/tree/main/docs/verification/2026-12-07/independent-30-render-diagnostic) và bản Local Offline BM25 (https://github.com/thinhsp-203/OpsMind-Helpdesk/tree/main/docs/verification/2026-12-07/independent-30-local).
   - Nhật ký prompt bổ sung `07/12`: của Thịnh (`A009`–`A023`, https://github.com/thinhsp-203/OpsMind-Helpdesk/tree/main/docs/verification/2026-12-07/thinh-prompt-log) và của Trung (`d97eae5`, https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/main/docs/verification/2026-12-07/trung_prompt.md).
   - Sửa `app/store.py` + `tests/test_store.py`, đồng bộ `docs/RUNBOOK_DUYET_CHUYEN_MON.md`, `docs/AI_USAGE_LOG.md`, `docs/README.md` và báo cáo này.

---

### Phần B: Các đầu việc còn chờ con người xác nhận / thực hiện *(Trung, Huy, Thịnh — tuyệt đối không làm thay)*

1. **Đính kèm ảnh chụp Render Dashboard cho `Deploy ID: dep-dcb2sq49v7es738ecaq0` (`e9a7a85`) — *Thịnh hoặc Huy*:**
   - Chụp ảnh lịch sử deploy trên Render Dashboard của `opsmind-helpdesk-a7ke` hiển thị rõ `dep-dcb2sq49v7es738ecaq0` (`e9a7a85`, trạng thái `Deploy succeeded`, dấu thời gian `04:56:28 GMT` / `11:56:28 GMT+7`) và thay thế placeholder tại [`docs/verification/2026-12-07/render-benchmark/README.md`](../verification/2026-12-07/render-benchmark/README.md#5-placeholder-ảnh-chụp-render-dashboard-deploy-id-dep-dcb2sq49v7es738ecaq0-commit-e9a7a85). *(Nhắc lại: việc push bản vá `app/store.py` sẽ tạo thêm deploy mới phía trên, nhưng `dep-dcb2sq49v7es738ecaq0` vẫn tồn tại trong lịch sử Deploy để chụp lại nguyên trạng).*
2. **Chấm điểm ngữ nghĩa bổ sung trên bản Local Offline *(tùy chọn — bản Render Live đã chấm đủ `30/30` ca bởi Trung)*:**
   - Phạm Đức Trung đã hoàn tất chấm `30/30` ca trên Render Live tại [`independent-30-render/SCORING_SHEET.md`](../verification/2026-12-07/independent-30-render/SCORING_SHEET.md). Nếu muốn bổ sung chấm ngữ nghĩa cho tầng truy xuất BM25 cục bộ (`Hit@3 = 96.7%`), nhóm có thể điền thêm vào [`independent-30-local/SCORING_SHEET.md`](../verification/2026-12-07/independent-30-local/SCORING_SHEET.md).
   - *(Tùy chọn rà soát thêm)*: `dataset_audit.json` vẫn ghi nhận `4` cảnh báo độ trùng từ khóa thấp (`low_keyword_overlap_with_expected_runbook`) tại `EVAL-09`, `EVAL-10`, `EVAL-18`, `EVAL-29` và `2` dấu cách thừa trong `created_by`/`reviewed_by`; nếu Trung giữ nguyên bộ khóa `1.0.0-frozen` thì có thể ghi chú giải thích trực tiếp khi chấm, còn nếu muốn chỉnh sửa phải nâng phiên bản mới chứ không ghi đè im lặng bản đã khóa.
3. **Ký duyệt chuyên môn cho nhánh trợ lý có cấu trúc (`NET-*`, `PRINT-*`) — *Người duyệt chuyên môn thật & nhóm* *(chỉ khi kích hoạt bước hướng dẫn thay `HANDOFF_PREVIEW`)*:**
   - Nếu nhóm muốn `POST /rag/ask` trả các bước hướng dẫn tự động thay cho trạng thái fail-closed `HANDOFF_PREVIEW` hiện tại, người duyệt chuyên môn thật cần điền đầy đủ thông tin tại [`docs/RUNBOOK_DUYET_CHUYEN_MON.md § 4`](../RUNBOOK_DUYET_CHUYEN_MON.md#4-phiếu-ký-duyệt-chuyên-môn-chi-tiết-cho-2-nhánh-trợ-lý-trọng-tâm-net--print-) và cập nhật [`data/assistant_runbooks.json`](../../data/assistant_runbooks.json) theo quy trình 5 cổng (bao gồm cập nhật ca test cách ly cho `test_unapproved_guide_and_invalid_fact_fail_closed`).
4. **Hoàn thiện các khoảng trống lịch sử nhật ký AI & dọn nhánh Git cũ *(nếu còn nguồn truy cập)*:**
   - **Thịnh (`thinhsp-203`):** bổ sung (hoặc xác nhận mất lịch sử phiên) cho các đợt tháng 10 (`05–06/10`, `14–23/10`, `26–31/10`) và `18–25/11/2026` đang gắn nhãn `(C)` trong [`docs/AI_USAGE_LOG.md § Phần 5`](../AI_USAGE_LOG.md#phần-5-tổng-hợp-tồn-đọng-thu-thập-nguyên-văn-prompt-theo-từng-thành-viên-cập-nhật-07122026).
   - **Trung (`Binpham29`):** cung cấp raw timestamped transcript từ công cụ AI cho đợt `30/11` và `07/12` (`e9a7a85`) nếu muốn nâng từ mức `(B)` lên `(A)`, và đối chiếu 2 độ lệch dữ kiện lịch sử trong `TRUNG_PROMPT_LOG.txt` (`PROMPT-03`, `PROMPT-05`).
   - **Huy & nhóm:** xác nhận danh tính và tình trạng dùng AI cho tài khoản `24tx610005-cyber` (`3` commit ngày `08/10/2026`), đồng thời triage đóng/gộp 4 nhánh từ xa cũ chưa gộp (`5a5032a`, `2fda8ee`, `39225b0`, `5d2a0c4`).
