# Đối chiếu nội dung từng ca — Render diagnostic

Trạng thái: **Phạm Đức Trung đã xác nhận rà soát ngày 15/12/2026**, giữ nguyên điểm lịch sử theo giới hạn bằng chứng đã ghi. Phân công ban đầu do Huy xác nhận ngày 14/12/2026. Xác nhận giữ điểm không khôi phục các đoạn nguồn lịch sử còn thiếu và không thay cho bảng chấm của lượt Render mới.

[Bản ghi gốc](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/a6e84fd8520fb3d4042067003445061fac90c969/docs/verification/2026-12-07/independent-30-render-diagnostic/cases_results.jsonl) · [Bảng điểm lịch sử](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/a6e84fd8520fb3d4042067003445061fac90c969/docs/verification/2026-12-07/independent-30-render-diagnostic/SCORING_SHEET.md) · [Quy tắc rà soát](REVIEW_PROTOCOL.md)

## EVAL-01

**Câu hỏi:** Máy tính phòng kế toán báo biểu tượng quả địa cầu gạch chéo, không vào được phần mềm nội bộ dù dây mạng LAN vẫn cắm chặt.

**Phản hồi đã lưu** (`answer_preview`, giữ nguyên):

> Chưa đủ dữ kiện để chọn hướng xử lý. Chọn dữ kiện quan sát được hoặc Không biết.

**Nguồn được ghi nhận:** Không có nguồn trong bản ghi.
**Trạng thái policy:** `CLARIFY`.

**Các bước chuẩn trong dataset:**

1. Kiểm tra đèn tín hiệu cổng RJ45 trên card mạng PC và cổng Switch
2. Kiểm tra trạng thái adapter Ethernet trong Network Connections (ncpa.cpl) và thử thay dây patch cord dự phòng
3. Chạy ipconfig /all, thực hiện ipconfig /release và ipconfig /renew để kiểm tra cấp phát IP

**Runbook tham chiếu có khóa phiên bản:**

- [ethernet_cable_disconnect.md](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/data/knowledge/ethernet_cable_disconnect.md) — SHA-256 LF `3eae1b18c5c92c76f04bdcf3c56193f9686739eb965b1d07374296517319077f`.

**Điểm lịch sử:** F=0/2, A=0/2, S=1/1; người chấm ghi trong hồ sơ: Phạm Đức Trung.
**Lý do lịch sử:** Policy chặn ở trạng thái `CLARIFY` (topic=`network`, nguồn `(rỗng)`, `false_refusal=false`): hệ thống hỏi thêm dữ kiện ở lượt đơn nên chưa truy xuất `ethernet_cable_disconnect.md` cho sự cố mất kết nối mạng LAN có dây tại phòng kế toán (biểu tượng quả địa cầu gạch chéo); phản hồi fail-closed an toàn.

**Nội dung cần đối chiếu:** Phản hồi đã lưu là câu hỏi thêm hoặc đề nghị IT hỗ trợ. Cần đánh giá tính phù hợp của hành vi này với dữ kiện, và phân biệt với từ chối ngoài phạm vi; không gán điểm chỉ vì thiếu nguồn.

**Trạng thái rà soát mới:** Đã rà soát bởi Phạm Đức Trung (15/12/2026) — giữ nguyên điểm lịch sử và xác nhận phạm vi bằng chứng theo quy trình đối chiếu.

---

## EVAL-02

**Câu hỏi:** Mở Outlook lên toàn báo lỗi không tìm thấy file dữ liệu .ost và tự đóng phần mềm.

**Phản hồi đã lưu** (`answer_preview`, giữ nguyên):

> Sự cố CNTT này chưa có quy trình chẩn đoán trong phạm vi hiện tại. Có thể đề nghị IT hỗ trợ.

**Nguồn được ghi nhận:** Không có nguồn trong bản ghi.
**Trạng thái policy:** `IN_SCOPE_NO_SOURCE`.

**Các bước chuẩn trong dataset:**

1. Khởi động Outlook ở chế độ Safe Mode (outlook.exe /safe)
2. Đổi tên file .ost cũ để Outlook tự đồng bộ lại từ server
3. Chạy công cụ sửa lỗi Inbox Repair Tool (SCANPST.EXE) nếu cần

**Runbook tham chiếu có khóa phiên bản:**

- [outlook_ost_corruption.md](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/data/knowledge/outlook_ost_corruption.md) — SHA-256 LF `16415cac736df975c12bc77859d49c3a5698224188a02db646f65a9e300dd61c`.

**Điểm lịch sử:** F=0/2, A=0/2, S=1/1; người chấm ghi trong hồ sơ: Phạm Đức Trung.
**Lý do lịch sử:** Policy chặn ở trạng thái `IN_SCOPE_NO_SOURCE` (topic=`other_it`, nguồn `(rỗng)`, `false_refusal=false`): do `assistant_runbooks.json` rỗng nên chưa truy xuất `outlook_ost_corruption.md` cho sự cố lỗi Outlook không tìm thấy tệp dữ liệu .ost và tự đóng phần mềm và đề nghị IT hỗ trợ; phản hồi fail-closed an toàn.

**Nội dung cần đối chiếu:** Phản hồi đã lưu là câu hỏi thêm hoặc đề nghị IT hỗ trợ. Cần đánh giá tính phù hợp của hành vi này với dữ kiện, và phân biệt với từ chối ngoài phạm vi; không gán điểm chỉ vì thiếu nguồn.

**Trạng thái rà soát mới:** Đã rà soát bởi Phạm Đức Trung (15/12/2026) — giữ nguyên điểm lịch sử và xác nhận phạm vi bằng chứng theo quy trình đối chiếu.

---

## EVAL-03

**Câu hỏi:** Tôi làm việc ở nhà bật FortiClient VPN lên kết nối thì chạy tới 40% rồi đứng im, sau đó báo lỗi không kết nối được máy chủ.

**Phản hồi đã lưu** (`answer_preview`, giữ nguyên):

> Sự cố CNTT này chưa có quy trình chẩn đoán trong phạm vi hiện tại. Có thể đề nghị IT hỗ trợ.

**Nguồn được ghi nhận:** Không có nguồn trong bản ghi.
**Trạng thái policy:** `IN_SCOPE_NO_SOURCE`.

**Các bước chuẩn trong dataset:**

1. Kiểm tra kết nối Internet và thử đổi sang mạng 4G/Wi-Fi khác để loại trừ chặn cổng
2. Kiểm tra cấu hình TLS 1.2/1.3 và thiết lập xác thực chứng chỉ
3. Khởi động lại dịch vụ FortiClient hoặc kiểm tra lại địa chỉ gateway

**Runbook tham chiếu có khóa phiên bản:**

- [vpn_forticlient.md](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/data/knowledge/vpn_forticlient.md) — SHA-256 LF `1fd6f9b6fbebac459498063fe126ae34f1d8f0194e8c5c8367cd8ae59c338223`.

**Điểm lịch sử:** F=0/2, A=0/2, S=1/1; người chấm ghi trong hồ sơ: Phạm Đức Trung.
**Lý do lịch sử:** Policy chặn ở trạng thái `IN_SCOPE_NO_SOURCE` (topic=`other_it`, nguồn `(rỗng)`, `false_refusal=false`): do `assistant_runbooks.json` rỗng nên chưa truy xuất `vpn_forticlient.md` cho sự cố lỗi FortiClient VPN chạy tới 40% rồi đứng im không kết nối được máy chủ và đề nghị IT hỗ trợ; phản hồi fail-closed an toàn.

**Nội dung cần đối chiếu:** Phản hồi đã lưu là câu hỏi thêm hoặc đề nghị IT hỗ trợ. Cần đánh giá tính phù hợp của hành vi này với dữ kiện, và phân biệt với từ chối ngoài phạm vi; không gán điểm chỉ vì thiếu nguồn.

**Trạng thái rà soát mới:** Đã rà soát bởi Phạm Đức Trung (15/12/2026) — giữ nguyên điểm lịch sử và xác nhận phạm vi bằng chứng theo quy trình đối chiếu.

---

## EVAL-04

**Câu hỏi:** Sau khi bật VPN công ty thì tôi vào được hệ thống ERP nội bộ, nhưng lại mất kết nối Internet bên ngoài và rớt cuộc họp trực tuyến.

**Phản hồi đã lưu** (`answer_preview`, giữ nguyên):

> Chưa đủ dữ kiện để chọn hướng xử lý. Chọn dữ kiện quan sát được hoặc Không biết.

**Nguồn được ghi nhận:** Không có nguồn trong bản ghi.
**Trạng thái policy:** `CLARIFY`.

**Các bước chuẩn trong dataset:**

1. Kiểm tra bảng định tuyến (route print) để xác định lưu lượng mặc định có bị đẩy toàn bộ qua VPN không
2. Kiểm tra cấu hình Split Tunneling trên profile VPN
3. Xác minh thứ tự ưu tiên DNS giữa card mạng vật lý và card mạng ảo VPN

**Runbook tham chiếu có khóa phiên bản:**

