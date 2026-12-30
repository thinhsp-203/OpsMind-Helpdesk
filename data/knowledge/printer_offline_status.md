# Khắc phục lỗi máy in để bàn và máy photocopy báo trạng thái Offline

**Từ khóa:** máy in offline, máy in ngoại tuyến, máy in không nhận, mất kết nối máy in, SNMP, trạng thái offline, máy in photocopy, máy in để bàn, IP máy in, Print Spooler, cáp mạng máy in.

## Triệu chứng / Dấu hiệu nhận biết
- Trong danh sách máy in của Windows, tên máy in hiển thị chữ mờ đi kèm thông báo trạng thái "Offline" (Ngoại tuyến).
- Khi bấm in, Windows thông báo: "Printer is offline. Check connection" và không gửi được lệnh in đến thiết bị.
- Sự cố xảy ra với cả máy in để bàn cắm cổng USB/mạng hoặc máy in photocopy đa chức năng kết nối qua mạng LAN.

## Các bước tự khắc phục nhanh (Self-service)
1. **Kiểm tra dây cáp và nguồn điện:**
   - Đối với máy in để bàn cắm USB: Kiểm tra dây cáp USB cắm chắc chắn vào cả máy in và máy tính.
   - Đối với máy in kết nối mạng (Network Printer): Kiểm tra dây cáp mạng cắm vào phía sau máy in, đèn cổng mạng (xanh/cam) phải sáng nhấp nháy. Đảm bảo màn hình máy in đã bật và không ở chế độ ngủ sâu (Sleep).
2. **Kiểm tra tùy chọn "Use Printer Offline" trong Windows:**
   - Mở *Open print queue* của máy in bị lỗi.
   - Nhấp vào menu *Printer* ở góc trên cửa sổ.
   - Nếu mục *Use Printer Offline* đang có dấu tích chọn, hãy nhấp vào đó để bỏ tích.
3. **Khởi động lại máy in và máy tính:** Tắt bật lại máy in và khởi động lại máy tính để làm mới nhận diện thiết bị.

## Khi nào cần chuyển thẳng cho IT (Escalation)
- Địa chỉ IP của máy in hoặc máy photocopy bị thay đổi do máy chủ DHCP cấp lại địa chỉ mới khác với cổng in đã cấu hình trên máy tính.
- Card mạng trên máy photocopy bị lỗi phần cứng không nhận tín hiệu mạng nội bộ.
- Cần IT cấu hình lại địa chỉ IP tĩnh (Static IP) chuẩn cho máy in và chia sẻ lại trên mạng nội bộ.
- **Thao tác quản trị IT — Tắt kiểm tra trạng thái SNMP trên cổng TCP/IP (chỉ áp dụng khi máy in mạng báo Offline):** Nếu máy in kết nối mạng nội bộ vẫn hoạt động bình thường nhưng hiển thị trạng thái Offline do giao thức SNMP bị tường lửa chặn hoặc không phản hồi, quản trị viên có quyền **IT Administrator** (không tự thực hiện bởi người dùng phổ thông) sẽ vào *Control Panel -> Devices and Printers -> Printer properties -> Ports*, chọn cổng Standard TCP/IP của máy in, bấm *Configure Port* và bỏ dấu tích *SNMP Status Enabled* rồi bấm OK. Lưu ý giới hạn phạm vi: thao tác `Configure Port` / tắt `SNMP Status Enabled` này **chỉ áp dụng riêng cho máy in mạng đang báo Offline**, tuyệt đối không áp dụng cho sự cố thiết bị ngoại vi USB, lỗi quét tài liệu `Scan to Folder` (SMB), hoặc lỗi hàng đợi Print Spooler / kẹt khi xuất PDF.

## Phê duyệt chuyên môn
- **Người duyệt (`technical_reviewer`):** Phạm Đức Trung
- **Vai trò (`reviewer_role`):** Kỹ thuật viên CNTT (CRTC) - MSSV: 24TX810031
- **Ngày duyệt (`reviewed_at`):** 07/12/2026
- **Trạng thái (`approval_status`):** `approved`
- **Nhận xét chuyên môn:** Đã kiểm tra các bước ping kiểm tra kết nối tới IP máy in, bỏ chọn chế độ Use Printer Offline trong hàng đợi in và tắt tính năng SNMP Status Enabled trong cấu hình Standard TCP/IP Port.
