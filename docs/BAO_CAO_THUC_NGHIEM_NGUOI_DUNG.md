# Báo cáo Thực nghiệm Người dùng — OpsMind Helpdesk (TC2.7)

> **Phạm vi tài liệu:** Tệp này tách riêng nội dung **khảo sát và thực nghiệm khả dụng với người dùng (TC2.7)** khỏi tài liệu kế hoạch và kết quả kiểm thử phần mềm tại [`KE_HOACH_THUC_NGHIEM.md`](KE_HOACH_THUC_NGHIEM.md) (TC2.5).

## 1. Thông tin đối chiếu

- **Hệ thống thực nghiệm:** OpsMind Helpdesk (`https://opsmind-helpdesk-a7ke.onrender.com`)
- **Nhóm thực hiện:** Trần Quốc Huy (`24TX610005` — nhóm trưởng), Nguyễn Tấn Thịnh (`24TX810029`), Phạm Đức Trung (`24TX810031`)
- **Trạng thái dữ liệu (cập nhật 19/12/2026):**
  - **Khảo sát nhu cầu trước khi xây dựng (17–19/10/2026):** Đã hoàn tất với **11 người dùng thật** (8 nhân viên văn phòng, 3 kỹ thuật viên IT Support).
  - **Thực nghiệm tác vụ T1–T5 & thang đo SUS sau triển khai:** Đã hoàn thiện kịch bản, quy tắc chấm và biểu mẫu ẩn danh; **chưa có dữ liệu thu thập thực tế** để tính tỷ lệ hoàn thành tác vụ hoặc điểm SUS trung bình (không dùng điểm hài lòng khảo sát nhu cầu để thay thế SUS).

## 2. Tổng hợp khảo sát nhu cầu người dùng thật (17–19/10/2026)

| Hạng mục quan sát | Kết quả ghi nhận | Hàm ý đưa vào thiết kế sản phẩm |
|---|---|---|
| Nhân viên gặp sự cố mạng, Wi-Fi hoặc Internet thường xuyên | `8/8` (`100%`) | Bổ sung bộ runbook mạng có dây, Wi-Fi, VPN, DNS/DHCP |
| Nhân viên báo lỗi qua Zalo / Messenger rời rạc | `6/8` (`75%`) | Gom về hệ thống ticket tập trung có trạng thái, hạn SLA và lịch sử |
| Nhân viên chỉ thỉnh thoảng tự tìm được hướng dẫn trước khi hỏi IT | `6/8` (`75%`) | Xây dựng tra cứu runbook tiếng Việt (BM25 + từ điển) kèm trích nguồn |
| Nhân viên chưa rõ có cần đính kèm ảnh chụp màn hình | `5/8` (`62,5%`) | Thiết kế luồng hỏi bổ sung dữ kiện và bản nháp bàn giao trước khi tạo ticket |
| Điểm hài lòng với quy trình hỗ trợ hiện tại (thang 1–5) | Trung bình `3,38/5` (`8` phản hồi) | Chỉ phản ánh hiện trạng khảo sát ban đầu, tách biệt hoàn toàn với điểm SUS |
| IT Support gặp yêu cầu lặp lại về cài đặt/cấp quyền phần mềm | `3/3` (`100%`) | Quản trị runbook theo phiên bản, vai trò và điều kiện phê duyệt |
| IT Support gặp yêu cầu lặp lại về sự cố phần cứng | `2/3` (`66,7%`) | Quy định rõ điều kiện chuyển cấp sang kỹ thuật viên |

## 3. Kịch bản 5 tác vụ thực nghiệm khả dụng (`T1`–`T5`)

| Mã tác vụ | Vai trò thử nghiệm | Nội dung kịch bản trên bản live Render | Điều kiện tính là hoàn thành độc lập |
|---|---|---|---|
| `T1` | Nhân viên (`user`) | Tra cứu hướng dẫn xử lý sự cố máy in báo Offline | Mở đúng runbook liên quan qua luồng đã chỉ định mà không cần gợi ý thao tác |
| `T2` | Nhân viên (`user`) | Chuyển tình huống chưa giải quyết được từ trợ lý sang ticket | Rà/sửa bản nháp, bấm xác nhận gửi và nhận được mã ticket trên hệ thống |
| `T3` | Nhân viên (`user`) | Kiểm tra tiến độ xử lý của ticket đã gửi | Chỉ đúng trạng thái hiện tại, hạn SLA và người phụ trách hiển thị |
| `T4` | Kỹ thuật viên (`agent`) | Tiếp nhận một yêu cầu từ hàng đợi và cập nhật tiến độ | Nhận/phân công ticket, ghi phản hồi trao đổi và chuyển trạng thái hợp lệ |
| `T5` | Quản trị viên (`admin`) | Rà soát và quản lý phiên bản một tài liệu trong kho tri thức | Đưa tài liệu qua đúng trạng thái duyệt/xuất bản và tra lại được lịch sử phiên bản |

## 4. Thang đo khả dụng SUS (Brooke, 1996) & Quy tắc tính

- Sử dụng đủ **10 phát biểu chuẩn SUS** (thang Likert `1`–`5`, xem danh sách đầy đủ tại Mục 4.2 của [`KE_HOACH_THUC_NGHIEM.md`](KE_HOACH_THUC_NGHIEM.md)).
- **Công thức quy đổi từng phiếu hợp lệ:** Câu lẻ `(điểm - 1)`, câu chẵn `(5 - điểm)`, nhân tổng với `2,5` để quy về thang `0`–`100`.
- **Quy tắc minh bạch:** Phân tách riêng *hoàn thành độc lập*, *hoàn thành có trợ giúp* và *không hoàn thành*; không loại bỏ ca thất bại khỏi tổng hợp định tính; ghi rõ trạng thái phê duyệt của `data/assistant_runbooks.json` tại thời điểm thử `T1`.

## 5. Bảng ghi nhận phiên thực nghiệm (Ẩn danh — Chờ thu thập thực tế)

| Mã ẩn danh | Vai trò | Tác vụ | Hoàn thành độc lập (Có/Không) | Thời gian (giây) | Điểm SUS (0–100) | Vướng mắc quan sát & ghi chú |
|---|---|---|---|---|---|---|
| *(Chưa thực hiện)* | — | `T1`–`T5` | — | — | — | Dự kiến tổ chức tối thiểu `10` người dùng mục tiêu; mục tiêu đề xuất `≥ 80%` hoàn thành tác vụ và `SUS ≥ 68` |

## 6. Quy trình vòng cải tiến sau thực nghiệm

1. Gom nhóm vướng mắc theo 3 loại: lỗi giao diện/nhãn nút, lỗi dữ liệu runbook và nhánh policy đúng thiết kế (ví dụ hỏi thêm dữ kiện).
2. Ưu tiên sửa các điểm gây thất bại hoặc kéo dài thời gian ở `T1`–`T2` (như phân biệt bản nháp và ticket đã ghi nhận).
3. Triển khai bản sửa, ghi rõ commit/Deploy ID và đo lặp lại trên cùng kịch bản để đối chiếu mức cải thiện.
