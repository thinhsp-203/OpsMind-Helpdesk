# Minh chứng vận hành thực tế: Email giao việc, Cảnh báo P1 & Xác nhận tiếp nhận P1 (16/12/2026)

- **Ngày kiểm chứng:** 16/12/2026 (16:30–17:00 GMT+7)
- **Người thực hiện kiểm chứng:** Nguyễn Tấn Thịnh (`MSSV: 24TX810029`)
- **Commit triển khai trên `origin/main`:**
  - `27cd8b5` — A (Email giao việc) + B (Cảnh báo P1 nghiêm trọng qua Telegram & Email Admin)
  - `5f91480` — C (Xác nhận tiếp nhận P1 `POST /tickets/{id}/acknowledge` + nhắc lại sau 15 phút trên Telegram + nút UI)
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

## 3. Minh chứng C — Nhắc tiếp nhận P1 quá hạn 15 phút & Xác nhận tiếp nhận trên giao diện

### 3.1. Tin nhắc tự động trên Telegram (`p1_ack_reminder:11`, `p1_ack_reminder:12`)
- **Thời điểm nhận tin:** `16:56` (`4:56 CH`) ngày `16/12/2026` (GMT+7) sau khi `5f91480` lên Live trên Render và worker nền `scan_sla_alerts()` quét định kỳ.
- **Kiểm tra đạt yêu cầu:** Cả Ticket `#11` (quá `1 giờ 12 phút`) và Ticket `#12` (quá `22 phút`) chưa có nhân viên xác nhận tiếp nhận đều tự động đẩy **tối đa 1** tin `🚨 NHẮC TIẾP NHẬN SỰ CỐ P1` kèm liên kết mở thẳng ticket và nhắc bấm `"Đã tiếp nhận"`.

![Minh chứng Telegram nhắc tiếp nhận P1 cho Ticket #11 và #12](p1_ack_reminder_telegram_tickets11_12.jpg)

### 3.2. Xác nhận tiếp nhận P1 trực tiếp trên giao diện Ticket `HD-0012`
- **Kết quả sau khi bấm nút `✓ Đã tiếp nhận` (`POST /tickets/12/acknowledge`):** Giao diện hiển thị nhãn xác nhận màu xanh **`✓ Đã tiếp nhận P1: thinh`** ngay trên thẻ `HD-0012` (cùng cột mốc SLA `Còn 1h 34p`), khóa nguyên tử không cho ghi đè lần 2 và lưu vết `p1_acknowledged` trong Audit Log.

![Minh chứng nhãn xác nhận tiếp nhận P1 trên giao diện cho HD-0012](p1_acknowledged_ui_ticket12.png)

---

## 4. Giới hạn trung thực được ghi nhận

1. **Giới hạn hạ tầng Render Free:** Dịch vụ miễn phí tự ngủ khi không có truy cập, khi đó worker nền tạm dừng; các bản ghi tồn trong `notification_outbox` sẽ được phát tiếp khi dịch vụ thức dậy (không cam kết thời gian thực tuyệt đối).
2. **Phân biệt phát tin với tiếp nhận:** Trạng thái `accepted` trên outbox chỉ xác nhận nhà cung cấp (Telegram/Brevo) đã chấp nhận yêu cầu gửi; chỉ thao tác bấm **`✓ Đã tiếp nhận`** (`p1_acknowledged_by` / `p1_acknowledged_at`) mới xác nhận có nhân viên IT/Admin tiếp nhận sự cố P1.
3. **Phạm vi kiểm chứng:** Toàn bộ 5 ảnh chụp xác nhận đường đi thực tế End-to-End của **A** (email giao việc), **B** (cảnh báo P1 Telegram + email Admin) và **C** (nhắc tiếp nhận P1 sau 15 phút + xác nhận tiếp nhận trên UI) trực tiếp trên môi trường Render live (`27cd8b5`–`5f91480`).
