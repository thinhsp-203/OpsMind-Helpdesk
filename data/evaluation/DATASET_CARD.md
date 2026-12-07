# Dataset Card: OpsMind Helpdesk RAG Evaluation Sets

**Phiên bản:** `1.0.0-frozen`
**Ngày khóa dữ liệu (Freeze Date):** 21/10/2026
**Trạng thái Audit:** Giải quyết finding **AUD-19** (Holdout & Quality Gate Independence).

---

## 1. Danh mục tập dữ liệu & Mã băm toàn vẹn (Cryptographic Hashes)

| Tệp dữ liệu | Phiên bản | Số câu | In-scope | Out-of-scope | Dung lượng | SHA-256 Checksum |
|---|---|---:|---:|---:|---:|---|
| `rag_questions.csv` | `1.0.0-draft` | 30 | 28 | 2 | 4,614 bytes | `8e1bf0f6a4024e3515ef8f4a8077e3558bd29dcbff426bf3182a5d112781c994` |
| `rag_holdout.csv` | `1.0.0-frozen` | 60 | 30 | 30 | 10,463 bytes | `d272c6cc0540745dc4b0d2590f1eb208d2968e7d55b0cfca2ebce1e4d53abbaf` |

**Đính chính 29/10/2026:** mã băm cũ được tính trên CRLF (Windows). Bảng trên tính trên đúng byte UTF-8/LF đã lưu trong Git; `.gitattributes` cố định LF khi checkout. Không sửa câu hỏi, nhãn, thứ tự hay phiên bản nội dung. Đây là sửa metadata toàn vẹn, không phải tái đóng băng dữ liệu sau khi đánh giá.

Mọi sự thay đổi về nội dung, thứ tự hoặc cấu trúc của các tệp trên sẽ làm thay đổi SHA-256 và lập tức kích hoạt lỗi trượt kiểm thử CI tại `tests/test_rag_dataset.py::test_evaluation_datasets_provenance_and_frozen_hash`.

---

## 2. Phân định vai trò & Ranh giới kỹ thuật (AUD-19 Scope)

### 2.1 Vai trò thực tế của `rag_holdout.csv`
- Tập 60 câu hỏi `rag_holdout.csv` được phân định rõ ràng là **Frozen Fixed Regression Benchmark Gate Set** (Tập kiểm thử hồi quy cố định đã đóng băng).
- **Mục đích:** Bảo vệ hệ thống RAG không bị suy thoái (non-regression) đối với các kịch bản sự cố CNTT đã được định nghĩa trong 30 Runbook doanh nghiệp (Active Directory, BitLocker, FortiClient VPN, Outlook, Print Spooler, Network DHCP, BSOD, Disk 100%, v.v.).
- **Giới hạn quan trọng:** Như được ghi nhận minh bạch trong `docs/AI_USAGE_LOG.md` (mục 8), từ điển RAG (`rag_dictionary.json`), từ dừng và trọng số tiêu đề đã từng được tinh chỉnh để giải quyết sự cạnh tranh BM25 giữa các tài liệu tương tự nhằm đạt Hit@3 tối đa trên tập này. Do đó:
  - Kết quả Hit@3 = 100% trên `rag_holdout.csv` chứng minh **độ tin cậy hồi quy (regression reliability)** của hệ thống tri thức hiện có.
  - Kết quả này **KHÔNG đại diện cho độ tổng quát hóa độc lập (independent generalization)** trên các câu hỏi hoàn toàn mới ngoài phân phối (out-of-distribution) chưa từng thấy.

  ### 2.2 Vai trò của `independent_30_cases.json` (Tập đánh giá độc lập - Tuần 7)
- **Thông tin định danh:** Phiên bản `1.0.0-frozen` (khởi tạo ngày `07/12/2026`, commit `23413ed`), dung lượng `24994` bytes, SHA-256: `b6b63bf0181b6aab90533348ac9503b06830c38dd187b1f4082bbd267ebf475e`.
- **Phân công thực hiện:** Biên soạn kịch bản & đáp án chuẩn bởi **Phạm Đức Trung** (`24TX810031`); rà soát & chuẩn hóa kỹ thuật bởi **Nguyễn Tấn Thịnh** (`24TX810029`).
- **Phạm vi & Phân bổ (30 câu in-scope độc lập `EVAL-01` đến `EVAL-30`):**
  - **Network (10 ca):** Sự cố Wi-Fi, VPN FortiClient, Split Tunneling, xung đột DHCP/DNS, độ trễ mạng, cấu hình Proxy/PAC.
  - **System (8 ca):** Lỗi màn hình xanh BSOD, Windows Update, kích hoạt bản quyền KMS, lỗi nhận diện thiết bị ngoại vi USB.
  - **Application (7 ca):** Lỗi tệp dữ liệu Outlook `.ost`, máy in báo Offline, kẹt hàng đợi Print Spooler, cài đặt driver máy in.
  - **Security (5 ca):** Phân quyền thư mục dùng chung NTFS/Share, Scan to Folder qua giao thức SMB, kết nối Remote Desktop (RDP/CredSSP).