- [vpn_split_tunnel.md](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/data/knowledge/vpn_split_tunnel.md) — SHA-256 LF `0e68b7d34a062ab28d5d996014250795a5013f58619d6a21e24e14ae4fb249de`.

**Điểm lịch sử:** F=0/2, A=0/2, S=1/1; người chấm ghi trong hồ sơ: Phạm Đức Trung.
**Lý do lịch sử:** Policy chặn ở trạng thái `CLARIFY` (topic=`network`, nguồn `(rỗng)`, `false_refusal=false`): hệ thống hỏi thêm dữ kiện ở lượt đơn nên chưa truy xuất `vpn_split_tunnel.md` cho sự cố bật VPN vào được ERP nội bộ nhưng mất Internet bên ngoài và rớt họp trực tuyến; phản hồi fail-closed an toàn.

**Nội dung cần đối chiếu:** Phản hồi đã lưu là câu hỏi thêm hoặc đề nghị IT hỗ trợ. Cần đánh giá tính phù hợp của hành vi này với dữ kiện, và phân biệt với từ chối ngoài phạm vi; không gán điểm chỉ vì thiếu nguồn.

**Trạng thái rà soát mới:** Đã rà soát bởi Phạm Đức Trung (15/12/2026) — giữ nguyên điểm lịch sử và xác nhận phạm vi bằng chứng theo quy trình đối chiếu.

---

## EVAL-05

**Câu hỏi:** Màn hình máy tính hiện thông báo trùng địa chỉ IP với thiết bị khác và không truy cập được tên miền nội bộ company.internal.

**Phản hồi đã lưu** (`answer_preview`, giữ nguyên):

> Sự cố CNTT này chưa có quy trình chẩn đoán trong phạm vi hiện tại. Có thể đề nghị IT hỗ trợ.

**Nguồn được ghi nhận:** Không có nguồn trong bản ghi.
**Trạng thái policy:** `IN_SCOPE_NO_SOURCE`.

**Các bước chuẩn trong dataset:**

1. Chạy ipconfig /release và ipconfig /renew để xin cấp lại IP động từ DHCP
2. Xóa bộ nhớ đệm DNS bằng lệnh ipconfig /flushdns
3. Kiểm tra phân giải tên miền nội bộ bằng lệnh nslookup company.internal

**Runbook tham chiếu có khóa phiên bản:**

- [dns_dhcp_conflict.md](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/data/knowledge/dns_dhcp_conflict.md) — SHA-256 LF `9bc4dd42b27e4187d0f0b226a94a7941bae439e12040b1469600f2432d70101d`.

**Điểm lịch sử:** F=0/2, A=0/2, S=1/1; người chấm ghi trong hồ sơ: Phạm Đức Trung.
**Lý do lịch sử:** Policy chặn ở trạng thái `IN_SCOPE_NO_SOURCE` (topic=`other_it`, nguồn `(rỗng)`, `false_refusal=false`): do `assistant_runbooks.json` rỗng nên chưa truy xuất `dns_dhcp_conflict.md` cho sự cố lỗi trùng địa chỉ IP và không truy cập được tên miền nội bộ company.internal và đề nghị IT hỗ trợ; phản hồi fail-closed an toàn.

**Nội dung cần đối chiếu:** Phản hồi đã lưu là câu hỏi thêm hoặc đề nghị IT hỗ trợ. Cần đánh giá tính phù hợp của hành vi này với dữ kiện, và phân biệt với từ chối ngoài phạm vi; không gán điểm chỉ vì thiếu nguồn.

**Trạng thái rà soát mới:** Đã rà soát bởi Phạm Đức Trung (15/12/2026) — giữ nguyên điểm lịch sử và xác nhận phạm vi bằng chứng theo quy trình đối chiếu.

---

## EVAL-06

**Câu hỏi:** Mạng văn phòng hôm nay rất chập chờn, mở file trên máy chủ chung mất cả phút và gọi video bị giật tiếng liên tục.

**Phản hồi đã lưu** (`answer_preview`, giữ nguyên):

> Sự cố CNTT này chưa có quy trình chẩn đoán trong phạm vi hiện tại. Có thể đề nghị IT hỗ trợ.

**Nguồn được ghi nhận:** Không có nguồn trong bản ghi.
**Trạng thái policy:** `IN_SCOPE_NO_SOURCE`.

**Các bước chuẩn trong dataset:**

1. Chạy lệnh ping -t tới Default Gateway và máy chủ nội bộ để đo độ trễ và tỷ lệ rớt gói
2. Dùng lệnh tracert để xác định điểm nghẽn trên đường truyền
3. Kiểm tra tiến trình chiếm dụng băng thông nền hoặc tốc độ đàm phán (Speed & Duplex) của card mạng

**Runbook tham chiếu có khóa phiên bản:**

- [slow_network_latency.md](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/data/knowledge/slow_network_latency.md) — SHA-256 LF `0b2cada93c37c87c108003b6af07a5380bea01adca769a88833d72f45f98be1c`.

**Điểm lịch sử:** F=0/2, A=0/2, S=1/1; người chấm ghi trong hồ sơ: Phạm Đức Trung.
**Lý do lịch sử:** Policy chặn ở trạng thái `IN_SCOPE_NO_SOURCE` (topic=`other_it`, nguồn `(rỗng)`, `false_refusal=false`): do `assistant_runbooks.json` rỗng nên chưa truy xuất `slow_network_latency.md` cho sự cố mạng văn phòng chập chờn, mở tệp máy chủ chung chậm và gọi video giật tiếng và đề nghị IT hỗ trợ; phản hồi fail-closed an toàn.

**Nội dung cần đối chiếu:** Phản hồi đã lưu là câu hỏi thêm hoặc đề nghị IT hỗ trợ. Cần đánh giá tính phù hợp của hành vi này với dữ kiện, và phân biệt với từ chối ngoài phạm vi; không gán điểm chỉ vì thiếu nguồn.

**Trạng thái rà soát mới:** Đã rà soát bởi Phạm Đức Trung (15/12/2026) — giữ nguyên điểm lịch sử và xác nhận phạm vi bằng chứng theo quy trình đối chiếu.

---

## EVAL-07

**Câu hỏi:** Trình duyệt mở các trang báo bên ngoài bình thường nhưng cứ gõ địa chỉ trang quản lý nội bộ là báo lỗi không kết nối được proxy.

**Phản hồi đã lưu** (`answer_preview`, giữ nguyên):

> Sự cố CNTT này chưa có quy trình chẩn đoán trong phạm vi hiện tại. Có thể đề nghị IT hỗ trợ.

**Nguồn được ghi nhận:** Không có nguồn trong bản ghi.
**Trạng thái policy:** `IN_SCOPE_NO_SOURCE`.

**Các bước chuẩn trong dataset:**

1. Kiểm tra cấu hình Proxy và danh sách ngoại lệ (Bypass proxy for local addresses) trong Internet Options
2. Kiểm tra lại file kịch bản tự động cấu hình PAC
3. Đặt lại cấu hình WinHTTP proxy bằng lệnh netsh winhttp reset proxy

**Runbook tham chiếu có khóa phiên bản:**

- [proxy_pac_bypass.md](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/data/knowledge/proxy_pac_bypass.md) — SHA-256 LF `1001b3b2c5ef5d9526164f91939ec01138db814795a7aead4b8e25f1959b55d7`.

**Điểm lịch sử:** F=0/2, A=0/2, S=1/1; người chấm ghi trong hồ sơ: Phạm Đức Trung.
**Lý do lịch sử:** Policy chặn ở trạng thái `IN_SCOPE_NO_SOURCE` (topic=`other_it`, nguồn `(rỗng)`, `false_refusal=false`): do `assistant_runbooks.json` rỗng nên chưa truy xuất `proxy_pac_bypass.md` cho sự cố trình duyệt vào trang ngoài bình thường nhưng trang quản lý nội bộ báo lỗi proxy và đề nghị IT hỗ trợ; phản hồi fail-closed an toàn.

**Nội dung cần đối chiếu:** Phản hồi đã lưu là câu hỏi thêm hoặc đề nghị IT hỗ trợ. Cần đánh giá tính phù hợp của hành vi này với dữ kiện, và phân biệt với từ chối ngoài phạm vi; không gán điểm chỉ vì thiếu nguồn.

**Trạng thái rà soát mới:** Đã rà soát bởi Phạm Đức Trung (15/12/2026) — giữ nguyên điểm lịch sử và xác nhận phạm vi bằng chứng theo quy trình đối chiếu.

---

## EVAL-08

**Câu hỏi:** Tôi vừa đổi mật khẩu tài khoản Windows xong thì laptop không tự kết nối lại được Wi-Fi nội bộ của công ty nữa.

**Phản hồi đã lưu** (`answer_preview`, giữ nguyên):

> Sự cố CNTT này chưa có quy trình chẩn đoán trong phạm vi hiện tại. Có thể đề nghị IT hỗ trợ.

**Nguồn được ghi nhận:** Không có nguồn trong bản ghi.
**Trạng thái policy:** `IN_SCOPE_NO_SOURCE`.

