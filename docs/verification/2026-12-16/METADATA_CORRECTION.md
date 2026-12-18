# Đính chính trạng thái và metadata tuần 10

## Phạm vi

Đối chiếu nền `79a9fcba8dbf1ad460104e2c3a3efb3366e42640`. Phần sửa này đồng bộ metadata của hồ sơ đã có, không tạo lượt đánh giá Render mới và không thay đổi quyết định của người chấm.

## Các thay đổi

| Phần hồ sơ | Trước sửa | Sau sửa |
|---|---|---|
| 120 cặp rà soát | Assignment vẫn chờ, kết quả đã xác nhận | Cả hai trường cùng `reviewed_confirmed` theo xác nhận Trung ngày 15/12 có sẵn; giữ nguyên điểm, lý do và ngày |
| README và quy trình rà soát | Lẫn thông báo đã xác nhận và đang chờ đọc | Ghi xác nhận đã có, tách phần nguồn lịch sử chưa khôi phục và lượt mới chưa được chấm |
| Đếm bộ 36 ca | Metadata ghi 36 trong phạm vi, 0 OOS | 30 trong phạm vi, 6 OOS; dữ liệu gốc và bộ ca giữ nguyên |
| Phạm vi runbook | Tính nhãn `None` như một runbook, thành 19 | 18/30 runbook thực; ca OOS không cần nhãn runbook hoặc độ khó |
| Mẫu số bảng chấm | Dùng 36 cho truy xuất; OOS xuất hiện như ca trượt | Dùng 30 cho Hit@1/Hit@3; OOS hiển thị N/A cho retrieval và thống kê riêng 6/6 bị từ chối |
| Phiên bản/ngày khóa | Bộ mở rộng mang ngày khóa kế thừa 07/12 và ghi chú EVAL-01 pre-freeze | Giữ ngày 07/12 làm `source_frozen_date`; không khẳng định bộ mở rộng đã khóa |
| Tiêu đề và ghi chú | Tiêu đề 30 ca, ghi cố định 30 phiên | Lấy số ca/tên dataset thực từ metadata |

## Cách đính chính dữ liệu đã công bố

`summary.json` và `results.json` được tổng hợp lại từ các bản ghi đã lưu trong từng thư mục ngày 15/12. Giữ nguyên `generated_at_utc` của lượt chạy, thời gian request, phản hồi HTTP và mọi giá trị đo. Trường `metadata_correction` nêu căn cứ đính chính và SHA-256 của bản ghi nguồn; không dùng thời điểm sửa metadata làm thời điểm đo mới.

`retrieval_metrics` tiếp tục giữ số tổng hợp cũ trên toàn bộ bản ghi để tránh thay đổi ý nghĩa dữ liệu lịch sử. Trường `retrieval_metrics_scope=all_cases_legacy_aggregate` nêu phạm vi đó. Với bộ hỗn hợp, dùng `in_scope_metrics` (Hit@3 27/30 = 90%) và `oos_metrics` (từ chối đúng 6/6) để báo cáo. Danh sách retrieval misses chỉ chứa ca trong phạm vi.

Mã băm được cập nhật theo byte thực của tệp ở cả ba manifest có liên quan. Các bản lịch sử trước sửa vẫn truy cập được qua commit nền; việc đính chính không mô tả đây là kết quả đo mới.

## Phần không được xác nhận thêm

- Xác nhận rà soát của Trung được giữ theo hồ sơ đã có; không bổ sung lời xác nhận mới hoặc giả lập việc đọc đoạn nguồn lịch sử còn thiếu.
- `evidence_references` trong quyết định lịch sử giữ nguyên. Runbook tham chiếu không được đổi thành phản hồi lịch sử.
- Bảng chấm ngữ nghĩa của lượt mới vẫn chờ người chấm; không tự điền các cột điểm.
- EVAL-01/EVAL-20 vẫn CLARIFY; EVAL-10 vẫn chưa đạt Hit@3 trong lượt Render đã ghi nhận. Sửa metadata không thay đổi những kết quả này.

## Tệp đối chiếu

- [Trạng thái 120 cặp](../2026-12-14/semantic-review/audit_summary.json)
- [Tổng hợp lượt Render 36 ca](../2026-12-15/week10-render-36cases-live/summary.json)
- [Bảng chấm lượt Render 36 ca](../2026-12-15/week10-render-36cases-live/SCORING_SHEET.md)
- [Tổng hợp lượt local có lưu đầu ra đầy đủ](../2026-12-15/week10-eval-full-http-v3/summary.json)
