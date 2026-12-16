# Đối chiếu Minh chứng SHA, Deploy ID & Rà soát Ca Đặc thù (Tuần 10)

- **Người lập bản ban đầu:** Phạm Đức Trung (`MSSV: 24TX810031`)
- **Đính chính 16/12/2026:** Codex hỗ trợ theo yêu cầu của Huy; chưa có xác nhận mới của người chấm. Các thông tin Dashboard trong bản ban đầu chưa có ảnh/export đính kèm trong thư mục này.
- **Ngày hoàn tất đối chiếu:** 16/12/2026
- **Phạm vi:** Lượt đo thực tế trên Render ngày 15/12/2026 (`docs/verification/2026-12-15/week10-render-36cases-live/`)

---

## 1. Minh chứng SHA, Commit & Thông số Triển khai Render

| Thành phần đối chiếu | Giá trị xác thực | Ghi chú truy nguyên |
| :--- | :--- | :--- |
| **Môi trường đích** | `https://opsmind-helpdesk-a7ke.onrender.com` | Bản ban đầu ghi `srv-d6498fh42bec73d2zehg`; chưa có ảnh đối chiếu service này. Dashboard ngày 16/12 hiển thị URL ứng dụng này thuộc `srv-db4a69h42hec73al2a1g`; xem [bằng chứng hiện tại](../../2026-12-16/week10-render-followup/README.md). Không coi hai service là một khi chưa xác minh. |
| **SHA Live trong khoảng chạy đo** | Chưa xác minh trực tiếp; `022d407` là commit sửa định tuyến được viện dẫn | Header `date` và `rndr-id` nhận diện thời gian/request, không chứa SHA Git hay Render Deploy ID. Mốc `12:33:14` là lúc sinh tổng hợp, không phải bằng chứng SHA của từng request. |
| **Render Deploy ID kế tiếp do bản ban đầu ghi lại (chưa đối chiếu độc lập)** | `dep-dcgj94rtqb8s73au2t20` | Bản deploy của commit `0144452` (bản ban đầu ghi build `12:36:39 UTC`, Live `12:38:20 UTC`; Dashboard bổ sung tại mục 4 hiển thị DEPLOYED `12:37:39 UTC`, duration `41s` ngày `15/12/2026`, sau lượt đo; được bản ban đầu mô tả là gộp tài liệu PR #26; không dùng deploy sau phép đo để xác nhận SHA Live trong phép đo) |
| **Thời điểm sinh tổng hợp (UTC; không phải thời điểm từng request)** | `2026-12-15T12:33:14.154193+00:00` | Tương ứng `19:33:14` giờ Việt Nam (`UTC+7`) |
| **Commit vá định tuyến 8 ca CLARIFY** | `022d407` | Sửa `app/assistant_policy.py`, `app/rag.py`, `app/routers/rag.py`, `data/assistant_runbooks.json` |
| **Commit gộp PR #26 (mốc ngày chấm)** | `0144452` | Xác nhận mốc `10/12`, `11/12` và giữ mốc lịch sử Render cũ `07/12/2026` |
| **Commit gộp PR #29 (chuẩn hóa OOS & review)** | `05f98d6` | Đồng bộ `semantic-review/` và tách riêng `in_scope_metrics` / `oos_metrics` |
| **Commit tham chiếu hồ sơ sau PR #29 (không phải HEAD hiện tại hoặc SHA Live)** | `05f98d645c35236f6f2fa1dd4afb52500f4e6bd1` | Nhánh `main` sau khi gộp PR #29 |
| **Bộ dữ liệu đánh giá (`v1.1.0-with-oos`)** | `data/evaluation/independent_30_plus_oos_cases.json` | `36` ca (`30` in-scope + `6` OOS), `26,779` bytes |
| **SHA-256 Dataset (LF & Raw)** | `ea70ee7d83cb0025f9307f7944deadd164ef5d916f8e7d50ea614d8ab656cfce` | Khớp tuyệt đối trong `dataset_audit.json` và `SCORING_SHEET.md` |
| **Tính toàn vẹn HTTP Response** | `36/36` bản ghi (`http_status=200`) | Lưu đầy đủ `response_headers` và `raw_http_body` trong `raw_responses.jsonl` |
| **Header phản hồi mẫu từ Render** | `{"date": "Tue, 15 Dec 2026 12:30:26 GMT", "rndr-id": "ed26abbe-48a4-43ed", "server": "cloudflare", "x-render-origin-server": "uvicorn", "cf-ray": "a6a575918e38ddc0-HKG"}` | Trích trực tiếp từ `raw_responses.jsonl` |

---

## 2. Kết quả Rà soát `EVAL-01`, `EVAL-20` và `EVAL-10`

### 2.1. `EVAL-01` và `EVAL-20` giữ trạng thái `CLARIFY` (Hành vi chủ đích — Fail-Closed)
- **Bằng chứng HTTP response (`raw_responses.jsonl`):**
  - `EVAL-01`: `HTTP 200`, `state = "CLARIFY"`, `retrieved_sources = []`, trả về 3 câu hỏi xác minh: ['Máy báo mất liên kết hay đã kết nối?', 'Chỉ một máy hay nhiều máy bị?', 'Tài nguyên nội bộ có truy cập được không?'].
  - `EVAL-20`: `HTTP 200`, `state = "CLARIFY"`, `retrieved_sources = []`, trả về 3 câu hỏi xác minh: ['Máy in nối USB hay qua mạng?', 'Chỉ máy bạn hay nhiều người không in được?', 'Bảng điều khiển máy in có báo lỗi không?'].
- **Căn cứ kỹ thuật:** Theo `docs/ASSISTANT_SPEC_V1.md` (R03, R04, R14) và các ca kiểm thử khóa hành vi trong `tests/test_api.py` (`test_diagnostic_questions_and_session_context`, `test_diagnostics_do_not_escalate_weather_or_claim_cable_failure`), các mô tả triệu chứng tổng quát về mất mạng dây LAN hoặc máy in Offline không được tự động phát runbook ở lượt đầu khi chưa làm rõ phạm vi ảnh hưởng và trạng thái đèn/cổng vật lý.
- **Kết luận:** Giữ nguyên cơ chế `CLARIFY` cho `EVAL-01` và `EVAL-20`; ghi nhận đây là chặn an toàn (`policy_intercepted = 2/30`), tách biệt hoàn toàn với từ chối ngoài phạm vi (`FalseRefusal = 0/30`).

### 2.2. `EVAL-10` chưa truy xuất đúng `slow_network_latency.md` trên Render
- **Bằng chứng HTTP response (`raw_responses.jsonl`):** `HTTP 200`, `state = "KB_GROUNDED"` (đã thoát khỏi chặn `CLARIFY`), nhưng Top-3 trả về `['ethernet_cable_disconnect.md', 'usb_peripheral_not_recognized.md', 'erp_accounting.md']` (`top1_score = 14.7938`).
- **Quan sát có thể kiểm tra:** Phản hồi không chứa `slow_network_latency.md` trong Top-3. Điều này chứng minh ca truy xuất chưa đạt; chưa đủ để xác định duy nhất nguyên nhân tại cơ sở dữ liệu Render.
- **Giả thuyết cần kiểm chứng:** Nội dung runbook đang công bố trong DB có thể khác tệp đóng gói. `seed_builtin_knowledge()` bỏ qua tài liệu đã tồn tại (`app/store.py`); cần xuất/đối chiếu phiên bản nội dung DB thực tế trước khi kết luận chỉ mục cũ.
- **Đính chính thao tác Reindex:** `reindex_knowledge_document()` (`app/routers/knowledge.py`) chỉ xóa cache và dựng lại BM25 từ Knowledge Base hiện tại; không nhập hoặc ghi đè nội dung Markdown từ Git. Nếu xác nhận DB đang dùng bản cũ, quản trị viên phải cập nhật và duyệt phiên bản runbook qua quy trình KB, kiểm tra nội dung công bố, rồi mới Reindex. Đây là kế hoạch tại thời điểm đính chính ban đầu; kết quả đồng bộ dòng từ khóa và Reindex sau đó được ghi ở mục 4 và hồ sơ lượt mới.
- **Kết luận:** Giữ nguyên kết quả đo trượt Top-3 và điểm đã công bố trong bản lưu. Bản đối chiếu AI đề xuất A=1 vì đoạn Ethernet có bước thử dây cáp khác, nhưng thiếu Link Speed/Auto Negotiation; cần người chấm xác nhận. Không suy điểm ngữ nghĩa từ Hit@3. Sau khi xử lý KB, chạy lượt mới trong thư mục riêng và lưu SHA/Deploy ID trước/sau.

## 3. Giới hạn xác nhận

Tại thời điểm đính chính ban đầu, chưa có ảnh lịch sử SHA Live của lượt ngày 15/12 và chưa sửa KB/chạy lại Render. Bằng chứng hồi cứu và lượt chạy sau đó được ghi riêng ở mục 4. Các đề xuất điểm trong [AI_ASSISTED_REVIEW.md](AI_ASSISTED_REVIEW.md) đang chờ người chấm xác nhận. EVAL-01/EVAL-20 vẫn CLARIFY và EVAL-10 vẫn trượt trong dữ liệu gốc. Không ghi các mục này là đã được khắc phục bằng đợt đính chính tài liệu.

## 4. Đối chiếu bổ sung sau lượt mới ngày 16/12/2026

Đã đồng bộ riêng dòng từ khóa của KB sản xuất thành v2 bằng tài khoản huy và Reindex (HTTP 200), rồi chạy một lượt 36 ca mới. Xem [hồ sơ mới](../../2026-12-16/week10-render-followup/README.md): Hit@3 28/30, EVAL-10 đúng nguồn hạng 1, EVAL-01/20 vẫn CLARIFY; chưa có xác nhận chấm ngữ nghĩa mới. Dữ liệu lượt ngày 15/12 giữ nguyên.

Lịch sử Dashboard nay có bằng chứng cho deploy 0779b57 (`dep-dcgj52jtqb8s73atrgeg`) lúc 19:28:58 GMT+7, nằm trước lượt HTTP 19:30:26–19:33:08; deploy 0144452 sau đó lúc 19:37:39. 022d407 là commit vá runtime; Git chỉ ra 0779b57 chỉ thay script đánh giá so với 022d407. Không ghi header date/rndr-id là chứng cứ trực tiếp SHA. Các mốc DEPLOYED và DURATION trong ảnh lịch sử thay thế cách hiểu nhầm đầu cửa sổ hiển thị log là giờ build.

## 5. Công bố kiểm toán bổ sung ngày 16/12/2026 (`ERR-04` / `ERR-05`)

- **Phạm vi sửa đổi ở commit `022d407` (tính chất kiểm chứng hồi quy):** Ngoài các quy tắc định tuyến (`app/assistant_policy.py`, `app/rag.py`, `app/routers/rag.py`, `data/assistant_runbooks.json` với `week10_routing_policy`), commit `022d407` còn bổ sung trực tiếp từ khóa trên hai tệp KB: `data/knowledge/printer_driver_install.md` (dòng 3) và `data/knowledge/slow_network_latency.md` (dòng 3). Vì vậy cả lượt `2026-12-15` lẫn lượt sau đồng bộ KB ngày `2026-12-16` phải được diễn giải là **kiểm chứng hồi quy sau chỉnh sửa (post-fix regression verification)**, không phải đánh giá tổng quát hóa mù không chạm (`zero-touch blinded generalization`).
- **Tài liệu ngoài Git trên DB Render (`EVAL-24`):** Trong `raw_responses.jsonl` của `EVAL-24`, hệ thống trả về tài liệu `xu_ly_loi_may_in_bao_offline_khong_in_duoc.md` ở hạng 2 (điểm BM25 `16.1946`) — tài liệu này tồn tại trên cơ sở dữ liệu Render nhưng không có trong `data/knowledge/` của Git, xác nhận sự phân kỳ giữa DB sản xuất và 30 runbook đóng gói trong mã nguồn.
- **Cảnh báo rà soát `Actionability (A=2)` trên `SCORING_SHEET.md` (giữ nguyên điểm lịch sử):** Đối chiếu `raw_responses.jsonl` cho thấy cả 22 ca Hit@1 chỉ trả về câu dẫn mặc định ở trường `answer`; xét đoạn trích hạng 1 (`matches[0].content`), chỉ **6/22 ca** (`EVAL-02`, `11`, `19`, `23`, `28`, `30`) chứa trực tiếp mục các bước tự khắc phục nhanh, còn **16/22 ca** (`EVAL-03`, `04`, `05`, `06`, `07`, `12`, `13`, `14`, `15`, `17`, `21`, `22`, `24`, `25`, `27`, `29`) chỉ trả về tiêu đề/từ khóa/triệu chứng hoặc mục escalation nhưng lịch sử đều ghi `A=2`. Toàn bộ 16 ca này được gắn cờ để người chấm trực tiếp phúc tra cùng [AI_ASSISTED_REVIEW.md](AI_ASSISTED_REVIEW.md) mà không tự ý sửa điểm lịch sử.
