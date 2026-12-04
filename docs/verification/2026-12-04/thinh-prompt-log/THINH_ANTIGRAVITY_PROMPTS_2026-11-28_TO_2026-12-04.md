# Nhật ký Prompt Antigravity của Nguyễn Tấn Thịnh — 28/11 đến 04/12/2026

- **Nguồn:** Phiên làm việc Antigravity `5bf47fff-b1b6-4eb5-9376-4c53b20105db` (lịch sử thật của phiên, giữ nguyên thứ tự và múi giờ Việt Nam `+07:00`).
- **Thông tin đã che:** Mật khẩu tài khoản kiểm thử được thay bằng `[REDACTED_PASSWORD]`; không ghi token JWT hoặc cookie phiên.
- **Phạm vi:** Chỉ gồm các lượt trao đổi trong phiên `5bf47fff` từ `28/11/2026` đến `04/12/2026`; không đại diện cho toàn bộ các phiên tháng 10 hoặc các cuộc trò chuyện ngoài phiên này.

## A001 — 2026-11-28T08:48:46+07:00

```text
Tài liệu đặc tả yêu cầu và thiết kế (SRS/SDD) kèm theo các sơ đồ thiết kế
Báo cáo phân tích tĩnh mã nguồn, báo cáo quét secret, tài liệu về coding convention.
Kế hoạch kiểm thử, bộ test case, mã nguồn test tự động, báo cáo độ phủ, danh sách defect và trạng thái.
Tệp cấu hình pipeline, lịch sử các lần chạy và triển khai, link môi trường đã triển khai.
Báo cáo thực nghiệm người dùng: kịch bản tác vụ, danh sách người tham gia (ẩn danh), dữ liệu thu thập, chỉ số đo, cải tiến đã thực hiện.
Báo cáo kiểm tra trùng lặp của luận văn; danh mục tài liệu tham khảo có đánh dấu tài liệu ngoại ngữ.
Minh chứng cho các kết quả nổi bật: bài báo, giải thưởng, văn bản xác nhận của đơn vị sử dụng, chứng nhận sở hữu trí tuệ…
```

## A002 — 2026-11-28T08:54:49+07:00

```text
Chỉ thẳng các file nào có
```

## A003 — 2026-11-30T14:15:07+07:00

```text
Việc cần làm tuần sau:
1. Hai hình xác nhận đổi mật khẩu đang gửi qua mail — em đưa vào repo (docs/verification/) để hồ sơ tự đủ bằng chứng, khỏi phụ thuộc mail.
2. Em Trung đến nay chưa có minh chứng riêng; tuần sau cần ít nhất một commit hoặc tài liệu mang tên em trong phần runbook hoặc bộ đánh giá độc lập.
3. Phần hiệu năng của em Thịnh đi đúng hướng (thí nghiệm pool giảm đọc ticket từ ~623 ms xuống ~16 ms) nhưng mới ở mức cục bộ; tuần sau đo lại trên Render đúng commit đã deploy.
4. Nhật ký prompt toàn dự án và bộ 30 ca độc lập là hai khoản nợ lớn nhất trước nghiệm thu; báo cáo tuần sau phải có lịch thực hiện cụ thể cho cả hai, kèm người phụ trách. Runbook duyệt chuyên môn cần chỉ định người duyệt thật và ghi ngày duyệt.
/teamwork
https://github.com/thinhsp-203/OpsMind-Helpdesk.git
```

## A004 — 2026-11-30T14:22:48+07:00 *(Trả lời câu hỏi phỏng vấn phạm vi Teamwork)*

```text
A1: xem thông tin trước, lập plan, chừa phần Trung ra vì trung sẽ tự thêm
Cần thì gọi gemini cli lên để chạy
A2: phần này Huy nhóm trưởng sẽ thêm thủ công
A3: Trung tự làm
A4: https://opsmind-helpdesk-a7ke.onrender.com/
Tài khoản
thinh
[REDACTED_PASSWORD]
A5: Để đội ngũ tự quyết định (OPEN)
A6: Lập lịch trong báo cáo tuần và đồng thời bổ sung Nhật ký prompt toàn dự án
A7: Không có thêm tài nguyên ngoài các tệp hiện có trong repo (mặc định)
A8: Sao chép nguyên văn nội dung báo cáo, runbook hoặc bộ đánh giá có sẵn mà không kiểm chứng lại với hiện trạng repo, Dùng mẫu tự động hoặc dữ liệu giả để điền sẵn số đo, nhật ký prompt, ca đánh giá, hoặc tên/ngày duyệt
```

## A005 — 2026-11-30T14:26:51+07:00 *(Phê duyệt task prompt Teamwork)*

```text
(Recommended) Phê duyệt bản nháp này và bắt đầu chạy Teamwork
```

## A006 — 2026-12-03T12:51:55+07:00

```text
[Dán nội dung Báo cáo tiến độ Tuần 7 (03/12/2026) để đối chiếu với trạng thái kho mã nguồn và minh chứng]
```

## A007 — 2026-12-04T08:38:51+07:00 *(Chọn hạng mục xử lý tiếp cho Báo cáo Tuần 7)*

```text
- (Recommended) Đồng bộ worktree lên main/PR mới nhất và chạy đo lại đọc ticket có xác thực trên Render đúng SHA Live c5c0c64
- Xử lý các hạng mục tồn đọng Mục 6 (nhật ký prompt Thịnh, rà soát bộ 30 ca, công cụ chấm JSON, duyệt runbook)
- Rà soát / đối chiếu chất lượng và các lỗ hổng có thể bị giảng viên hỏi từ Báo cáo Tuần 7
```

## A008 — 2026-12-04T08:53:59+07:00 *(Chuẩn hóa hồ sơ AI Usage Log & Prompt của Thịnh theo Rubric CNPM v2)*

```text
bổ sung promt của Thịnh theo rubric chấm điểm này : https://docs.google.com/document/d/1juEuPZqhd7-ZqkM5EcUMriEUEbTT4rph/edit?rtpof=true&sd=true&tab=t.0
```