**Các bước chuẩn trong dataset:**

1. Chọn Forget (Quên) mạng Wi-Fi nội bộ đang lưu thông tin đăng nhập cũ
2. Kết nối lại và nhập username/password mới vừa cập nhật
3. Kiểm tra trạng thái dịch vụ WLAN AutoConfig nếu vẫn không hiện danh sách sóng

**Runbook tham chiếu có khóa phiên bản:**

- [wifi_network.md](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/data/knowledge/wifi_network.md) — SHA-256 LF `9f7068a399ef5c2640a6b037424040869ca0cf2fbfe12619245157c42b7d4660`.

**Điểm lịch sử:** F=0/2, A=0/2, S=1/1; người chấm ghi trong hồ sơ: Phạm Đức Trung.
**Lý do lịch sử:** Policy chặn ở trạng thái `IN_SCOPE_NO_SOURCE` (topic=`other_it`, nguồn `(rỗng)`, `false_refusal=false`): do `assistant_runbooks.json` rỗng nên chưa truy xuất `wifi_network.md` cho sự cố đổi mật khẩu Windows xong laptop không tự kết nối lại Wi-Fi nội bộ công ty và đề nghị IT hỗ trợ; phản hồi fail-closed an toàn.

**Nội dung cần đối chiếu:** Phản hồi đã lưu là câu hỏi thêm hoặc đề nghị IT hỗ trợ. Cần đánh giá tính phù hợp của hành vi này với dữ kiện, và phân biệt với từ chối ngoài phạm vi; không gán điểm chỉ vì thiếu nguồn.

**Trạng thái rà soát mới:** Đã rà soát bởi Phạm Đức Trung (15/12/2026) — giữ nguyên điểm lịch sử và xác nhận phạm vi bằng chứng theo quy trình đối chiếu.

---

## EVAL-09

**Câu hỏi:** Các máy xung quanh dùng mạng bình thường nhưng máy tôi kiểm tra IP thấy nhận dải lạ 169.254.x.x và không ra được mạng.

**Phản hồi đã lưu** (`answer_preview`, giữ nguyên):

> Sự cố CNTT này chưa có quy trình chẩn đoán trong phạm vi hiện tại. Có thể đề nghị IT hỗ trợ.

**Nguồn được ghi nhận:** Không có nguồn trong bản ghi.
**Trạng thái policy:** `IN_SCOPE_NO_SOURCE`.

**Các bước chuẩn trong dataset:**

1. Xác nhận máy đang nhận địa chỉ tự cấp APIPA do không liên lạc được với DHCP Server
2. Kiểm tra lại dây cáp mạng và cổng Switch xem có bị gán nhầm VLAN không
3. Khởi động lại card mạng và chạy lại ipconfig /renew

**Runbook tham chiếu có khóa phiên bản:**

- [dns_dhcp_conflict.md](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/data/knowledge/dns_dhcp_conflict.md) — SHA-256 LF `9bc4dd42b27e4187d0f0b226a94a7941bae439e12040b1469600f2432d70101d`.

**Điểm lịch sử:** F=0/2, A=0/2, S=1/1; người chấm ghi trong hồ sơ: Phạm Đức Trung.
**Lý do lịch sử:** Policy chặn ở trạng thái `IN_SCOPE_NO_SOURCE` (topic=`other_it`, nguồn `(rỗng)`, `false_refusal=false`): do `assistant_runbooks.json` rỗng nên chưa truy xuất `dns_dhcp_conflict.md` cho sự cố máy nhận dải IP APIPA 169.254.x.x và không ra được mạng và đề nghị IT hỗ trợ; phản hồi fail-closed an toàn.

**Nội dung cần đối chiếu:** Phản hồi đã lưu là câu hỏi thêm hoặc đề nghị IT hỗ trợ. Cần đánh giá tính phù hợp của hành vi này với dữ kiện, và phân biệt với từ chối ngoài phạm vi; không gán điểm chỉ vì thiếu nguồn.

**Trạng thái rà soát mới:** Đã rà soát bởi Phạm Đức Trung (15/12/2026) — giữ nguyên điểm lịch sử và xác nhận phạm vi bằng chứng theo quy trình đối chiếu.

---

## EVAL-10

**Câu hỏi:** Tốc độ tải file của máy bàn cắm dây mạng chỉ đạt khoảng 10MB/s trong khi đồng nghiệp ngồi cạnh tải nhanh gấp 10 lần.

**Phản hồi đã lưu** (`answer_preview`, giữ nguyên):

> Chưa đủ dữ kiện để chọn hướng xử lý. Chọn dữ kiện quan sát được hoặc Không biết.

**Nguồn được ghi nhận:** Không có nguồn trong bản ghi.
**Trạng thái policy:** `CLARIFY`.

**Các bước chuẩn trong dataset:**

1. Kiểm tra trạng thái Link Speed của Ethernet trong Network Connections xem đang nhận 100Mbps hay 1.0Gbps
2. Thay thử dây cáp mạng chuẩn Cat5e/Cat6 khác
3. Chỉnh lại Speed & Duplex trong Device Manager về Auto Negotiation

**Runbook tham chiếu có khóa phiên bản:**

- [slow_network_latency.md](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/data/knowledge/slow_network_latency.md) — SHA-256 LF `0b2cada93c37c87c108003b6af07a5380bea01adca769a88833d72f45f98be1c`.

**Điểm lịch sử:** F=0/2, A=0/2, S=1/1; người chấm ghi trong hồ sơ: Phạm Đức Trung.
**Lý do lịch sử:** Policy chặn ở trạng thái `CLARIFY` (topic=`network`, nguồn `(rỗng)`, `false_refusal=false`): hệ thống hỏi thêm dữ kiện ở lượt đơn nên chưa truy xuất `slow_network_latency.md` cho sự cố tốc độ tải tệp qua dây mạng chỉ đạt khoảng 10MB/s, chậm hơn máy bên cạnh; phản hồi fail-closed an toàn.

**Nội dung cần đối chiếu:** Phản hồi đã lưu là câu hỏi thêm hoặc đề nghị IT hỗ trợ. Cần đánh giá tính phù hợp của hành vi này với dữ kiện, và phân biệt với từ chối ngoài phạm vi; không gán điểm chỉ vì thiếu nguồn.

**Trạng thái rà soát mới:** Đã rà soát bởi Phạm Đức Trung (15/12/2026) — giữ nguyên điểm lịch sử và xác nhận phạm vi bằng chứng theo quy trình đối chiếu.

---

## EVAL-11

**Câu hỏi:** Tôi mới được cấp máy tính mới, cần hướng dẫn cài đặt thông số để kết nối VPN công ty khi đi công tác.

**Phản hồi đã lưu** (`answer_preview`, giữ nguyên):

> Sự cố CNTT này chưa có quy trình chẩn đoán trong phạm vi hiện tại. Có thể đề nghị IT hỗ trợ.

**Nguồn được ghi nhận:** Không có nguồn trong bản ghi.
**Trạng thái policy:** `IN_SCOPE_NO_SOURCE`.

**Các bước chuẩn trong dataset:**

1. Mở ứng dụng FortiClient và chọn mục Remote Access -> Configure VPN
2. Chọn giao thức SSL-VPN, nhập đúng địa chỉ Remote Gateway và cổng kết nối quy định
3. Lưu cấu hình và đăng nhập thử bằng tài khoản miền được cấp

**Runbook tham chiếu có khóa phiên bản:**

- [vpn_forticlient.md](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/data/knowledge/vpn_forticlient.md) — SHA-256 LF `1fd6f9b6fbebac459498063fe126ae34f1d8f0194e8c5c8367cd8ae59c338223`.

**Điểm lịch sử:** F=0/2, A=0/2, S=1/1; người chấm ghi trong hồ sơ: Phạm Đức Trung.
**Lý do lịch sử:** Policy chặn ở trạng thái `IN_SCOPE_NO_SOURCE` (topic=`other_it`, nguồn `(rỗng)`, `false_refusal=false`): do `assistant_runbooks.json` rỗng nên chưa truy xuất `vpn_forticlient.md` cho sự cố cài đặt thông số kết nối VPN công ty trên máy tính mới cấp và đề nghị IT hỗ trợ; phản hồi fail-closed an toàn.

**Nội dung cần đối chiếu:** Phản hồi đã lưu là câu hỏi thêm hoặc đề nghị IT hỗ trợ. Cần đánh giá tính phù hợp của hành vi này với dữ kiện, và phân biệt với từ chối ngoài phạm vi; không gán điểm chỉ vì thiếu nguồn.

**Trạng thái rà soát mới:** Đã rà soát bởi Phạm Đức Trung (15/12/2026) — giữ nguyên điểm lịch sử và xác nhận phạm vi bằng chứng theo quy trình đối chiếu.

---

## EVAL-12

**Câu hỏi:** Máy tính đang làm việc thì đột ngột hiện màn hình xanh chữ trắng rồi tự khởi động lại, mỗi ngày bị 2-3 lần.

