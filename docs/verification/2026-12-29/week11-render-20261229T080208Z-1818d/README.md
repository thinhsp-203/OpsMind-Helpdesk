# Kiểm thử hồi quy tuần 11 trên Render

Ứng dụng [OpsMind Helpdesk](https://opsmind-helpdesk-a7ke.onrender.com) nhận 36 yêu cầu POST /rag/ask có xác thực, mỗi ca mở hội thoại riêng. Dữ liệu do công cụ Python thu với Codex hỗ trợ. Giữ nguyên bộ 30 ca đã khóa và 6 câu ngoài phạm vi đã dùng ở tuần 10.

## Bản triển khai

[Dashboard](https://dashboard.render.com/web/srv-db4a69h42hec73al2a1g/deploys/dep-dcplf0h42hec73eud120) hiển thị **Deploy succeeded | Live** cho [commit 4319e58](https://github.com/thinhsp-203/OpsMind-Helpdesk/commit/4319e58cdd9b98af5d42e23953d4c2bcd336edc1). Deploy ID `dep-dcplf0h42hec73eud120` khớp giữa [trước lượt đo](deployment-before.json) và [sau lượt đo](deployment-after.json). Hai bản ghi chép lại trạng thái Dashboard tại thời điểm quan sát.

Lượt đo từ 2026-12-29T08:02:08.353597+00:00 đến 2026-12-29T08:05:05.556336+00:00 theo UTC. Mốc đầu gồm thời gian đăng nhập. Các phân vị chỉ tính độ trễ HTTP của 36 yêu cầu trợ lý.

## Kết quả

| Chỉ số | Render 16/12 | Lượt này |
|---|---|---|
| HTTP 200 | 36/36 | 36/36 |
| Hit@1 | 23/30 | 25/30 |
| Hit@3 | 28/30 | 29/30 |
| MRR@3 | 0,8444 | 0.8944 |
| CLARIFY | 2 | 1 |
| KB_GROUNDED | 28 | 29 |
| Từ chối sai | 0/30 | 0/30 |
| Từ chối đúng | 6/6 | 6/6 |
| p50 HTTP (ms) | 4790,31 | 4829.88 |
| p95 HTTP (ms) | 5100,91 | 5533.72 |

[Đối chiếu từng ca](COMPARISON.md) · [Dữ liệu HTTP](raw_responses.jsonl) · [Tổng hợp](summary.json) · [Bảng chấm mới](SCORING_SHEET.md) · [Mã băm](MANIFEST_SHA256.json)

Dùng in_scope_metrics cho 30 ca, oos_metrics cho 6 ca ngoài phạm vi. Trường retrieval_metrics gộp 36 ca chỉ phục vụ tương thích với công cụ cũ. Số lượng runbook trong dataset_audit phản ánh kho Git khi kiểm tra, không phải kiểm kê trực tiếp cơ sở dữ liệu Render. Thời gian p50 là trung vị, p95 lấy hạng gần nhất làm tròn lên.

Ca chỉ tham khảo triệu chứng (reference_only) gồm EVAL-01. Hit@3 chỉ đo tìm đúng nguồn. Cần chấm thủ công lại F/A/S, đặc biệt EVAL-07, 13, 16, 22 và 24. Điểm xác nhận ngày 25/12 chỉ áp dụng cho lượt 16/12.


## Đối chiếu các ca trọng tâm

- EVAL-01 trả đúng tài liệu LAN ở hạng 1 nhưng chỉ hiển thị dấu hiệu và gợi ý thông tin cần chuyển IT.
- EVAL-20 vẫn hỏi loại kết nối, số máy bị ảnh hưởng và đèn báo lỗi. Khác với lượt cục bộ, phản hồi này không có nguồn. Không đủ dữ liệu để kết luận chính xác tài liệu nào đứng đầu trước khi chính sách quyết định hỏi thêm.
- EVAL-07, 13, 16 và 22 lần lượt chỉ trả một nguồn về Proxy, Windows Update, BSOD và driver máy in. Cả bốn đều có phần tự khắc phục và điều kiện chuyển IT. Các nguồn phụ lệch chủ đề của lượt cũ không xuất hiện. Chưa có xác nhận điểm an toàn mới.
- EVAL-24 trả printer_queue.md ở hạng 1. [Bản trích nguồn hạng 2](EVAL-24-source.md) giữ nguyên nội dung trường `full_http_response.http_response_json.matches[1].content` tại [dòng 24](raw_responses.jsonl#L24) cho tài liệu `xu_ly_loi_may_in_bao_offline_khong_in_duoc.md`. Bản trích ngày 29/12 chứa trọn đoạn đã lưu [ngày 16/12](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/4319e58/docs/verification/2026-12-16/week10-render-followup/independent-36-post-kb-sync/raw_responses.jsonl#L24). Chưa xác nhận hai phiên bản toàn văn giống nhau. Không sửa kho tri thức trong lượt đo.
- Hai lần đăng nhập trước đó không thành công, chưa gửi câu hỏi. Số liệu chỉ tính 36 yêu cầu trợ lý trong lượt xác thực thành công, từ 15 giờ 02 phút 08 giây đến 15 giờ 05 phút 05 giây ngày 29/12/2026 theo giờ Việt Nam. Có 36 mã phiên khác nhau. Không có phản hồi nào ghi nhận LLM sinh câu trả lời.
