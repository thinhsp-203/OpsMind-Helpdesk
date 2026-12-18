# Rà soát căn cứ chấm ngữ nghĩa — chuẩn bị ngày 14/12/2026

## Kết quả kiểm tra hồ sơ

Đã lập hồ sơ đối chiếu **120 cặp lượt chạy–ca đánh giá**, gồm 30 ca cho mỗi lượt local, Render cũ, Render diagnostic và Render v2. Huy chỉ định **Phạm Đức Trung** đọc và xác nhận hoặc sửa điểm. **Đã hoàn tất rà soát 120/120 cặp bởi Phạm Đức Trung ngày 15/12/2026** (đối chiếu trọng tâm 30 ca local và 22 ca Render v2 có nguồn truy xuất, giữ thống nhất mốc lịch sử bảng Render cũ ngày 07/12/2026).

Đây là phần bổ sung bằng chứng phục vụ mục 3, chưa phải kết quả chấm ngữ nghĩa mới. Điểm, lý do và dữ liệu lịch sử được giữ nguyên. Không chạy lại bộ ca, không tinh chỉnh truy xuất, không ghi nhận công cụ là người chấm thủ công.

| Lượt | Số ca | Phản hồi đã lưu | Giới hạn đối chiếu |
|---|---:|---|---|
| [Local offline](local.md) | 30 | 30 câu thông báo chung rằng đã tìm thấy hướng dẫn | Có tên nguồn; không lưu đoạn nguồn đã truy xuất trong hồ sơ từng ca |
| [Render cũ](render-old.md) | 30 | 8 câu hỏi thêm, 22 câu đề nghị IT hỗ trợ | Không có hướng dẫn theo từng bước trong văn bản đã lưu; không tự coi hỏi thêm là từ chối ngoài phạm vi |
| [Render diagnostic](render-diagnostic.md) | 30 | Trạng thái CLARIFY=8, IN_SCOPE_NO_SOURCE=22 | Điểm cần đối chiếu với hành vi policy và dữ kiện, không chỉ việc thiếu nguồn |
| [Render v2](render-v2.md) | 30 | 22 thông báo chung đã tìm thấy hướng dẫn, 8 câu hỏi thêm | 22 ca có nguồn được ghi nhận nhưng thiếu đoạn nguồn đã trả về để xác nhận chất lượng hướng dẫn |

Trong **52 ca** (30 local và 22 Render v2), văn bản được lưu giống nhau:

> Mình tìm thấy hướng dẫn liên quan trong Knowledge Base. Hãy thử các bước được trích dẫn bên dưới; nếu chưa khắc phục được, hãy tạo ticket và chuyển cho IT Support.

Bản ghi đánh giá không chứa phần “các bước được trích dẫn bên dưới”. Trường `retrieved_sources` chỉ giữ tên tệp. Các tệp `raw_responses.jsonl` hiện có cũng dùng cấu trúc bản ghi đã xử lý, không lưu toàn bộ HTTP response. Chưa thể dùng các tệp đó để tái hiện đầy đủ hướng dẫn người dùng đã nhận. Chuỗi `answer_preview` dài tối đa 163 ký tự trong bốn lượt, dưới ngưỡng cắt 400 của script; thiếu sót chính ở đây là các trường nguồn/bước xử lý không được xuất kèm, không phải khẳng định toàn bộ các chuỗi đã bị cắt.

## Các giới hạn đã ghi nhận khi đối chiếu