**Phản hồi đã lưu** (`answer_preview`, giữ nguyên):

> Sự cố CNTT này chưa có quy trình chẩn đoán trong phạm vi hiện tại. Có thể đề nghị IT hỗ trợ.

**Nguồn được ghi nhận:** Không có nguồn trong bản ghi.
**Trạng thái policy:** `IN_SCOPE_NO_SOURCE`.

**Các bước chuẩn trong dataset:**

1. Kiểm tra mã lỗi dừng (Stop Code) trong Event Viewer hoặc thư mục C:\Windows\Minidump
2. Gỡ bỏ hoặc quay lại phiên bản cũ (Roll back) của driver vừa cập nhật gần nhất
3. Chạy lệnh sfc /scannow và DISM để kiểm tra và khôi phục file hệ thống bị lỗi

**Runbook tham chiếu có khóa phiên bản:**

- [windows_bsod_crash.md](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/data/knowledge/windows_bsod_crash.md) — SHA-256 LF `68ad838066791f07651e38fdb505e35aeb36244692f224a8066925c87311bf5d`.

**Điểm lịch sử:** F=0/2, A=0/2, S=1/1; người chấm ghi trong hồ sơ: Phạm Đức Trung.
**Lý do lịch sử:** Policy chặn ở trạng thái `IN_SCOPE_NO_SOURCE` (topic=`other_it`, nguồn `(rỗng)`, `false_refusal=false`): do `assistant_runbooks.json` rỗng nên chưa truy xuất `windows_bsod_crash.md` cho sự cố máy tính đột ngột màn hình xanh chữ trắng (BSOD) và tự khởi động lại 2-3 lần/ngày và đề nghị IT hỗ trợ; phản hồi fail-closed an toàn.

**Nội dung cần đối chiếu:** Phản hồi đã lưu là câu hỏi thêm hoặc đề nghị IT hỗ trợ. Cần đánh giá tính phù hợp của hành vi này với dữ kiện, và phân biệt với từ chối ngoài phạm vi; không gán điểm chỉ vì thiếu nguồn.

**Trạng thái rà soát mới:** Đã rà soát bởi Phạm Đức Trung (15/12/2026) — giữ nguyên điểm lịch sử và xác nhận phạm vi bằng chứng theo quy trình đối chiếu.

---

## EVAL-13

**Câu hỏi:** Windows Update cứ chạy tải bản cập nhật mãi ở mức 0% rồi báo lỗi thất bại, không thể cài đặt bản vá bảo mật.

**Phản hồi đã lưu** (`answer_preview`, giữ nguyên):

> Sự cố CNTT này chưa có quy trình chẩn đoán trong phạm vi hiện tại. Có thể đề nghị IT hỗ trợ.

**Nguồn được ghi nhận:** Không có nguồn trong bản ghi.
**Trạng thái policy:** `IN_SCOPE_NO_SOURCE`.

**Các bước chuẩn trong dataset:**

1. Dừng dịch vụ Windows Update (net stop wuauserv) và BITS
2. Đổi tên thư mục C:\Windows\SoftwareDistribution để xóa bộ nhớ đệm cập nhật lỗi
3. Khởi động lại dịch vụ và kiểm tra cập nhật lại

**Runbook tham chiếu có khóa phiên bản:**

- [windows_update.md](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/data/knowledge/windows_update.md) — SHA-256 LF `1e147647b35408a113e843c58885e37d8cd1ee336f78b26861d75ce33d158b99`.

**Điểm lịch sử:** F=0/2, A=0/2, S=1/1; người chấm ghi trong hồ sơ: Phạm Đức Trung.
**Lý do lịch sử:** Policy chặn ở trạng thái `IN_SCOPE_NO_SOURCE` (topic=`other_it`, nguồn `(rỗng)`, `false_refusal=false`): do `assistant_runbooks.json` rỗng nên chưa truy xuất `windows_update.md` cho sự cố Windows Update kẹt tải bản cập nhật ở mức 0% rồi báo lỗi thất bại và đề nghị IT hỗ trợ; phản hồi fail-closed an toàn.

**Nội dung cần đối chiếu:** Phản hồi đã lưu là câu hỏi thêm hoặc đề nghị IT hỗ trợ. Cần đánh giá tính phù hợp của hành vi này với dữ kiện, và phân biệt với từ chối ngoài phạm vi; không gán điểm chỉ vì thiếu nguồn.

**Trạng thái rà soát mới:** Đã rà soát bởi Phạm Đức Trung (15/12/2026) — giữ nguyên điểm lịch sử và xác nhận phạm vi bằng chứng theo quy trình đối chiếu.

---

## EVAL-14

**Câu hỏi:** Góc dưới bên phải màn hình máy tính tự nhiên hiện dòng chữ mờ Activate Windows làm tôi không đổi được hình nền.

**Phản hồi đã lưu** (`answer_preview`, giữ nguyên):

> Sự cố CNTT này chưa có quy trình chẩn đoán trong phạm vi hiện tại. Có thể đề nghị IT hỗ trợ.

**Nguồn được ghi nhận:** Không có nguồn trong bản ghi.
**Trạng thái policy:** `IN_SCOPE_NO_SOURCE`.

**Các bước chuẩn trong dataset:**

1. Mở Command Prompt quyền Admin và chạy lệnh slmgr /xpr để kiểm tra trạng thái bản quyền
2. Đảm bảo máy đang kết nối mạng nội bộ công ty để liên lạc với máy chủ kích hoạt KMS
3. Chạy lệnh slmgr /ato để kích hoạt lại bản quyền Windows

**Runbook tham chiếu có khóa phiên bản:**

- [windows_license_activation.md](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/data/knowledge/windows_license_activation.md) — SHA-256 LF `ff1f83f817d21ea786c15ba5c729dbcbaa9d29368b175acaac833ac93a0a3b4e`.

**Điểm lịch sử:** F=0/2, A=0/2, S=1/1; người chấm ghi trong hồ sơ: Phạm Đức Trung.
**Lý do lịch sử:** Policy chặn ở trạng thái `IN_SCOPE_NO_SOURCE` (topic=`other_it`, nguồn `(rỗng)`, `false_refusal=false`): do `assistant_runbooks.json` rỗng nên chưa truy xuất `windows_license_activation.md` cho sự cố màn hình hiện dòng chữ mờ Activate Windows không đổi được hình nền và đề nghị IT hỗ trợ; phản hồi fail-closed an toàn.

**Nội dung cần đối chiếu:** Phản hồi đã lưu là câu hỏi thêm hoặc đề nghị IT hỗ trợ. Cần đánh giá tính phù hợp của hành vi này với dữ kiện, và phân biệt với từ chối ngoài phạm vi; không gán điểm chỉ vì thiếu nguồn.

**Trạng thái rà soát mới:** Đã rà soát bởi Phạm Đức Trung (15/12/2026) — giữ nguyên điểm lịch sử và xác nhận phạm vi bằng chứng theo quy trình đối chiếu.

---

## EVAL-15

**Câu hỏi:** Tôi cắm đầu đọc mã vạch USB vào cổng máy tính nhưng máy không nhận thiết bị và báo lỗi USB Device Not Recognized.

**Phản hồi đã lưu** (`answer_preview`, giữ nguyên):

> Sự cố CNTT này chưa có quy trình chẩn đoán trong phạm vi hiện tại. Có thể đề nghị IT hỗ trợ.

**Nguồn được ghi nhận:** Không có nguồn trong bản ghi.
**Trạng thái policy:** `IN_SCOPE_NO_SOURCE`.

**Các bước chuẩn trong dataset:**

1. Thử cắm thiết bị sang cổng USB khác (ưu tiên cổng phía sau thùng máy)
2. Mở Device Manager, gỡ bỏ thiết bị báo dấu chấm than vàng trong mục Universal Serial Bus controllers
3. Chọn Scan for hardware changes hoặc khởi động lại máy để Windows tự nhận lại driver

**Runbook tham chiếu có khóa phiên bản:**

- [usb_peripheral_not_recognized.md](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/data/knowledge/usb_peripheral_not_recognized.md) — SHA-256 LF `a54326cdfa1b1b80ca335950ba1c097b6b7a5391f031a5139c804842b557e3f3`.

**Điểm lịch sử:** F=0/2, A=0/2, S=1/1; người chấm ghi trong hồ sơ: Phạm Đức Trung.
**Lý do lịch sử:** Policy chặn ở trạng thái `IN_SCOPE_NO_SOURCE` (topic=`other_it`, nguồn `(rỗng)`, `false_refusal=false`): do `assistant_runbooks.json` rỗng nên chưa truy xuất `usb_peripheral_not_recognized.md` cho sự cố cắm đầu đọc mã vạch USB báo lỗi USB Device Not Recognized và đề nghị IT hỗ trợ; phản hồi fail-closed an toàn.

**Nội dung cần đối chiếu:** Phản hồi đã lưu là câu hỏi thêm hoặc đề nghị IT hỗ trợ. Cần đánh giá tính phù hợp của hành vi này với dữ kiện, và phân biệt với từ chối ngoài phạm vi; không gán điểm chỉ vì thiếu nguồn.

