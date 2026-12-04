# Kiểm kê hiện trạng kho mã nguồn & Kế hoạch tuần tới trước nghiệm thu (30/11/2026)

- **Ngày lập:** 30/11/2026
- **Commit nền đối chiếu (`origin/main`):** `e7869e334101bfc94006771b07bfdb51491f8263` (`2026-11-30T14:03:05+07:00`, `Binpham29`)
- **Tài liệu liên quan:** [Báo cáo tiến độ tuần — 30/11/2026](BAO_CAO_TIEN_DO_TUAN_2026-11-30.md), [Phụ lục tuần 6 — 20/11/2026](WEEK6_RESUBMISSION_2026-11-20.md), [Nhật ký sử dụng AI](../AI_USAGE_LOG.md), [Minh chứng Render — 30/11/2026](../verification/2026-11-30/SUMMARY.md), [Runbook duyệt chuyên môn](../RUNBOOK_DUYET_CHUYEN_MON.md)

> **Ranh giới phạm vi bắt buộc (R1 — Chừa phần việc tự phụ trách của Trung & ảnh thủ công của Huy):**
> 1. **Phần minh chứng riêng của Phạm Đức Trung:** Các commit ngày 30/11/2026 của Trung (`5039473` duyệt 3 runbook mạng, `23413ed` bản nháp `data/evaluation/independent_30_cases.json`, `e70635a` cập nhật `DATASET_CARD.md`, `e7869e3` đặt `reviewer = 'trung'` mặc định trong `app/store.py`) cùng phần tự rà soát nguyên văn prompt/minh chứng cá nhân của Trung được **giữ nguyên hiện trạng**, không chỉnh sửa hay ghi đè thay Trung.
> 2. **Hai hình xác nhận đổi mật khẩu của nhóm trưởng Huy:** Thư mục `docs/verification/` hiện chỉ có `2026-10-29/`, `2026-11-12/`, `2026-11-30/` và chưa chứa hai ảnh xác nhận đổi mật khẩu cho hai tài khoản từng lộ ở tuần 4. Phần đưa hai hình này vào `docs/verification/` thuộc **nhiệm vụ thủ công của Huy**, tuyệt đối không chèn ảnh giả hoặc ảnh giữ chỗ.

---

## 1. Kiểm kê hiện trạng kho mã nguồn (tại 30/11/2026)

### 1.1. Trạng thái nhánh, commit và tệp mới trong working tree

- **Đồng bộ worktree `thesis_supporting_documents_archive`:** Đã fast-forward sạch từ mốc `7469366abd2f64b251ff4651ce1865a65830423f` (31/10/2026) lên đúng `origin/main` **`e7869e334101bfc94006771b07bfdb51491f8263`** (30/11/2026).
- **Tổng số commit đã kiểm kê:**
  - `origin/main` (`e1ff70e` ngày 05/10/2026 → `e7869e3` ngày 30/11/2026): **142 commit**.
  - Các nhánh từ xa chưa gộp (`unmerged remote branches`): **4 commit** trên 4 nhánh (`146` commit trên tất cả nhánh/remote).
  - `refs/stash` cục bộ (`fix/aud-01-frontend-boot` ngày 02/11/2026, `thinhsp-203`): **3 đối tượng WIP** (`5f2b56a`, `918ed80`, `d870c7e`), giải thích tổng `149` đối tượng trên `git rev-list --all --count`.
- **Các mốc lớn mới hợp nhất lên `origin/main` sau `7469366`:**
  - PR #18 (`3c41319` = `7acbede` + `a9ba417`): Tối ưu connection pool PostgreSQL (`app/postgres.py`, `app/store.py`, `app/main.py`, `docs/DIAGNOSE_DB_LATENCY_2026-11-14.md`).
  - PR #19 (`23fd7e3`): Vá phiên bản `opentelemetry-api==1.45.2`.
  - PR #20 (`829abfa`, 20/11/2026): Công bố [WEEK6_RESUBMISSION_2026-11-20.md](WEEK6_RESUBMISSION_2026-11-20.md), [docs/README.md](../README.md) và hồ sơ kiểm chứng `docs/verification/2026-11-12/`.
  - PR #21 (`f711427`): Sửa truyền tham số `diagnose()` và ưu tiên ngữ cảnh/policy.
  - 4 commit ngày 30/11/2026 của `Binpham29` (Phạm Đức Trung): `5039473`, `23413ed`, `e70635a`, `e7869e3`.
