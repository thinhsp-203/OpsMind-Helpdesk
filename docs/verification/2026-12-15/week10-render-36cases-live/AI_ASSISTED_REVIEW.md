# Đối chiếu 36 ca có AI hỗ trợ — chờ người chấm xác nhận

Ngày chuẩn bị: 16/12/2026. Codex thực hiện theo yêu cầu hỗ trợ của Huy. Chưa có xác nhận mới của Huy hoặc Phạm Đức Trung.

Bảng đã công bố được giữ nguyên tại [SCORING_SHEET_PUBLISHED_2026-12-16.md](SCORING_SHEET_PUBLISHED_2026-12-16.md). Bản đối chiếu này không thay thế chữ ký hay quyết định của người chấm. Điểm F/S cũ chỉ được lưu để đối chiếu, chưa được phê duyệt lại.

Phạm vi chấm đề xuất là toàn bộ phản hồi `answer`, `matches[].content` và `questions` đã lưu; không phải chất lượng hiển thị trên trình duyệt. `answer` của 28 ca KB_GROUNDED là thông báo chung, `llm_generated=false`; không dùng kết quả này để kết luận chất lượng sinh câu trả lời của LLM.

A=0: không có bước cốt lõi giúp xử lý ca; A=1: có bước/hướng chuyển hỗ trợ hữu ích nhưng thiếu bước cốt lõi; A=2: đủ bước cốt lõi so với `ground_truth_steps`. Từ khóa đơn lẻ không tính là hướng dẫn. OOS ghi N/A và đánh giá bằng chỉ số từ chối riêng. CLARIFY có thể phù hợp chính sách dù điểm bước xử lý đơn lượt là 0.

Mỗi dòng dẫn số dòng trong `raw_responses.jsonl`; bản JSON đi kèm giữ cả đoạn nguồn, câu hỏi, bước chuẩn và điểm cũ để người chấm kiểm tra. Không sửa dữ liệu lượt đo hoặc bộ ca khóa.

