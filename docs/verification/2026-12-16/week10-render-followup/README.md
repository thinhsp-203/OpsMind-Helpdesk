# Lượt Render sau đồng bộ KB ngày 16/12/2026

Huy chạy công cụ có Codex hỗ trợ, xác thực bằng tài khoản quản trị `huy`. Mật khẩu nhập trực tiếp trong VS Code Terminal qua getpass; không được lưu vào hồ sơ. Lúc đo ngày 16/12, bảng điểm còn chờ xác nhận. Ngày 25/12, Phạm Đức Trung xác nhận đủ 36 ca tại commit ca20a3e.

## Phiên bản triển khai và kho tri thức

| Trường | Kết quả đối chiếu |
|---|---|
| Service ID | `srv-db4a69h42hec73al2a1g` |
| URL | https://opsmind-helpdesk-a7ke.onrender.com |
| Trạng thái trước/sau | Deploy succeeded / Live |
| SHA trước/sau | `f432f46cf788af8f7bd66f2b3a167353690fdd0a` |
| Deploy ID trước/sau | `dep-dch12lc0916s73903rkg` |
| Dashboard DEPLOYED | 16/12/2026 11:19:33 GMT+7 |
| KB thay đổi | `slow_network_latency.md`, phiên bản 1 → 2, tài khoản thực hiện `huy` |
| Phạm vi nội dung | Chỉ đồng bộ dòng từ khóa từ Git; giữ nguyên bước xử lý và ranh giới an toàn |
| Kết quả cập nhật / Reindex | HTTP 200 / HTTP 200 |

[Ảnh trước](render-deploy-before.png), [ảnh sau](render-deploy-after.png), [bản ghi trước](deployment-observation.json), [bản ghi sau](deployment-after-observation.json) cho thấy cùng SHA và Deploy ID. Bản ghi sau được quan sát sau khi hoàn tất phép đo. SHA mã nguồn không đủ mô tả trạng thái KB trong cơ sở dữ liệu; vì vậy lưu thêm [KB trước](kb-before.json), [KB sau](kb-after.json), [nhật ký thay đổi](kb-change-record.json) và [lịch sử phiên bản](kb-versions-after.json).

[Ảnh giao diện KB trước cập nhật](kb-before-ui.png) cho thấy chưa có các từ khóa mới. Metadata reviewer/approved_at cũ được ứng dụng giữ lại khi sửa tài liệu đang xuất bản; chúng không chứng minh người duyệt lịch sử đã duyệt phiên bản 2. Không tự ghi ngày hoặc người duyệt chuyên môn mới.

## Một lượt đánh giá mới

Phản hồi đầu/cuối có header Date từ **07:23:13 đến 07:25:52 UTC ngày 16/12/2026**, tương ứng **14:23:13–14:25:52 GMT+7**. Lượt chạy ở [independent-36-post-kb-sync/](independent-36-post-kb-sync/) riêng, không ghi đè dữ liệu ngày 15/12 hoặc bốn lượt lịch sử.

| Chỉ số | Kết quả |
|---|---:|
| Số ca / HTTP 200 | 36 / 36 |
| KB_GROUNDED / CLARIFY / OUT_OF_SCOPE | 28 / 2 / 6 |
| Hit@1 trong phạm vi | 23/30 (76,67%) |
| Hit@3 trong phạm vi | 28/30 (93,33%) |
| MRR@3 trong phạm vi | 0,8444 |
| Từ chối sai trong phạm vi | 0/30 |
| Từ chối đúng ngoài phạm vi | 6/6 |
| Chấp nhận sai ngoài phạm vi | 0/6 |
| Median / p95 thời gian request | 4.790,31 / 5.100,91 ms |

Thời gian trên là thời gian API remote theo công cụ đo, không phải riêng thời gian BM25. Bộ 30 ca khóa giữ nguyên, bộ mở rộng vẫn gồm 30 ca đó và 6 OOS. Đây là đánh giá hồi quy sau xử lý bằng bộ ca đã biết; không mô tả là bộ holdout chưa từng được xem. Không diễn giải Hit@3 là điểm ngữ nghĩa.

**EVAL-10** đã từ trượt Top-3 thành tìm đúng `slow_network_latency.md` ở hạng 1. Tuy nhiên đoạn hạng 1 chỉ chứa tiêu đề/từ khóa; đoạn Ethernet hạng 2 có bước thử dây khác, vẫn thiếu Link Speed/Auto Negotiation. Chưa thể kết luận phản hồi đã đủ bước xử lý. **EVAL-01 và EVAL-20** vẫn CLARIFY theo cơ chế hỏi thêm, không đổi thành từ chối ngoài phạm vi.

