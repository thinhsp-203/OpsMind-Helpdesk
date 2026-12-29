# Runbook: Xử lý lỗi máy in báo Offline không in được

- **Mã tài liệu:** RB-HW-PRINTER-001
- **Danh mục:** Phần cứng / Máy in
- **Mức độ ưu tiên mặc định:** P3 · Thông thường
- **Phạm vi áp dụng:** Máy tính văn phòng và máy in nội bộ (kết nối USB hoặc qua mạng LAN)

## 1. Dấu hiệu nhận biết
- Hàng đợi in báo trạng thái **Offline** hoặc lệnh in kẹt không chạy.
- Người dùng không thể in tài liệu từ máy trạm.

## 2. Dữ kiện cần kiểm tra nhanh
- **Kiểu kết nối:** Cổng USB trực tiếp hay qua mạng nội bộ (IP / Print Server).
- **Phạm vi ảnh hưởng:** Chỉ 1 máy trạm/người dùng hay nhiều người cùng bị.
- **Bảng điều khiển máy in:** Có đèn/mã lỗi phần cứng (kẹt giấy, hết mực, lỗi nắp...) hay không.

## 3. Các bước xử lý cơ bản
1. **Kiểm tra nguồn và kết nối vật lý:** Đảm bảo máy in đang bật nguồn, cáp USB hoặc cáp mạng cắm chắc chắn, không lỏng lẻo.
2. **Kiểm tra trạng thái Offline trên máy tính:**
   - Mở *Printers & scanners* -> chọn máy in -> kiểm tra và bỏ tích *Use Printer Offline* (nếu có).
3. **Xóa lệnh in bị kẹt & khởi động lại dịch vụ Print Spooler:**
   - Hủy các job lỗi trong hàng đợi in.
   - Khởi động lại dịch vụ **Print Spooler** (hoặc khởi động lại máy trạm nếu cần).
4. **Kiểm tra kết nối mạng (nếu in qua mạng):** Kiểm tra máy in còn nhận IP và phản hồi `ping` từ máy trạm hay không.

## 4. Điều kiện chuyển IT (Escalate)
- Nhiều máy trạm cùng không in được tới máy in mạng/print server.
- Bảng điều khiển máy in hiển thị mã lỗi phần cứng hoặc nghi ngờ hỏng bo mạch/cổng kết nối.
- Đã thử các bước cơ bản nhưng trạng thái *Offline* vẫn không khắc phục được.
