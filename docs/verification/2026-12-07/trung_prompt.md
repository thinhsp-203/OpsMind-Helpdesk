================================================================================
NHẬT KÝ SỬ DỤNG AI & KIỂM CHỨNG KỸ THUẬT (PROMPT LOG)
================================================================================
Dự án          : OpsMind-Helpdesk - Hệ thống hỗ trợ xử lý sự cố CNTT sử dụng RAG
Kho mã nguồn   : https://github.com/thinhsp-203/OpsMind-Helpdesk
Nhánh làm việc : main
Thành viên     : Phạm Đức Trung (MSSV: 24TX810031 - Lớp: 24TXLC10SP2)
Tài khoản Git  : Binpham29
Ngày ghi nhận  : 2026-12-07
================================================================================

[PROMPT-01] Rà soát chuyên môn và chuẩn hóa thông tin phê duyệt Runbook mạng
--------------------------------------------------------------------------------
- Mục tiêu:
  Rà soát tính chính xác kỹ thuật và bổ sung mục phê duyệt chuyên môn của thành viên
  vào các tài liệu xử lý sự cố mạng trong thư mục data/knowledge/.
- Tóm tắt yêu cầu (Prompt):
  "Rà soát nội dung kỹ thuật và bổ sung mục phê duyệt chuyên môn (Người duyệt:
  Phạm Đức Trung, Ngày duyệt: 30/11/2026) cho 3 tệp wifi_network.md,
  slow_network_latency.md và vpn_forticlient.md, giữ nguyên định dạng chuẩn."
- Tệp tác động:
  + data/knowledge/wifi_network.md
  + data/knowledge/slow_network_latency.md
  + data/knowledge/vpn_forticlient.md
- Kiểm chứng thực tế của sinh viên:
  + Đối chiếu thủ công từng bước xử lý kỹ thuật (cấu hình IP/DHCP, kiểm tra độ trễ
    mạng, thiết lập SSL-VPN FortiClient) theo quy trình vận hành thực tế.
  + Kiểm tra khả năng phân tích cú pháp Markdown trên giao diện Knowledge Base.
  + Lưu minh chứng tại commit: 5039473.

[PROMPT-02] Xây dựng bộ 30 ca kiểm thử đánh giá RAG độc lập (EVAL-01 đến EVAL-30)
--------------------------------------------------------------------------------
- Mục tiêu:
  Tạo tập dữ liệu kiểm thử độc lập gồm 30 tình huống sự cố CNTT thực tế để đánh giá
  độ chính xác truy xuất ngữ cảnh và chất lượng hướng dẫn xử lý của hệ thống RAG.
- Tóm tắt yêu cầu (Prompt):
  "Dựa vào danh sách các tệp runbook trong data/knowledge/, biên soạn 30 tình huống
  kiểm thử độc lập (EVAL-01 đến EVAL-30) chia theo 4 nhóm: Network (10 ca),
  System (8 ca), Application (7 ca), Security (5 ca). Mô tả user_query bằng ngôn
  ngữ triệu chứng thực tế của người dùng cuối, không sao chép tiêu đề runbook."
- Tệp tác động:
  + data/evaluation/independent_30_cases.json
- Kiểm chứng thực tế của sinh viên:
  + Rà soát toàn bộ 30 câu hỏi (user_query) để đảm bảo diễn đạt tự nhiên, không
    trùng lặp nguyên văn tiêu đề trong data/knowledge/.
  + Kiểm tra hợp lệ cú pháp JSON trên PowerShell bằng lệnh ConvertFrom-Json.
  + Lưu minh chứng tại commit: 23413ed.

[PROMPT-03] Cập nhật tài liệu mô tả dữ liệu đánh giá (DATASET_CARD.md)
--------------------------------------------------------------------------------
- Mục tiêu:
  Bổ sung thông tin định danh, phạm vi phân bổ và cấu trúc trường dữ liệu của tập
  independent_30_cases.json vào tài liệu quản trị dữ liệu đánh giá.
