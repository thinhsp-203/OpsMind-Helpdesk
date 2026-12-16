# Minh chứng vận hành thực tế: Email giao việc & Cảnh báo P1 nghiêm trọng (16/12/2026)

- **Ngày kiểm chứng:** 16/12/2026 (16:30–16:34 GMT+7)
- **Người thực hiện kiểm chứng:** Nguyễn Tấn Thịnh (`MSSV: 24TX810029`)
- **Commit triển khai trên `origin/main`:** `27cd8b5` (`feat(notifications): add assignment email (A) and P1 critical alerts (B) via durable outbox`)
- **Môi trường triển khai công khai:** `https://opsmind-helpdesk-a7ke.onrender.com`
- **Kênh phát tin thực tế:** Telegram Bot API (`api.telegram.org`) & Brevo HTTP API (`brevosend.com`) thông qua bảng hàng đợi bền vững `notification_outbox` (tách biệt hoàn toàn với `email_deliveries` của luồng đặt lại mật khẩu)

---

## 1. Minh chứng A — Email thông báo giao việc cho kỹ thuật viên IT (Ticket `#11`)

- **Thời điểm nhận thư:** `16:30` ngày `16/12/2026` (GMT+7)
- **Tiêu đề thư:** `[OpsMind] Bạn được giao ticket #11 · P1 · Khẩn cấp`
- **Kiểm tra đạt yêu cầu:**
  - Hiển thị đầy đủ mã ticket (`#11`), tiêu đề, danh mục (`Tài khoản & Bảo mật`), mức ưu tiên (`P1 · Khẩn cấp`), hạn xử lý SLA theo giờ Việt Nam (`17:43 16/12/2026 (GMT+7)`), người giao việc (`admin`) và liên kết mở trực tiếp (`https://opsmind-helpdesk-a7ke.onrender.com/#ticket-11`).
  - Đảm bảo tối thiểu hóa dữ liệu (data minimization): **không** đính kèm mô tả sự cố chi tiết và **không** đính kèm thông tin người yêu cầu trong nội dung email hay payload outbox.

![Minh chứng Email giao việc thật qua Brevo cho Ticket #11](assignment_email_ticket11.jpg)

---

## 2. Minh chứng B — Cảnh báo P1 nghiêm trọng qua Telegram & Email Quản trị viên (Ticket `#12`)

### 2.1. Cảnh báo nghiêm trọng trên nhóm Telegram (`p1:12`)
- **Thời điểm nhận tin:** `16:34` ngày `16/12/2026` (GMT+7)
- **Định dạng phân biệt:** Tiêu đề `🚨🚨 SỰ CỐ NGHIÊM TRỌNG · P1 [OpsMind Helpdesk]` thay thế cho tin `created` thông thường (chống bắn 2 tin trùng lặp nhờ khóa xác định `event_id = p1:12`).
- **Thông tin hiển thị:** Mã sự cố `#12`, tiêu đề, danh mục `Tài khoản & Bảo mật`, mức ưu tiên `P1 · Khẩn cấp`, hạn SLA `18:33 16/12/2026 (GMT+7)`, đường dẫn trực tiếp `#ticket-12`, và ghi chú trung thực *"⚠️ Chưa có xác nhận nhân viên tiếp nhận. Vui lòng tiếp nhận và xử lý ngay lập tức!"*.

![Minh chứng cảnh báo P1 nghiêm trọng trên Telegram cho Ticket #12](p1_telegram_alert_ticket12.jpg)

### 2.2. Email cảnh báo P1 gửi Quản trị viên
- **Tiêu đề thư:** `[OpsMind] 🚨 Cảnh báo sự cố NGHIÊM TRỌNG P1 · Ticket #12`
- **Kiểm tra đạt yêu cầu:** Tự động phát qua `notification_outbox` (kênh `email`) tới các Quản trị viên đang hoạt động có địa chỉ email hợp lệ; ghi nhận rõ trạng thái *"Chưa có xác nhận nhân viên tiếp nhận."* và liên kết `#ticket-12`; không rò rỉ mô tả sự cố hay tên người yêu cầu.

![Minh chứng Email cảnh báo P1 gửi Quản trị viên cho Ticket #12](p1_admin_email_ticket12.png)

---

## 3. Giới hạn trung thực được ghi nhận

1. **Giới hạn hạ tầng Render Free:** Dịch vụ miễn phí tự ngủ khi không có truy cập, khi đó worker nền tạm dừng; các bản ghi tồn trong `notification_outbox` sẽ được phát tiếp khi dịch vụ thức dậy (không cam kết thời gian thực tuyệt đối).
2. **Phân biệt phát tin với tiếp nhận:** Trạng thái `accepted` trên outbox chỉ xác nhận nhà cung cấp (Telegram/Brevo) đã chấp nhận yêu cầu gửi, **chưa** xác nhận kỹ thuật viên đã đọc hay tiếp nhận xử lý sự cố.
3. **Phạm vi kiểm chứng:** Ảnh chụp xác nhận đường đi thực tế End-to-End của A (email giao việc) và B (cảnh báo P1 Telegram + email Admin) trên Render sau commit `27cd8b5`; tính năng xác nhận tiếp nhận P1 (C) được tách ở giai đoạn tiếp theo.
