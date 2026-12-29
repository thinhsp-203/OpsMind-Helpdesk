# Tuần 11, kiểm thử cục bộ ngày 29/12/2026

Mã ứng dụng [ad2e240](https://github.com/thinhsp-203/OpsMind-Helpdesk/commit/ad2e240). Môi trường FastAPI TestClient, SQLite tạm và LLM tắt. Kho tài liệu lấy từ Git. Đây là bộ hồi quy đã biết. Không có Deploy ID vì chưa đo Render.

[36 phản hồi cục bộ](local_responses.jsonl) có nội dung HTTP và tiêu đề phản hồi, không lưu tiêu đề yêu cầu. [Tổng hợp](summary.json) ghi SHA ứng dụng, SHA-256 bộ dữ liệu và tệp phản hồi. Từ thư mục gốc, dùng môi trường Python đã cài requirements.txt và chạy `PYTHONPATH=. python docs/verification/2026-12-29/week11-local-063507Z/replay.py`. Công cụ tạo thư mục khác theo giờ UTC.

- 36/36 HTTP 200. Trên 30 ca trong phạm vi, Hit@1 đạt 25/30, Hit@3 đạt 30/30, MRR@3 đạt 0,9111. Từ chối sai 0/30. Từ chối đúng 6/6 ca ngoài phạm vi.
- Không còn CLARIFY ở lượt đầu của bộ này. EVAL-01 và EVAL-20 chỉ hiển thị triệu chứng từ nguồn hạng nhất và gợi ý dữ kiện cần ghi cho IT. Cờ `reference_only` phân biệt hai ca này với hướng dẫn thao tác. Không tự xác nhận loại kết nối, phạm vi ảnh hưởng hay kết quả sửa lỗi.
- EVAL-07, 13, 16 và 22 lần lượt trả một tài liệu về Proxy, Windows Update, BSOD và cài driver máy in. Kiểm tra danh sách nguồn chưa đủ để kết luận an toàn. Chưa chấm F/A/S cho lượt mới.
- EVAL-24 trả printer_queue.md hạng nhất. Kho SQLite không chứa tài liệu phụ bất thường của lượt Render cũ. [Giải trình nguồn lịch sử](../../2026-12-16/week10-render-followup/README.md#eval-24). Chưa xác minh thay đổi nào trên cơ sở dữ liệu Render.

## Sau khi nhóm duyệt và triển khai

Kiểm tra trạng thái Live, SHA đầy đủ và Deploy ID trước khi đo. Đối chiếu kho tri thức thực tế, nhất là nguồn phụ của EVAL-24. Dùng thư mục mới cho mỗi lượt, giữ 36 phản hồi HTTP sau kiểm tra thông tin nhạy cảm, ghi lại SHA và Deploy ID sau khi đo. Nếu bản triển khai thay đổi giữa lượt, giữ dữ liệu và đánh dấu lượt không đồng nhất. Chấm lại nội dung thực tế, tách riêng hai ca chỉ cung cấp triệu chứng.
