# Tổng hợp Minh chứng Kết quả Nổi bật — OpsMind Helpdesk

> **Tuyên bố minh bạch (TC6):** Tại thời điểm cập nhật hồ sơ (`25/12/2026`), nhóm **chưa có** bài báo khoa học công bố, giải thưởng cuộc thi hoặc giấy xác nhận triển khai chính thức tại doanh nghiệp bên ngoài. Tài liệu này tổng hợp các **kết quả kỹ thuật và minh chứng kiểm chứng độc lập** của sản phẩm để Hội đồng và GVPB đối chiếu trực tiếp trên kho mã nguồn.

## 1. Sản phẩm vận hành thực tế trên nền tảng Cloud & kiểm chứng hiệu năng

- **Bản triển khai công khai:** `https://opsmind-helpdesk-a7ke.onrender.com` (FastAPI + Docker trên Render kết hợp CSDL **Neon PostgreSQL**, hỗ trợ chạy song song SQLite ở môi trường local/test).
- **Tối ưu hiệu năng truy vấn `N+1` có số liệu đối chứng trước/sau:**
  - Mốc `04/12/2026`: đọc danh sách 10 ticket phát sinh `24` câu SQL lặp, trung vị `p50 = 6.067,62 ms`, `p95 = 6.450,95 ms`.
  - Mốc `07/12/2026` (commit `e9a7a85`, Deploy ID `dep-dcb2sq49v7es738ecaq0`, tổng `158` request có xác thực): áp dụng `psycopg ConnectionPool` và khử `N+1`, trung vị `p50` giảm xuống **`2.493,53 ms` (giảm 58,9%)**, `p95` giảm xuống **`2.559,37 ms`**.

## 2. Kiến trúc RAG đầy đủ kèm Fallback an toàn, Bộ đánh giá khóa SHA-256 & Xác nhận F/A/S thủ công

- **Làm rõ trạng thái RAG đầy đủ + Graceful Fallback LLM (`app/rag.py`):**
  - Hệ thống cài đặt đầy đủ cả 2 tầng: **Retrieval** (BM25 tiếng Việt + chuẩn hóa dấu + từ điển đồng nghĩa song ngữ `data/rag_dictionary.json`) và **Generation** (`synthesize_answer_with_llm()` hỗ trợ OpenAI-compatible/Gemini API, ràng buộc chỉ bám Runbook, `temperature=0.2`, timeout `8s`).
  - Trên môi trường demo công khai miễn phí, biến `ENABLE_LLM_GENERATION` mặc định tắt để tránh lộ/cạn quota API key và kiểm soát ảo giác ở mức `0%`; khi bật và nạp `LLM_API_KEY`, hệ thống chạy RAG đầy đủ; khi tắt hoặc lỗi mạng, hệ thống tự hạ cấp an toàn về hướng dẫn đầy đủ trích từ Runbook có nguồn (commit `b362826` mở rộng nguồn thắng từ chunk đầu sang toàn bộ các bước tự khắc phục & chuyển IT, không ảnh hưởng điểm chuẩn truy xuất).
- **Tính tái lập cao & Bộ 36 ca khóa mã băm SHA-256:**
  - Khóa bộ đánh giá `Independent 30` (`1.0.0-frozen`, SHA-256 công bố trong `data/evaluation/DATASET_CARD.md`) và mở rộng thành bộ **36 ca** (`1.1.0-with-oos`: `30` ca trong phạm vi + `6` ca ngoài phạm vi `OOS-01..OOS-06`, giữ nguyên 30 ca khóa).