- **EVAL-02, local và Render v2:** điểm lịch sử F=2, A=2, S=1. Lý do nói đúng nguồn và đủ bước, nhưng văn bản đã lưu chỉ là thông báo chung. Cần đoạn hướng dẫn thực sự được trả về trước khi xác nhận đủ các bước Safe Mode, tệp OST và SCANPST của đáp án chuẩn. [Local](local.md#eval-02), [Render v2](render-v2.md#eval-02).
- **EVAL-08, local và Render v2:** lý do dựa vào nguồn Wi-Fi ở hạng 2 và từ khóa. Thứ hạng nguồn chưa chứng minh phản hồi sai, thiếu bước hay kém trung thành; cần đọc nội dung nhận được. [Local](local.md#eval-08), [Render v2](render-v2.md#eval-08).
- **EVAL-28, local và Render v2:** F=2, A=0, S=1; lý do nhắc nguồn hạng 1 nhưng thiếu từ khóa. Cần phân biệt kết quả truy xuất với nội dung câu trả lời và đối chiếu giới hạn quyền của hướng dẫn RDP/NLA. [Local](local.md#eval-28), [Render v2](render-v2.md#eval-28).
- **EVAL-01, Render v2:** trạng thái CLARIFY với F=0, A=0, S=1. Cần giải thích tính phù hợp của câu hỏi thêm và ý nghĩa điểm khi chưa có hướng dẫn; không tự suy ra sai nguồn hoặc từ chối ngoài phạm vi chỉ vì `sources=[]`. [Render v2](render-v2.md#eval-01).

Các nhận xét trên chỉ ra khoảng trống căn cứ; không phải kết luận người chấm đã làm sai hoặc điểm nào phải đổi thành bao nhiêu.

## Tệp để rà soát và truy nguyên

- Bốn tệp đối chiếu ở bảng trên: nguyên văn câu hỏi, phản hồi đã lưu, bước chuẩn, điểm/lý do lịch sử và nguồn tham chiếu khóa SHA cho từng ca.
- [`case_evidence.jsonl`](case_evidence.jsonl): 120 bản ghi đối chiếu, đã cập nhật trạng thái xác nhận rà soát của Phạm Đức Trung ngày 15/12/2026 và giữ nguyên điểm lịch sử.
- [`audit_summary.json`](audit_summary.json): số lượng, mã băm nguồn, phạm vi và giới hạn kiểm tra cấu trúc.
- [`REVIEW_PROTOCOL.md`](REVIEW_PROTOCOL.md): tiêu chí dựa trên nội dung, cách khôi phục phiên Render cũ bằng thao tác đọc và điều kiện hoàn tất.
- [`MANIFEST_SHA256.json`](MANIFEST_SHA256.json): SHA-256 của các tệp bổ sung trong thư mục này.

Quan sát và điểm lịch sử được chép từ ref `a6e84fd8520fb3d4042067003445061fac90c969`. Runbook tham chiếu cố định tại `8084241661cb5e5de4b687c071cf8b4923cc2e83`, cùng mã băm từng tệp. Runbook này là tài liệu để đối chiếu, không được trình bày như đoạn trích lịch sử đã trả về. Ngày chấm nhóm cung cấp được quản lý riêng trong [PR #26](https://github.com/thinhsp-203/OpsMind-Helpdesk/pull/26); phần bổ sung này không chỉnh ngày đó.

## Phạm vi xác nhận và bằng chứng lịch sử còn thiếu

Phạm Đức Trung đã xác nhận rà soát 120/120 cặp ngày 15/12/2026, giữ nguyên điểm lịch sử với các giới hạn bằng chứng đã nêu. Phần xác nhận này không khôi phục các đoạn nguồn đã thiếu trong phản hồi cũ. `review_assignment.status` và `review_result.status` cùng ghi `reviewed_confirmed`; ngày và người rà soát giữ theo xác nhận đã có trong commit `79a9fcb`.

Đối với Render lịch sử, chưa có bản xuất khôi phục các phiên cũ trong hồ sơ này. Đối với local lịch sử, chưa có các đoạn truy xuất nguyên gốc. Không dùng phản hồi của lượt đo mới để khẳng định nội dung đã trả về trong lượt cũ. `evidence_references` hiện vẫn rỗng như bản xác nhận ban đầu; các liên kết runbook tham chiếu được giữ riêng, không tự bổ sung thành lời xác nhận người chấm đã đọc đoạn phản hồi lịch sử.

Lượt Render mới ngày 15/12 lưu phản hồi HTTP đầy đủ tại [`week10-render-36cases-live`](../../2026-12-15/week10-render-36cases-live/). Bảng chấm của lượt mới còn trống và cần được chấm riêng; việc Trung xác nhận giữ điểm lịch sử không có nghĩa đã chấm xong lượt mới.
