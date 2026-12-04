# Báo Cáo Phân Tích Tĩnh Mã Nguồn & Chất Lượng Git — 04/12/2026 (TC2.4)

- **Ngày thực hiện:** `04/12/2026`
- **Commit đối chiếu:** `63b90dd` (`origin/main`) + các tệp bổ sung hồ sơ Mục 8
- **Tài liệu quy chuẩn:** [`docs/CODING_CONVENTION.md`](../../CODING_CONVENTION.md) | [`pyproject.toml`](../../../pyproject.toml)

---

## 1. Kết quả Phân tích tĩnh Python & JavaScript

| Công cụ / Kiểm tra | Lệnh thực thi | Phạm vi | Kết quả đo thật | Trạng thái |
|---|---|---|---|---|
| **Ruff `0.11.13`** (Lint + Bảo mật Bandit `E4,E7,E9,F,S`) | `python -m ruff check app tests scripts --statistics` | `app/`, `tests/`, `scripts/` | **0 lỗi** (0 issue Blocker/Critical/Security, 0 lỗi lint / 1000 dòng) | **PASS** |
| **Python Bytecode Compile** | `python -m compileall -q app tests scripts` | Toàn bộ mã Python | **0 lỗi cú pháp** (exit code `0`) | **PASS** |
| **Node.js Syntax Check** | `node --check app/static/app.js` & `app/static/i18n.js` | Frontend JS cốt lõi | **0 lỗi cú pháp** (exit code `0`) | **PASS** |
| **Frontend JS Unit Checks** | `node --test tests/test_*.js` (`15` tệp) | Boot, i18n, handoff, queue, concurrency, logout, UI | **15 / 15 PASS** | **PASS** |
| **Kiểm tra độ trùng lặp mã (`app/*.py`)** | Cửa sổ trượt 6 dòng thực thi (bỏ dòng trống & comment) trên 20 tệp `app/**/*.py` | `6,734` LOC Python (`20` tệp); `4,370` LOC JS (`6` tệp) | **`57 / 5,771` cửa sổ = `0.99%`** *(đạt ngưỡng ≤ 3% của TC2.4 Mức 5)* | **PASS** |
| **Dependency Audit (CI)** | `python -m pip_audit -r requirements.txt --disable-pip` | 11 gói trực tiếp + toàn bộ transitive locked hashes | Chạy tự động trên cả `ubuntu-latest` và `windows-latest` trong `.github/workflows/ci.yml` | **CI Gate** |

> **Giới hạn minh bạch:** Repository sử dụng Ruff (tích hợp bộ luật Bandit `S`) và Node syntax check trong CI thay vì máy chủ SonarQube độc lập. Phép đo trùng lặp `0.99%` được tính bằng script Python cục bộ theo cửa sổ 6 dòng thực thi trên 20 tệp `app/**/*.py`.

---

## 2. Chỉ số Quản lý Git & Quy trình Pull Request (đo từ `git log` đến `63b90dd`)

| Chỉ số TC2.4 | Giá trị đo thực tế | Ghi chú trung thực |
|---|---|---|
| Thời gian lịch sử commit | `05/10/2026` – `04/12/2026` (`9` tuần ISO: `W41`–`W49`) | Trải đều xuyên suốt kỳ đồ án, không dồn cuối kỳ |
| Tỉ lệ tuần có commit | **`8 / 9` tuần (`88.9%`) trên `main`** (`9 / 9 = 100%` nếu tính cả nhánh `5d2a0c4` tuần W48 ngày `25/11`) | Đạt sát ngưỡng Mức 5 (`≥ 90%`) |
| Tổng số commit trên `main` | **`148` commit** (`18` merge commit PR) | Có cả thay đổi qua PR (#1–#23, PR #24 đang mở) và một số commit trực tiếp trên `main` (đã ghi nhận rõ trong báo cáo rà soát) |
| Danh mục nợ kỹ thuật | [`docs/DEFECT_TECH_DEBT_LOG.md`](../../DEFECT_TECH_DEBT_LOG.md) | Theo dõi `AUD-01..24`, `SEC-01..09`, `TD-01..11` và Issue #17 |
