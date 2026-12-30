# Hướng dẫn cấu hình Proxy và tệp PAC truy cập mạng nội bộ

**Từ khóa:** Proxy, tệp PAC, không tải được trang web nội bộ, proxy bypass, cấu hình mạng, winhttp, mạng công ty, netsh, proxy server.

## Triệu chứng / Dấu hiệu nhận biết
- Trình duyệt web Chrome, Edge thông báo lỗi: "The proxy server is refusing connections" hoặc "ERR_PROXY_CONNECTION_FAILED".
- Không thể truy cập được các trang web nghiệp vụ nội bộ hoặc không vào được Internet dù máy tính vẫn hiển thị biểu tượng kết nối mạng.
- Cài đặt Proxy trên máy tính tự ý bị bật lên hoặc trỏ sai đường dẫn tệp PAC cấu hình tự động.

## Các bước tự khắc phục nhanh (Self-service)
1. **Kiểm tra thiết lập Proxy trong Windows Settings:**
   - Vào *Settings -> Network & internet -> Proxy*.
   - Tại mục *Automatically detect settings*: Bật sang **On**.
   - Tại mục *Use setup script*: Nếu công ty có quy định dùng file PAC, kiểm tra đường dẫn script xem có chính xác hay không.
   - Tại mục *Manual proxy setup*: Nếu không có yêu cầu dùng Proxy thủ công, hãy tắt mục *Use a proxy server* sang **Off**.
2. **Khởi động lại trình duyệt web:** Tắt hẳn trình duyệt Chrome/Edge rồi mở lại để áp dụng cài đặt mạng mới.
3. **Khởi động lại máy tính:** Khởi động lại máy tính để hệ điều hành làm mới toàn bộ tiến trình mạng.

## Khi nào cần chuyển thẳng cho IT (Escalation)
- Cài đặt Proxy bị khóa cứng bởi chính sách quản trị tập trung (Group Policy) và người dùng không thể tự thay đổi.
- Cần quản trị viên IT cung cấp đường dẫn tệp PAC chuẩn hoặc danh sách các dải IP được miễn trừ qua Proxy (Bypass Proxy).
- Máy chủ Proxy trung gian của công ty gặp sự cố ngắt quãng dịch vụ.
- **Thao tác quản trị IT — Đặt lại cấu hình Proxy WinHTTP (chỉ thực hiện với quyền IT Administrator):** Chỉ khi đã xác minh sự cố xuất phát từ cấu hình WinHTTP proxy của hệ điều hành doanh nghiệp (không áp dụng cho lỗi xung đột địa chỉ IP, cấu hình hoặc kết nối VPN, hay các sự cố mạng ngoài phạm vi WinHTTP), quản trị viên **IT Administrator** (hoặc thực hiện theo hướng dẫn trực tiếp của IT) mở **Command Prompt (Administrator)** và chạy lệnh sau để tránh ghi đè ngoài ý muốn các thiết lập Proxy/GPO đang được quản lý tập trung:
  ```cmd
  netsh winhttp reset proxy
  ```

## Phê duyệt chuyên môn
- **Người duyệt (`technical_reviewer`):** Phạm Đức Trung
- **Vai trò (`reviewer_role`):** Kỹ thuật viên CNTT (CRTC) - MSSV: 24TX810031
- **Ngày duyệt (`reviewed_at`):** 07/12/2026
- **Trạng thái (`approval_status`):** `approved`
- **Nhận xét chuyên môn:** Đã kiểm tra cấu hình Automatic configuration script (.pac) trong Internet Options, xác minh danh sách ngoại lệ (Bypass proxy server for local addresses) cho các hệ thống nội bộ và kiểm tra xung đột biến môi trường.