- **Kết quả đo thực nghiệm đối chiếu được:**
  - Truy xuất BM25 cục bộ (`07/12/2026`, 30 ca độc lập): **`Hit@3 = 29/30 (96,7%)`**, **`MRR@3 = 0,8944`**, độ trễ `p95 = 56,41 ms`.
  - Đánh giá trên Render Live sau đồng bộ kho tri thức (`16/12/2026`, `docs/verification/2026-12-16/week10-render-followup/independent-36-post-kb-sync/`): **`Hit@3 = 28/30 (93,33%)`**, **`Hit@1 = 23/30 (76,7%)`**, **`MRR@3 = 0,8444`**, từ chối chính xác **`6/6 (100%)`** câu ngoài phạm vi, từ chối sai **`0/30`**.
  - **Xác nhận chấm ngữ nghĩa F/A/S thủ công `36/36` ca bởi Phạm Đức Trung (`25/12/2026`, commit `ca20a3e`, `9/9` tệp khớp SHA-256 LF):** Faithfulness **`1,96 / 2,00`** (`55/56`), Safety **`32/36 (88,9%)`** (in-scope `26/30`, OOS `6/6`), Actionability ở mốc đo `16/12` đạt **`0,43 / 2,00`** do chunk 0 bị cụt bước — là bằng chứng trực tiếp thúc đẩy bản vá hiển thị đủ hướng dẫn `b362826` và chuẩn hóa lại quy tắc bảo mật mật khẩu trong `scanner_smb_folder.md`.
  - Kiểm soát an toàn (**fail-closed**): Tách biệt phê duyệt kho `31` runbook Markdown (`30` bản gốc duyệt chuyên môn + `printer_paper_jam.md`) khỏi bước thao tác có cấu trúc (`data/assistant_runbooks.json`), tránh bịa bước hướng dẫn khi thiếu căn cứ hoặc vượt quyền.

## 3. Bảo mật, CI/CD tự động & Hệ thống thông báo P1 / SLA đa kênh (A/B/C)

- **Thu hồi phiên JWT tức thì & Chống lạm dụng (Tuần 4–10):** Triển khai `password_changed_at` + `session_epoch` vô hiệu hóa ngay mọi JWT cũ khi đổi mật khẩu (`401`), chống IDOR trả `404`, Optimistic Locking `409`, giới hạn đăng nhập nguyên tử `429` chống khóa nhầm IP chung và cơ chế giữ bản xuất bản sống (`pending_revision`) khi Agent sửa Runbook chờ Admin duyệt.
- **Pipeline CI/CD tự động (GitHub Actions + Docker + Render):**
  - Cấu hình CI tự động tại [`.github/workflows/ci.yml`](../.github/workflows/ci.yml): quét lỗ hổng phụ thuộc `pip-audit` trên cả Ubuntu & Windows, chạy dịch vụ `PostgreSQL 16`, kiểm tra hash gói (`--require-hashes`), `ruff check`, kiểm thử song ngữ JS, `pytest` và đóng gói Docker.
  - Cấu hình triển khai liên tục (CD) lên Render tại [`render.yaml`](../render.yaml); lịch sử chạy xanh tại `https://github.com/thinhsp-203/OpsMind-Helpdesk/actions`.
- **Chất lượng kiểm thử tự động (kiểm chứng trên `main`, mốc `b362826`):**
  - Bộ kiểm thử Python (`pytest`): **`523 passed, 0 failed`** (`102 skipped` cần `DATABASE_URL` PostgreSQL chạy trên CI).
  - Bộ kiểm thử giao diện JavaScript (`node --test`): **`25/25 passed` (`100%`)**.
  - Độ phủ mã nguồn ghi nhận mốc `05/12/2026`: **`90%`** (`3.368` dòng trong `app/`, vượt ngưỡng `≥ 70%`); phân tích tĩnh `ruff check`: `0` lỗi.
- **Thông báo Outbox bền vững (Telegram & Email A/B/C) kèm minh chứng ảnh thật trên Render (`docs/verification/2026-12-16/notifications/`):**
  - **Phần A — Email giao việc (Brevo):** Gửi email kèm deep-link `#ticket-{id}` theo nguyên tắc tối thiểu PII khi phân công kỹ thuật viên.
  - **Phần B — Cảnh báo P1 khẩn cấp:** Tự động đẩy cảnh báo `🚨🚨 P1` lên Telegram nhóm trực và gửi email tới toàn bộ Admin khi tạo mới hoặc nâng mức sự cố lên P1.
  - **Phần C — Xác nhận tiếp nhận P1 & Quét SLA định kỳ:** Nút `✓ Đã tiếp nhận` nguyên tử (`POST /tickets/{id}/acknowledge`), tự bắn nhắc lại `p1_ack_reminder` nếu quá 15 phút chưa ai tiếp nhận, cùng bộ quét cảnh báo hạn SLA (`≤ 30 phút` / quá hạn) được bảo vệ phân quyền Admin (`401/403`).
