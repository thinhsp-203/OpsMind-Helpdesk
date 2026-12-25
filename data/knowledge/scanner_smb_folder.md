# Hướng dẫn xử lý lỗi scan từ máy photocopy về thư mục SMB trên máy tính và NAS

**Từ khóa:** máy scan, máy quét, scan to folder, quét tài liệu, giao thức SMB, máy photocopy, scan về máy tính, scan về NAS, SMBv2, SMBv3, chia sẻ thư mục, phân quyền mạng.

## Triệu chứng / Dấu hiệu nhận biết
- Thao tác quét tài liệu từ màn hình cảm ứng máy in photocopy về thư mục máy tính cá nhân nhưng máy photocopy báo lỗi: "Transmission failed", "Cannot connect to server" hoặc "Authentication error".
- Tài liệu quét không xuất hiện trong thư mục `Scan` chia sẻ trên máy tính hoặc trên ổ cứng mạng NAS.
- Lỗi xuất hiện sau khi người dùng vừa đổi mật khẩu tài khoản máy tính hoặc sau khi Windows cập nhật bản vá bảo mật.

## Các bước tự khắc phục nhanh (Self-service)
1. **Kiểm tra thông tin tài khoản đăng nhập máy photocopy (Nguyên tắc an toàn thông tin):** Khi vừa đổi mật khẩu đăng nhập Windows, thông tin xác thực lưu trên danh bạ (Address Book) của máy photocopy sẽ không còn khớp. **Tuyệt đối không chia sẻ mật khẩu cá nhân cho đồng nghiệp**; chỉ tự cập nhật nếu công ty cho phép người dùng tự thao tác trực tiếp, hoặc tạo ticket để IT cấu hình lại bằng tài khoản scan chuyên dụng (Service Account) trên máy photocopy.
2. **Kiểm tra quyền chia sẻ của thư mục Scan trên máy tính:**
   - Nhấp chuột phải vào thư mục `Scan` trên máy tính -> chọn *Properties*.
   - Chuyển sang thẻ *Sharing* -> kiểm tra thư mục đã được *Shared* hay chưa. Bấm *Advanced Sharing -> Permissions*, đảm bảo tài khoản người dùng có đầy đủ quyền *Read* và *Change*.
3. **Kiểm tra địa chỉ IP của máy tính cá nhân:** Nếu cấu hình scan sử dụng địa chỉ IP của máy tính, hãy kiểm tra xem IP của máy tính mình có bị thay đổi hay không (nhấn `Windows + R`, gõ `cmd`, gõ `ipconfig` để kiểm tra IPv4).
4. **Kiểm tra tường lửa Windows Firewall:** Đảm bảo tường lửa không chặn giao thức chia sẻ file và máy in (File and Printer Sharing).

## Khi nào cần chuyển thẳng cho IT (Escalation)
- Toàn bộ nhân viên trong văn phòng đều không thể scan tài liệu về máy tính hoặc scan về ổ đĩa mạng NAS.
- Máy photocopy đời cũ chỉ hỗ trợ giao thức SMBv1 (đã bị Windows 10/11 tắt mặc định vì lý do an ninh mạng), cần IT thẩm định và cấu hình giải pháp chuyển tiếp an toàn.
- Cần quản trị viên IT cấp tài khoản chuyên dụng dùng riêng cho chức năng quét tài liệu mạng trên máy chủ NAS.

## Phê duyệt chuyên môn
- **Người duyệt (`technical_reviewer`):** Phạm Đức Trung
- **Vai trò (`reviewer_role`):** Kỹ thuật viên CNTT (CRTC) - MSSV: 24TX810031
- **Ngày duyệt (`reviewed_at`):** 07/12/2026
- **Trạng thái (`approval_status`):** `approved`
- **Nhận xét chuyên môn:** Đã kiểm tra cấu hình đường dẫn mạng SMB (\\Hostname\ScanFolder), quyền ghi (Modify/Write) của tài khoản scan trên thư mục đích, tương thích phiên bản SMBv2/SMBv3 và quy tắc tường lửa File and Printer Sharing.