- **Nguyên tắc độc lập:** Toàn bộ câu hỏi (`user_query`) được diễn đạt theo ngôn ngữ mô tả triệu chứng thực tế của người dùng cuối, không sao chép tiêu đề từ `data/knowledge/` và **tuyệt đối không dùng để tinh chỉnh `rag_dictionary.json` hay trọng số BM25** trước khi chạy đo kiểm baseline trên Render.

---
- **Khóa dữ liệu (07/12/2026):** Đã đóng băng phiên bản `1.0.0-frozen` (`24994` bytes, SHA-256: `b6b63bf0181b6aab90533348ac9503b06830c38dd187b1f4082bbd267ebf475e`) và làm rõ căn cứ `EVAL-01` thuộc kịch bản dây mạng LAN (`ethernet_cable_disconnect.md`).
- **Phiên bản đóng băng (Frozen):** `1.0.0-frozen` (Ngày khóa: `07/12/2026`)
- **Dung lượng & Tính toàn vẹn (SHA-256):** `24994` bytes — `b6b63bf0181b6aab90533348ac9503b06830c38dd187b1f4082bbd267ebf475e`
- **Căn cứ chuẩn hóa `EVAL-01`:** Xác định rõ tình huống gốc là sự cố kết nối **dây mạng LAN** (`ethernet_cable_disconnect.md`), đồng bộ thống nhất `user_query`, `expected_keywords` và `ground_truth_steps` trước khi khóa dữ liệu.

## 3. Cấu trúc trường dữ liệu & Tiêu chí gán nhãn (Annotation Protocol)

Mỗi tệp CSV bao gồm 6 trường bắt buộc:
1. `id`: Mã định danh duy nhất của câu hỏi (`Q01`-`Q30` đối với dev, `H01`-`H60` đối với holdout).
2. `question`: Câu hỏi tự nhiên của người dùng bằng tiếng Việt hoặc tiếng Anh.
3. `topic`: Chủ đề kỹ thuật (VPN, Security, Printer, Email, Network, Pure OOS, Near-domain OOS, v.v.).
4. `expected_source`: Tên tệp Markdown runbook đích kỳ vọng được truy xuất đứng trong top kết quả (đối với in-scope); để trống đối với out-of-scope.
5. `required_evidence`: Danh sách các bằng chứng / từ khóa kỹ thuật cốt lõi (ngăn cách bởi dấu chấm phẩy `;`) bắt buộc phải xuất hiện trong ngữ cảnh truy xuất để câu trả lời có căn cứ xác thực (grounded). Đối với câu out-of-scope, trường này định nghĩa lý do từ chối ngoài phạm vi.
6. `scope`: `in_scope` (thuộc phạm vi IT Helpdesk) hoặc `out_of_scope` (ngoài phạm vi cần từ chối).

### Phân rã Out-of-Scope (30 câu holdout):
- **Pure OOS (15 câu):** Hoàn toàn không liên quan đến CNTT (thời tiết, nấu ăn, du lịch, âm nhạc, đồ gia dụng). Hệ thống phải từ chối 100%.
- **Near-domain OOS (15 câu):** Các sự cố thiết bị tiêu dùng cá nhân hoặc dịch vụ dân dụng dễ gây nhầm lẫn (máy giặt Electrolux, tivi Sony, game online, truyền hình cáp). Hệ thống phải nhận diện ranh giới doanh nghiệp và từ chối.

### 3.1 Cấu trúc trường dữ liệu của `independent_30_cases.json`
Tệp JSON gồm khối `metadata` (phiên bản, tác giả, người duyệt, ngày tạo) và mảng `test_cases`, mỗi phần tử gồm 7 trường:
1. `case_id`: Mã định danh ca kiểm thử (`EVAL-01` đến `EVAL-30`).
2. `category`: Nhóm chuyên môn (`Network`, `System`, `Application`, `Security`).
3. `difficulty`: Mức độ phức tạp của tình huống (`Easy`, `Medium`, `Hard`).
4. `user_query`: Mô tả triệu chứng sự cố bằng ngôn ngữ tự nhiên của người dùng cuối.
5. `expected_runbook`: Tên tệp Markdown runbook đích kỳ vọng trong `data/knowledge/`.
6. `expected_keywords`: Mảng các từ khóa kỹ thuật cốt lõi bắt buộc có trong ngữ cảnh truy xuất.
7. `ground_truth_steps`: Danh sách các bước xử lý chuẩn dùng làm căn cứ đối chiếu chất lượng câu trả lời.

---