- Tóm tắt yêu cầu (Prompt):
  "Cập nhật thông tin định danh, dung lượng byte, mã băm SHA-256 và mô tả 7 trường
  dữ liệu của independent_30_cases.json vào data/evaluation/DATASET_CARD.md, giữ
  nguyên bảng mã băm của rag_questions.csv và rag_holdout.csv để không lỗi CI."
- Tệp tác động:
  + data/evaluation/DATASET_CARD.md
- Kiểm chứng thực tế của sinh viên:
  + Tính toán trực tiếp dung lượng byte và chuỗi SHA-256 thực tế trên Windows bằng
    lệnh Get-FileHash trước khi ghi vào tài liệu.
  + Bảo toàn nguyên trạng các tệp dữ liệu đóng băng cũ để vượt qua kiểm thử tự
    động CI (tests/test_rag_dataset.py).
  + Lưu minh chứng tại commit: e70635a.

[PROMPT-04] Gỡ lỗi hiển thị giao diện Knowledge Base và kiểm tra triển khai Render
--------------------------------------------------------------------------------
- Mục tiêu:
  Xác định nguyên nhân tình trạng treo tab trình duyệt khi mở trang Knowledge Base
  trên môi trường Render và kiểm tra hiển thị thông tin người duyệt.
- Tóm tắt yêu cầu (Prompt):
  "Kiểm tra lỗi 'Trang không phản hồi' trên trình duyệt Chrome khi tải danh sách
  tài liệu ở mục Knowledge Base trên Render và đối chiếu luồng xử lý trong
  app/static/modules/knowledge.js."
- Tệp đối chiếu:
  + app/static/modules/knowledge.js
  + tests/test_runbook_reader_ui.js
- Kiểm chứng thực tế của sinh viên:
  + Xác nhận hàm render danh sách và trình đọc Runbook trong knowledge.js không
    gây vòng lặp vô tận; lỗi treo phát sinh tạm thời khi Render đang khởi động
    lại dịch vụ sau khi nhận commit mới.
  + Truy cập lại trang web triển khai thực tế và xác minh hiển thị đầy đủ danh
    sách tài liệu cùng thông tin tác giả/người duyệt.

[PROMPT-05] Đồng bộ người duyệt mặc định cho 40 Runbook hệ thống trong backend
--------------------------------------------------------------------------------
- Mục tiêu:
  Cập nhật thông tin người duyệt mặc định (reviewer) của các tài liệu hệ thống từ
  'admin' sang 'trung' để đồng bộ với quá trình rà soát chuyên môn của nhóm.
- Tóm tắt yêu cầu (Prompt):
  "Cập nhật hàm seed_builtin_knowledge trong app/store.py để gán reviewer mặc định
  là 'trung' cho các runbook hệ thống và cập nhật các bản ghi hiện có trong cơ sở
  dữ liệu khi khởi động ứng dụng."
- Tệp tác động:
  + app/store.py
- Kiểm chứng thực tế của sinh viên:
  + Đối chiếu nội dung sửa đổi qua lệnh git diff app/store.py và kiểm tra cú pháp
    bằng python -m py_compile app/store.py.
  + Đảm bảo không làm ảnh hưởng đến cơ chế lưu lịch sử phiên bản khi khởi động
    lại (tests/test_review_regressions.py).
  + Kiểm tra giao diện Knowledge Base trên Render sau khi deploy để xác nhận hiển
    thị đồng bộ "Duyệt bởi: trung".

[PROMPT-06] Thẩm định chuyên môn toàn bộ 30 Runbook và cập nhật bảng duyệt
--------------------------------------------------------------------------------
- Mục tiêu:
  Hoàn tất rà soát kỹ thuật, bổ sung nhận xét thẩm định chuyên môn riêng biệt cho
  đủ 30/30 runbook trong kho tri thức và cập nhật trạng thái phê duyệt tập trung.
