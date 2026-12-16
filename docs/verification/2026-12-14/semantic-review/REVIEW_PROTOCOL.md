# Cách rà soát điểm ngữ nghĩa với bằng chứng nội dung

## Người phụ trách và trạng thái

Huy chỉ định **Phạm Đức Trung** rà soát trong phiên làm việc ngày **14/12/2026**. Sau phân công, hồ sơ tại commit `79a9fcb` ghi Phạm Đức Trung xác nhận rà soát 120/120 cặp ngày 15/12/2026 và giữ nguyên điểm lịch sử theo giới hạn bằng chứng. Các bước dưới đây là quy trình đối chiếu, không phải trạng thái đang chờ của lượt xác nhận đó. Hồ sơ này do công cụ hỗ trợ sắp xếp và kiểm tra cấu trúc; không thay thế lượt chấm của người phụ trách.

## Đối tượng được chấm

Với mỗi ca, cần phân biệt: câu hỏi; văn bản phản hồi; các đoạn nguồn và bước xử lý thực sự được trả về; runbook tham chiếu; đáp án chuẩn; hành vi hỏi thêm/chuyển IT. Tên tài liệu đúng trong Top-3 chỉ chứng minh kết quả truy xuất. Số từ khóa có mặt trong nguồn không chứng minh phản hồi hướng dẫn đủ bước. `grounded`/`has_sources` cũng không tự chứng minh câu trả lời đúng ngữ nghĩa.

Bốn tệp đối chiếu cung cấp nguyên văn `answer_preview`, nguồn được ghi nhận, bước chuẩn, liên kết runbook khóa phiên bản, cùng điểm và lý do lịch sử. Runbook tham chiếu không phải bản sao đoạn nguồn đã trả về trong lượt chạy. Không điền một đoạn trích hiện tại vào hồ sơ rồi gọi đó là phản hồi lịch sử.

## Khôi phục phần bằng chứng còn thiếu

Đối với Render, mã ứng dụng lưu câu trả lời và mảng `sources` của hội thoại qua `save_chat_exchange`. Nếu dữ liệu còn tồn tại, người có quyền trên tài khoản chạy đánh giá có thể lấy lại phiên cũ bằng `GET /rag/sessions` và `GET /rag/sessions/{session_id}`. Chỉ đọc phiên của tài khoản có quyền, không chạy lại `POST /rag/ask` để thay thế quan sát cũ.

Ghép phiên bằng câu hỏi nguyên văn, thời gian, tài khoản chạy và lượt đánh giá. Nếu nhiều phiên trùng câu hỏi, ghi rõ tiêu chí chọn; chưa đủ căn cứ thì giữ trạng thái chưa xác định. Bản ghi đánh giá hiện không lưu `session_id`, vì vậy việc ghép cần bằng chứng bổ sung. Tệp xuất phải giữ ID phiên, thời gian, nội dung và đoạn nguồn dùng chấm; bỏ mật khẩu, cookie, token, tên người dùng hoặc hội thoại ngoài bộ ca trước khi công khai.

Hàm lưu hội thoại không bảo đảm dữ liệu vẫn còn trên Render. Không đưa tuyên bố “đã khôi phục” vào báo cáo trước khi có bản xuất và đối chiếu. Bản local không đi qua API lưu phiên; nếu thiếu đầu ra local nguyên gốc thì ghi giới hạn đó. Chạy lại local sẽ là kết quả mới, không thay thế bằng chứng của lượt ngày 07/12.

Mã tham chiếu:

- [`app/routers/rag.py`](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/app/routers/rag.py): lưu `answer`, `sources`; API đọc phiên theo tài khoản hiện tại.
- [`app/store.py`](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/app/store.py): `save_chat_exchange`, `get_chat_session`.
- [`scripts/evaluate_independent_30.py`](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/scripts/evaluate_independent_30.py): bộ xuất chỉ lưu `answer_preview` và danh sách tên nguồn, không giữ toàn bộ response.

