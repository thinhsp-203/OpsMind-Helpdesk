# Tổng hợp Minh chứng Kết quả Nổi bật — OpsMind Helpdesk

> **Tuyên bố minh bạch (TC6):** Tại thời điểm nộp hồ sơ (`19/12/2026`), nhóm **chưa có** bài báo khoa học công bố, giải thưởng cuộc thi hoặc giấy xác nhận triển khai chính thức tại doanh nghiệp bên ngoài. Tài liệu này tổng hợp các **kết quả kỹ thuật và minh chứng kiểm chứng độc lập** của sản phẩm để Hội đồng đối chiếu.

## 1. Sản phẩm vận hành thực tế trên nền tảng Cloud & kiểm chứng hiệu năng

- **Bản triển khai công khai:** `https://opsmind-helpdesk-a7ke.onrender.com` (FastAPI + PostgreSQL trên Render).
- **Tối ưu hiệu năng truy vấn `N+1` có số liệu đối chứng trước/sau:**
  - Mốc `04/12/2026`: đọc danh sách 10 ticket phát sinh `24` câu SQL lặp, trung vị `p50 = 6.067,62 ms`, `p95 = 6.450,95 ms`.
  - Mốc `07/12/2026` (commit `e9a7a85`, Deploy ID `dep-dcb2sq49v7es738ecaq0`, tổng `158` request có xác thực): trung vị `p50` giảm xuống **`2.493,53 ms` (giảm 58,9%)**, `p95` giảm xuống **`2.559,37 ms`**.

## 2. Bộ đánh giá truy xuất RAG khóa mã băm SHA-256 & kiểm soát an toàn fail-closed

- **Tính tái lập cao:** Khóa bộ đánh giá `Independent 30` (`1.0.0-frozen`, SHA-256 công bố trong dataset card) và mở rộng thành bộ **36 ca** (`1.1.0-with-oos`: `30` ca trong phạm vi + `6` ca ngoài phạm vi).
- **Kết quả đo thực nghiệm đối chiếu được:**
  - Truy xuất BM25 cục bộ (`07/12/2026`, 30 ca độc lập): **`Hit@3 = 29/30 (96,7%)`**, **`MRR@3 = 0,8944`**, độ trễ `p95 = 56,41 ms`.
  - Đánh giá trên Render live sau đồng bộ kho tri thức (`16/12/2026`, `docs/verification/2026-12-16/week10-render-followup/`): **`Hit@3 = 28/30 (93,33%)`**, từ chối chính xác **`6/6 (100%)`** câu hỏi ngoài phạm vi.
  - Kiểm soát an toàn (**fail-closed**): Tách biệt phê duyệt runbook Markdown (`30/30` tài liệu đã rà soát) khỏi phê duyệt bước thao tác tự động (`data/assistant_runbooks.json`), tránh bịa bước hướng dẫn khi thiếu căn cứ hoặc thiếu quyền.

## 3. Cơ chế bảo mật, độ phủ kiểm thử tự động & cảnh báo hạn SLA

- **Xử lý triệt để thu hồi phiên JWT (Tuần 4–6):** Triển khai cơ chế `password_changed_at` + `session_epoch` vô hiệu hóa tức thì toàn bộ JWT cũ ngay khi đổi mật khẩu (`401 Unauthorized`), kèm kiểm thử tự động hồi quy.
- **Chất lượng kiểm thử tự động (kiểm chứng ngày `19/12/2026` trên `main`):**
  - Toàn bộ bộ kiểm thử Python (`pytest`): **`520 passed, 0 failed`** (`102 skipped` thuộc nhóm ca cần `DATABASE_URL` PostgreSQL chạy trên CI).
  - Bộ kiểm thử giao diện JavaScript (`node`): `test_i18n.js`, `test_queue.js`, `test_frontend_boot.js` đều đạt `100%`.
  - Độ phủ mã nguồn ghi nhận mốc `05/12/2026`: **`90%`** (`3.368` dòng trong `app/`, vượt ngưỡng đề xuất `≥ 70%`).
  - Phân tích tĩnh `ruff check app tests`: `0` lỗi.
- **Tính năng cảnh báo hạn xử lý SLA định kỳ (Tuần 10 — commit `b979a37`, `f432f46`):** Tự động quét ticket sắp hết hạn (`≤ 30 phút`) và quá hạn qua `notification_outbox` chống gửi trùng, cảnh báo Telegram, hiển thị banner lọc nhanh trên hàng đợi và bảo vệ endpoint `/admin/notifications/sla-scan` bằng phân quyền Admin (`401/403`).
