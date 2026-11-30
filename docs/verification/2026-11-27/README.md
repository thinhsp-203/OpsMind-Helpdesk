# Hồ sơ đổi mật khẩu và thu hồi phiên hai tài khoản từng lộ (báo cáo tuần 4)

Ngày lập hồ sơ: 30/11/2026. Người lập: Trần Quốc Huy.

Thư mục này đưa hai hình xác nhận đổi mật khẩu (trước đây gửi qua mail) vào repository để hồ sơ tự đủ bằng chứng.

## Cơ chế thu hồi phiên

OpsMind dùng JWT và không lưu danh sách phiên hoạt động. Mỗi lần đổi mật khẩu, đặt lại mật khẩu hoặc khóa/mở khóa tài khoản, hệ thống ghi `password_changed_at` và thay `session_epoch` trong cùng một lệnh cập nhật (`app/store.py`, hàm `_set_user_password`). Mọi JWT phát hành trước đó mang `session_epoch` cũ nên bị từ chối (HTTP 401). Vì vậy thời điểm đổi mật khẩu cũng là thời điểm các phiên cũ hết hiệu lực.

Kiểm thử tự động liên quan (căn cứ phụ): `tests/test_session_lifecycle.py::test_password_reset_and_admin_reset_rotate_epoch`, `tests/test_session_lifecycle.py::test_tokens_do_not_resurrect_after_account_cycles`.

## Hồ sơ từng tài khoản

| Tài khoản | Thời điểm đổi mật khẩu (theo trường “Mật khẩu đổi lần cuối” trong Hồ sơ cá nhân) | Người thực hiện, cách thức | Kiểm tra phiên đối chứng | Hình |
|---|---|---|---|---|
| `huy` (Quản trị IT) | 09:40 25/11/2026 | Trần Quốc Huy, đổi mật khẩu trên giao diện web | Đã kiểm tra thực tế: phiên đăng nhập trước khi đổi/đặt lại mật khẩu không còn sử dụng được; đăng nhập bằng mật khẩu mới thành công | [huy-password-changed-2026-11-25.png](huy-password-changed-2026-11-25.png) |
| `user` (Nhân viên) | 11:21 27/11/2026 | Trần Quốc Huy, Admin đặt lại mật khẩu trên giao diện web | Đã kiểm tra thực tế: phiên đăng nhập trước khi đổi/đặt lại mật khẩu không còn sử dụng được; đăng nhập bằng mật khẩu mới thành công | [user-password-changed-2026-11-27.png](user-password-changed-2026-11-27.png) |

Kết quả kiểm tra phiên đối chứng do Trần Quốc Huy xác nhận; ngày giờ thực hiện kiểm tra chưa được cung cấp. Hai hình ghi nhận thời điểm đổi mật khẩu, không phải bằng chứng trực tiếp của bước kiểm tra phiên cũ.

Lần đổi mật khẩu do Nguyễn Tấn Thịnh thực hiện khoảng ngày 20/11/2026 không còn hồ sơ giờ chính xác, vì giá trị `password_changed_at` đã bị các lần đổi sau ghi đè.

## Kiểm tra toàn vẹn

| Tệp | SHA-256 |
|---|---|
| `huy-password-changed-2026-11-25.png` | `4946b8838c3f36b949b11214ad7b53343fd5ed2a6f8b0d9496f75edff96e57d2` |
| `user-password-changed-2026-11-27.png` | `1e6e6b8fe325065487c8d78e60e09420a35315ff8c3259ed0f947466cd5fff79` |

## Thông tin đã loại bỏ

Hình là ảnh cắt từ màn hình Hồ sơ cá nhân. Không chứa mật khẩu, token, session ID hay email cá nhân; các ô email, số điện thoại chỉ hiển thị chữ gợi ý mặc định của giao diện.
