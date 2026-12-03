# Minh chứng tuần 7 — cập nhật 03/12/2026

## Phép đo Render công khai

[summary.json](render-public/summary.json), [requests.jsonl](render-public/requests.jsonl), [công cụ đã dùng](render-public/measure_public.py) và [kết quả đọc nhanh](render-public/KET_QUA.txt).

Render Dashboard được quan sát trước và sau phép đo: commit Live `90ccb3681b2a872970f27b2241c74d18bc75e079`, deploy `dep-dc6l6a3rjlhs73a6bo60`, service `srv-db4a69h42hec73al2a1g`, Free / Ohio. [Trang deploy](https://dashboard.render.com/web/srv-db4a69h42hec73al2a1g/deploys/dep-dc6l6a3rjlhs73a6bo60) yêu cầu quyền truy cập. Ảnh Dashboard được bổ sung sau phép đo; xem mục đối chiếu phiên bản bên dưới.

| Endpoint | Mẫu sau warm-up | HTTP 200 | p50 (ms) | p95 (ms) |
|---|---:|---:|---:|---:|
| `/health` | 30 | 30 | 1246.55 | 1593.94 |
| `/config` | 30 | 30 | 400.81 | 510.18 |

66 GET tuần tự, concurrency 1: hai lượt truy cập đầu, bốn warm-up và 60 mẫu chính thức. Tất cả HTTP 200. Lượt `/health` đầu 34089.727 ms được giữ riêng; chưa xác định nguyên nhân. Độ trễ đo tại máy khách gồm thiết lập HTTPS và đọc body, mỗi yêu cầu mở kết nối mới, không tự retry; p95 nearest rank. Client macOS ARM64 / Python 3.9.6, không phải môi trường runtime của Render.

**Chưa đo ticket/RAG có đăng nhập; chưa có so sánh Render trước/sau cùng điều kiện; chưa kết luận đạt NFR hoặc cải thiện ticket từ 623 ms xuống 16 ms trên Render.** Các số 623/16 ms thuộc thí nghiệm local trước đây.

Để tái lập, sao chép `measure_public.py` vào thư mục đầu ra mới, trống rồi chạy `python3 measure_public.py`. Script dùng thư viện chuẩn, không tự đăng nhập; cần mạng và chứng chỉ HTTPS hợp lệ. Script gốc được giữ nguyên như lượt chạy; nó ghi nối tiếp `requests.jsonl`, nên không chạy lại trong thư mục chứa hồ sơ gốc. Mỗi lượt mới phải xác nhận lại SHA Live trước/sau, không tái sử dụng metadata SHA đã ghi cứng cho lượt cũ.

## Nhật ký prompt của Huy

[Bản đọc TXT](huy-prompt-log/HUY_PROMPT_LOG.txt), [JSON truy vết](huy-prompt-log/HUY_PROMPT_LOG.json), [CSV](huy-prompt-log/HUY_PROMPT_LOG.csv).

200 mục chữ được trích từ 238 lượt trong 6 chat Codex liên quan, giai đoạn 08/10–03/12/2026. Đây là bản trích xuất hồi cứu từ lịch sử còn truy cập được, đã bỏ ngữ cảnh tự động và che thông tin nhạy cảm/cấu hình, liên kết tài khoản và tài liệu riêng khi phát hiện. Mốc giờ là bắt đầu lượt trao đổi, không phải timestamp riêng của tin nhắn. Mỗi mục có mã chat, lượt, tin nhắn và trạng thái che thông tin.

Không xuất ảnh/tệp đính kèm, reasoning hoặc raw output công cụ. Chưa bao gồm lịch sử Thịnh/Trung, các phiên bị xóa hoặc tài khoản/thiết bị khác. Danh sách link trong JSON chỉ là link từng được AI nhắc, không chứng minh công việc đã được kiểm thử lại. Không gọi đây là nhật ký toàn dự án đã hoàn tất.

GPT/Codex đã hỗ trợ tham khảo, giải thích mã, chỉnh sửa một số phần mã, biên tập tài liệu và thực hiện một số thao tác theo yêu cầu. Không mô tả phạm vi sử dụng chỉ là tham khảo. Nhóm chịu trách nhiệm đối chiếu kết quả trước khi công bố.

## Toàn vẹn và phạm vi

[MANIFEST_SHA256.json](MANIFEST_SHA256.json) ghi SHA-256 của mọi tệp trong thư mục trừ chính manifest. Dữ liệu đo giữ nguyên; nhật ký công khai là bản đã che, khác byte với bản cục bộ. Thay đổi tài liệu sau phép đo không đổi SHA của ứng dụng đã được đo. Bản triển khai mới hơn cần hồ sơ đo riêng.


## Ảnh Dashboard bổ sung sau phép đo — 03/12/2026

Sau khi PR #23 được gộp, Render tự deploy bản tài liệu mới. Hai ảnh sau được chụp trực tiếp, chỉ cắt vùng thông tin deploy để không đưa log runtime hoặc cấu hình riêng vào ảnh; không thêm/sửa chữ trong ảnh.

- [Ảnh bản đã đo `90ccb36`](render-public/render-deploy-measured-90ccb36.jpg): deploy `dep-dc6l6a3rjlhs73a6bo60`, trạng thái hiện tại `Deploy succeeded`; đây là bản gắn với 66 bản ghi đo buổi sáng. Ảnh chụp sau khi bản này đã được thay thế, không phải ảnh trạng thái Live tại lúc đo.
- [Ảnh Live hiện tại `c5c0c64`](render-public/render-dashboard-live-c5c0c64.jpg): thấy `Deploy succeeded | Live`, commit `c5c0c64`, deploy ID `dep-dc8eadcs728c73827ap0` trên breadcrumb; Dashboard ghi deploy ngày 03/12/2026 lúc 10:42:45 GMT+7.

![Live hiện tại c5c0c64](render-public/render-dashboard-live-c5c0c64.jpg)

SHA đầy đủ của bản Live trong ảnh: `c5c0c649dd70f382b91316fd394880014f231466`. [Trang deploy mới](https://dashboard.render.com/web/srv-db4a69h42hec73al2a1g/deploys/dep-dc8eadcs728c73827ap0) yêu cầu đăng nhập. **Không gán số đo của `90ccb36` cho `c5c0c64`; chưa đo lại trên commit mới.** `summary.json` và dữ liệu đo gốc được giữ nguyên.