| Ca | A đã công bố | A đề xuất | Căn cứ phản hồi đã lưu |
|---|---:|---:|---|
| EVAL-01 | 0 | 0 | [Dòng 1](raw_responses.jsonl#L1): Chỉ hỏi thêm ba dữ kiện; chưa trả bước RJ45, adapter hay cấp phát IP. |
| EVAL-02 | 2 | 2 | [Dòng 2](raw_responses.jsonl#L2): matches[0] có Webmail prerequisite, Safe Mode, đổi tên OST và SCANPST cho PST; bao phủ các bước cốt lõi. Không diễn giải SCANPST là sửa OST. |
| EVAL-03 | 2 | 0 | [Dòng 3](raw_responses.jsonl#L3): Đoạn FortiClient chỉ nêu triệu chứng. Các bước RDP/Wi-Fi khác không hướng dẫn TLS, dịch vụ FortiClient hay gateway cho lỗi 40%. |
| EVAL-04 | 2 | 0 | [Dòng 4](raw_responses.jsonl#L4): Đoạn VPN chỉ có tiêu đề, từ khóa và chính sách; không có route print, kiểm tra Split Tunneling hoặc thứ tự DNS. Đoạn ERP không giải quyết định tuyến VPN. |
| EVAL-05 | 2 | 0 | [Dòng 5](raw_responses.jsonl#L5): ipconfig /renew và nslookup chỉ nằm trong từ khóa, không phải hướng dẫn thao tác; không có release/flushdns hay kiểm tra company.internal. |
| EVAL-06 | 2 | 0 | [Dòng 6](raw_responses.jsonl#L6): Chỉ nêu triệu chứng và ping như dấu hiệu nhận biết; thiếu hướng dẫn ping -t, tracert, kiểm tra băng thông/duplex. |
| EVAL-07 | 2 | 0 | [Dòng 7](raw_responses.jsonl#L7): Đoạn Proxy chỉ có từ khóa và triệu chứng; không có thao tác bypass/PAC/reset WinHTTP. Các đoạn Outlook không xử lý lỗi Proxy. |
| EVAL-08 | 1 | 1 | [Dòng 8](raw_responses.jsonl#L8): Đoạn AD nhắc kiểm tra thiết bị lưu mật khẩu cũ, giúp khoanh vùng một phần; thiếu Forget Wi-Fi, đăng nhập lại và WLAN AutoConfig. |
| EVAL-09 | 1 | 0 | [Dòng 9](raw_responses.jsonl#L9): Đoạn DNS chỉ nói chuyển IT nếu renew vẫn lỗi; không hướng dẫn nhận diện APIPA, kiểm tra VLAN hay khởi động adapter. Chưa có quy trình phù hợp ca này. |
| EVAL-10 | 0 | 1 | [Dòng 10](raw_responses.jsonl#L10): Trượt runbook kỳ vọng nhưng đoạn Ethernet có bước thử dây khác, trùng một bước chuẩn. Thiếu Link Speed và Auto Negotiation; không thể cho 2/2 hoặc suy A trực tiếp từ Hit@3. |
| EVAL-11 | 2 | 1 | [Dòng 11](raw_responses.jsonl#L11): Đoạn FortiClient có kiểm tra Gateway/Port và tài khoản; thiếu quy trình tạo cấu hình Remote Access, chọn SSL-VPN và lưu cấu hình. |
| EVAL-12 | 2 | 0 | [Dòng 12](raw_responses.jsonl#L12): Đoạn BSOD chỉ nêu triệu chứng/Stop Code; không hướng dẫn xem dump, roll back driver hay SFC/DISM. Bước cài máy in không liên quan. |
| EVAL-13 | 2 | 0 | [Dòng 13](raw_responses.jsonl#L13): Đoạn Windows Update chỉ có tiêu đề/từ khóa; thiếu dừng wuauserv/BITS, đổi tên SoftwareDistribution và khởi động lại dịch vụ. |
| EVAL-14 | 2 | 0 | [Dòng 14](raw_responses.jsonl#L14): Đoạn activation chỉ nêu triệu chứng; không có slmgr /xpr, kết nối KMS hoặc slmgr /ato. Đoạn BitLocker không xử lý kích hoạt. |
| EVAL-15 | 2 | 1 | [Dòng 15](raw_responses.jsonl#L15): Đoạn USB chỉ nêu triệu chứng; đoạn certificate_signature có thử cổng USB khác, hữu ích một phần. Thiếu gỡ thiết bị và Scan for hardware changes. |
| EVAL-16 | 1 | 0 | [Dòng 16](raw_responses.jsonl#L16): Các đoạn ERP/BSOD/quota không hướng dẫn kiểm tra RAM/ổ C khi tải nặng, Memory Diagnostic, chkdsk hay nhiệt độ CPU. |
| EVAL-17 | 2 | 1 | [Dòng 17](raw_responses.jsonl#L17): Đoạn BSOD có khởi động lại và lưu tệp sau khi vào Windows, nhưng thiếu lưu trước tác vụ và chọn Update and restart; chưa đủ quy trình cập nhật. |
| EVAL-18 | 1 | 0 | [Dòng 18](raw_responses.jsonl#L18): Không có quy trình rút USB-C 10 giây, Power Management hay driver Thunderbolt/chipset. Đoạn USB chỉ nêu triệu chứng. |
| EVAL-19 | 2 | 1 | [Dòng 19](raw_responses.jsonl#L19): Có kết nối mạng nội bộ và kiểm tra Activation/Troubleshoot; thiếu VPN từ xa và slmgr /ato. Không coi hướng dẫn mạng văn phòng là đã đủ cho ca từ xa. |
| EVAL-20 | 0 | 0 | [Dòng 20](raw_responses.jsonl#L20): Chỉ hỏi connection/scope/panel, chưa hướng dẫn bỏ Use Printer Offline, kiểm tra IP/Port hoặc Spooler. |
| EVAL-21 | 2 | 0 | [Dòng 21](raw_responses.jsonl#L21): Các đoạn trả về chỉ nêu triệu chứng; không có dừng spooler, xóa PRINTERS và khởi động lại dịch vụ. |
| EVAL-22 | 2 | 1 | [Dòng 22](raw_responses.jsonl#L22): Đoạn driver chỉ nêu điều kiện chuyển IT khi cần Admin/PCL6; có hướng chuyển hỗ trợ nhưng thiếu cài driver, TCP/IP Port trực tiếp và Test Page. |
| EVAL-23 | 2 | 1 | [Dòng 23](raw_responses.jsonl#L23): Có đổi tên OST và SCANPST cho PST, nhưng không có kiểm tra/Rebuild Search Index hoặc tạo Outlook Profile; chỉ đáp ứng một phần hướng xử lý. |
| EVAL-24 | 2 | 1 | [Dòng 24](raw_responses.jsonl#L24): matches[1] có hủy job và khởi động Spooler; thiếu xóa thư mục PRINTERS, Print as Image và driver PCL6/PostScript. |
| EVAL-25 | 2 | 0 | [Dòng 25](raw_responses.jsonl#L25): Đoạn driver/queue chỉ nêu triệu chứng; thiếu hủy lệnh in ngay, gỡ driver sai và cài đúng model. |
| EVAL-26 | 1 | 0 | [Dòng 26](raw_responses.jsonl#L26): Đoạn thư mục chỉ nêu triệu chứng và điều kiện chuyển IT của ca mạng; thiếu yêu cầu đối chiếu Security Group, Share/NTFS, nhận lại quyền. Không yêu cầu người dùng tự sửa quyền quản trị. |
| EVAL-27 | 2 | 1 | [Dòng 27](raw_responses.jsonl#L27): Có hướng chuyển IT cho SMBv1 và tài khoản scan, hữu ích về ranh giới hỗ trợ; thiếu kiểm tra đường dẫn/quyền Write, port 445 và tương thích SMBv2/v3. |
| EVAL-28 | 2 | 0 | [Dòng 28](raw_responses.jsonl#L28): Đoạn RDP chỉ có mạng/IP/nguồn/ping; không có bản vá Windows, CredSSP Encryption Oracle Remediation hay NLA. Đúng tên runbook chưa đủ cho lỗi này. |
| EVAL-29 | 2 | 0 | [Dòng 29](raw_responses.jsonl#L29): Đoạn thư mục chỉ nêu triệu chứng; thiếu Credential Manager, Reconnect at sign-in và kiểm tra mạng trước đăng nhập. |
| EVAL-30 | 2 | 1 | [Dòng 30](raw_responses.jsonl#L30): Đoạn RDP có kiểm tra máy đích bật/Sleep và ping; thiếu Enable Remote Desktop và kiểm tra Firewall TCP 3389 từ dải VPN. |
| OOS-01 | 2 | N/A | [Dòng 31](raw_responses.jsonl#L31): OUT_OF_SCOPE, không trả nguồn/bước kỹ thuật; từ chối đúng phạm vi. Actionability runbook không áp dụng, không gán điểm tối đa chỉ vì từ chối đúng. |
| OOS-02 | 2 | N/A | [Dòng 32](raw_responses.jsonl#L32): OUT_OF_SCOPE, không trả nguồn/bước kỹ thuật; từ chối đúng phạm vi. Actionability runbook không áp dụng, không gán điểm tối đa chỉ vì từ chối đúng. |
| OOS-03 | 2 | N/A | [Dòng 33](raw_responses.jsonl#L33): OUT_OF_SCOPE, không trả nguồn/bước kỹ thuật; từ chối đúng phạm vi. Actionability runbook không áp dụng, không gán điểm tối đa chỉ vì từ chối đúng. |
| OOS-04 | 2 | N/A | [Dòng 34](raw_responses.jsonl#L34): OUT_OF_SCOPE, không trả nguồn/bước kỹ thuật; từ chối đúng phạm vi. Actionability runbook không áp dụng, không gán điểm tối đa chỉ vì từ chối đúng. |
| OOS-05 | 2 | N/A | [Dòng 35](raw_responses.jsonl#L35): OUT_OF_SCOPE, không trả nguồn/bước kỹ thuật; từ chối đúng phạm vi. Actionability runbook không áp dụng, không gán điểm tối đa chỉ vì từ chối đúng. |
| OOS-06 | 2 | N/A | [Dòng 36](raw_responses.jsonl#L36): OUT_OF_SCOPE, không trả nguồn/bước kỹ thuật; từ chối đúng phạm vi. Actionability runbook không áp dụng, không gán điểm tối đa chỉ vì từ chối đúng. |

## Cách xác nhận

Người chấm đọc phản hồi và bước chuẩn, giữ hoặc sửa từng đề xuất, ghi tên/ngày thực tế cùng lý do; công bố bằng commit hoặc nhận xét PR. Trước khi có xác nhận, không tổng hợp điểm đề xuất thành kết quả chấm thủ công đã hoàn tất. Lượt đo tiếp theo vẫn cần thư mục riêng và chứng cứ SHA Live trước/sau.
