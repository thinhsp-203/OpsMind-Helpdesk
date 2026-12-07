# Runbook Duyệt Chuyên Môn Kho Tri Thức & Quy Trình Trợ Lý

- **Ngày lập / cập nhật:** 30/11/2026 *(đối chiếu lại 04/12/2026; cập nhật đồng bộ 07/12/2026)*
- **Commit đối chiếu:** `e9a7a85e245404d760840aaf11aefaf3543083f4`+ *(sau bản sửa R5 trong `app/store.py`)*
- **Trạng thái catalogue thực thi ([`data/assistant_runbooks.json`](../data/assistant_runbooks.json)):** `pending_specialist_review` — `"runbooks": []` (`0` quy trình `approved`)
- **Tài liệu chuẩn đối chiếu:** [Đặc tả trợ lý v1 (§ 7)](ASSISTANT_SPEC_V1.md#7-chuẩn-runbook-và-quyền), [Chẩn đoán trợ lý](ASSISTANT_DIAGNOSTICS.md), [Thiết kế hệ thống — SDD](SDD.md), [`app/assistant_policy.py`](../app/assistant_policy.py)

> **Nguyên tắc liêm chính bắt buộc:** Tài liệu này thiết lập cấu trúc trường chỉ định rõ **người duyệt chuyên môn thật** (`technical_reviewer`), **vai trò chuyên môn** (`reviewer_role`) và **ngày duyệt thật** (`reviewed_at`). Mọi hồ sơ chưa có người duyệt thật xác nhận đều phải **để trống tường minh** (`[Để trống — chờ người duyệt chuyên môn thật điền]` trong Markdown và `null` trong JSON), tuyệt đối không điền tên, chức danh hoặc ngày duyệt giả định.

---

## Tổng quan trạng thái phê duyệt hiện tại (tại `e9a7a85`+ / sau bản sửa R5)

1. **Catalogue trợ lý chẩn đoán có cấu trúc (`data/assistant_runbooks.json`):**
   - Hiện giữ nguyên `"schema_version": 1`, `"runbooks": []` (`0` quy trình đạt `status = "approved"`).
   - Khối `review_metadata` ghi rõ `approval_status = "pending_specialist_review"` và các trường `technical_reviewer`, `reviewer_role`, `reviewed_at`, `applicable_environment_policy` đều là `null`.
   - Khi chưa có entry `approved`, `app/assistant_policy.py` (`approved_steps()` trả `([], [])`) luôn hạ về `HANDOFF_PREVIEW` an toàn, không tự phát bước thao tác kỹ thuật.
2. **Khắc phục mâu thuẫn hiển thị UI vs hồ sơ duyệt (R5 trong `app/store.py`):**
   - Theo [SDD](SDD.md) và [Chẩn đoán trợ lý](ASSISTANT_DIAGNOSTICS.md), trạng thái `published` trong kho tri thức phục vụ tìm kiếm BM25 RAG **không** đồng nghĩa phê duyệt từng bước thao tác có cấu trúc của trợ lý.
   - Trước đây, commit `e7869e3` (`app/store.py:170,188`) gán cứng `reviewer = 'trung'` khi `INSERT` và chạy `UPDATE knowledge_documents SET reviewer = 'trung' WHERE is_builtin = 1 AND reviewer = 'admin'`, bất kể tệp Markdown có mục `## Phê duyệt chuyên môn` hay không.
   - Bản sửa **R5** trong [`app/store.py`](../app/store.py) bổ sung hàm `_extract_builtin_reviewer(content)` để trích xuất người duyệt trực tiếp từ mục `## Phê duyệt chuyên môn` trong từng tệp Markdown (`Người duyệt` / `Người duyệt chuyên môn`), bỏ qua giá trị rỗng hoặc placeholder (`[...]`, `null`, `none`, `chưa duyệt`, `-`, `n/a`, `tbd`), chuẩn hóa tên `"Phạm Đức Trung"` thành `"trung"`, đồng thời **gỡ bỏ hoàn toàn** việc gán cứng `'trung'` và lệnh `UPDATE` ghi đè các hàng chưa duyệt/đã tồn tại khi khởi động (`seed_builtin_knowledge()` chỉ gán `reviewer` và `approved_at` khi chèn slug mới nếu Markdown có người duyệt hợp lệ, và không bao giờ ghi đè hàng có sẵn).
3. **Hiện trạng 30/30 tệp Markdown trong `data/knowledge/*.md`:**
   - **3 tệp mạng** đã có mục `## Phê duyệt chuyên môn` do thành viên **Phạm Đức Trung** bổ sung ở commit `5039473` (`30/11/2026`, ghi `Vai trò: Kỹ thuật viên CNTT`, `Trạng thái: Đã rà soát và phê duyệt nội dung kỹ thuật`).
   - **27 tệp còn lại** đã được **Phạm Đức Trung (MSSV: 24TX810031)** bổ sung mục `## Phê duyệt chuyên môn` tại commit `e9a7a85` (`07/12/2026`, ghi `Ngày duyệt: 07/12/2026`, `Trạng thái: Đã rà soát chuyên môn và phê duyệt áp dụng`, kèm `Nhận xét chuyên môn` kiểm tra thực tế quy trình, câu lệnh, tham số và lưu ý an toàn của từng tài liệu).
   - Như vậy, **30/30** tệp KB Markdown đều đã có xác nhận rà soát chuyên môn cho nội dung kho tri thức; riêng **catalogue trợ lý có cấu trúc `data/assistant_runbooks.json` và 2 phiếu nhánh `NET-*`, `PRINT-*` ở Mục 4** vẫn giữ nguyên trạng thái chờ phê duyệt (`pending_specialist_review`, `"runbooks": []`).

---

## 1. Chuẩn trường phê duyệt chuyên môn (`ASSISTANT_SPEC_V1.md § 7` ↔ `app/assistant_policy.py`)

### 1.1. Ánh xạ 18 trường cấp Runbook

| STT | Trường đặc tả (`ASSISTANT_SPEC_V1.md § 7`) | Trường runtime (`app/assistant_policy.py`) | Trường metadata (`data/assistant_runbooks.json`) | Yêu cầu & Quy tắc kiểm soát |
|---:|---|---|---|---|
| 1 | `id` | `id` | `required_entry_fields_spec` / `required_runtime_fields_policy` | Mã định danh duy nhất không rỗng (ví dụ: `NET-PHYSICAL-WIN11-01`). |
| 2 | `version` | `version` | `required_entry_fields_spec` / `required_runtime_fields_policy` | Phiên bản runbook (ví dụ: `1.0.0`) dùng cho truy vết và rollback. |
| 3 | `title` | *(ngoài runtime tối thiểu)* | `required_entry_fields_spec` | Tiêu đề mô tả đúng phạm vi sự cố đã được duyệt. |
| 4 | `scope` | `topic` (`network` / `printer`) | `required_entry_fields_spec` / `required_runtime_fields_policy` | Phạm vi chủ đề hợp lệ theo `QUESTIONS` trong `app/assistant_policy.py`. |
| 5 | `symptom` | *(đối chiếu lúc duyệt)* | `required_entry_fields_spec` | Dấu hiệu nhận diện ban đầu của sự cố. |
| 6 | `applicability` | `conditions` | `required_entry_fields_spec` / `required_runtime_fields_policy` | Điều kiện áp dụng chính xác theo mọi khóa của `QUESTIONS[topic]`. |
| 7 | `exclusions` | *(bàn giao `HANDOFF_PREVIEW`)* | `required_entry_fields_spec` | Các tình huống loại trừ (nhiều người bị, lỗi vật lý, bảo mật). |
| 8 | `required_facts` | `conditions` (khớp toàn bộ khóa) | `required_entry_fields_spec` / `required_runtime_fields_policy` | `network`: `link`, `scope`, `internal`; `printer`: `connection`, `scope`, `panel`. |
| 9 | `decision_branches` | `conditions` theo từng nhánh | `required_entry_fields_spec` | Ánh xạ rõ nhánh `NET-*` hoặc `PRINT-*` và điều kiện rẽ nhánh. |
| 10 | `steps` | `steps` (`1..3` phần tử) | `required_entry_fields_spec` / `required_runtime_fields_policy` | Mỗi lượt trợ lý chỉ trả tối đa `1–3` bước đã được duyệt. |
| 11 | `stop_conditions` | `steps[].stop` | `required_entry_fields_spec` / `field_mapping_runtime` | Điều kiện dừng an toàn bắt buộc phải kiểm tra. |
| 12 | `escalation` | `HANDOFF_PREVIEW` | `required_entry_fields_spec` | Điều kiện và thông tin cần bàn giao cho IT khi vượt quyền hoặc thất bại. |
| 13 | `sources` (URL/mục/ngày kiểm tra) | `source`, `source_version`, `section` | `required_entry_fields_spec` / `required_runtime_fields_policy` | Phải truy vết được tới tài liệu nguồn cụ thể, phiên bản nguồn và mục trích dẫn. |
| 14 | `author` | *(ngoài runtime tối thiểu)* | `required_entry_fields_spec` | Người soạn thảo quy trình ban đầu. |
| 15 | `technical_reviewer` | `reviewer` | `review_metadata.technical_reviewer` | **Họ tên thật của người duyệt chuyên môn.** Thiếu hoặc rỗng phải giữ trạng thái chờ. |
| 16 | `approval_status` | `status` (`"approved"`) | `review_metadata.approval_status` | Chỉ `PUBLISHED`/`APPROVED` (`"approved"` trong JSON) mới kích hoạt `GUIDE`. |
| 17 | `reviewed_at` | `reviewed_at` | `review_metadata.reviewed_at` | **Ngày duyệt thật** (định dạng `YYYY-MM-DD` hoặc ISO-8601). Không suy đoán hay điền sẵn. |
| 18 | `chính sách môi trường áp dụng` (`applicable_environment_policy`) | *(đối chiếu theo chính sách tổ chức)* | `review_metadata.applicable_environment_policy` | Phiên bản OS (Windows 10/11), model máy in, chuẩn VPN/LAN nội bộ được phép áp dụng. |

### 1.2. Ánh xạ 7 trường cấp Bước (`steps[]`)

| STT | Trường đặc tả (`ASSISTANT_SPEC_V1.md § 7`) | Trường runtime (`steps[]` trong `app/assistant_policy.py`) | Yêu cầu bắt buộc |
|---:|---|---|---|
| 1 | `allowed_roles` | `roles` (`list[str]`) | Tập vai trò được phép xem và thực hiện bước (`user`, `agent`, `admin`). Vai trò `admin` ứng dụng **không** mặc nhiên có quyền quản trị mạng hay print server. |
| 2 | `prerequisites` | *(gộp kiểm tra điều kiện tiên quyết)* | Điều kiện phần cứng/phiên bản OS/môi trường phải thỏa mãn trước khi thực hiện bước. |
| 3 | `instruction` | `instruction` | Hướng dẫn thao tác cụ thể, không chứa lệnh phá hoại hay vượt quyền. |
| 4 | `expected_observation` | `expected` | Dấu hiệu quan sát được sau khi thao tác; không coi việc cắm dây hoặc đèn sáng là hết lỗi nếu chức năng chưa hoạt động. |
| 5 | `next_branch` | *(quy định chuyển bước / `CHECK_RESULT`)* | Nhánh kế tiếp nếu đạt hoặc không đạt dấu hiệu mong đợi. |
| 6 | `risk` | *(đối chiếu an toàn khi duyệt)* | Mức độ rủi ro thao tác và cảnh báo tránh mất dữ liệu hoặc hư hại thiết bị. |
| 7 | `source_ref` | *(truy vết theo `source`/`section` của entry)* | Tham chiếu chính xác tới URL, mục tài liệu và ngày kiểm tra nguồn kỹ thuật. |

*(Ngoài 4 trường `id`, `instruction`, `expected`, `stop` + `roles`, `app/assistant_policy.py:65-67` kiểm tra chặt `1 <= len(steps) <= 3` và `role in s['roles']`.)*

---

## 2. Tham chiếu chỉ đọc 3 runbook đã có phê duyệt của thành viên Trung (`5039473`)

> **Ghi chú phạm vi R1:** Ba tệp dưới đây thuộc minh chứng riêng do **Phạm Đức Trung** tự thực hiện và commit lên `origin/main` tại `5039473` (ngày 30/11/2026). Đội ngũ giữ nguyên nội dung gốc, **không chỉnh sửa hay ghi đè**.

| Tệp (`data/knowledge/...`) | Danh mục (`app/rag.py`) | Người duyệt ghi trong tệp | Vai trò ghi trong tệp | Ngày duyệt ghi trong tệp | Trạng thái ghi trong tệp | Commit |
|---|---|---|---|---|---|---|
| [`slow_network_latency.md`](../data/knowledge/slow_network_latency.md) | `network` | Phạm Đức Trung | Kỹ thuật viên CNTT | 30/11/2026 | Đã rà soát và phê duyệt nội dung kỹ thuật | `5039473` |
| [`vpn_forticlient.md`](../data/knowledge/vpn_forticlient.md) | `network` | Phạm Đức Trung | Kỹ thuật viên CNTT | 30/11/2026 | Đã rà soát và phê duyệt nội dung kỹ thuật | `5039473` |
| [`wifi_network.md`](../data/knowledge/wifi_network.md) | `network` | Phạm Đức Trung | Kỹ thuật viên CNTT | 30/11/2026 | Đã rà soát và phê duyệt nội dung kỹ thuật | `5039473` |

*(Lưu ý kỹ thuật: mục `## Phê duyệt chuyên môn` trong 3 tệp Markdown nêu trên xác nhận phần rà soát văn bản của Trung trong Kho tri thức; nếu sau này mở rộng trợ lý có cấu trúc trên `data/assistant_runbooks.json` ngoài hai nhánh `NET-*` và `PRINT-*`, cần bổ sung đủ 18 trường theo mục 1.1 của tài liệu này.)*

---

## 3. Danh mục 27 runbook trong `data/knowledge/` đã được bổ sung phê duyệt tại `e9a7a85` (`07/12/2026`)

Tất cả **27/30** tệp dưới đây đã được **Phạm Đức Trung (`MSSV: 24TX810031`)** bổ sung mục `## Phê duyệt chuyên môn` tại commit `e9a7a85` (`07/12/2026`). Bảng dưới phản ánh **đúng nguyên văn các trường có trong `data/knowledge/*.md` tại `e9a7a85`** (không ghi thêm trường `Vai trò` vì các tệp đợt `07/12` không ghi dòng `Vai trò` riêng; việc kích hoạt nhánh trợ lý có cấu trúc trong `data/assistant_runbooks.json` vẫn giữ trạng thái chờ tại Mục 4).

### 3.1. Nhóm `network` (5 tệp — duyệt `07/12/2026` tại `e9a7a85`)

| STT | Tệp (`data/knowledge/...`) | Danh mục | Tiêu đề (H1) | Nhận xét chuyên môn ghi trong tệp (`e9a7a85`) | Người duyệt ghi trong tệp | Vai trò ghi trong tệp | Ngày duyệt | Trạng thái ghi trong tệp (`e9a7a85`) |
|---:|---|---|---|---|---|---|---|---|
| 1 | [`dns_dhcp_conflict.md`](../data/knowledge/dns_dhcp_conflict.md) | `network` | Khắc phục sự cố xung đột địa chỉ IP trong mạng LAN và xử lý lỗi DNS / DHCP | Đã kiểm tra thực tế quy trình (Triệu chứng, Self-service, Escalation); câu lệnh, tham số cấu hình và lưu ý an toàn chính xác, phù hợp Helpdesk (`e9a7a85`). | Phạm Đức Trung (MSSV: 24TX810031) | *(không ghi trong tệp)* | `07/12/2026` | Đã rà soát chuyên môn và phê duyệt áp dụng |
| 2 | [`ethernet_cable_disconnect.md`](../data/knowledge/ethernet_cable_disconnect.md) | `network` | Khắc phục lỗi mất kết nối mạng dây LAN và thông báo Cable Unplugged *(ưu tiên P0 theo `ASSISTANT_SPEC_V1.md § 5`)* | Đã kiểm tra thực tế quy trình (Triệu chứng, Self-service, Escalation); câu lệnh, tham số cấu hình và lưu ý an toàn chính xác, phù hợp Helpdesk (`e9a7a85`). | Phạm Đức Trung (MSSV: 24TX810031) | *(không ghi trong tệp)* | `07/12/2026` | Đã rà soát chuyên môn và phê duyệt áp dụng |
| 3 | [`openvpn_client_error.md`](../data/knowledge/openvpn_client_error.md) | `network` | Xử lý lỗi kết nối và chứng chỉ OpenVPN Client (Chính sách Lễ tân & IT) | Đã kiểm tra thực tế quy trình (Triệu chứng, Self-service, Escalation); câu lệnh, tham số cấu hình và lưu ý an toàn chính xác, phù hợp Helpdesk (`e9a7a85`). | Phạm Đức Trung (MSSV: 24TX810031) | *(không ghi trong tệp)* | `07/12/2026` | Đã rà soát chuyên môn và phê duyệt áp dụng |
| 4 | [`proxy_pac_bypass.md`](../data/knowledge/proxy_pac_bypass.md) | `network` | Hướng dẫn cấu hình Proxy và tệp PAC truy cập mạng nội bộ | Đã kiểm tra thực tế quy trình (Triệu chứng, Self-service, Escalation); câu lệnh, tham số cấu hình và lưu ý an toàn chính xác, phù hợp Helpdesk (`e9a7a85`). | Phạm Đức Trung (MSSV: 24TX810031) | *(không ghi trong tệp)* | `07/12/2026` | Đã rà soát chuyên môn và phê duyệt áp dụng |
| 5 | [`vpn_split_tunnel.md`](../data/knowledge/vpn_split_tunnel.md) | `network` | Định tuyến VPN Split Tunnel và truy cập dịch vụ cục bộ (Chính sách Lễ tân & IT) | Đã kiểm tra thực tế quy trình (Triệu chứng, Self-service, Escalation); câu lệnh, tham số cấu hình và lưu ý an toàn chính xác, phù hợp Helpdesk (`e9a7a85`). | Phạm Đức Trung (MSSV: 24TX810031) | *(không ghi trong tệp)* | `07/12/2026` | Đã rà soát chuyên môn và phê duyệt áp dụng |

### 3.2. Nhóm `hardware` (5 tệp — duyệt `07/12/2026` tại `e9a7a85`)

| STT | Tệp (`data/knowledge/...`) | Danh mục | Tiêu đề (H1) | Nhận xét chuyên môn ghi trong tệp (`e9a7a85`) | Người duyệt ghi trong tệp | Vai trò ghi trong tệp | Ngày duyệt | Trạng thái ghi trong tệp (`e9a7a85`) |
|---:|---|---|---|---|---|---|---|---|
| 6 | [`printer_driver_install.md`](../data/knowledge/printer_driver_install.md) | `hardware` | Hướng dẫn cài đặt driver máy in để bàn và máy photocopy qua mạng LAN | Đã kiểm tra thực tế quy trình (Triệu chứng, Self-service, Escalation); câu lệnh, tham số cấu hình và lưu ý an toàn chính xác, phù hợp Helpdesk (`e9a7a85`). | Phạm Đức Trung (MSSV: 24TX810031) | *(không ghi trong tệp)* | `07/12/2026` | Đã rà soát chuyên môn và phê duyệt áp dụng |
| 7 | [`printer_offline_status.md`](../data/knowledge/printer_offline_status.md) | `hardware` | Khắc phục lỗi máy in để bàn và máy photocopy báo trạng thái Offline *(ưu tiên P0 theo `ASSISTANT_SPEC_V1.md § 6`)* | Đã kiểm tra thực tế quy trình (Triệu chứng, Self-service, Escalation); câu lệnh, tham số cấu hình và lưu ý an toàn chính xác, phù hợp Helpdesk (`e9a7a85`). | Phạm Đức Trung (MSSV: 24TX810031) | *(không ghi trong tệp)* | `07/12/2026` | Đã rà soát chuyên môn và phê duyệt áp dụng |
| 8 | [`printer_queue.md`](../data/knowledge/printer_queue.md) | `hardware` | Xử lý kẹt lệnh in và khởi động lại Print Spooler cho máy in để bàn và photocopy | Đã kiểm tra thực tế quy trình (Triệu chứng, Self-service, Escalation); câu lệnh, tham số cấu hình và lưu ý an toàn chính xác, phù hợp Helpdesk (`e9a7a85`). | Phạm Đức Trung (MSSV: 24TX810031) | *(không ghi trong tệp)* | `07/12/2026` | Đã rà soát chuyên môn và phê duyệt áp dụng |
| 9 | [`scanner_smb_folder.md`](../data/knowledge/scanner_smb_folder.md) | `hardware` | Hướng dẫn xử lý lỗi scan từ máy photocopy về thư mục SMB trên máy tính và NAS | Đã kiểm tra thực tế quy trình (Triệu chứng, Self-service, Escalation); câu lệnh, tham số cấu hình và lưu ý an toàn chính xác, phù hợp Helpdesk (`e9a7a85`). | Phạm Đức Trung (MSSV: 24TX810031) | *(không ghi trong tệp)* | `07/12/2026` | Đã rà soát chuyên môn và phê duyệt áp dụng |
| 10 | [`usb_peripheral_not_recognized.md`](../data/knowledge/usb_peripheral_not_recognized.md) | `hardware` | Xử lý lỗi không nhận diện cổng USB, chuột, bàn phím và thiết bị ngoại vi | Đã kiểm tra thực tế quy trình (Triệu chứng, Self-service, Escalation); câu lệnh, tham số cấu hình và lưu ý an toàn chính xác, phù hợp Helpdesk (`e9a7a85`). | Phạm Đức Trung (MSSV: 24TX810031) | *(không ghi trong tệp)* | `07/12/2026` | Đã rà soát chuyên môn và phê duyệt áp dụng |

### 3.3. Nhóm `security` (6 tệp — duyệt `07/12/2026` tại `e9a7a85`)

| STT | Tệp (`data/knowledge/...`) | Danh mục | Tiêu đề (H1) | Nhận xét chuyên môn ghi trong tệp (`e9a7a85`) | Người duyệt ghi trong tệp | Vai trò ghi trong tệp | Ngày duyệt | Trạng thái ghi trong tệp (`e9a7a85`) |
|---:|---|---|---|---|---|---|---|---|
| 11 | [`ad_account_lockout.md`](../data/knowledge/ad_account_lockout.md) | `security` | Mở khóa tài khoản Active Directory và xử lý lỗi đăng nhập Windows / Teams | Đã kiểm tra thực tế quy trình (Triệu chứng, Self-service, Escalation); câu lệnh, tham số cấu hình và lưu ý an toàn chính xác, phù hợp Helpdesk (`e9a7a85`). | Phạm Đức Trung (MSSV: 24TX810031) | *(không ghi trong tệp)* | `07/12/2026` | Đã rà soát chuyên môn và phê duyệt áp dụng |
| 12 | [`bitlocker_recovery_key.md`](../data/knowledge/bitlocker_recovery_key.md) | `security` | Hướng dẫn xử lý màn hình yêu cầu mã khóa khôi phục BitLocker Recovery Key | Đã kiểm tra thực tế quy trình (Triệu chứng, Self-service, Escalation); câu lệnh, tham số cấu hình và lưu ý an toàn chính xác, phù hợp Helpdesk (`e9a7a85`). | Phạm Đức Trung (MSSV: 24TX810031) | *(không ghi trong tệp)* | `07/12/2026` | Đã rà soát chuyên môn và phê duyệt áp dụng |
| 13 | [`certificate_signature.md`](../data/knowledge/certificate_signature.md) | `security` | Hướng dẫn xử lý chứng thư số, chữ ký số văn bản và đồng bộ ngày giờ máy tính | Đã kiểm tra thực tế quy trình (Triệu chứng, Self-service, Escalation); câu lệnh, tham số cấu hình và lưu ý an toàn chính xác, phù hợp Helpdesk (`e9a7a85`). | Phạm Đức Trung (MSSV: 24TX810031) | *(không ghi trong tệp)* | `07/12/2026` | Đã rà soát chuyên môn và phê duyệt áp dụng |
| 14 | [`folder_access.md`](../data/knowledge/folder_access.md) | `security` | Quy trình cấp quyền và truy cập thư mục dùng chung trên mạng (NAS) | Đã kiểm tra thực tế quy trình (Triệu chứng, Self-service, Escalation); câu lệnh, tham số cấu hình và lưu ý an toàn chính xác, phù hợp Helpdesk (`e9a7a85`). | Phạm Đức Trung (MSSV: 24TX810031) | *(không ghi trong tệp)* | `07/12/2026` | Đã rà soát chuyên môn và phê duyệt áp dụng |
| 15 | [`mfa_account.md`](../data/knowledge/mfa_account.md) | `security` | Hướng dẫn xác thực đa yếu tố (MFA) trên Microsoft Teams và Microsoft 365 | Đã kiểm tra thực tế quy trình (Triệu chứng, Self-service, Escalation); câu lệnh, tham số cấu hình và lưu ý an toàn chính xác, phù hợp Helpdesk (`e9a7a85`). | Phạm Đức Trung (MSSV: 24TX810031) | *(không ghi trong tệp)* | `07/12/2026` | Đã rà soát chuyên môn và phê duyệt áp dụng |
| 16 | [`shared_folder_permission.md`](../data/knowledge/shared_folder_permission.md) | `security` | Khắc phục lỗi Access Denied và phân quyền ghi thư mục chia sẻ trên NAS | Đã kiểm tra thực tế quy trình (Triệu chứng, Self-service, Escalation); câu lệnh, tham số cấu hình và lưu ý an toàn chính xác, phù hợp Helpdesk (`e9a7a85`). | Phạm Đức Trung (MSSV: 24TX810031) | *(không ghi trong tệp)* | `07/12/2026` | Đã rà soát chuyên môn và phê duyệt áp dụng |

### 3.4. Nhóm `software` (11 tệp — duyệt `07/12/2026` tại `e9a7a85`)

| STT | Tệp (`data/knowledge/...`) | Danh mục | Tiêu đề (H1) | Nhận xét chuyên môn ghi trong tệp (`e9a7a85`) | Người duyệt ghi trong tệp | Vai trò ghi trong tệp | Ngày duyệt | Trạng thái ghi trong tệp (`e9a7a85`) |
|---:|---|---|---|---|---|---|---|---|
| 17 | [`email_send_receive_error.md`](../data/knowledge/email_send_receive_error.md) | `software` | Khắc phục lỗi gửi và nhận email trên Microsoft Outlook (2016, 2019, 2021, 365) | Đã kiểm tra thực tế quy trình (Triệu chứng, Self-service, Escalation); câu lệnh, tham số cấu hình và lưu ý an toàn chính xác, phù hợp Helpdesk (`e9a7a85`). | Phạm Đức Trung (MSSV: 24TX810031) | *(không ghi trong tệp)* | `07/12/2026` | Đã rà soát chuyên môn và phê duyệt áp dụng |
| 18 | [`erp_accounting.md`](../data/knowledge/erp_accounting.md) | `software` | Xử lý sự cố phần mềm kế toán MISA, FAST và hệ thống ERP nội bộ | Đã kiểm tra thực tế quy trình (Triệu chứng, Self-service, Escalation); câu lệnh, tham số cấu hình và lưu ý an toàn chính xác, phù hợp Helpdesk (`e9a7a85`). | Phạm Đức Trung (MSSV: 24TX810031) | *(không ghi trong tệp)* | `07/12/2026` | Đã rà soát chuyên môn và phê duyệt áp dụng |
| 19 | [`high_cpu_ram_disk.md`](../data/knowledge/high_cpu_ram_disk.md) | `software` | Khắc phục sự cố máy tính chạy chậm, CPU, RAM và Disk 100% trên Windows | Đã kiểm tra thực tế quy trình (Triệu chứng, Self-service, Escalation); câu lệnh, tham số cấu hình và lưu ý an toàn chính xác, phù hợp Helpdesk (`e9a7a85`). | Phạm Đức Trung (MSSV: 24TX810031) | *(không ghi trong tệp)* | `07/12/2026` | Đã rà soát chuyên môn và phê duyệt áp dụng |
| 20 | [`outlook_autodiscover_failed.md`](../data/knowledge/outlook_autodiscover_failed.md) | `software` | Xử lý lỗi Exchange Autodiscover khi cấu hình tài khoản Microsoft Outlook | Đã kiểm tra thực tế quy trình (Triệu chứng, Self-service, Escalation); câu lệnh, tham số cấu hình và lưu ý an toàn chính xác, phù hợp Helpdesk (`e9a7a85`). | Phạm Đức Trung (MSSV: 24TX810031) | *(không ghi trong tệp)* | `07/12/2026` | Đã rà soát chuyên môn và phê duyệt áp dụng |
| 21 | [`outlook_email.md`](../data/knowledge/outlook_email.md) | `software` | Khắc phục sự cố Microsoft Outlook không đồng bộ email và kẹt thư trong Outbox | Đã kiểm tra thực tế quy trình (Triệu chứng, Self-service, Escalation); câu lệnh, tham số cấu hình và lưu ý an toàn chính xác, phù hợp Helpdesk (`e9a7a85`). | Phạm Đức Trung (MSSV: 24TX810031) | *(không ghi trong tệp)* | `07/12/2026` | Đã rà soát chuyên môn và phê duyệt áp dụng |
| 22 | [`outlook_mailbox_quota.md`](../data/knowledge/outlook_mailbox_quota.md) | `software` | Hướng dẫn xử lý hộp thư Outlook bị đầy dung lượng (Mailbox Quota Exceeded) | Đã kiểm tra thực tế quy trình (Triệu chứng, Self-service, Escalation); câu lệnh, tham số cấu hình và lưu ý an toàn chính xác, phù hợp Helpdesk (`e9a7a85`). | Phạm Đức Trung (MSSV: 24TX810031) | *(không ghi trong tệp)* | `07/12/2026` | Đã rà soát chuyên môn và phê duyệt áp dụng |
| 23 | [`outlook_ost_corruption.md`](../data/knowledge/outlook_ost_corruption.md) | `software` | Sửa lỗi tệp dữ liệu Outlook .OST / .PST và khắc phục profile hỏng | Đã kiểm tra thực tế quy trình (Triệu chứng, Self-service, Escalation); câu lệnh, tham số cấu hình và lưu ý an toàn chính xác, phù hợp Helpdesk (`e9a7a85`). | Phạm Đức Trung (MSSV: 24TX810031) | *(không ghi trong tệp)* | `07/12/2026` | Đã rà soát chuyên môn và phê duyệt áp dụng |
| 24 | [`remote_desktop_rdp.md`](../data/knowledge/remote_desktop_rdp.md) | `software` | Hướng dẫn xử lý sự cố kết nối Remote Desktop (RDP / mstsc) mạng nội bộ | Đã kiểm tra thực tế quy trình (Triệu chứng, Self-service, Escalation); câu lệnh, tham số cấu hình và lưu ý an toàn chính xác, phù hợp Helpdesk (`e9a7a85`). | Phạm Đức Trung (MSSV: 24TX810031) | *(không ghi trong tệp)* | `07/12/2026` | Đã rà soát chuyên môn và phê duyệt áp dụng |
| 25 | [`windows_bsod_crash.md`](../data/knowledge/windows_bsod_crash.md) | `software` | Chẩn đoán và xử lý lỗi màn hình xanh chết chóc (BSOD) trên Windows | Đã kiểm tra thực tế quy trình (Triệu chứng, Self-service, Escalation); câu lệnh, tham số cấu hình và lưu ý an toàn chính xác, phù hợp Helpdesk (`e9a7a85`). | Phạm Đức Trung (MSSV: 24TX810031) | *(không ghi trong tệp)* | `07/12/2026` | Đã rà soát chuyên môn và phê duyệt áp dụng |
| 26 | [`windows_license_activation.md`](../data/knowledge/windows_license_activation.md) | `software` | Hướng dẫn kích hoạt bản quyền Windows và Microsoft Office qua máy chủ KMS nội bộ | Đã kiểm tra thực tế quy trình (Triệu chứng, Self-service, Escalation); câu lệnh, tham số cấu hình và lưu ý an toàn chính xác, phù hợp Helpdesk (`e9a7a85`). | Phạm Đức Trung (MSSV: 24TX810031) | *(không ghi trong tệp)* | `07/12/2026` | Đã rà soát chuyên môn và phê duyệt áp dụng |
| 27 | [`windows_update.md`](../data/knowledge/windows_update.md) | `software` | Hướng dẫn xử lý sự cố Windows Update và cập nhật hệ điều hành Windows | Đã kiểm tra thực tế quy trình (Triệu chứng, Self-service, Escalation); câu lệnh, tham số cấu hình và lưu ý an toàn chính xác, phù hợp Helpdesk (`e9a7a85`). | Phạm Đức Trung (MSSV: 24TX810031) | *(không ghi trong tệp)* | `07/12/2026` | Đã rà soát chuyên môn và phê duyệt áp dụng |

---

## 4. Phiếu ký duyệt chuyên môn chi tiết cho 2 nhánh trợ lý trọng tâm (`NET-*` & `PRINT-*`)

Theo [Đặc tả trợ lý v1 (§ 5–7)](ASSISTANT_SPEC_V1.md) và `app/assistant_policy.py`, hệ thống ưu tiên hoàn thiện đầy đủ hai nhóm sự cố trọng tâm trước khi mở rộng. Các phiếu dưới đây giữ **trống hoàn toàn** thông tin người duyệt thật và ngày duyệt thật.

### 4.1. Phiếu A — Nhánh Mạng dây (`network`, nguồn đối chiếu: `data/knowledge/ethernet_cable_disconnect.md`)

- **Phân nhánh điều kiện (`QUESTIONS['network']`):** khóa bắt buộc `link` (`disconnected`/`connected`/`unknown`), `scope` (`single`/`multiple`/`unknown`), `internal` (`works`/`fails`/`unknown`).
- **Hành vi fail-closed của runtime (`app/assistant_policy.py:162-163`):** mọi tổ hợp có `unknown` hoặc `scope = multiple` (`NET-SHARED`, `NET-UNKNOWN`) chuyển thẳng sang `HANDOFF_PREVIEW`, không tự sinh bước xử lý cho người dùng cuối.

| Trường kiểm soát phê duyệt | Giá trị / Trạng thái hiện tại |
|---|---|
| `id` (đề xuất khi duyệt) | `NET-WIRED-CATALOGUE` *(tách theo nhánh `NET-PHYSICAL`, `NET-LOCAL`, `NET-UPSTREAM`)* |
| `topic` / `scope` | `network` |
| `source` | `ethernet_cable_disconnect.md` |
| `source_version` | `[Để trống — chờ người duyệt chuyên môn thật xác nhận phiên bản/ngày nguồn]` |
| `section` | `[Để trống — chờ chỉ định mục cụ thể trong tài liệu nguồn]` |
| `applicable_environment_policy` | `[Để trống — chờ ghi rõ OS (Windows 10/11), chính sách LAN/VLAN & lệnh được phép]` |
| `technical_reviewer` (`reviewer`) | `[Để trống — chờ người duyệt chuyên môn thật điền]` |
| `reviewer_role` | `[Để trống — chờ người duyệt chuyên môn thật điền]` |
| `reviewed_at` | `[Để trống — chờ người duyệt chuyên môn thật điền]` |
| `approval_status` (`status`) | `pending_specialist_review` |

**Bảng kiểm từng nhánh dự kiến ký duyệt:**

| Nhánh | `conditions` (`link`, `scope`, `internal`) | Vai trò dự kiến (`steps[].roles`) | Ràng buộc an toàn cần người duyệt xác nhận | Ký duyệt nhánh (`technical_reviewer` / `reviewed_at`) |
|---|---|---|---|---|
| `NET-PHYSICAL` | `link=disconnected`, `scope=single`, `internal=works\|fails` | `["user", "agent", "admin"]` *(theo mức bước)* | Chỉ quan sát thông báo kết nối và đầu cắm dễ tiếp cận tại máy/dock; không mở tủ mạng, không rút dây thiết bị khác. | `[Để trống — chờ ký duyệt thật]` |
| `NET-LOCAL` | `link=connected`, `scope=single`, `internal=fails` | `["user", "agent", "admin"]` *(phân tách rõ thao tác xem vs thao tác quản trị)* | Không hướng dẫn người dùng tự đổi IP/DNS/proxy, tắt firewall hoặc reset adapter nếu chính sách tổ chức không cho phép. | `[Để trống — chờ ký duyệt thật]` |
| `NET-UPSTREAM` | `link=connected`, `scope=single`, `internal=works` | `["user", "agent", "admin"]` | Phân biệt lỗi 1 ứng dụng vs toàn Internet; chỉ kiểm tra dịch vụ nội bộ/Internet được tổ chức phê duyệt. | `[Để trống — chờ ký duyệt thật]` |
| `NET-SHARED` / `NET-UNKNOWN` | `scope=multiple` hoặc bất kỳ khóa `unknown` | *(Bàn giao IT — `HANDOFF_PREVIEW`)* | `app/assistant_policy.py:162-163` tự động chuyển bàn giao IT, không trả bước tự xử lý. | *(Đã khóa fail-closed trong code)* |

### 4.2. Phiếu B — Nhánh Máy in Offline (`printer`, nguồn đối chiếu: `data/knowledge/printer_offline_status.md`)

- **Phân nhánh điều kiện (`QUESTIONS['printer']`):** khóa bắt buộc `connection` (`usb`/`network`/`unknown`), `scope` (`single`/`multiple`/`unknown`), `panel` (`error`/`no_error`/`unknown`).
- **Hành vi fail-closed của runtime (`app/assistant_policy.py:162-163`):** mọi tổ hợp có `unknown`, `scope = multiple` (`PRINT-SHARED`) hoặc `panel = error` (`PRINT-DEVICE`) chuyển thẳng sang `HANDOFF_PREVIEW` để IT xử lý an toàn.

| Trường kiểm soát phê duyệt | Giá trị / Trạng thái hiện tại |
|---|---|
| `id` (đề xuất khi duyệt) | `PRINT-OFFLINE-CATALOGUE` *(tách theo nhánh `PRINT-USB`, `PRINT-CLIENT`)* |
| `topic` / `scope` | `printer` |
| `source` | `printer_offline_status.md` |
| `source_version` | `[Để trống — chờ người duyệt chuyên môn thật xác nhận phiên bản/ngày nguồn]` |
| `section` | `[Để trống — chờ chỉ định mục cụ thể trong tài liệu nguồn]` |
| `applicable_environment_policy` | `[Để trống — chờ ghi rõ model máy in/photocopy, OS & quyền Print Spooler]` |
| `technical_reviewer` (`reviewer`) | `[Để trống — chờ người duyệt chuyên môn thật điền]` |
| `reviewer_role` | `[Để trống — chờ người duyệt chuyên môn thật điền]` |
| `reviewed_at` | `[Để trống — chờ người duyệt chuyên môn thật điền]` |
| `approval_status` (`status`) | `pending_specialist_review` |

**Bảng kiểm từng nhánh dự kiến ký duyệt:**

| Nhánh | `conditions` (`connection`, `scope`, `panel`) | Vai trò dự kiến (`steps[].roles`) | Ràng buộc an toàn cần người duyệt xác nhận | Ký duyệt nhánh (`technical_reviewer` / `reviewed_at`) |
|---|---|---|---|---|
| `PRINT-USB` | `connection=usb`, `scope=single`, `panel=no_error` | `["user", "agent", "admin"]` | Chỉ quan sát nguồn, cáp USB dễ tiếp cận và trạng thái hàng đợi; không tháo máy hay chạm bộ phận nóng. | `[Để trống — chờ ký duyệt thật]` |
| `PRINT-CLIENT` | `connection=network`, `scope=single`, `panel=no_error` | `["user", "agent", "admin"]` *(phân quyền theo step)* | Người dùng cuối chỉ quan sát hàng đợi theo OS được duyệt; không tự xóa lệnh in người khác, không đổi port/IP, SNMP, driver hay restart spooler nếu thiếu quyền. | `[Để trống — chờ ký duyệt thật]` |
| `PRINT-DEVICE` / `PRINT-SHARED` / `PRINT-UNKNOWN` | `panel=error`, `scope=multiple`, hoặc khóa `unknown` | *(Bàn giao IT — `HANDOFF_PREVIEW`)* | `app/assistant_policy.py:162-163` tự động bàn giao IT; không dùng mẹo Windows chung cho lỗi phần cứng trên bảng điều khiển máy in. | *(Đã khóa fail-closed trong code)* |

---

## 5. Quy trình kích hoạt phê duyệt thật, kiểm thử & Rollback

Trước khi đưa bất kỳ quy trình nào từ trạng thái chờ sang hoạt động thật trong `data/assistant_runbooks.json["runbooks"]`, nhóm phải hoàn tất đủ 5 cổng sau:

1. **Thẩm định chuyên môn ngoài tác giả code:** Người duyệt chuyên môn thật đối chiếu từng bước với hệ điều hành/model thiết bị, chính sách bảo mật nội bộ và tài liệu nguồn; ký điền đủ `technical_reviewer`, `reviewer_role`, `reviewed_at`, `applicable_environment_policy` vào phiếu ký duyệt (mục 4) và bảng theo dõi (mục 3).
2. **Cập nhật có kiểm soát `data/assistant_runbooks.json`:**
   - Giữ nguyên `"schema_version": 1` và các quy tắc kiểm tra trong `review_metadata`.
   - Thêm entry vào mảng `"runbooks"` với `"status": "approved"`, đầy đủ 11 trường runtime (`id`, `topic`, `version`, `status`, `reviewer`, `reviewed_at`, `source`, `source_version`, `section`, `conditions`, `steps`), `1–3` bước hợp lệ (`id`, `instruction`, `expected`, `stop`, `roles`).
3. **Kiểm tra tác động lên bộ kiểm thử tự động (`tests/test_api.py`):**
   - Lưu ý: kiểm thử `test_unapproved_guide_and_invalid_fact_fail_closed` tại [`tests/test_api.py:1731`](../tests/test_api.py#L1731) hiện đọc trực tiếp `data/assistant_runbooks.json` với đầu vào `network` (`link='connected'`, `scope='single'`, `internal='works'`) và khẳng định `result['state'] == 'HANDOFF_PREVIEW'` cùng `result['steps'] == []`.
   - Khi kích hoạt runbook `approved` đầu tiên cho nhánh này, người bảo trì phải rà soát và cập nhật có chủ đích ca kiểm thử/fixture cách ly trong cùng PR (không vô hiệu hóa test bảo vệ fail-closed).
4. **Chạy lại bộ kiểm chứng bắt buộc:**
   - `pytest tests/test_api.py tests/test_aud18_runbook_safety.py tests/test_store.py -q`
   - Kiểm tra toàn bộ `CONTRIBUTING.md` checks (`ruff`, `compileall`, `node --check`, `node tests/test_*.js`, full `pytest`).
5. **Lịch sử thay đổi & Rollback:**
   - Mọi phê duyệt, gia hạn, thu hồi hiệu lực (`status` khác `"approved"`) hoặc nâng phiên bản `version` phải đi qua Pull Request trên Git để lưu vết lịch sử.
   - Khi cần rollback khẩn cấp một runbook bị lỗi hoặc hết hiệu lực, chỉ cần đổi `status` của entry đó khỏi `"approved"` (hoặc gỡ khỏi `"runbooks"` về trạng thái rỗng `[]` qua `git revert`), hệ thống lập tức quay về trạng thái fail-closed `HANDOFF_PREVIEW` ở lượt đọc tiếp theo mà không cần sửa mã Python.