- **Hồ sơ cập nhật trong đợt kiểm chứng 30/11/2026 (đang nằm trong working tree trên nền `e7869e3`):**
  - M1 (R2): [`scripts/benchmark_render_tickets.py`](../../scripts/benchmark_render_tickets.py) và [`docs/verification/2026-11-30/`](../verification/2026-11-30/README.md) (`README.md`, `SUMMARY.md`, `deployment.json`, `results.json`, `requests.jsonl`).
  - M2 (R4): [`docs/AI_USAGE_LOG.md`](../AI_USAGE_LOG.md) mở rộng đầy đủ 142 commit `origin/main` + 4 nhánh chưa gộp + 3 stash + bảng tồn đọng prompt `§ Phần 5`.
  - M3 (R1/R3): Tài liệu kế hoạch này, [Báo cáo tiến độ tuần — 30/11/2026](BAO_CAO_TIEN_DO_TUAN_2026-11-30.md), [Runbook duyệt chuyên môn](../RUNBOOK_DUYET_CHUYEN_MON.md), metadata chờ duyệt trong [`data/assistant_runbooks.json`](../../data/assistant_runbooks.json) và cập nhật [Mục lục tài liệu](../README.md).

### 1.2. Kiểm kê 4 nhánh từ xa chưa gộp (`unmerged remote branches`) & bản ghi `WEEK6_RESUBMISSION`

| Nhánh từ xa (`origin/*`) | Commit SHA (nhánh cha) | Ngày (VN) | Tác giả Git | Nội dung thay đổi đã kiểm chứng | Tình trạng trên `origin/main` (`e7869e3`) |
|---|---|---|---|---|---|
| `origin/fix/rag-vietnamese-retrieval` | `5a5032a` (cha `860a211`) | 10/10/2026 | `Tran Quoc Huy` | Từ điển đồng nghĩa Việt–Anh, chuẩn hóa `Wi-Fi`, domain guard, mở rộng tập 96 câu, sửa `.dockerignore` | **Chưa gộp** (cần rà soát xem phần nào đã có ở PR sau hoặc đóng/gộp có kiểm soát). |
| `origin/feat/kb-reference-and-ablation` | `2fda8ee` (cha `8fd6604`) | 07/11/2026 | `Tran Quoc Huy` | Bổ sung `kb_references` (ngưỡng `>= 0.5`) cho `IN_SCOPE_NO_SOURCE`, UI tham chiếu ticket, `scripts/ablation_rag.py`, `docs/RAG_BASELINE.md` | **Chưa gộp** (cần đối chiếu tương thích với `ASSISTANT_SPEC_V1.md` trước khi quyết định). |
| `origin/fix/ui-diagnostic-and-mobile-layout` | `39225b0` (cha `d610a71`) | 12/11/2026 | `Tran Quoc Huy` | Định dạng `.diagnostic-questions` và bố cục 1 cột dưới `900px` (`app.js`, `assistant.css`, `index.html`, `styles.css`) | **Chưa gộp** (cần kiểm tra xung đột với UI hiện tại trên `main` và `test_frontend_boot.js`). |
| `origin/docs/week6-gvhd-corrections-2026-11-25` | `5d2a0c4` (cha `f711427`) | 25/11/2026 | `thinhsp-203` | Sửa `docs/reports/WEEK6_RESUBMISSION_2026-11-20.md`: cập nhật ngày `25/11/2026`, bảng xác nhận tài khoản `user` & `huy` (`~20/11/2026`), phân biệt `8ea71e2` vs `a128aa7`, ghi đã sửa lỗi gõ `Ihttps://` tại MC07 | **Chưa gộp lên `main`**. Do đó trên `origin/main` (`e7869e3`), tệp [WEEK6_RESUBMISSION_2026-11-20.md](WEEK6_RESUBMISSION_2026-11-20.md) vẫn là bản `20/11/2026` chưa có bảng `user`/`huy` và mục MC07 vẫn để mở. |

---

