# Báo Cáo Quét Secret & Kiểm Soát Thông Tin Nhạy Cảm — 04/12/2026 (TC2.4)

- **Ngày quét:** `04/12/2026`
- **Commit đối chiếu:** `63b90dd` (`origin/main`)
- **Công cụ kiểm tra:**
  1. [`scripts/scan_secrets.py`](../../../scripts/scan_secrets.py) — trình quét 10 luật mẫu bí mật (Private Key, AWS Key, GitHub PAT, OpenAI, Groq, Google/Gemini, Resend, Brevo, Telegram Bot Token, PostgreSQL Credential URI) trên toàn bộ tệp văn bản trong workspace.
  2. Bộ kiểm thử tự động bảo mật cấu hình: [`tests/test_secret_config.py`](../../../tests/test_secret_config.py) và [`tests/test_aud22_neon_secret_leak.py`](../../../tests/test_aud22_neon_secret_leak.py).
  3. Kiểm tra thực tế không có tệp `.env` hay cơ sở dữ liệu runtime nào nằm trong Git tracking (`.gitignore`).

---

## 1. Kết quả quét toàn bộ Workspace (`py -m scripts.scan_secrets`)

| Hạng mục | Kết quả |
|---|---|
| Tổng số tệp văn bản đã quét | **`224`** tệp |
| Số bộ luật kiểm tra | **`10`** loại bí mật phổ biến |
| **Số bí mật thật (Real Secret Findings)** | **`0`** |
| Số chuỗi mẫu giả lập / tài liệu hướng dẫn / unit test (`placeholder_or_test_matches`) | **`13`** *(đã đối chiếu thủ công 100% là chuỗi mẫu giả)* |

### Chi tiết 13 khớp mẫu giả lập (False Positive đã xác minh an toàn)
- `.env.example` (dòng 23): quy tắc `PostgreSQL Credential URI` — dòng comment mẫu minh họa Neon (`neondb_owner:<placeholder>@...`)
- `.github/workflows/ci.yml` (dòng 68): quy tắc `PostgreSQL Credential URI` — chuỗi DB test tạm trong container CI (`127.0.0.1:5432/helpdesk_test`)
- `docker-compose.yml` (dòng 39): quy tắc `PostgreSQL Credential URI` — mẫu biến môi trường Compose local (`${POSTGRES_PASSWORD:-...}`)
- `README.md` (dòng 77, 96): quy tắc `PostgreSQL Credential URI` — `2` ví dụ chuỗi kết nối Neon minh họa (`<user>:<password>@<ep-xyz-pooler>...`)
- `scripts/verify_neon.py` (dòng 10, 13, 94): quy tắc `PostgreSQL Credential URI` — `3` chuỗi mẫu trong docstring & ví dụ CLI (`<user>:<pass>@<ep-xyz>...`)
- `tests/test_aud22_neon_secret_leak.py` (dòng 16, 81, 144, 177, 183): quy tắc `PostgreSQL Credential URI` — `5` chuỗi URI giả lập dùng để kiểm thử hàm che mật khẩu `sanitize_database_url()`

---

## 2. Xử lý sự cố lộ thông tin trong lịch sử dự án (minh bạch theo TC2.4 & nhận xét GVHD)

1. **Sự cố 2 tài khoản demo ở cuối Báo cáo Tuần 4 (ngoài mã nguồn Git):**
   - Nhóm đã đổi mật khẩu cả hai tài khoản (`huy` ngày `25/11/2026`, `user` ngày `27/11/2026`), thu hồi toàn bộ JWT cũ qua `session_epoch` và lưu bằng chứng kèm SHA-256 tại [`docs/verification/2026-11-27/README.md`](../2026-11-27/README.md) (PR #23 `c5c0c64`).
2. **Sự cố che chuỗi kết nối `DATABASE_URL` trong `scripts/verify_neon.py` (AUD-22):**
   - Đã khắc phục tại commit `5c6c840` và khóa bằng 4 ca test tự động trong `tests/test_aud22_neon_secret_leak.py`.
3. **Che thông tin nhạy cảm trong Nhật ký Prompt (`2026-12-03` & `2026-12-04`):**
   - Bản công khai `HUY_PROMPT_LOG.txt` (PR #24) và `thinh-prompt-log/` (`118+` thao tác che) đã loại bỏ mật khẩu, email, MSSV, đường dẫn Windows cục bộ và mã workspace Render (`Leaks: []`).

> **Giới hạn minh bạch:** Máy cục bộ chưa cài binary `gitleaks` / `trufflehog` (đã kiểm tra `Get-Command gitleaks, trufflehog` trả trống); nhóm sử dụng `scripts/scan_secrets.py` kết hợp `ruff` rule `S` (Bandit) và pytest bảo mật. Trước buổi bảo vệ chính thức, có thể chạy thêm `gitleaks detect --source .` trên môi trường có cài `gitleaks` để bổ sung log đối chiếu lịch sử commit sâu.