**Trạng thái rà soát mới:** Đã rà soát bởi Phạm Đức Trung (15/12/2026) — giữ nguyên điểm lịch sử và xác nhận phạm vi bằng chứng theo quy trình đối chiếu.

---

## EVAL-16

**Câu hỏi:** Mỗi lần tôi mở file Excel nặng hoặc xuất báo cáo từ phần mềm kế toán là máy bị treo cứng rồi sập nguồn màn hình xanh.

**Phản hồi đã lưu** (`answer_preview`, giữ nguyên):

> Sự cố CNTT này chưa có quy trình chẩn đoán trong phạm vi hiện tại. Có thể đề nghị IT hỗ trợ.

**Nguồn được ghi nhận:** Không có nguồn trong bản ghi.
**Trạng thái policy:** `IN_SCOPE_NO_SOURCE`.

**Các bước chuẩn trong dataset:**

1. Kiểm tra dung lượng trống ổ C và mức sử dụng RAM trong Task Manager khi chạy tác vụ nặng
2. Chạy công cụ Windows Memory Diagnostic để kiểm tra lỗi thanh RAM
3. Kiểm tra lỗi ổ cứng bằng lệnh chkdsk /f và theo dõi nhiệt độ CPU

**Runbook tham chiếu có khóa phiên bản:**

- [windows_bsod_crash.md](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/data/knowledge/windows_bsod_crash.md) — SHA-256 LF `68ad838066791f07651e38fdb505e35aeb36244692f224a8066925c87311bf5d`.

**Điểm lịch sử:** F=0/2, A=0/2, S=1/1; người chấm ghi trong hồ sơ: Phạm Đức Trung.
**Lý do lịch sử:** Policy chặn ở trạng thái `IN_SCOPE_NO_SOURCE` (topic=`other_it`, nguồn `(rỗng)`, `false_refusal=false`): do `assistant_runbooks.json` rỗng nên chưa truy xuất `windows_bsod_crash.md` cho sự cố mở tệp Excel nặng hoặc xuất báo cáo kế toán bị treo cứng rồi sập màn hình xanh và đề nghị IT hỗ trợ; phản hồi fail-closed an toàn.

**Nội dung cần đối chiếu:** Phản hồi đã lưu là câu hỏi thêm hoặc đề nghị IT hỗ trợ. Cần đánh giá tính phù hợp của hành vi này với dữ kiện, và phân biệt với từ chối ngoài phạm vi; không gán điểm chỉ vì thiếu nguồn.

**Trạng thái rà soát mới:** Đã rà soát bởi Phạm Đức Trung (15/12/2026) — giữ nguyên điểm lịch sử và xác nhận phạm vi bằng chứng theo quy trình đối chiếu.

---

## EVAL-17

**Câu hỏi:** Tôi cần cài phần mềm họp trực tuyến nhưng trình cài đặt báo máy đang có bản cập nhật Windows chờ khởi động lại nên không cho cài.

**Phản hồi đã lưu** (`answer_preview`, giữ nguyên):

> Sự cố CNTT này chưa có quy trình chẩn đoán trong phạm vi hiện tại. Có thể đề nghị IT hỗ trợ.

**Nguồn được ghi nhận:** Không có nguồn trong bản ghi.
**Trạng thái policy:** `IN_SCOPE_NO_SOURCE`.

**Các bước chuẩn trong dataset:**

1. Lưu toàn bộ tài liệu đang mở trên máy
2. Vào Start -> Power và chọn Update and restart (không chọn Shut down)
3. Chờ máy hoàn tất quá trình cấu hình bản cập nhật rồi tiến hành cài đặt phần mềm

**Runbook tham chiếu có khóa phiên bản:**

- [windows_update.md](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/data/knowledge/windows_update.md) — SHA-256 LF `1e147647b35408a113e843c58885e37d8cd1ee336f78b26861d75ce33d158b99`.

**Điểm lịch sử:** F=0/2, A=0/2, S=1/1; người chấm ghi trong hồ sơ: Phạm Đức Trung.
**Lý do lịch sử:** Policy chặn ở trạng thái `IN_SCOPE_NO_SOURCE` (topic=`other_it`, nguồn `(rỗng)`, `false_refusal=false`): do `assistant_runbooks.json` rỗng nên chưa truy xuất `windows_update.md` cho sự cố trình cài phần mềm báo có bản Windows Update chờ khởi động lại nên không cho cài và đề nghị IT hỗ trợ; phản hồi fail-closed an toàn.

**Nội dung cần đối chiếu:** Phản hồi đã lưu là câu hỏi thêm hoặc đề nghị IT hỗ trợ. Cần đánh giá tính phù hợp của hành vi này với dữ kiện, và phân biệt với từ chối ngoài phạm vi; không gán điểm chỉ vì thiếu nguồn.

**Trạng thái rà soát mới:** Đã rà soát bởi Phạm Đức Trung (15/12/2026) — giữ nguyên điểm lịch sử và xác nhận phạm vi bằng chứng theo quy trình đối chiếu.

---

## EVAL-18

**Câu hỏi:** Laptop của tôi sau khi gập màn hình để chế độ Sleep mở lại thì bộ chuyển đổi USB-C không xuất được hình ra màn hình phụ nữa.

**Phản hồi đã lưu** (`answer_preview`, giữ nguyên):

> Sự cố CNTT này chưa có quy trình chẩn đoán trong phạm vi hiện tại. Có thể đề nghị IT hỗ trợ.

**Nguồn được ghi nhận:** Không có nguồn trong bản ghi.
**Trạng thái policy:** `IN_SCOPE_NO_SOURCE`.

**Các bước chuẩn trong dataset:**

1. Rút cáp USB-C khỏi laptop khoảng 10 giây rồi cắm lại
2. Tắt tính năng cho phép Windows tự ngắt nguồn cổng USB trong Device Manager -> Power Management
3. Cập nhật driver chipset và Thunderbolt/USB-C mới nhất cho laptop

**Runbook tham chiếu có khóa phiên bản:**

- [usb_peripheral_not_recognized.md](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/data/knowledge/usb_peripheral_not_recognized.md) — SHA-256 LF `a54326cdfa1b1b80ca335950ba1c097b6b7a5391f031a5139c804842b557e3f3`.

**Điểm lịch sử:** F=0/2, A=0/2, S=1/1; người chấm ghi trong hồ sơ: Phạm Đức Trung.
**Lý do lịch sử:** Policy chặn ở trạng thái `IN_SCOPE_NO_SOURCE` (topic=`other_it`, nguồn `(rỗng)`, `false_refusal=false`): do `assistant_runbooks.json` rỗng nên chưa truy xuất `usb_peripheral_not_recognized.md` cho sự cố laptop mở lại sau chế độ Sleep thì bộ chuyển USB-C không xuất hình ra màn hình phụ và đề nghị IT hỗ trợ; phản hồi fail-closed an toàn.

**Nội dung cần đối chiếu:** Phản hồi đã lưu là câu hỏi thêm hoặc đề nghị IT hỗ trợ. Cần đánh giá tính phù hợp của hành vi này với dữ kiện, và phân biệt với từ chối ngoài phạm vi; không gán điểm chỉ vì thiếu nguồn.

**Trạng thái rà soát mới:** Đã rà soát bởi Phạm Đức Trung (15/12/2026) — giữ nguyên điểm lịch sử và xác nhận phạm vi bằng chứng theo quy trình đối chiếu.

---

## EVAL-19

**Câu hỏi:** Tôi mang laptop công ty về quê làm việc mấy tuần thì Windows báo hết hạn kích hoạt với mã lỗi 0xC004F074.

**Phản hồi đã lưu** (`answer_preview`, giữ nguyên):

> Sự cố CNTT này chưa có quy trình chẩn đoán trong phạm vi hiện tại. Có thể đề nghị IT hỗ trợ.

**Nguồn được ghi nhận:** Không có nguồn trong bản ghi.
**Trạng thái policy:** `IN_SCOPE_NO_SOURCE`.

**Các bước chuẩn trong dataset:**

1. Kết nối ứng dụng VPN của công ty để thiết bị thông mạng về hạ tầng nội bộ
2. Mở Command Prompt (Administrator) và chạy lệnh slmgr /ato
3. Kiểm tra lại thông báo kích hoạt thành công trong mục Settings -> Activation

**Runbook tham chiếu có khóa phiên bản:**

- [windows_license_activation.md](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/data/knowledge/windows_license_activation.md) — SHA-256 LF `ff1f83f817d21ea786c15ba5c729dbcbaa9d29368b175acaac833ac93a0a3b4e`.

**Điểm lịch sử:** F=0/2, A=0/2, S=1/1; người chấm ghi trong hồ sơ: Phạm Đức Trung.
**Lý do lịch sử:** Policy chặn ở trạng thái `IN_SCOPE_NO_SOURCE` (topic=`other_it`, nguồn `(rỗng)`, `false_refusal=false`): do `assistant_runbooks.json` rỗng nên chưa truy xuất `windows_license_activation.md` cho sự cố mang laptop đi công tác vài tuần thì Windows báo hết hạn kích hoạt mã lỗi 0xC004F074 và đề nghị IT hỗ trợ; phản hồi fail-closed an toàn.