## 2. Tóm tắt hiện trạng hiệu năng Render `e7869e3` (M1 / R2) & mục tiêu tối ưu Issue #17

### 2.1. Kết quả đo thực tế trên `https://opsmind-helpdesk-a7ke.onrender.com/`

Theo hồ sơ tại [`docs/verification/2026-11-30/SUMMARY.md`](../verification/2026-11-30/SUMMARY.md) và [`results.json`](../verification/2026-11-30/results.json), dịch vụ Render đã được xác chứng chạy đúng commit **`e7869e334101bfc94006771b07bfdb51491f8263`** (`GET /knowledge` trả `reviewer = "trung"`, `Last-Modified: Mon, 30 Nov 2026 07:03:14 GMT`, khớp SHA-256/Git blob tĩnh và OpenAPI docstring sau PR #13). Đợt đo chỉ đọc ghi nhận **112 request**, **0 lỗi 5xx**:

- **Pha tuần tự (`N = 20`, `concurrency = 1`):**
  - `GET /config` (0 DB, đối chứng mạng): Median **`303.36 ms`** (Mean `297.38 ms`, p95 `340.50 ms`).
  - `GET /health` (1 lease DB): Median **`1,116.11 ms`** (Mean `1,146.21 ms`, p95 `1,405.05 ms`, excess `+812.75 ms` — giảm ~50% so với mốc trước pool `a128aa7` `2,235 / 2,260 ms`).
  - `GET /tickets/10` (2 lease DB, 6 câu SQL): Median **`2,372.03 ms`** (Mean `2,414.69 ms`, p95 `2,659.05 ms`, excess `+2,068.67 ms`).
  - `GET /tickets` (10 ticket dưới tài khoản `thinh`, 2 lease DB, 24 câu SQL): Median **`6,137.62 ms`** (Mean `6,179.55 ms`, p95 `6,408.87 ms`, excess `+5,834.26 ms`).
- **Pha đồng thời (`N = 20`, `concurrency = 4` trên `GET /tickets/10`):** **`20/20`** HTTP `200`, Median **`2,398.95 ms`**, Mean `2,606.10 ms`, p95 **`3,204.28 ms`**, Max `3,894.45 ms` (4 request đầu `2,628.83–3,894.45 ms` mở pool `1→4`, 16 request sau tái sử dụng pool `2,325.92–3,040.23 ms`).
- **Đối chiếu trung thực với thí nghiệm local (`623.13 ms → 15.58 ms`):** Pool của PR #18 đã loại bỏ chi phí bắt tay TCP/TLS/SCRAM mỗi request (giúp `/health` giảm một nửa), nhưng Render↔Neon vẫn chịu `~303.36 ms` HTTP RTT và `~220–280 ms` cho mỗi round-trip SQL qua mạng WAN, khác với PostgreSQL local (`< 1 ms`/query).

### 2.2. Các điểm nghẽn mục tiêu cần xử lý tiếp cho Issue #17 (tọa độ mã nguồn đã kiểm chứng)

Nếu nhóm quyết định mở bản sửa tiếp theo cho [Issue #17](https://github.com/thinhsp-203/OpsMind-Helpdesk/issues/17) trước nghiệm thu, ba điểm nghẽn đã xác minh trực tiếp trong mã nguồn là:

1. **Truy vấn N+1 trong `_ticket_dict()` và `list_tickets()` (`app/store.py:1097-1115, 1193-1230`):** `list_tickets()` mở lease tại `app/store.py:1225` rồi lặp `[_ticket_dict(connection, row) for row in rows]` (`app/store.py:1230`), bắn thêm 2 câu SQL riêng (`comments` ở dòng `1101-1105` và `ticket_attachments` ở dòng `1109-1113`) cho từng ticket — tạo thành `24` câu SQL cho 10 ticket. Hướng xử lý: gom truy vấn bằng `WHERE ticket_id = ANY(...)` / `JOIN` theo lô.
2. **Mở 2 lease DB tuần tự cho mỗi request đọc ticket (`app/dependencies.py:175, 219`, `app/routers/tickets.py:68, 71-79, 117-118`, `app/store.py:617-625`):** `get_tickets()` (dòng `68`, `71-79`) và `get_one_ticket()` (dòng `117`, `118`) đều gọi `current_user(request)` (`app/dependencies.py:175` → `store.get_user_credentials()` ở `app/store.py:617-625`, Lease #1) rồi mới gọi `store.list_tickets()` hoặc `visible_ticket()` (`app/dependencies.py:219` → `store.get_ticket()`, Lease #2). Mỗi lease phát sinh commit/check riêng qua mạng Render↔Neon.
3. **`check=ConnectionPool.check_connection` tại `app/postgres.py:29`:** Gửi thêm 1 lệnh `SELECT 1` ở mỗi lần mượn kết nối từ pool (`~220–280 ms`/lease). Cần đánh giá đánh đổi giữa kiểm tra `max_idle` / kiểm tra có điều kiện và giữ an toàn khi Neon đóng kết nối nhàn rỗi.

---

## 3. Danh mục đầu việc tuần tới trước nghiệm thu (01/12/2026 → trước bảo vệ)

| Hạng mục | Đầu việc cụ thể cần thực hiện | Bằng chứng / Vấn đề hiện tại cần xử lý | Người phụ trách chính | Điều kiện hoàn thành (Definition of Done) |
|---|---|---|---|---|
| **1. Hoàn tất Nhật ký prompt toàn dự án (R4)** | Thu thập đầy đủ nguyên văn prompt (hoặc xác nhận làm thủ công không dùng AI) cho các khoảng còn thiếu liệt kê tại [`docs/AI_USAGE_LOG.md § Phần 5`](../AI_USAGE_LOG.md#phần-5-tổng-hợp-tồn-đọng-thu-thập-nguyên-văn-prompt-theo-từng-thành-viên-phục-vụ-báo-cáo-tuần-m3). | Thịnh (`115`/`118` + `2 Copilot App` + M1 `30/11`), Huy (`13`), `24tx610005-cyber` (`3` commit `08/10` + xác nhận danh tính), Trung (`13` — **giữ thuộc phạm vi Trung tự phụ trách theo R1**). | Nguyễn Tấn Thịnh (điều phối & phần của mình); Trần Quốc Huy; `24tx610005-cyber`; Phạm Đức Trung *(phần riêng)* | Không còn dòng thiếu xác nhận ngoài phạm vi đã ghi rõ; giữ phân tách mức `(A)/(B)/(C)`, tuyệt đối không dùng mẫu tự động hay dữ liệu giả. |
| **2. Chuẩn hóa & chạy Bộ 30 ca độc lập** | Rà soát bản nháp `23413ed`/`e70635a` của Trung; đối chiếu `EVAL-01`; chuẩn hóa metadata; khóa dung lượng/SHA-256; đối chiếu `ASSISTANT_SPEC_V1.md § 10`; chạy đo kiểm trực tiếp trên Render. | - [`DATASET_CARD.md`](../../data/evaluation/DATASET_CARD.md) dòng `32` vẫn còn `<DUNG_LUONG_BYTES>` và `<CHUOI_SHA256>`.<br>- [`independent_30_cases.json`](../../data/evaluation/independent_30_cases.json) dòng `4–5` có dấu cách thừa sau `created_by`/`reviewed_by`.<br>- `EVAL-01` (dòng `12–23`) mô tả cáp mạng dây (`ipconfig`, `cáp mạng`, `VLAN`) nhưng `expected_runbook` đang đặt `wifi_network.md` (cần trao đổi với Trung để xác nhận/sửa về `ethernet_cable_disconnect.md`).<br>- Bộ 30 ca hiện toàn bộ in-scope, chưa có 4 ca OOS / 3 ca `IN_SCOPE_NO_SOURCE` / 3 ca cross-turn handoff theo `ASSISTANT_SPEC_V1.md § 10` (ngưỡng `27/30`). | **Phạm Đức Trung** *(chủ biên bản nháp & phần việc riêng theo R1)* + **Nguyễn Tấn Thịnh** *(rà soát kỹ thuật & chạy Render theo `DATASET_CARD.md §2.2`)* + **Chuyên gia IT duyệt độc lập** *(nếu có)* | Khóa xong byte/SHA-256 vào `DATASET_CARD.md`; thống nhất phạm vi bổ sung ca OOS/handoff theo `§ 10`; có log chạy thực tế trên Render (`e7869e3+`) kèm bảng chấm 4 cột nhị phân đạt ngưỡng `>= 27/30` (lỗi hạ tầng ghi `BLOCKED`). |
| **3. Ký duyệt chuyên môn Runbook & `assistant_runbooks.json`** | Mời người duyệt chuyên môn thật kiểm tra 27 runbook chưa duyệt trong `data/knowledge/` (đặc biệt `ethernet_cable_disconnect.md` & `printer_offline_status.md`) và điền phiếu ký duyệt tại [`docs/RUNBOOK_DUYET_CHUYEN_MON.md`](../RUNBOOK_DUYET_CHUYEN_MON.md). | 27/30 tệp KB chưa có `technical_reviewer`/`reviewed_at`; `data/assistant_runbooks.json` hiện rỗng (`runbooks: []`); 3 tệp của Trung (`5039473`) giữ nguyên chỉ đọc. Lưu ý cập nhật có chủ đích `tests/test_api.py:1731` khi kích hoạt entry `approved`. | Nhóm trưởng Trần Quốc Huy (điều phối người duyệt) + Nguyễn Tấn Thịnh (cập nhật JSON & kiểm thử) + Người duyệt chuyên môn thật `[Để trống tên]` | Có chữ ký/tên thật & ngày duyệt thật cho nhánh `NET-*` và `PRINT-*` (hoặc ghi nhận rõ nhánh chưa duyệt); pass `pytest tests/test_api.py`. |
| **4. Bổ sung 2 ảnh đổi mật khẩu & chốt nhánh `5d2a0c4` + 3 nhánh chưa gộp** | 1) **Huy tự tải thủ công 2 hình xác nhận đổi mật khẩu** vào `docs/verification/`.<br>2) Triage 4 nhánh từ xa (`5d2a0c4`, `5a5032a`, `2fda8ee`, `39225b0`) và quyết định xóa/hợp nhất `refs/stash` cũ (`02/11`). | Thư mục `docs/verification/` chưa có 2 ảnh đổi mật khẩu; `5d2a0c4` (25/11) đã sửa `WEEK6_RESUBMISSION_2026-11-20.md` nhưng chưa gộp vào `main`. | Trần Quốc Huy (2 ảnh thủ công + 3 nhánh RAG/UI); Nguyễn Tấn Thịnh (`5d2a0c4` + `refs/stash`) | 2 ảnh thật nằm trong `docs/verification/`; nhánh `5d2a0c4` và các nhánh cũ được merge hoặc đóng sạch trên GitHub trước khi đóng băng bản nộp. |
| **5. Đóng các cổng thực nghiệm & Nợ kỹ thuật mở (`KE_HOACH_THUC_NGHIEM.md` & `DEFECT_TECH_DEBT_LOG.md`)** | - Khảo sát SUS với `>= 10` người dùng thật qua 3 tác vụ chuẩn (`TD-02`, `KE_HOACH_THUC_NGHIEM.md § 4`).<br>- Thêm smoke test browser E2E qua 3 vai trò (`TD-03`).<br>- Chạy lại benchmark HTTP đa luồng 50 RPS thật (`TD-09`, khắc phục hạn chế `TestClient` của `benchmark_load.py`).<br>- Hoàn thiện hồ sơ backup/restore & persistent storage (`TD-01`/`TD-07`), audit log đổi quyền/UX hết phiên (`TD-04`), chính sách đính kèm (`TD-11`) và quyết định tối ưu N+1/lease cho Issue #17. | Hiện SUS = 0 người dùng thật, Faithfulness/Ragas chưa đo, `TD-03`/`TD-09`/`TD-11` đang mở, `TD-04`/`TD-05` đang xử lý. | Nguyễn Tấn Thịnh (Issue #17, `TD-03`, `TD-09`, `TD-01`/`TD-04`/`TD-07`); Trần Quốc Huy & cả nhóm (tuyển mẫu SUS `TD-02` + E2E) | Có báo cáo SUS thật (độ tuổi/mẫu/điểm phân tán), artifact Playwright/browser E2E, báo cáo HTTP load test mới, và quyết định rõ trạng thái đóng/chấp nhận rủi ro cho từng mã `TD-*` trước hội đồng. |
