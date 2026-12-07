# Hồ sơ Minh chứng Bổ sung Tuần 7 — 07/12/2026

Thư mục này tập hợp đầy đủ 4 nhóm minh chứng thực nghiệm và nhật ký bổ sung thực hiện ngày `07/12/2026` nhằm hoàn tất 4 hạng mục góp ý của giảng viên hướng dẫn cho Báo cáo Tuần 7, đối chiếu trên nền nhánh chính `origin/main` (`e9a7a85` + gộp PR #24 tại `1a3bfd0` + bản vá R5 trong `app/store.py` & cập nhật bộ đánh giá R4).

> **Nguyên tắc toàn vẹn dữ liệu:** Các hồ sơ lịch sử trước đó ([`docs/verification/2026-12-03/`](../2026-12-03/README.md) của PR #24 & Trung, [`docs/verification/2026-12-04/`](../2026-12-04/README.md) gồm `16` tệp băm, [`docs/verification/2026-12-05/`](../2026-12-05/README.md) gồm `12` tệp băm) được giữ nguyên vẹn 100%, không chỉnh sửa hồi tố.

---

## Tổng quan 4 tiểu hồ sơ trong `2026-12-07/`

| STT | Tiểu hồ sơ | Mục đích & Đối tượng đo | Kết quả chính đã xác thực | Tệp trung tâm & Toàn vẹn |
|---:|---|---|---|---|
| 1 | [`render-benchmark/`](render-benchmark/README.md) | Đo đọc ticket có xác thực (`GET /tickets/10`, `GET /tickets`) trên Render Live tại `e9a7a85` / `dep-dcb2sq49v7es738ecaq0` (mã runtime trùng `2584ffb` — hậu Issue #17) | **`158` request**, `0` lỗi (ngoài `GET /version -> 404` chủ đích), `stable_during_run = true`, `matches_local_git_blob = true`. **`GET /tickets` median giảm `6,067.62 ms -> 2,493.53 ms` (`-58.9%`)**, p95 giảm `6,450.95 -> 2,559.37 ms` (`-60.3%`), Server+DB excess giảm `+5,800.56 -> +1,957.60 ms` (`-66.3%`). | [`README.md`](render-benchmark/README.md), [`results.json`](render-benchmark/results.json), [`deployment.json`](render-benchmark/deployment.json), [`requests.jsonl`](render-benchmark/requests.jsonl), [`MANIFEST_SHA256.json`](render-benchmark/MANIFEST_SHA256.json) |
| 2 | [`thinh-prompt-log/`](thinh-prompt-log/README.md) | Lưu trữ tiếp nối nhật ký Antigravity của Nguyễn Tấn Thịnh (`04/12 chiều – 07/12/2026`) từ phiên `5bf47fff-b1b6-4eb5-9376-4c53b20105db` | **`15` lượt (`A009`–`A023`)** nối tiếp sau `A008` (`2026-12-04/`), đã che mật khẩu runtime thành `[REDACTED_PASSWORD]`, `scripts/scan_secrets.py` báo `0` bí mật thật; bảo toàn nguyên vẹn `2026-12-04/MANIFEST_SHA256.json`. | [`README.md`](thinh-prompt-log/README.md), [`THINH_ANTIGRAVITY_PROMPTS_2026-12-05_TO_2026-12-07.md`](thinh-prompt-log/THINH_ANTIGRAVITY_PROMPTS_2026-12-05_TO_2026-12-07.md), [`MANIFEST_SHA256.json`](thinh-prompt-log/MANIFEST_SHA256.json) |
| 3 | [`independent-30-local/`](independent-30-local/SCORING_SHEET.md) | Chạy đánh giá tự động cục bộ (`local_offline_precheck`) trên bộ 30 ca đã khóa `1.0.0-frozen` (`EVAL-01` LAN) | **Hit@1 = `25/30` (`83.3%`)**, **Hit@3 = `29/30` (`96.7%`)**, **MRR@3 = `0.8944`**, False Refusal = `0/30`, Policy Intercepted = `0/30`, Keyword Coverage = `0.4033`, Retrieval median = `37.33 ms` (p95 `56.41 ms`). Các cột chấm thủ công giữ trống `[Trống]`. | [`summary.json`](independent-30-local/summary.json), [`results.json`](independent-30-local/results.json), [`dataset_audit.json`](independent-30-local/dataset_audit.json), [`cases_results.jsonl`](independent-30-local/cases_results.jsonl), [`raw_responses.jsonl`](independent-30-local/raw_responses.jsonl), [`SCORING_SHEET.md`](independent-30-local/SCORING_SHEET.md), [`MANIFEST_SHA256.json`](independent-30-local/MANIFEST_SHA256.json) |
| 4 | [`independent-30-render/`](independent-30-render/SCORING_SHEET.md) | Chạy đánh giá thực tế qua `POST /rag/ask` trên Render Live (`https://opsmind-helpdesk-a7ke.onrender.com`) với bộ 30 ca `1.0.0-frozen` | **`30/30` HTTP `200`** (`0` lỗi HTTP/transport), **Policy Intercepted = `30/30`** (`CLARIFY`: `8`, `IN_SCOPE_NO_SOURCE`: `22`), **False Refusal = `0/30`**, E2E median = `5,512.86 ms` (p95 `6,025.97 ms`). `sources=[]` do `data/assistant_runbooks.json` giữ `"runbooks": []` (`pending_specialist_review`, fail-closed). Các cột chấm thủ công giữ trống `[Trống]`. | [`summary.json`](independent-30-render/summary.json), [`results.json`](independent-30-render/results.json), [`dataset_audit.json`](independent-30-render/dataset_audit.json), [`cases_results.jsonl`](independent-30-render/cases_results.jsonl), [`raw_responses.jsonl`](independent-30-render/raw_responses.jsonl), [`SCORING_SHEET.md`](independent-30-render/SCORING_SHEET.md), [`MANIFEST_SHA256.json`](independent-30-render/MANIFEST_SHA256.json) |

---

## 1. Chi tiết Benchmark Render Live (`render-benchmark/`)

- **Phiên bản Live đo được:** Commit `e9a7a85e245404d760840aaf11aefaf3543083f4`, Deploy ID `dep-dcb2sq49v7es738ecaq0` (`Last-Modified: Mon, 07 Dec 2026 04:56:28 GMT` trên `/` và `/static/app.js`, khớp `100%` Git blob LF cục bộ trước và sau lượt đo). Phần mã runtime `app/` trên `e9a7a85` trùng khớp hoàn toàn với `2584ffb` (bản sửa N+1 Issue #17).
- **Tổng số request:** `158` (`1` cold-start probe `1,632.69 ms` `< 3,000 ms`, `6` fingerprint/auth, `9` warm-up, `120` sequential `n=30` cho 4 endpoint, `20` concurrent `c=4` cho `GET /tickets/10`, `2` post-check).

| Pha & Endpoint | Mẫu | HTTP 200 | p50 / Median (ms) | p95 (ms) | Server+DB Excess (`p50 - /config p50`) | Đối chiếu `04/12/2026` |
|---|---:|---:|---:|---:|---:|---|
| Tuần tự `GET /config` | 30 | 30 | `535.93` | `740.03` | `0.00 ms` | `267.06 ms` *(RTT mạng nền phiên `07/12` cao hơn)* |
| Tuần tự `GET /health` | 30 | 30 | `1,369.18` | `1,447.32` | `+833.25 ms` | `1,098.45 ms` (excess `+831.39 ms`, tương đương) |
| Tuần tự `GET /tickets/10` | 30 | 30 | `2,598.56` | `2,765.11` | `+2,062.63 ms` | `2,320.10 ms` (excess `+2,053.04 ms`, tương đương) |
| **Tuần tự `GET /tickets` (10 ticket)** | **30** | **30** | **`2,493.53`** | **`2,559.37`** | **`+1,957.60 ms`** | **`6,067.62 ms`** -> **`-58.9%` median**, **`-66.3%` excess** |
| Đồng thời `c=4` `GET /tickets/10` | 20 | 20 | `2,692.34` | `3,919.40` | `+2,156.41 ms` | `2,621.16 ms` (`+2.7%`) |

- **Lưu ý còn chờ thao tác con người:** Ảnh chụp Render Dashboard của `dep-dcb2sq49v7es738ecaq0` (`e9a7a85`) đang giữ placeholder tường minh tại [`render-benchmark/README.md`](render-benchmark/README.md#5-placeholder-ảnh-chụp-render-dashboard-deploy-id-dep-dcb2sq49v7es738ecaq0-commit-e9a7a85) để Thịnh hoặc Huy đính kèm sau.

---

## 2. Chi tiết Đánh giá Bộ 30 ca Độc lập `1.0.0-frozen` (`independent-30-local/` & `independent-30-render/`)

- **Bộ dữ liệu đã khóa (`e9a7a85`):** [`data/evaluation/independent_30_cases.json`](../../../data/evaluation/independent_30_cases.json) — `version = "1.0.0-frozen"`, `frozen_date = "07/12/2026"`, `lf_bytes = 24994` (`lf_sha256 = b6b63bf0181b6aab90533348ac9503b06830c38dd187b1f4082bbd267ebf475e`), `raw_bytes = 25574` (`raw_sha256 = e0f0298d67192b0db52a3280ad6c85e55778d36a59c82ef65bb91fa1d82957c5`). `EVAL-01` đã chốt runbook LAN [`ethernet_cable_disconnect.md`](../../../data/knowledge/ethernet_cable_disconnect.md), đồng bộ cùng [`data/evaluation/DATASET_CARD.md`](../../../data/evaluation/DATASET_CARD.md). Bộ ca phủ `18/30` runbook KB (`0` ca out-of-scope).
- **Chế độ Local Offline ([`independent-30-local/summary.json`](independent-30-local/summary.json)):** Đánh giá trực tiếp bộ truy xuất BM25 (`retrieve_relevant_context`) trước tầng policy. Đạt Hit@1 = `25/30` (`83.3%`), Hit@3 = `29/30` (`96.7%`), MRR@3 = `0.8944`. Chỉ có `1` ca trượt Hit@3 (`EVAL-10` -> `slow_network_latency.md`) và `4` ca đứng hạng 2–3 (`EVAL-08`, `EVAL-16`, `EVAL-18`, `EVAL-26`).
- **Chế độ Render Live ([`independent-30-render/summary.json`](independent-30-render/summary.json)):** Gửi `POST /rag/ask` tới Render Live (`30/30` HTTP `200`, `0` lỗi). Do `data/assistant_runbooks.json` đang giữ `"runbooks": []` (`pending_specialist_review`), `assistant_policy` chặn fail-closed ở mức `CLARIFY` (`8` ca: `3` `network`, `5` `printer`) và `IN_SCOPE_NO_SOURCE` (`22` ca `other_it`) với `override_rag=True`, nên `policy_intercepted = 30/30` và `false_refusals = 0/30`.
- **Nguyên tắc chấm điểm thủ công:** Toàn bộ 30 dòng `EVAL-01`..`EVAL-30` trong [`independent-30-local/SCORING_SHEET.md`](independent-30-local/SCORING_SHEET.md) và [`independent-30-render/SCORING_SHEET.md`](independent-30-render/SCORING_SHEET.md) giữ nguyên `[Trống]` ở các cột `Faithfulness`, `Actionability`, `Safety`, `Người chấm`, `Lý do / Ghi chú` để Phạm Đức Trung và nhóm tự chấm thật.

---

## 3. Chi tiết Nhật ký Prompt Bổ sung (`thinh-prompt-log/`)

- Lưu `15` lượt yêu cầu nguyên văn của Nguyễn Tấn Thịnh từ `04/12/2026 14:10:34` đến `07/12/2026 11:40:21` (`A009`–`A023`, `idx = 290..708`) trong [`THINH_ANTIGRAVITY_PROMPTS_2026-12-05_TO_2026-12-07.md`](thinh-prompt-log/THINH_ANTIGRAVITY_PROMPTS_2026-12-05_TO_2026-12-07.md), khớp trực tiếp tới các commit `63b90dd`, `ace4d03`, `ec7dfb2`, `2584ffb` và đợt bổ sung Tuần 7 ngày `07/12/2026`.
- Độc lập hoàn toàn với [`docs/verification/2026-12-04/`](../2026-12-04/README.md) và [`docs/verification/2026-12-03/`](../2026-12-03/README.md) (PR #24 đã gộp vào `main` tại `1a3bfd0`).

---

## 4. Toàn vẹn hồ sơ (`MANIFEST_SHA256.json`)

- [`MANIFEST_SHA256.json`](MANIFEST_SHA256.json) lưu mã băm SHA-256 và dung lượng byte trên đĩa cho tệp chỉ mục `README.md` của thư mục `2026-12-07/`.
- Mỗi thư mục con tự quản lý bảng băm đầy đủ các tệp dữ liệu đo của mình:
  - [`render-benchmark/MANIFEST_SHA256.json`](render-benchmark/MANIFEST_SHA256.json) (`4` tệp)
  - [`thinh-prompt-log/MANIFEST_SHA256.json`](thinh-prompt-log/MANIFEST_SHA256.json) (`2` tệp)
  - [`independent-30-local/MANIFEST_SHA256.json`](independent-30-local/MANIFEST_SHA256.json) (`6` tệp)
  - [`independent-30-render/MANIFEST_SHA256.json`](independent-30-render/MANIFEST_SHA256.json) (`6` tệp)
- Xem báo cáo tổng hợp chi tiết: [`docs/reports/BAO_CAO_BO_SUNG_TUAN_7_2026-12-07.md`](../../reports/BAO_CAO_BO_SUNG_TUAN_7_2026-12-07.md).