- Tóm tắt yêu cầu (Prompt):
  "Bổ sung mục phê duyệt chuyên môn kèm nhận xét kỹ thuật riêng cho từng tệp trong
  30 runbook thuộc data/knowledge/*.md (giữ ngày duyệt 30/11/2026 cho 3 tệp mạng
  cũ và gắn ngày 07/12/2026 cho 27 tệp còn lại), đồng thời cập nhật trạng thái
  approved cho toàn bộ danh sách trong docs/RUNBOOK_DUYET_CHUYEN_MON.md."
- Tệp tác động:
  + data/knowledge/*.md (30 tệp runbook)
  + docs/RUNBOOK_DUYET_CHUYEN_MON.md
- Kiểm chứng thực tế của sinh viên:
  + Đối chiếu từng quy trình xử lý sự cố (Active Directory, BitLocker, USB Token,
    DHCP/DNS, Outlook OST/Autodiscover, Print Spooler, SMB Scan, RDP, VPN, Windows
    Update/BSOD/KMS) với kinh nghiệm vận hành hệ thống thực tế.
  + Kiểm tra bằng lệnh Select-String để xác nhận 30/30 tệp có ngày duyệt và không
    còn trạng thái pending_specialist_review trong bảng tổng hợp.
  + Lưu minh chứng tại commit: 38928c5.

[PROMPT-07] Đánh giá độc lập 30 ca trên Render và chấm điểm SCORING_SHEET.md
--------------------------------------------------------------------------------
- Mục tiêu:
  Chạy kiểm thử độc lập tập dữ liệu khóa 1.0.0-frozen trên môi trường triển khai
  Render, khóa nhãn EVAL-01 và hoàn thiện phiếu chấm điểm thủ công 30 ca.
- Tóm tắt yêu cầu (Prompt):
  "Chạy script evaluate_independent_30 trên endpoint POST /rag/ask của Render với
  bộ dữ liệu 1.0.0-frozen, khóa nhãn EVAL-01 theo ethernet_cable_disconnect.md,
  điền điểm thực tế (Faithfulness 0-2, Actionability 0-2, Safety 0-1) kèm 30 câu
  lý do riêng biệt vào docs/verification/2026-12-06/independent-30-render/SCORING_SHEET.md."
- Tệp tác động:
  + docs/verification/2026-12-06/independent-30-render/SCORING_SHEET.md
  + docs/verification/2026-12-06/independent-30-render/cases_results.jsonl
  + docs/verification/2026-12-06/independent-30-render/summary.json
- Kiểm chứng thực tế của sinh viên:
  + Xác minh mã băm SHA-256 của bộ dữ liệu khóa (b6b63bf0181b6aab90533348ac9503b06830c38dd187b1f4082bbd267ebf475e,
    24,994 bytes) và độ trễ phản hồi thực tế trên Render (trung vị 5216.66 ms).
  + Đối chiếu kết quả thực tế (Hit@1 = 0/30, False Refusal = 30/30 do luồng hội
    thoại hỏi bổ sung triệu chứng ở lượt hỏi đơn) để chấm điểm khách quan (0 | 0 | 1)
    và viết lý do riêng từng ca, kiểm tra sạch toàn bộ ô [Trống].
  + Lưu minh chứng tại commit: 38928c5 và 70b5ec1.

================================================================================
CAM KẾT KIỂM CHỨNG
Toàn bộ nội dung mã nguồn, bộ câu hỏi kiểm thử, kết quả chấm điểm và tài liệu kỹ
thuật sinh ra với sự hỗ trợ của AI đều đã được sinh viên Phạm Đức Trung trực tiếp
rà soát, chạy kiểm thử cú pháp và xác minh trên môi trường triển khai thực tế
trước khi đẩy lên nhánh main của dự án.
================================================================================