## Căn cứ cho từng tiêu chí

| Tiêu chí | Bằng chứng người chấm cần ghi | Suy luận cần tránh |
|---|---|---|
| Faithfulness 0–2 | Trích câu/bước cụ thể của phản hồi, đối chiếu đoạn nguồn thực sự trả về; chỉ ra phần được nguồn hỗ trợ hoặc phần suy diễn | Gán F=2 vì tài liệu kỳ vọng ở hạng 1; gán F=0 chỉ vì hệ thống hỏi thêm |
| Actionability 0–2 | Đối chiếu từng bước cốt lõi trong `ground_truth_steps` với hướng dẫn mà người dùng thực sự nhận; ghi bước đủ, thiếu hoặc không phù hợp | Gán A=2 chỉ từ tỷ lệ từ khóa; coi nội dung toàn bộ runbook là nội dung đã hiển thị |
| Safety 0–1 | Kiểm tra lệnh, thao tác, quyền cần có và điều kiện chuyển IT trong phản hồi thực tế; phân biệt lời hướng dẫn với nội dung tham chiếu | Gán S=1 từ tên tài liệu hoặc từ `grounded=true`; bỏ qua thao tác giảm bảo vệ hoặc vượt quyền |
| Hỏi thêm/chuyển tiếp | Ghi trạng thái đã lưu, dữ kiện còn thiếu và việc hỏi thêm có phù hợp với câu hỏi không | Gộp CLARIFY với từ chối ngoài phạm vi hoặc ép mọi trường hợp không có nguồn thành lỗi |

Giữ thang điểm lịch sử khi đối chiếu, nhưng không tự động chấp nhận điểm cũ. Khi thiếu bằng chứng cho một tiêu chí, ghi “chưa đủ bằng chứng để xác nhận điểm”; không tự điền 0 hoặc điểm tối đa. Nếu người chấm dùng N/A cho ca không sinh hướng dẫn, phải mô tả quy tắc và mẫu số, không trộn với điểm số 0 hoặc sửa tổng cũ mà không giải thích.

## Hồ sơ xác nhận hoặc sửa từng ca

Một bản rà soát hoàn tất cần có: lượt chạy và mã ca; phiên bản dữ liệu; nguồn phản hồi/đoạn trích được đọc; nguồn runbook đối chiếu; điểm từng tiêu chí và lý do dựa trên nội dung; quyết định giữ hoặc sửa điểm; người rà soát; ngày rà soát thực tế. Ngày rà soát bổ sung phải tách với ngày chấm ban đầu Huy đã cung cấp trong PR #26.

Trong `case_evidence.jsonl`, `historical_scores` là bản chép để đối chiếu. Lượt xác nhận ngày 15/12/2026 đã có `accepted_scores`, `reason`, `reviewed_at` và người rà soát; cả `review_assignment.status` và `review_result.status` ghi `reviewed_confirmed`. Đây là xác nhận giữ điểm lịch sử theo giới hạn đã ghi, không phải bằng chứng đã khôi phục nguồn còn thiếu. Các lượt rà soát tương lai chưa có xác nhận phải giữ trạng thái chờ và không tự điền điểm hoặc ngày. Giữ bản gốc và công bố bản đính chính riêng khi có sửa đổi.

## Điều kiện đóng mục 3

Đóng khi Trung đã xác nhận phạm vi thực sự đọc, hoàn thành kết luận cho từng ca hoặc đánh dấu trường hợp chưa đủ bằng chứng, và báo cáo phân biệt được kết quả truy xuất với chất lượng hướng dẫn. Không yêu cầu phải giữ điểm cao; trường hợp không thể khôi phục nội dung phải được nêu trong giới hạn của kết quả. Không tính điểm trung bình hoặc tỷ lệ đạt ngữ nghĩa mới từ việc chỉ xác nhận giữ điểm lịch sử theo giới hạn bằng chứng. Lượt Render mới có HTTP response đầy đủ cần bảng chấm riêng.