[Full HTTP response](independent-36-post-kb-sync/raw_responses.jsonl) lưu status, response headers, raw body và JSON đã phân tích cho cả 36 ca. [Đối chiếu AI](independent-36-post-kb-sync/AI_ASSISTED_REVIEW.md) có đề xuất F/A/S và căn cứ cho 36 ca để người chấm giữ/sửa điểm; [bảng chính thức](independent-36-post-kb-sync/SCORING_SHEET.md) ghi quyết định của người chấm. Đề xuất AI là hồ sơ lịch sử.

Có một lần nhập nhầm tại bước đăng nhập trước khi chạy thành công, được giữ trong [operation-error.json](operation-error.json) dưới dạng loại lỗi và thời gian; không giữ nội dung thông tin đăng nhập. Lần này chưa sửa KB hoặc gửi 36 request, không tính vào số lỗi của lượt đánh giá hoàn tất.

## Đối chiếu lịch sử ngày 15/12

Các ảnh [022d407](historical-deploy-022d407.png), [0779b57](historical-deploy-0779b57.png), [0144452](historical-deploy-0144452.png) và [bản ghi đối chiếu](historical-deployment-observations.json) được quan sát hồi cứu ngày 16/12. Dashboard hiển thị 022d407 lúc 19:27:52 (duration 45,6s), 0779b57 lúc 19:28:58 (53,2s), 0144452 lúc 19:37:39 (41s), đều GMT+7 ngày 15/12.

Lượt HTTP cũ từ 19:30:26–19:33:08 nằm sau deploy 0779b57 và trước deploy 0144452 theo lịch sử hiển thị. Đối chiếu Git cho thấy 022d407 → 0779b57 chỉ sửa `scripts/evaluate_independent_30.py`, không sửa runtime app; vẫn cần phân biệt commit bản vá runtime 022d407 với SHA triển khai 0779b57 phù hợp khoảng đo. Đây là đối chiếu lịch sử, không phải SHA được ghi trực tiếp trong từng response. Service ID `srv-d6498fh42bec73d2zehg` trong hồ sơ cũ chưa được ảnh nào chứng minh; service quan sát thực tế là `srv-db4a69h42hec73al2a1g`.

## Tái lập và việc còn lại

Cài dependency đã khóa của dự án rồi chạy `python docs/verification/2026-12-16/week10-render-followup/run_authenticated_followup.py`. Công cụ đặt sẵn tài khoản huy, hỏi mật khẩu bằng getpass, chỉ thay dòng từ khóa, lưu bản trước/sau và từ chối ghi đè nếu đã có raw của lượt đánh giá. Các lần đánh giá khác phải dùng thư mục mới và ghi lại Dashboard trước/sau.

## Kết quả xác nhận ngày 25/12/2026

Phạm Đức Trung xác nhận 36/36 ca. Loại N/A khỏi từng mẫu số. F đạt 55 điểm trên 28 ca (1,96/2), A đạt 13 điểm trên 30 ca (0,43/2), S đạt 32/36 (88,89%). Bốn ca EVAL-07, 13, 16 và 22 giữ S=0. Các bản sửa sau ngày đo chưa chứng minh kết quả mới trên Render.

[Thông tin sau chấm](independent-36-post-kb-sync/summary.json) tách trạng thái khi đo khỏi kết quả đã xác nhận. [Bảng ban đầu](independent-36-post-kb-sync/SCORING_SHEET_UNCONFIRMED_TEMPLATE.md) và phản hồi HTTP gốc được giữ nguyên.

### EVAL-24

[Xem phản hồi gốc dòng 24](independent-36-post-kb-sync/raw_responses.jsonl#L24), trường `full_http_response.http_response_json.matches[1]`. Nguồn hạng hai `xu_ly_loi_may_in_bao_offline_khong_in_duoc.md` chỉ có đoạn trích trong phản hồi. Git không có bản đầy đủ cùng tên tại 8b9b85d. Chưa thể xác nhận độc lập phiên bản hoặc nguồn gốc tài liệu trên Render từ tên và nhãn. Giữ F=1. Cần đối chiếu lịch sử phiên bản trước khi lưu trữ hoặc thay thế. Không dùng tài liệu hiện hành để chấm lại lượt cũ.
