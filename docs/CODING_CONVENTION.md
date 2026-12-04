# Quy Chuẩn Viết Mã (Coding Convention) — OpsMind Helpdesk (TC2.4)

- **Phiên bản:** `1.0` — Đồng bộ với `pyproject.toml`, `CONTRIBUTING.md` và `.github/workflows/ci.yml` (`04/12/2026`).
- **Phạm vi áp dụng:** Toàn bộ mã nguồn Backend Python (`app/`, `tests/`, `scripts/`), Frontend JavaScript/HTML/CSS (`app/static/`), cấu hình triển khai và tài liệu Markdown (`docs/`, `data/knowledge/`).

---

## 1. Quy chuẩn Python (Backend, Scripts, Tests)

### 1.1. Phiên bản & Kiểu dữ liệu
- **Python mục tiêu:** Python `3.11+` (`pyproject.toml`: `target-version = "py311"`).
- Sử dụng `from __future__ import annotations` và type annotations cho tham số/kiểu trả về hàm công khai.
- Độ dài dòng tối đa: **`100` ký tự** (`line-length = 100`).

### 1.2. Đặt tên & Phân lớp kiến trúc
- **Module / hàm / biến:** `snake_case` (hàm nội bộ bắt đầu bằng `_`, ví dụ `_is_safe_url()`, `_connect()`).
- **Lớp / Pydantic Schema / Exception:** `PascalCase` (ví dụ `TicketCreate`, `KnowledgeBaseUnavailableError`).
- **Hằng số cấp module:** `UPPER_SNAKE_CASE` (`TRANSITIONS`, `PRIORITY_HOURS`, `MIN_PASSWORD_LENGTH = 12`).
- **Phân lớp bắt buộc:**
  - `app/routers/*.py`: Chỉ tiếp nhận HTTP, validate qua `app/schemas.py`, kiểm tra quyền qua `app/dependencies.py`, gọi tầng nghiệp vụ. Không viết SQL trực tiếp trong router.
  - `app/store.py` & `app/postgres.py`: Quản lý transaction, truy vấn SQL tham số hóa (`?` / `%s`), FSM ticket và khóa đồng thời.
  - `app/rag.py` & `app/assistant_policy.py`: Tách biệt truy xuất BM25, bộ lọc ngoài phạm vi và chính sách chẩn đoán fail-closed.
  - `app/email_outbox.py` & `app/notification_outbox.py`: Mẫu Transactional Outbox — `enqueue()` chạy trong transaction nghiệp vụ của caller, không thực hiện I/O mạng trong transaction DB.

### 1.3. Quy tắc An toàn & Phân tích tĩnh bắt buộc (`Ruff 0.11.13`)
Cấu hình chuẩn trong `pyproject.toml`:
```toml
[tool.ruff]
target-version = "py311"
line-length = 100

[tool.ruff.lint]
select = ["E4", "E7", "E9", "F", "S"]

[tool.ruff.lint.per-file-ignores]
"tests/**/*.py" = ["S101"]
```
- `E4`, `E7`, `E9`: lỗi import, câu lệnh và cú pháp nghiêm trọng.
- `F` (Pyflakes): biến chưa dùng, import thừa, tham chiếu chưa định nghĩa.
- `S` (flake8-bandit): kiểm tra bảo mật tĩnh (SQL injection, `subprocess` không an toàn, `assert` ngoài test, mật khẩu hardcode, hàm băm yếu).
- Mọi câu lệnh SQL bắt buộc dùng tham số ràng buộc (`parameters`), cấm ghép chuỗi SQL từ đầu vào người dùng.
- Cấm dùng `hashlib.md5`/`sha1` cho mật khẩu/token; mật khẩu dùng PBKDF2-SHA256 (`180,000` vòng), token đặt lại mật khẩu lưu mã băm SHA-256.

---

## 2. Quy chuẩn Frontend (JavaScript, HTML, CSS)

- **Vanilla ES JavaScript** theo cấu trúc module (`app/static/app.js`, `app/static/i18n.js`, `app/static/modules/*.js`), không phụ thuộc bundler phức tạp.
- **Chống XSS bắt buộc:** Tuyệt đối không gán trực tiếp dữ liệu người dùng (tiêu đề/mô tả ticket, bình luận, trích đoạn nguồn) vào `innerHTML`; dựng DOM bằng `document.createElement()` và `textContent`.
- **Song ngữ VI/EN (`app/static/i18n.js`):** Mọi nhãn giao diện và thông báo lỗi mới phải có đủ hai ngôn ngữ và vượt qua `node tests/test_i18n.js`.
- **Kiểm tra cú pháp & hành vi bắt buộc:** `node --check app/static/app.js`, `node --check app/static/i18n.js` và toàn bộ 15 kịch bản `node tests/test_*.js`.

---

## 3. Quy chuẩn Quản lý Phụ thuộc, Bí mật & Git

- **Khóa phụ thuộc kèm mã băm:** Khai báo phụ thuộc trực tiếp tại `requirements.in`, sinh `requirements.txt` bằng `uv pip compile --universal --python-version 3.11 --generate-hashes` và cài đặt bằng `pip install --require-hashes -r requirements.txt`. Không sửa tay file lock.
- **Quản lý cấu hình & bí mật:** Toàn bộ bí mật (`SECRET_KEY`, `DATABASE_URL`, `LLM_API_KEY`, `RESEND_API_KEY`, `BREVO_API_KEY`, `TELEGRAM_BOT_TOKEN`) nạp qua biến môi trường. Cấm commit `.env`, `data/helpdesk.sqlite3`, token hoặc ảnh chụp chứa dữ liệu/mật khẩu thật.
- **Quy chuẩn xuống dòng:** `.gitattributes` cố định LF (`eol=lf`) nhất quán cho bộ dataset đánh giá đóng băng (`data/evaluation/*.csv`) và hồ sơ kiểm chứng `docs/verification/2026-12-04/**` để bảo toàn SHA-256 trên cả Windows và Linux.
- **Quy trình Git & Commit Message:** Tạo nhánh tính năng/sửa lỗi từ `main`, đặt tên commit theo Conventional Commits (`feat(...)`, `fix(...)`, `docs(...)`, `test(...)`, `perf(...)`, `chore(...)`), chạy đủ bộ kiểm tra `CONTRIBUTING.md` trước khi mở Pull Request.

---

## 4. Cổng Kiểm Tra Trước Khi Mở Pull Request

```powershell
py -m ruff check app tests scripts
py -m compileall -q app tests scripts
node --check app/static/app.js
node --check app/static/i18n.js
node tests/test_i18n.js
node tests/test_frontend_boot.js
node --test tests/test_*.js
py -m scripts.scan_secrets
py -m pytest --cov=app --cov-report=term-missing --cov-report=xml
py -m scripts.evaluate_rag
```
