# Nhật ký Prompt Có Thể Kiểm Chứng — Nguyễn Tấn Thịnh (`thinhsp-203`)

- **Ngày tổng hợp:** `04/12/2026`
- **Mục tiêu:** Thực hiện mục kế hoạch `04–05/12/2026` trong Báo cáo Tuần 7 (*"Bổ sung nhật ký prompt của Thịnh và Trung — Prompt còn lưu, nguồn, phạm vi và khoảng trống"*).

## 1. Hồ sơ chuẩn hóa theo Rubric TC2.3 & các tệp nguyên văn đã che thông tin nhạy cảm

| Tệp | Nguồn gốc thực tế | Giai đoạn | Số bản ghi | Thông tin đã che |
|---|---|---|---:|---|
| **[`THINH_AI_USAGE_LOG_RUBRIC_TC2_3.md`](THINH_AI_USAGE_LOG_RUBRIC_TC2_3.md)** | Hồ sơ tổng hợp cá nhân Nguyễn Tấn Thịnh bám sát 4 điều kiện **TC2.3 Mức 5**, 8 lỗi AI kèm commit SHA thật, quy trình kiểm soát 4 trụ cột (có kiểm tra giấy phép 11 gói), và khung tự ôn vấn đáp 6 vị trí mã nguồn theo **Bước 6.2 Rubric CNPM v2** | `05/10/2026` – `04/12/2026` | **9** giai đoạn đối chiếu Git + **8** lỗi AI + **6** mô-đun vấn đáp | Không chứa credential/PII; tuân thủ chặt quy tắc chặn G3/G4/V4. |
| [`THINH_CODEX_PROMPTS_2026-11-02_TO_2026-11-12.md`](THINH_CODEX_PROMPTS_2026-11-02_TO_2026-11-12.md) | Trích xuất từ Codex thread `01a19b84-e5f7-7083-ab7c-32e9cb1b5c4a` (bản lưu tại `Documents/Codex/2026-11-02/r-so-t-ti-n-opsmind-2/outputs/AI_PROMPTS_2026-11-12/PROMPTS.md`) | `02/11/2026` – `12/11/2026` (UTC) | **55** bản ghi `role=user` (`118+` thao tác che) | Credential, email, MSSV, đường dẫn Windows (`<USER>`), Render workspace ID (`<RENDER_WORKSPACE_ID>`). Không sao chép bytes ảnh đính kèm (`U032`). |
| [`CODEX_INDEX_2026-11-02_TO_2026-11-12.json`](CODEX_INDEX_2026-11-02_TO_2026-11-12.json) | Chỉ mục SHA-256 gốc của 55 bản ghi từ `AI_PROMPTS_2026-11-12/INDEX.json` | `02/11/2026` – `12/11/2026` (UTC) | **55** mục | SHA-256 tính trên bản gốc trước khi che thêm tên người dùng Windows cục bộ và mã workspace Render. |
| [`THINH_ANTIGRAVITY_PROMPTS_2026-11-28_TO_2026-12-04.md`](THINH_ANTIGRAVITY_PROMPTS_2026-11-28_TO_2026-12-04.md) | Phiên Antigravity `5bf47fff-b1b6-4eb5-9376-4c53b20105db` | `28/11/2026` – `04/12/2026` (GMT+7) | **8** lượt yêu cầu | Mật khẩu tài khoản kiểm thử (`[REDACTED_PASSWORD]`). |
| Nguyên văn đã lưu sẵn trong [`docs/AI_USAGE_LOG.md`](../../../AI_USAGE_LOG.md) | Lịch sử commit repo (`7acbede`, `a9ba417`, `3d5a4d0`) | `05/10/2026`, `14/11/2026`, `16/11/2026` | **3** mục trực tiếp | Đã ghi sẵn skill trigger `$diagnosing-bugs` và trích dẫn `05/10`. |

## 2. Khoảng trống còn lại (ghi rõ, tuyệt đối không bịa lại từ trí nhớ)

Các giai đoạn sau thuộc lịch sử Git của `thinhsp-203` hiện **chưa có tệp xuất nguyên văn prompt** trong workspace này (cần Thịnh kiểm tra thêm các cuộc trò chuyện cũ trên ChatGPT/Copilot/Codex nếu còn lưu, hoặc ghi nhận xác nhận không còn bản lưu):
- `05/10/2026` – `06/10/2026` (PR #1–#5: prototype, PostgreSQL/i18n, LLM synthesis, mở rộng 30 runbook)
- `14/10/2026` – `23/10/2026` (KB review, Render/Neon, HD-21..29, Email HTTPS, tách router, SEC-01..09, 25 slice AUD-01..24, nâng cấp 4 pha)
- `26/10/2026` – `31/10/2026` (PR #7, PR #9, phiên `grilling`/`tdd` `Q1–Q17` ngày `28/10`, `5f12186`–`95fde26`)
- `18/11/2026` – `25/11/2026` (PR #18–#21, `WEEK6_RESUBMISSION_2026-11-20.md`, nhánh `5d2a0c4`)

> **Kết luận phạm vi:** Hồ sơ này bổ sung minh chứng nguyên văn có thể kiểm chứng cho giai đoạn `02–12/11`, `14/11`, `16/11` và `28/11–04/12` của Nguyễn Tấn Thịnh, nhưng **chưa khẳng định đã thu thập 100% nguyên văn prompt toàn dự án**.