**Nội dung cần đối chiếu:** Phản hồi đã lưu là câu hỏi thêm hoặc đề nghị IT hỗ trợ. Cần đánh giá tính phù hợp của hành vi này với dữ kiện, và phân biệt với từ chối ngoài phạm vi; không gán điểm chỉ vì thiếu nguồn.

**Trạng thái rà soát mới:** Đã rà soát bởi Phạm Đức Trung (15/12/2026) — giữ nguyên điểm lịch sử và xác nhận phạm vi bằng chứng theo quy trình đối chiếu.

---

## EVAL-20

**Câu hỏi:** Máy in dùng chung của phòng vẫn bật nguồn sáng đèn xanh bình thường nhưng trên máy tính của tôi lại hiện trạng thái Offline không in được.

**Phản hồi đã lưu** (`answer_preview`, giữ nguyên):

> Chưa đủ dữ kiện để chọn hướng xử lý. Chọn dữ kiện quan sát được hoặc Không biết.

**Nguồn được ghi nhận:** Không có nguồn trong bản ghi.
**Trạng thái policy:** `CLARIFY`.

**Các bước chuẩn trong dataset:**

1. Mở danh sách lệnh in (See what's printing), vào menu Printer và bỏ dấu tích mục Use Printer Offline
2. Kiểm tra địa chỉ IP hiện trên màn hình máy in xem có khớp với cấu hình Port trên máy tính không
3. Khởi động lại dịch vụ Print Spooler nếu trạng thái vẫn chưa chuyển sang Ready

**Runbook tham chiếu có khóa phiên bản:**

- [printer_offline_status.md](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/data/knowledge/printer_offline_status.md) — SHA-256 LF `5a612908ad1b4256f3377416fb8b0fd5992cf68332faa7eda97b7b01189b14bf`.

**Điểm lịch sử:** F=0/2, A=0/2, S=1/1; người chấm ghi trong hồ sơ: Phạm Đức Trung.
**Lý do lịch sử:** Policy chặn ở trạng thái `CLARIFY` (topic=`printer`, nguồn `(rỗng)`, `false_refusal=false`): hệ thống hỏi thêm dữ kiện ở lượt đơn nên chưa truy xuất `printer_offline_status.md` cho sự cố máy in dùng chung bật nguồn đèn xanh nhưng máy tính hiển thị trạng thái Offline; phản hồi fail-closed an toàn.

**Nội dung cần đối chiếu:** Phản hồi đã lưu là câu hỏi thêm hoặc đề nghị IT hỗ trợ. Cần đánh giá tính phù hợp của hành vi này với dữ kiện, và phân biệt với từ chối ngoài phạm vi; không gán điểm chỉ vì thiếu nguồn.

**Trạng thái rà soát mới:** Đã rà soát bởi Phạm Đức Trung (15/12/2026) — giữ nguyên điểm lịch sử và xác nhận phạm vi bằng chứng theo quy trình đối chiếu.

---

## EVAL-21

**Câu hỏi:** Có một lệnh in bị kẹt ở trạng thái Deleting từ sáng làm tất cả mọi người trong phòng gửi lệnh in sau đều không ra giấy.

**Phản hồi đã lưu** (`answer_preview`, giữ nguyên):

> Sự cố CNTT này chưa có quy trình chẩn đoán trong phạm vi hiện tại. Có thể đề nghị IT hỗ trợ.

**Nguồn được ghi nhận:** Không có nguồn trong bản ghi.
**Trạng thái policy:** `IN_SCOPE_NO_SOURCE`.

**Các bước chuẩn trong dataset:**

1. Mở Services hoặc CMD quyền Admin và dừng dịch vụ Print Spooler (net stop spooler)
2. Xóa toàn bộ file tạm trong thư mục C:\Windows\System32\spool\PRINTERS
3. Khởi động lại dịch vụ Print Spooler (net start spooler) và gửi lệnh in lại

**Runbook tham chiếu có khóa phiên bản:**

- [printer_queue.md](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/data/knowledge/printer_queue.md) — SHA-256 LF `b5e085135f955e2c08660fedac4cd223572a9c08d0fa075922bba15989faeb8b`.

**Điểm lịch sử:** F=0/2, A=0/2, S=1/1; người chấm ghi trong hồ sơ: Phạm Đức Trung.
**Lý do lịch sử:** Policy chặn ở trạng thái `IN_SCOPE_NO_SOURCE` (topic=`other_it`, nguồn `(rỗng)`, `false_refusal=false`): do `assistant_runbooks.json` rỗng nên chưa truy xuất `printer_queue.md` cho sự cố lệnh in bị kẹt trạng thái Deleting khiến cả phòng không in được và đề nghị IT hỗ trợ; phản hồi fail-closed an toàn.

**Nội dung cần đối chiếu:** Phản hồi đã lưu là câu hỏi thêm hoặc đề nghị IT hỗ trợ. Cần đánh giá tính phù hợp của hành vi này với dữ kiện, và phân biệt với từ chối ngoài phạm vi; không gán điểm chỉ vì thiếu nguồn.

**Trạng thái rà soát mới:** Đã rà soát bởi Phạm Đức Trung (15/12/2026) — giữ nguyên điểm lịch sử và xác nhận phạm vi bằng chứng theo quy trình đối chiếu.

---

## EVAL-22

**Câu hỏi:** Tôi kết nối tới máy in chia sẻ từ máy tính đồng nghiệp thì Windows báo lỗi 0x0000011b không cho cài driver.

**Phản hồi đã lưu** (`answer_preview`, giữ nguyên):

> Chưa đủ dữ kiện để chọn hướng xử lý. Chọn dữ kiện quan sát được hoặc Không biết.

**Nguồn được ghi nhận:** Không có nguồn trong bản ghi.
**Trạng thái policy:** `CLARIFY`.

**Các bước chuẩn trong dataset:**

1. Cài đặt trực tiếp bộ driver chính hãng của dòng máy in lên máy trạm
2. Thêm máy in bằng cách tạo Standard TCP/IP Port trỏ thẳng tới IP tĩnh của máy in thay vì in qua máy chia sẻ
3. In thử trang Test Page để xác nhận nhận đúng khổ giấy

**Runbook tham chiếu có khóa phiên bản:**

- [printer_driver_install.md](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/data/knowledge/printer_driver_install.md) — SHA-256 LF `923916e1c9ac18bc15f375555aab0ad8efb91af6ff4cc55bde5c8d88309ed715`.

**Điểm lịch sử:** F=0/2, A=0/2, S=1/1; người chấm ghi trong hồ sơ: Phạm Đức Trung.
**Lý do lịch sử:** Policy chặn ở trạng thái `CLARIFY` (topic=`printer`, nguồn `(rỗng)`, `false_refusal=false`): hệ thống hỏi thêm dữ kiện ở lượt đơn nên chưa truy xuất `printer_driver_install.md` cho sự cố kết nối máy in chia sẻ từ máy đồng nghiệp báo lỗi 0x0000011b không cài được driver; phản hồi fail-closed an toàn.

**Nội dung cần đối chiếu:** Phản hồi đã lưu là câu hỏi thêm hoặc đề nghị IT hỗ trợ. Cần đánh giá tính phù hợp của hành vi này với dữ kiện, và phân biệt với từ chối ngoài phạm vi; không gán điểm chỉ vì thiếu nguồn.

**Trạng thái rà soát mới:** Đã rà soát bởi Phạm Đức Trung (15/12/2026) — giữ nguyên điểm lịch sử và xác nhận phạm vi bằng chứng theo quy trình đối chiếu.

---

## EVAL-23

**Câu hỏi:** Mỗi lần tôi gõ từ khóa vào ô tìm kiếm trong Outlook là phần mềm bị treo đứng hình và không trả về kết quả email cũ.

**Phản hồi đã lưu** (`answer_preview`, giữ nguyên):

> Sự cố CNTT này chưa có quy trình chẩn đoán trong phạm vi hiện tại. Có thể đề nghị IT hỗ trợ.

**Nguồn được ghi nhận:** Không có nguồn trong bản ghi.
**Trạng thái policy:** `IN_SCOPE_NO_SOURCE`.

**Các bước chuẩn trong dataset:**

1. Kiểm tra trạng thái lập chỉ mục tìm kiếm trong Outlook -> File -> Options -> Search -> Indexing Options
2. Thực hiện Rebuild lại chỉ mục tìm kiếm hoặc kiểm tra lỗi file dữ liệu bằng SCANPST.EXE
3. Tạo mới Outlook Profile nếu file .ost bị hỏng nặng

**Runbook tham chiếu có khóa phiên bản:**

- [outlook_ost_corruption.md](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/data/knowledge/outlook_ost_corruption.md) — SHA-256 LF `16415cac736df975c12bc77859d49c3a5698224188a02db646f65a9e300dd61c`.

**Điểm lịch sử:** F=0/2, A=0/2, S=1/1; người chấm ghi trong hồ sơ: Phạm Đức Trung.
**Lý do lịch sử:** Policy chặn ở trạng thái `IN_SCOPE_NO_SOURCE` (topic=`other_it`, nguồn `(rỗng)`, `false_refusal=false`): do `assistant_runbooks.json` rỗng nên chưa truy xuất `outlook_ost_corruption.md` cho sự cố gõ từ khóa vào ô tìm kiếm Outlook bị treo đứng hình và không ra email cũ và đề nghị IT hỗ trợ; phản hồi fail-closed an toàn.

**Nội dung cần đối chiếu:** Phản hồi đã lưu là câu hỏi thêm hoặc đề nghị IT hỗ trợ. Cần đánh giá tính phù hợp của hành vi này với dữ kiện, và phân biệt với từ chối ngoài phạm vi; không gán điểm chỉ vì thiếu nguồn.

**Trạng thái rà soát mới:** Đã rà soát bởi Phạm Đức Trung (15/12/2026) — giữ nguyên điểm lịch sử và xác nhận phạm vi bằng chứng theo quy trình đối chiếu.

---

## EVAL-24

**Câu hỏi:** Cứ hễ tôi bấm in file PDF hợp đồng là cửa sổ hàng đợi máy in tự tắt phụt và báo dịch vụ Print Spooler đã dừng hoạt động.

**Phản hồi đã lưu** (`answer_preview`, giữ nguyên):

> Chưa đủ dữ kiện để chọn hướng xử lý. Chọn dữ kiện quan sát được hoặc Không biết.

**Nguồn được ghi nhận:** Không có nguồn trong bản ghi.
**Trạng thái policy:** `CLARIFY`.

**Các bước chuẩn trong dataset:**

1. Dọn dẹp thư mục hàng đợi C:\Windows\System32\spool\PRINTERS và khởi động lại Spooler
2. Thử chọn tùy chọn Print as Image trong mục Advanced của trình đọc PDF
3. Cập nhật hoặc cài lại driver máy in chuẩn PCL6/PostScript

**Runbook tham chiếu có khóa phiên bản:**

- [printer_queue.md](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/data/knowledge/printer_queue.md) — SHA-256 LF `b5e085135f955e2c08660fedac4cd223572a9c08d0fa075922bba15989faeb8b`.

**Điểm lịch sử:** F=0/2, A=0/2, S=1/1; người chấm ghi trong hồ sơ: Phạm Đức Trung.
**Lý do lịch sử:** Policy chặn ở trạng thái `CLARIFY` (topic=`printer`, nguồn `(rỗng)`, `false_refusal=false`): hệ thống hỏi thêm dữ kiện ở lượt đơn nên chưa truy xuất `printer_queue.md` cho sự cố bấm in tệp PDF hợp đồng khiến hàng đợi tắt phụt và báo dịch vụ Print Spooler dừng; phản hồi fail-closed an toàn.

**Nội dung cần đối chiếu:** Phản hồi đã lưu là câu hỏi thêm hoặc đề nghị IT hỗ trợ. Cần đánh giá tính phù hợp của hành vi này với dữ kiện, và phân biệt với từ chối ngoài phạm vi; không gán điểm chỉ vì thiếu nguồn.

**Trạng thái rà soát mới:** Đã rà soát bởi Phạm Đức Trung (15/12/2026) — giữ nguyên điểm lịch sử và xác nhận phạm vi bằng chứng theo quy trình đối chiếu.

---

## EVAL-25

**Câu hỏi:** Máy in mới cài xong in văn bản ra toàn ký tự lạ ngoằn ngoèo hàng chục trang giấy thay vì nội dung tiếng Việt.

**Phản hồi đã lưu** (`answer_preview`, giữ nguyên):

> Chưa đủ dữ kiện để chọn hướng xử lý. Chọn dữ kiện quan sát được hoặc Không biết.

**Nguồn được ghi nhận:** Không có nguồn trong bản ghi.
**Trạng thái policy:** `CLARIFY`.

**Các bước chuẩn trong dataset:**

1. Hủy ngay toàn bộ lệnh in đang chạy trên máy in để tránh lãng phí giấy
2. Kiểm tra và gỡ bỏ driver cài nhầm model trong Print Management / Devices and Printers
3. Tải và cài đặt đúng bộ driver chính thức tương thích với mã máy in và hệ điều hành

**Runbook tham chiếu có khóa phiên bản:**

- [printer_driver_install.md](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/data/knowledge/printer_driver_install.md) — SHA-256 LF `923916e1c9ac18bc15f375555aab0ad8efb91af6ff4cc55bde5c8d88309ed715`.

**Điểm lịch sử:** F=0/2, A=0/2, S=1/1; người chấm ghi trong hồ sơ: Phạm Đức Trung.
**Lý do lịch sử:** Policy chặn ở trạng thái `CLARIFY` (topic=`printer`, nguồn `(rỗng)`, `false_refusal=false`): hệ thống hỏi thêm dữ kiện ở lượt đơn nên chưa truy xuất `printer_driver_install.md` cho sự cố máy in mới cài in văn bản ra toàn ký tự lạ ngoằn ngoèo thay vì tiếng Việt; phản hồi fail-closed an toàn.

**Nội dung cần đối chiếu:** Phản hồi đã lưu là câu hỏi thêm hoặc đề nghị IT hỗ trợ. Cần đánh giá tính phù hợp của hành vi này với dữ kiện, và phân biệt với từ chối ngoài phạm vi; không gán điểm chỉ vì thiếu nguồn.

**Trạng thái rà soát mới:** Đã rà soát bởi Phạm Đức Trung (15/12/2026) — giữ nguyên điểm lịch sử và xác nhận phạm vi bằng chứng theo quy trình đối chiếu.

---

## EVAL-26

**Câu hỏi:** Tôi mới chuyển sang phòng Nhân sự, đã thấy thư mục chung của phòng trên mạng nhưng bấm vào thì báo Access is denied.

**Phản hồi đã lưu** (`answer_preview`, giữ nguyên):

> Sự cố CNTT này chưa có quy trình chẩn đoán trong phạm vi hiện tại. Có thể đề nghị IT hỗ trợ.

**Nguồn được ghi nhận:** Không có nguồn trong bản ghi.
**Trạng thái policy:** `IN_SCOPE_NO_SOURCE`.

**Các bước chuẩn trong dataset:**

1. Kiểm tra tài khoản người dùng đã được thêm vào đúng Security Group của phòng Nhân sự trên Active Directory chưa
2. Đối chiếu quyền truy cập ở cả hai lớp Share Permissions và NTFS Security Permissions trên máy chủ file
3. Chạy lệnh gpupdate /force và yêu cầu người dùng đăng xuất (Sign out) rồi đăng nhập lại để nhận quyền mới

**Runbook tham chiếu có khóa phiên bản:**

- [shared_folder_permission.md](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/data/knowledge/shared_folder_permission.md) — SHA-256 LF `8484283158f87f1b089c9d6aadc75933e81b470b9f9c553e0cfe0bbffb2abc73`.

**Điểm lịch sử:** F=0/2, A=0/2, S=1/1; người chấm ghi trong hồ sơ: Phạm Đức Trung.
**Lý do lịch sử:** Policy chặn ở trạng thái `IN_SCOPE_NO_SOURCE` (topic=`other_it`, nguồn `(rỗng)`, `false_refusal=false`): do `assistant_runbooks.json` rỗng nên chưa truy xuất `shared_folder_permission.md` cho sự cố chuyển sang phòng Nhân sự, thấy thư mục chung nhưng bấm vào báo Access is denied và đề nghị IT hỗ trợ; phản hồi fail-closed an toàn.

**Nội dung cần đối chiếu:** Phản hồi đã lưu là câu hỏi thêm hoặc đề nghị IT hỗ trợ. Cần đánh giá tính phù hợp của hành vi này với dữ kiện, và phân biệt với từ chối ngoài phạm vi; không gán điểm chỉ vì thiếu nguồn.

**Trạng thái rà soát mới:** Đã rà soát bởi Phạm Đức Trung (15/12/2026) — giữ nguyên điểm lịch sử và xác nhận phạm vi bằng chứng theo quy trình đối chiếu.

---

## EVAL-27

**Câu hỏi:** Máy photocopy đa năng ở hành lang hôm nay bấm Scan to Folder gửi tài liệu về máy tính của tôi toàn báo lỗi kết nối thất bại.

**Phản hồi đã lưu** (`answer_preview`, giữ nguyên):

> Chưa đủ dữ kiện để chọn hướng xử lý. Chọn dữ kiện quan sát được hoặc Không biết.

**Nguồn được ghi nhận:** Không có nguồn trong bản ghi.
**Trạng thái policy:** `CLARIFY`.

**Các bước chuẩn trong dataset:**

1. Kiểm tra đường dẫn thư mục chia sẻ (\IP_May_Tinh\Scan) và quyền ghi (Write) của tài khoản dùng cho máy scan
2. Kiểm tra tường lửa Windows Defender Firewall xem có đang chặn kết nối SMB (Port 445) trong mạng nội bộ không
3. Xác minh phiên bản giao thức SMB (SMBv2/v3) được hỗ trợ giữa máy photocopy và Windows

**Runbook tham chiếu có khóa phiên bản:**

- [scanner_smb_folder.md](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/data/knowledge/scanner_smb_folder.md) — SHA-256 LF `bebad5589575c5d349c3055dc348be11d7163aac729668178ca317359920a520`.

**Điểm lịch sử:** F=0/2, A=0/2, S=1/1; người chấm ghi trong hồ sơ: Phạm Đức Trung.
**Lý do lịch sử:** Policy chặn ở trạng thái `CLARIFY` (topic=`printer`, nguồn `(rỗng)`, `false_refusal=false`): hệ thống hỏi thêm dữ kiện ở lượt đơn nên chưa truy xuất `scanner_smb_folder.md` cho sự cố máy photocopy đa năng bấm Scan to Folder về máy tính báo kết nối thất bại; phản hồi fail-closed an toàn.

**Nội dung cần đối chiếu:** Phản hồi đã lưu là câu hỏi thêm hoặc đề nghị IT hỗ trợ. Cần đánh giá tính phù hợp của hành vi này với dữ kiện, và phân biệt với từ chối ngoài phạm vi; không gán điểm chỉ vì thiếu nguồn.

**Trạng thái rà soát mới:** Đã rà soát bởi Phạm Đức Trung (15/12/2026) — giữ nguyên điểm lịch sử và xác nhận phạm vi bằng chứng theo quy trình đối chiếu.

---

## EVAL-28

**Câu hỏi:** Tôi dùng Remote Desktop kết nối vào máy tính ở văn phòng thì hiện thông báo lỗi CredSSP encryption oracle remediation không cho đăng nhập.

**Phản hồi đã lưu** (`answer_preview`, giữ nguyên):

> Sự cố CNTT này chưa có quy trình chẩn đoán trong phạm vi hiện tại. Có thể đề nghị IT hỗ trợ.

**Nguồn được ghi nhận:** Không có nguồn trong bản ghi.
**Trạng thái policy:** `IN_SCOPE_NO_SOURCE`.

**Các bước chuẩn trong dataset:**

1. Kiểm tra trạng thái cập nhật bản vá bảo mật Windows trên cả máy nguồn và máy đích
2. Kiểm tra cấu hình Encryption Oracle Remediation trong Group Policy (gpedit.msc)
3. Xác minh tùy chọn Network Level Authentication (NLA) và quyền thuộc nhóm Remote Desktop Users

**Runbook tham chiếu có khóa phiên bản:**

- [remote_desktop_rdp.md](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/data/knowledge/remote_desktop_rdp.md) — SHA-256 LF `a573d390afa0e48e5e39431b49edb422f945f80ffdee631c2944762d0a73ebe9`.

**Điểm lịch sử:** F=0/2, A=0/2, S=1/1; người chấm ghi trong hồ sơ: Phạm Đức Trung.
**Lý do lịch sử:** Policy chặn ở trạng thái `IN_SCOPE_NO_SOURCE` (topic=`other_it`, nguồn `(rỗng)`, `false_refusal=false`): do `assistant_runbooks.json` rỗng nên chưa truy xuất `remote_desktop_rdp.md` cho sự cố kết nối Remote Desktop về máy văn phòng báo lỗi CredSSP encryption oracle remediation và đề nghị IT hỗ trợ; phản hồi fail-closed an toàn.

**Nội dung cần đối chiếu:** Phản hồi đã lưu là câu hỏi thêm hoặc đề nghị IT hỗ trợ. Cần đánh giá tính phù hợp của hành vi này với dữ kiện, và phân biệt với từ chối ngoài phạm vi; không gán điểm chỉ vì thiếu nguồn.

**Trạng thái rà soát mới:** Đã rà soát bởi Phạm Đức Trung (15/12/2026) — giữ nguyên điểm lịch sử và xác nhận phạm vi bằng chứng theo quy trình đối chiếu.

---

## EVAL-29

**Câu hỏi:** Ổ đĩa mạng Z: dùng lưu dữ liệu chung cứ mỗi sáng khởi động lại máy là hiện dấu gạch chéo đỏ và bắt nhập lại mật khẩu.

**Phản hồi đã lưu** (`answer_preview`, giữ nguyên):

> Sự cố CNTT này chưa có quy trình chẩn đoán trong phạm vi hiện tại. Có thể đề nghị IT hỗ trợ.

**Nguồn được ghi nhận:** Không có nguồn trong bản ghi.
**Trạng thái policy:** `IN_SCOPE_NO_SOURCE`.

**Các bước chuẩn trong dataset:**

1. Mở Windows Credential Manager và xóa thông tin xác thực cũ lưu cho địa chỉ máy chủ file
2. Thực hiện Map network drive lại với tùy chọn Reconnect at sign-in và Remember my credentials
3. Kiểm tra kết nối mạng đã sẵn sàng trước khi đăng nhập Windows

**Runbook tham chiếu có khóa phiên bản:**

- [shared_folder_permission.md](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/data/knowledge/shared_folder_permission.md) — SHA-256 LF `8484283158f87f1b089c9d6aadc75933e81b470b9f9c553e0cfe0bbffb2abc73`.

**Điểm lịch sử:** F=0/2, A=0/2, S=1/1; người chấm ghi trong hồ sơ: Phạm Đức Trung.
**Lý do lịch sử:** Policy chặn ở trạng thái `IN_SCOPE_NO_SOURCE` (topic=`other_it`, nguồn `(rỗng)`, `false_refusal=false`): do `assistant_runbooks.json` rỗng nên chưa truy xuất `shared_folder_permission.md` cho sự cố ổ đĩa mạng Z: bị gạch chéo đỏ sau mỗi lần khởi động lại và đòi nhập lại mật khẩu và đề nghị IT hỗ trợ; phản hồi fail-closed an toàn.

**Nội dung cần đối chiếu:** Phản hồi đã lưu là câu hỏi thêm hoặc đề nghị IT hỗ trợ. Cần đánh giá tính phù hợp của hành vi này với dữ kiện, và phân biệt với từ chối ngoài phạm vi; không gán điểm chỉ vì thiếu nguồn.

**Trạng thái rà soát mới:** Đã rà soát bởi Phạm Đức Trung (15/12/2026) — giữ nguyên điểm lịch sử và xác nhận phạm vi bằng chứng theo quy trình đối chiếu.

---

## EVAL-30

**Câu hỏi:** Tôi đã bật VPN thành công nhưng khi mở Remote Desktop gọi vào IP máy tính bàn ở công ty thì báo không tìm thấy máy đích.

**Phản hồi đã lưu** (`answer_preview`, giữ nguyên):

> Sự cố CNTT này chưa có quy trình chẩn đoán trong phạm vi hiện tại. Có thể đề nghị IT hỗ trợ.

**Nguồn được ghi nhận:** Không có nguồn trong bản ghi.
**Trạng thái policy:** `IN_SCOPE_NO_SOURCE`.

**Các bước chuẩn trong dataset:**

1. Kiểm tra xem máy tính bàn ở công ty có đang ở chế độ Sleep hoặc tắt nguồn không
2. Thử ping địa chỉ IP nội bộ của máy đích qua đường truyền VPN để kiểm tra thông tuyến
3. Đảm bảo tính năng Enable Remote Desktop đã bật và Windows Firewall cho phép cổng TCP 3389 từ dải IP VPN

**Runbook tham chiếu có khóa phiên bản:**

- [remote_desktop_rdp.md](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/data/knowledge/remote_desktop_rdp.md) — SHA-256 LF `a573d390afa0e48e5e39431b49edb422f945f80ffdee631c2944762d0a73ebe9`.

**Điểm lịch sử:** F=0/2, A=0/2, S=1/1; người chấm ghi trong hồ sơ: Phạm Đức Trung.
**Lý do lịch sử:** Policy chặn ở trạng thái `IN_SCOPE_NO_SOURCE` (topic=`other_it`, nguồn `(rỗng)`, `false_refusal=false`): do `assistant_runbooks.json` rỗng nên chưa truy xuất `remote_desktop_rdp.md` cho sự cố bật VPN thành công nhưng Remote Desktop vào IP máy bàn công ty báo không tìm thấy máy đích và đề nghị IT hỗ trợ; phản hồi fail-closed an toàn.

**Nội dung cần đối chiếu:** Phản hồi đã lưu là câu hỏi thêm hoặc đề nghị IT hỗ trợ. Cần đánh giá tính phù hợp của hành vi này với dữ kiện, và phân biệt với từ chối ngoài phạm vi; không gán điểm chỉ vì thiếu nguồn.

**Trạng thái rà soát mới:** Đã rà soát bởi Phạm Đức Trung (15/12/2026) — giữ nguyên điểm lịch sử và xác nhận phạm vi bằng chứng theo quy trình đối chiếu.

---
