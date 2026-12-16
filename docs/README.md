# Mục lục tài liệu OpsMind

Chọn tài liệu theo nhu cầu bên dưới. Báo cáo và minh chứng có ngày là bản ghi của từng thời điểm; không dùng trạng thái trong bản lịch sử thay cho trạng thái hiện tại trên [GitHub Issues](https://github.com/thinhsp-203/OpsMind-Helpdesk/issues) và [Pull requests](https://github.com/thinhsp-203/OpsMind-Helpdesk/pulls).

## 0. Đối chiếu nhanh 11 hồ sơ minh chứng bắt buộc (Rubric CNPM v2 — Mục 8)

| STT | Hồ sơ minh chứng Mục 8 | Tiêu chí | Tệp / Bằng chứng trong Repo |
|---:|---|---|---|
| 1–3 | Phiếu đăng ký, sổ tiến độ tuần, cam kết sản phẩm & metric | Bước 1–3; TC1, TC2.2 | [Báo cáo tuần 30/11](reports/BAO_CAO_TIEN_DO_TUAN_2026-11-30.md), [Tuần 6](reports/WEEK6_RESUBMISSION_2026-11-20.md), [SRS](SRS.md), [Bối cảnh](BAO_CAO_BOI_CANH.md) *(kèm bản ký GVHD)* |
| 4 | Link Git repository có lịch sử commit suốt kỳ | TC2.2, TC2.4 | `https://github.com/thinhsp-203/OpsMind-Helpdesk` (`155+` commit `05/10`–`07/12`) |
| 5 | Nhật ký sử dụng AI (AI Usage Log) | **TC2.3** | [AI_USAGE_LOG.md](AI_USAGE_LOG.md), [Hồ sơ Thịnh chuẩn TC2.3](verification/2026-12-04/thinh-prompt-log/THINH_AI_USAGE_LOG_RUBRIC_TC2_3.md), [Thịnh Antigravity `04/12 chiều–07/12`](verification/2026-12-07/thinh-prompt-log/README.md), [HUY_PROMPT_LOG.txt](verification/2026-12-03/huy-prompt-log/HUY_PROMPT_LOG.txt) *(đã gộp PR #24 tại `1a3bfd0`)*, [TRUNG_PROMPT_LOG.txt](verification/2026-12-03/trung-prompt-log/TRUNG_PROMPT_LOG.txt), [Trung Prompt `07/12`](verification/2026-12-07/trung_prompt.md) |
| 6 | SRS/SDD kèm các sơ đồ thiết kế | **TC2.1** | [SRS.md](SRS.md), [SDD.md](SDD.md) *(gồm 6 sơ đồ + Từ điển 17 bảng ở Mục 12)*, [ASSISTANT_SPEC_V1.md](ASSISTANT_SPEC_V1.md) |
| 7 | Phân tích tĩnh, quét secret, coding convention | **TC2.4** | [CODING_CONVENTION.md](CODING_CONVENTION.md), [Phân tích tĩnh](verification/2026-12-04/static-analysis-report.md), [Quét secret](verification/2026-12-04/secret-scan-report.md), [`scripts/scan_secrets.py`](../scripts/scan_secrets.py) |
| 8 | Kế hoạch kiểm thử, bộ test, độ phủ, defect | **TC2.5** | [KE_HOACH_THUC_NGHIEM.md](KE_HOACH_THUC_NGHIEM.md) *(Mục 6: coverage cập nhật 05/12; hiện có 50 tệp test: 33 Python + 17 JS, 24 subtests JS)*, [TEST_TRACEABILITY.md](TEST_TRACEABILITY.md), [DEFECT_TECH_DEBT_LOG.md](DEFECT_TECH_DEBT_LOG.md), [`tests/`](../tests/), [Log coverage `04/12`](verification/2026-12-04/pytest-coverage-2026-12-04.txt), [E2E trình duyệt thật `05/12`](verification/2026-12-05/README.md) |
| 9 | Pipeline CI/CD, lịch sử chạy & triển khai, link môi trường | **TC2.6** | [`.github/workflows/ci.yml`](../.github/workflows/ci.yml), [`Dockerfile`](../Dockerfile), [`render.yaml`](../render.yaml), [DEPLOYMENT.md](DEPLOYMENT.md) *(Hồ sơ 108 CI runs & 7 mốc Render)*, [github-actions-runs.json](verification/2026-12-04/github-actions-runs.json) |
| 10 | Báo cáo thực nghiệm người dùng (kịch bản, ẩn danh, SUS) | **TC2.7** | [KE_HOACH_THUC_NGHIEM.md](KE_HOACH_THUC_NGHIEM.md) *(Mục 4–5: 5 kịch bản T1–T5, SUS Brooke 1996, bảng trống chờ đo thật)* |
| 11 | Báo cáo trùng lặp & danh mục TLTK đánh dấu ngoại ngữ | **TC4** | [REFERENCES.md](REFERENCES.md) *(14 TLTK gồm 12 `[Ngoại ngữ]` + Phiếu chờ PDF Turnitin)* |

## 1. Đặc tả và thiết kế

- [Bối cảnh đề tài](BAO_CAO_BOI_CANH.md): Bài toán, phạm vi và đối tượng sử dụng.
- [Yêu cầu phần mềm — SRS](SRS.md): Chức năng, tiêu chí chấp nhận và yêu cầu phi chức năng.
- [Thiết kế hệ thống — SDD](SDD.md): Kiến trúc, 6 sơ đồ thiết kế khớp mã nguồn (Context, Component, ERD 17 bảng, 2 Sequence, FSM Ticket, Deployment) và Từ điển dữ liệu.
- [Đặc tả trợ lý — phiên bản 1](ASSISTANT_SPEC_V1.md): Phạm vi, dữ kiện, hành động, quyền và thiết kế đánh giá độc lập.
- [RAG baseline](RAG_BASELINE.md): Phương pháp và kết quả truy xuất trong phạm vi tài liệu.

## 2. Hướng dẫn sử dụng, quy chuẩn và vận hành

- [Hướng dẫn sử dụng](USER_GUIDE.md): Thao tác theo vai trò Nhân viên, IT và Admin.
- [Hướng dẫn triển khai & Hồ sơ CI/CD](DEPLOYMENT.md): Môi trường, cấu hình, vận hành, 6+ chặng CI, lịch sử 108 lần chạy GitHub Actions & 7 mốc deploy Render.
- [Quy chuẩn viết mã — Coding Convention](CODING_CONVENTION.md): Quy tắc Python/JS, Ruff/Bandit, chống XSS, khóa phụ thuộc và quy trình Git.
- [Luồng demo](DEMO-WORKFLOW.md): Kịch bản trình diễn hệ thống.
- [Runbook duyệt chuyên môn](RUNBOOK_DUYET_CHUYEN_MON.md): Cấu trúc 18+7 trường phê duyệt chuyên môn thật, trạng thái `30/30` KB Markdown đã được Phạm Đức Trung rà soát (`5039473` & `e9a7a85`), bản sửa R5 trong `app/store.py` và 2 phiếu chờ `NET-*`/`PRINT-*` cho `data/assistant_runbooks.json`.
- [Hướng dẫn đóng góp](../CONTRIBUTING.md): Quy chuẩn repository và lệnh kiểm tra.
- [Quy ước domain cho agent](agents/domain.md) và [quy trình GitHub Issues](agents/issue-tracker.md).

## 3. Báo cáo và theo dõi công việc

- [Báo cáo bổ sung Tuần 7 — 07/12/2026](reports/BAO_CAO_BO_SUNG_TUAN_7_2026-12-07.md): Tổng hợp đối chiếu 4 hạng mục góp ý Tuần 7 trên `main` (`e9a7a85`+ & PR #24 `1a3bfd0`), tách rõ phần đã hoàn tất và danh mục chờ xác nhận thủ công từ Trung/Huy.
- [Kế hoạch tuần tới trước nghiệm thu — 30/11/2026](reports/KE_HOACH_TUAN_TOI_2026-11-30.md): Kiểm kê hiện trạng kho mã nguồn tại `e7869e3`, các nhánh chưa gộp và danh mục đầu việc tiền nghiệm thu.
- [Báo cáo tiến độ tuần — 30/11/2026](reports/BAO_CAO_TIEN_DO_TUAN_2026-11-30.md): Kết quả kiểm chứng Render R2, tiến độ R4/R3 và lịch thực hiện kèm người phụ trách cho Nhật ký prompt và Bộ 30 ca độc lập.
- [Tiếp thu góp ý báo cáo tuần 6 — 20/11/2026](reports/WEEK6_RESUBMISSION_2026-11-20.md): Phụ lục nộp lại; các trạng thái trong bản đối chiếu cần đọc cùng ngày cập nhật.
- [Nhật ký sử dụng AI](AI_USAGE_LOG.md): Công việc, nguồn hỗ trợ, lịch sử commit `05/10`–`07/12` (`155` commit tới `1a3bfd0`) và tồn đọng thu thập prompt.
- [Nhật ký lỗi và nợ kỹ thuật](DEFECT_TECH_DEBT_LOG.md): Đọc cùng trạng thái Issues hiện tại (cập nhật đối chiếu `AUD-01`–`AUD-24`, `TD-01`–`TD-11`, `TD-03`, `TD-04` và Issue #17 ngày `05/12/2026`).
- [Các vấn đề UI trợ lý](UI_ASSISTANT_ISSUES.md): Hồ sơ rà soát giao diện.
- [Chẩn đoán trợ lý](ASSISTANT_DIAGNOSTICS.md): Nguyên nhân và bằng chứng kiểm tra trong các lượt được ghi nhận.
- [Chẩn đoán chi phí kết nối DB — 14/11/2026](DIAGNOSE_DB_LATENCY_2026-11-14.md): Phân biệt đo mô phỏng local với số đo trên Render.

## 4. Kiểm thử, thực nghiệm, tài liệu tham khảo và minh chứng

- Hồ sơ Tuần 10 (`16/12/2026`):
  - [Minh chứng vận hành Email giao việc, Cảnh báo P1 & Xác nhận tiếp nhận P1 (`notifications/`)](verification/2026-12-16/notifications/README.md): 5 ảnh chụp thực tế trên Render live (`27cd8b5`–`5f91480`) gồm email giao việc Ticket `#11` (Brevo), cảnh báo nghiêm trọng Telegram `p1:12`, email cảnh báo P1 gửi Admin, tin nhắc tiếp nhận P1 sau 15 phút (`p1_ack_reminder:11/12`) và nhãn xác nhận `✓ Đã tiếp nhận P1: thinh` trên UI, kèm [`MANIFEST_SHA256.json`](verification/2026-12-16/notifications/MANIFEST_SHA256.json).
  - [Lượt Render sau đồng bộ KB (`week10-render-followup/`)](verification/2026-12-16/week10-render-followup/README.md): Đối chiếu Dashboard trước/sau (`f432f46`, `dep-dch12lc0916s73903rkg`), cập nhật từ khóa `slow_network_latency.md` v1 → v2 + Reindex, lượt chạy 36 ca mới ([`independent-36-post-kb-sync/`](verification/2026-12-16/week10-render-followup/independent-36-post-kb-sync/), Hit@1 `23/30`, Hit@3 `28/30`, OOS `6/6`) và đề xuất chấm ngữ nghĩa có AI hỗ trợ (chờ người chấm xác nhận).
  - [Đính chính trạng thái và metadata tuần 10 — 16/12/2026](verification/2026-12-16/METADATA_CORRECTION.md): Chuẩn hóa `in_scope_metrics` (30 trong phạm vi) / `oos_metrics` (6 OOS) trên kết quả đã lưu mà không chạy lại đánh giá hay tự điền điểm chấm mới.
- Hồ sơ Tuần 10 (`15/12/2026`):
  - [Lượt đo Render 36 ca (`week10-render-36cases-live/`)](verification/2026-12-15/week10-render-36cases-live/) — dữ liệu phản hồi HTTP đầy đủ ([`summary.json`](verification/2026-12-15/week10-render-36cases-live/summary.json)), [bảng chấm `SCORING_SHEET.md`](verification/2026-12-15/week10-render-36cases-live/SCORING_SHEET.md) và [công bố đối chiếu SHA/Deploy & cảnh báo rà soát `PROVENANCE_AND_CASE_REVIEW.md`](verification/2026-12-15/week10-render-36cases-live/PROVENANCE_AND_CASE_REVIEW.md).
  - [Lượt đo Local đầy đủ đầu ra (`week10-eval-full-http-v3/`)](verification/2026-12-15/week10-eval-full-http-v3/) — [`summary.json`](verification/2026-12-15/week10-eval-full-http-v3/summary.json) và [`SCORING_SHEET.md`](verification/2026-12-15/week10-eval-full-http-v3/SCORING_SHEET.md).
- Hồ sơ đối chiếu bổ sung (`14/12/2026`):
  - [Xác nhận ngày chấm ngữ nghĩa (`grading-dates/`)](verification/2026-12-14/grading-dates/README.md) — đối chiếu ngày chấm `10/12` và `11/12` do Huy cung cấp cùng các commit Git lịch sử.
  - [Đối chiếu deploy Render v2 (`render-v2-deployment/`)](verification/2026-12-14/render-v2-deployment/README.md) — bằng chứng deploy `8084241` (`dep-dce143gae00c73frq940`) trước lượt đo `11/12`.
  - [Rà soát căn cứ chấm ngữ nghĩa 120 cặp (`semantic-review/`)](verification/2026-12-14/semantic-review/README.md) — [`REVIEW_PROTOCOL.md`](verification/2026-12-14/semantic-review/REVIEW_PROTOCOL.md) và [`audit_summary.json`](verification/2026-12-14/semantic-review/audit_summary.json) xác nhận rà soát 120/120 cặp bởi Phạm Đức Trung ngày `15/12/2026`.
- [Đánh giá bộ 30 ca độc lập trên Render v2 — 11/12/2026 (`independent-30-render-v2/`)](verification/2026-12-11/independent-30-render-v2/): [`summary.json`](verification/2026-12-11/independent-30-render-v2/summary.json) (Hit@1 `17/30`, Hit@3 `22/30`), [`SCORING_SHEET.md`](verification/2026-12-11/independent-30-render-v2/SCORING_SHEET.md) và [`MANIFEST_SHA256.json`](verification/2026-12-11/independent-30-render-v2/MANIFEST_SHA256.json).
- [Hồ sơ bổ sung Tuần 7 — 07/12/2026](verification/2026-12-07/README.md):
  - [Benchmark Render có xác thực trên `e9a7a85` (`dep-dcb2sq49v7es738ecaq0`)](verification/2026-12-07/render-benchmark/) — đo lại đọc ticket sau bản sửa N+1 Issue #17 (`results.json`, `requests.jsonl`, `deployment.json`, `MANIFEST_SHA256.json`).
  - [Nhật ký prompt bổ sung `07/12/2026`](verification/2026-12-07/thinh-prompt-log/README.md) — của Thịnh (`15` lượt `A009`–`A023`) và [Trung (`trung_prompt.md`)](verification/2026-12-07/trung_prompt.md).
  - [Đánh giá bộ 30 ca độc lập `1.0.0-frozen`](verification/2026-12-07/independent-30-render/SCORING_SHEET.md) — [Render Live đã chấm `30/30` ca bởi Trung](verification/2026-12-07/independent-30-render/), [chẩn đoán Policy Render](verification/2026-12-07/independent-30-render-diagnostic/) và [Local Offline BM25](verification/2026-12-07/independent-30-local/).
- [Minh chứng E2E trình duyệt thật (Local) & Kiểm tra Read-Only Render Live — 05/12/2026 (`TD-03` & `TD-04`)](verification/2026-12-05/README.md): Kết quả 14/14 bước Chrome CDP trên cả 3 vai trò (`user`, `agent`, `admin`), kiểm chứng `account_audit_logs` & `401` UX (`0` lỗi console/page/5xx/alert), 9 ảnh chụp màn hình (`screenshots/`), [`e2e-results.json`](verification/2026-12-05/e2e-results.json), kiểm tra Render Live read-only [`render-readonly.json`](verification/2026-12-05/render-readonly.json), bài test tự động [`tests/test_e2e_browser.py`](../tests/test_e2e_browser.py) và [`MANIFEST_SHA256.json`](verification/2026-12-05/MANIFEST_SHA256.json).
- [Kế hoạch kiểm thử, độ phủ & Giao thức thực nghiệm người dùng](KE_HOACH_THUC_NGHIEM.md): Chiến lược 5 tầng test, bảng độ phủ cập nhật `05/12/2026`, tổng hợp defect, 5 kịch bản tác vụ T1–T5 & biểu mẫu SUS (chờ đo người dùng thật).
- [Danh mục Tài liệu Tham khảo (có đánh dấu Ngoại ngữ) & Phiếu kiểm tra trùng lặp](REFERENCES.md): 14 TLTK (12 `[Ngoại ngữ]`) và phiếu chờ PDF Turnitin.
- [Minh chứng Render, phân tích tĩnh, quét secret, độ phủ, RAG gate, rà soát bộ 30 ca & nhật ký prompt Thịnh — 04/12/2026](verification/2026-12-04/README.md): Đo đọc ticket có xác thực trên Render (`158` request), [Phân tích tĩnh](verification/2026-12-04/static-analysis-report.md), [Quét secret](verification/2026-12-04/secret-scan-report.md), [Log coverage](verification/2026-12-04/pytest-coverage-2026-12-04.txt), [Log RAG evaluation](verification/2026-12-04/rag-evaluation-2026-12-04.txt), [Rà soát bộ 30 ca](verification/2026-12-04/independent-30-precheck/AUDIT_SUMMARY.md), [Hồ sơ Prompt Thịnh chuẩn TC2.3](verification/2026-12-04/thinh-prompt-log/THINH_AI_USAGE_LOG_RUBRIC_TC2_3.md) và [Bảng băm toàn vẹn SHA-256](verification/2026-12-04/MANIFEST_SHA256.json).
- [Minh chứng Tuần 7 — 03/12/2026 (PR #24 đã gộp vào `main` tại `1a3bfd0`) & Nhật ký prompt Trung](verification/2026-12-03/README.md): Đo Render công khai `90ccb36`, 2 ảnh Dashboard (`render-public/`), [nhật ký prompt hồi cứu của Huy (`HUY_PROMPT_LOG.txt`, `200/238` lượt)](verification/2026-12-03/huy-prompt-log/HUY_PROMPT_LOG.txt), [nhật ký prompt tóm tắt của Trung (`TRUNG_PROMPT_LOG.txt`, `166c569`)](verification/2026-12-03/trung-prompt-log/TRUNG_PROMPT_LOG.txt) và [`MANIFEST_SHA256.json`](verification/2026-12-03/MANIFEST_SHA256.json).
- [Minh chứng hiệu năng Render — 30/11/2026](verification/2026-11-30/README.md): Đo thực nghiệm đọc ticket sau tối ưu pool trên `e7869e3` (112 request, 0 lỗi 5xx; xem [SUMMARY.md](verification/2026-11-30/SUMMARY.md)).
- [Hồ sơ đổi mật khẩu & thu hồi phiên — 27/11/2026](verification/2026-11-27/README.md): Hai ảnh xác nhận đổi mật khẩu `huy` và `user` kèm SHA-256 (PR #23 `c5c0c64`).
- [Ma trận truy vết kiểm thử](TEST_TRACEABILITY.md): Liên hệ yêu cầu với kiểm thử và giới hạn bằng chứng.
- [Minh chứng Render — 12/11/2026](verification/2026-11-12/README.md): Hướng dẫn đọc log/ảnh, provenance và công cụ tự đối chiếu.
- [Minh chứng kỹ thuật — 29/10/2026](verification/2026-10-29/): Log và thông tin phiên bản của lượt lịch sử này.
- [Rà soát và sửa lỗi — 29/10/2026](REVIEW_FIXES_2026-10-29.md), [Bản sửa xóa tài khoản — 03/11/2026](ACCOUNT_DELETE_FIX_2026-11-03.md), [Bản sửa P2 — 03/11/2026](SYSTEM_P2_FIX_2026-11-03.md).

## 5. Tài liệu nội bộ và lịch sử

- [Đối chiếu kế hoạch với thực tiễn](internal/DOI_CHIEU_PLAN_THUC_TIEN.md), [Đối chiếu chức năng và giao diện](internal/DOI_CHIEU_FEATURES_AND_UI.md), [Đối chiếu hướng dẫn bổ sung](internal/DOI_CHIEU_SUPPLEMENT_GUIDE.md).
- [SDD trước ngày 31/10/2026](history/SDD_before_2026-10-31.md): Bản thiết kế lịch sử.
- [Báo cáo tiến độ — 14/10/2026](history/BAO_CAO_TIEN_DO_TUAN_2026-10-14.md): Bản báo cáo lịch sử (đã dời từ gốc `docs/`), không phải báo cáo tuần mới nhất.
- [Các ticket nháp của đặc tả trợ lý](../.scratch/assistant-spec/issues/): Giữ để truy vết; công việc mới được theo dõi trên GitHub Issues.

[Về README repository](../README.md)
