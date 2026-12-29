# OpsMind Helpdesk · Đo lại 36 ca trên Render

Lượt đo từ 29/12/2026 15:52:11 đến 29/12/2026 15:55:05 (UTC+7). Công cụ gửi lần lượt 36 câu hỏi độc lập tới POST /rag/ask sau khi đăng nhập. Bộ 1.1.0-with-oos gồm 30 ca đã khóa và 6 ca ngoài phạm vi. SHA-256 chuẩn hóa LF của bộ 36 ca là `ea70ee7d83cb0025f9307f7944deadd164ef5d916f8e7d50ea614d8ab656cfce`.

## Đối chiếu môi trường

| Mốc (UTC+7) | Trạng thái | SHA | Deploy ID |
|---|---|---|---|
| Trước · 29/12/2026 15:51:46 | Live | 8bde87ba9950b18e3daa0aba2bd0ea5cf365315f | dep-dcpn7mp5efls738hca60 |
| Sau · 29/12/2026 15:55:41 | Live | 8bde87ba9950b18e3daa0aba2bd0ea5cf365315f | dep-dcpn7mp5efls738hca60 |

[Render Dashboard](https://dashboard.render.com/web/srv-db4a69h42hec73al2a1g/deploys/dep-dcpn7mp5efls738hca60) · [Mã nguồn đã triển khai](https://github.com/thinhsp-203/OpsMind-Helpdesk/tree/8bde87ba9950b18e3daa0aba2bd0ea5cf365315f) · [Lượt trước](https://github.com/thinhsp-203/OpsMind-Helpdesk/tree/935c69d4e335f3b710b532da2e42076432b646d4/docs/verification/2026-12-29/week11-render-20261229T080208Z-1818d)

## Kết quả

| Chỉ số | 4319e58 | 8bde87b |
|---|---:|---:|
| HTTP 200 | 36/36 | 36/36 |
| KB_GROUNDED | 29/30 | 30/30 |
| CLARIFY | 1/30 | 0/30 |
| Hit@1 | 25/30 | 26/30 |
| Hit@3 | 29/30 | 30/30 |
| MRR@3 | 0,8944 | 0,9278 |
| Từ chối đúng ngoài phạm vi | 6/6 | 6/6 |
| Từ chối sai trong phạm vi | 0/30 | 0/30 |
| p50, ms | 4829,88 | 4792,03 |
| p95, ms | 5533,72 | 5100,66 |

Hit@1, Hit@3 và MRR@3 dùng danh sách nguồn API trả về sau lọc của 30 ca trong phạm vi. Dùng in_scope_metrics trong summary.json. Mục retrieval_metrics cũ gộp cả 6 ca ngoài phạm vi. p50 là trung vị, p95 là giá trị thứ 35 trong 36 thời gian HTTP đã xếp tăng dần, không tính đăng nhập. Hai lượt đo khác thời điểm và nội dung kho nên không thể quy mọi thay đổi cho một commit.

## Ca cần đọc kỹ

Các ca chỉ tham khảo triệu chứng gồm EVAL-01, EVAL-20. Cờ reference_only không xác nhận xử lý thành công sự cố.

- [EVAL-01](raw_responses.jsonl#L1) có hạng nguồn kỳ vọng trước lọc 1.
- [EVAL-20](raw_responses.jsonl#L20) có trạng thái KB_GROUNDED, vị trí nguồn kỳ vọng sau lọc 1, hạng trước lọc 2. Nội dung trả về là “Tài liệu dưới đây mô tả dấu hiệu tương tự. Đèn xanh chưa cho biết máy in nối USB hay qua mạng. Khi gửi IT, ghi lại loại kết nối, số máy bị ảnh hưởng và mã lỗi trên bảng điều khiển nếu có.”
- [EVAL-27](raw_responses.jsonl#L27) đã có cảnh báo không chia sẻ mật khẩu cá nhân. Nguồn chính không còn yêu cầu nhờ đồng nghiệp nhập mật khẩu.

## Kiểm chứng

[Đối chiếu từng ca](COMPARISON.md) · [Phản hồi HTTP](raw_responses.jsonl) · [Tổng hợp](summary.json) · [Bảng chấm](SCORING_SHEET.md) · [Đối chiếu SHA-256](MANIFEST_SHA256.json)

Bản lưu gồm header phản hồi đã lọc trường xác thực nếu có, body gốc và JSON đối chiếu. Tệp chứa mã phiên hội thoại và mã yêu cầu kỹ thuật. Chưa có người chấm xác nhận điểm F/A/S của lượt này.

[Trích đoạn nguồn thứ hai EVAL-24](EVAL-24-source.md) lấy từ phản hồi mới và khớp bản lưu lượt trước. Nguồn đầu EVAL-27 khớp phần nội dung trước mục phê duyệt của scanner_smb_folder.md trên Git.

[Đề xuất F/A/S kèm lý do từng ca](AI_ASSISTED_REVIEW.md) do Codex hỗ trợ. Bảng chấm thủ công còn 0/36 ca xác nhận.