## 4. Tách biệt chỉ số CI Gate & Tiêu chuẩn chấm điểm bằng chứng (Answer Rubric)

Theo yêu cầu kiểm toán AUD-19, hệ thống phân tách rạch ròi hai tầng đo lường:

### Tầng 1: Retrieval CI Gate (scripts/evaluate_rag.py & pytest)
- **Hit@1 Rate:** >= 60%
- **Hit@3 Rate:** >= 85%
- **MRR@3:** >= 0.70
- **False-Positive Refusal Rate:** <= 5%
- **Out-of-Scope Refusal Rate:** Pure OOS >= 90%, Near-domain OOS >= 80%

Đây là ngưỡng hồi quy; kết quả đo phụ thuộc phiên bản mã và kho tri thức. Output chạy lại ngày 29/10/2026 lưu tại `docs/verification/2026-10-29/rag-evaluation.txt`, không thay số đo mới vào các bản ghi lịch sử.

### Tầng 2: Chẩn đoán từ vựng trong ngữ cảnh (không phải Answer Rubric)
- Chỉ tính khi toàn bộ cụm bằng chứng xuất hiện liên tiếp theo ranh giới từ trong **nội dung đoạn truy xuất**, không tính tiêu đề, không tính một từ trùng đơn lẻ.
- Chuẩn hóa Unicode NFC, chữ hoa/thường và dấu câu; giữ nguyên dấu tiếng Việt. Bằng chứng rỗng không được tính điểm hoàn hảo.
- `evidence_hit_rate` / `evidence_coverage_avg` là chỉ số từ vựng phục vụ chẩn đoán, **không phải Faithfulness/Answer Relevance**. Không dùng ngưỡng của bộ chấm một-từ cũ làm cổng chất lượng cho cách chấm mới.
- Phép khớp cụm từ vẫn không hiểu phủ định, điều kiện, quyền thực hiện hoặc diễn đạt tương đương. Cần chấm câu trả lời riêng bởi người có chuyên môn trước khi công bố chất lượng ngữ nghĩa.
- **Refusal Justification Rate:** >= 90%; chỉ kiểm tra lời từ chối có giải thích ngoài phạm vi, không chứng minh toàn bộ câu trả lời đúng.
- Số 95,6% coverage và 100% evidence hit trong báo cáo cũ được tạo bằng cách chấm lỏng; không dùng làm kết quả hiện tại hay so sánh trước/sau. Kết quả mới và môi trường chạy lưu riêng.

---

## 5. Quy thức thu thập tập kiểm thử độc lập tương lai (Blinded Test Protocol)

Để đo lường độ tổng quát hóa độc lập và chất lượng câu trả lời (Faithfulness/Answer Relevance) trong giai đoạn tiếp theo:
1. **Nguồn dữ liệu:** Trích xuất ngẫu nhiên 100 ticket thực tế mới phát sinh từ người dùng cuối, ẩn danh hóa toàn bộ thông tin định danh cá nhân (PII).
2. **Gán nhãn độc lập:** 02 kỹ sư CNTT độc lập gán nhãn `expected_source` và `required_evidence`.
3. **Độ đồng thuận (Inter-Annotator Agreement):** Chỉ giữ các câu hỏi có chỉ số đồng thuận Cohen's Kappa >= 0.80.
4. **Đóng băng trước khi chạy (Pre-evaluation Freeze):** Tập dữ liệu độc lập phải được băm SHA-256 và lưu trữ tách biệt; tuyệt đối không dùng để điều chỉnh từ điển hoặc prompt trước khi đo lường kết quả baseline.

- **Cập nhật tiến độ (30/11/2026):** Đã hoàn thành biên soạn bộ 30 ca kiểm thử độc lập đầu tiên tại `data/evaluation/independent_30_cases.json` (commit `23413ed`) để phục vụ chạy đo kiểm độc lập trên môi trường Render trước nghiệm thu.

## Quy ước byte khi checkout (29/10/2026)

Các SHA-256 công bố ở trên kiểm tra byte UTF-8 với xuống dòng CRLF. Git lưu blob chuẩn hóa LF; `.gitattributes` quy định `text eol=crlf` riêng cho hai CSV để checkout trên Windows/Linux có cùng byte với checksum công bố, độc lập `core.autocrlf`. Nội dung ô, thứ tự dòng và hash kỳ vọng không thay đổi. Không chuẩn hóa byte trong test trước khi hash: test vẫn phát hiện mọi thay đổi byte của file checkout.

Đã xác minh checkout cách ly với `core.autocrlf=false`, `true`, `input`: cả hai hash đều khớp. Đây là kiểm thử cấu hình Git trên Linux, chưa phải chạy hệ điều hành Windows thật. Với working tree cũ chưa được Git làm mới, hãy giữ các chỉnh sửa cá nhân trước khi checkout lại dataset; clone mới áp dụng quy tắc ngay.
