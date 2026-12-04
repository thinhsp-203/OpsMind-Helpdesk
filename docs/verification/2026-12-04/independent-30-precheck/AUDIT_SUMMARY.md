# Báo cáo Rà soát Trước Khóa (Pre-Freeze Audit) — `data/evaluation/independent_30_cases.json`

- **Ngày kiểm tra:** `04/12/2026`
- **Commit đối chiếu:** `166c569e5189c6fe03ced439415274e31708e959` (`data/evaluation/independent_30_cases.json` khởi tạo tại `23413ed`)
- **Công cụ kiểm tra:** `scripts/evaluate_independent_30.py --audit-only`
- **Tệp dữ liệu chi tiết:** [`dataset_audit.json`](dataset_audit.json)

> **Nguyên tắc độc lập:** Chưa chỉnh sửa `data/evaluation/independent_30_cases.json`, chưa tinh chỉnh `rag_dictionary.json` hoặc trọng số BM25, và chưa chạy đánh giá chính thức trước khi Trung và Thịnh thống nhất sửa nhãn & khóa bản `1.0.0-frozen`.

## 1. Thông số định danh & toàn vẹn tệp hiện tại (`23413ed`, bản nháp)

| Thuộc tính | Giá trị đo trực tiếp trên tệp hiện tại | Ghi chú |
|---|---|---|
| Đường dẫn | `data/evaluation/independent_30_cases.json` | Tồn tại trên `origin/main` |
| Dung lượng (LF / chuẩn Git) | **`23,407` bytes** | Dùng để điền `<DUNG_LUONG_BYTES>` sau khi chốt & khóa |
| SHA-256 (LF / chuẩn Git) | `0d6df09a7888efe0fdea8c4b3184134ff44a4faf3427dd876e80f703aa7d56d8` | Dùng đối chiếu trước khi sửa |
| Dung lượng (Raw checkout Windows CRLF) | `23,808` bytes | Khác LF do CRLF trên Windows |
| SHA-256 (Raw checkout Windows CRLF) | `1f4760853d00cfb43f3fd111b7cf75627a3fef64577d136be9e3d93c93be6e09` | Nên cố định `eol=lf` trong `.gitattributes` khi khóa |
| Tổng số ca | `30` (`EVAL-01` đến `EVAL-30`, `30` mã duy nhất) | 100% runbook đích đều tồn tại trong `data/knowledge/` |
| Phân bổ nhóm | Network: `10`, System: `8`, Application: `7`, Security: `5` | Khớp Báo cáo Tuần 7 và `DATASET_CARD.md` |
| Phân bổ độ khó | Easy: `11`, Medium: `12`, Hard: `7` | — |
| Độ phủ kho tri thức | **`17 / 30` runbook** (`13` runbook chưa có ca kiểm thử) | `0` ca Out-of-Scope |

## 2. Danh sách 8 cảnh báo cần xử lý trước khi khóa (`05/12/2026`)

### 2.1. Siêu dữ liệu & nhất quán tài liệu (3 vấn đề)
1. **Dấu cách thừa trong metadata:** `metadata.created_by = "Pham Duc Trung "` và `metadata.reviewed_by = "Nguyen Tan Thinh "` có dấu cách cuối chuỗi.
2. **Lệch phiên bản & placeholder chưa điền:** `independent_30_cases.json` ghi `"version": "1.0"`, trong khi `DATASET_CARD.md` dòng 32 ghi `1.0.0-draft` và vẫn còn hai chỗ giữ chỗ `<DUNG_LUONG_BYTES>` và `<CHUOI_SHA256>` (trái với mô tả ở `[PROMPT-03]` trong `TRUNG_PROMPT_LOG.txt` vốn ghi là đã tính và điền vào tài liệu).
3. **Trường `reviewed_by` điền sẵn trước khi rà soát xong:** `metadata.reviewed_by` đã ghi `"Nguyen Tan Thinh "` ngày `30/11/2026`, nhưng đến ngày `03/12/2026` Báo cáo Tuần 7 xác nhận bước rà soát nhãn vẫn đang chờ hoàn thành ngày `05/12/2026`.

### 2.2. Sai lệch nhãn `expected_runbook` và từ khóa đối chiếu với nội dung thật của `data/knowledge/*.md` (5 ca cần rà soát kỹ)

| Mã ca | Nhãn hiện tại | Tỷ lệ `expected_keywords` xuất hiện trong runbook đích | Vấn đề phát hiện | Đề xuất rà soát (Trung & Thịnh quyết định) |
|---|---|---:|---|---|
| **`EVAL-01`** | `wifi_network.md` | **1 / 5** (`ipconfig`; thiếu `gateway`, `ping`, `cáp mạng`, `VLAN`) | Câu hỏi mô tả **máy bàn cắm dây mạng** báo quả cầu gạch chéo (`"dù dây mạng vẫn cắm chặt"`), hoàn toàn khớp [`ethernet_cable_disconnect.md`](../../../../data/knowledge/ethernet_cable_disconnect.md) (`quả cầu gạch chéo`, `dây mạng`, `cổng RJ45`), không phải Wi-Fi. | **Đổi `expected_runbook` sang `ethernet_cable_disconnect.md`** và rà lại `expected_keywords`/`ground_truth_steps` theo nội dung runbook đó. |
| **`EVAL-10`** | `slow_network_latency.md` | **0 / 5** (thiếu cả 5: `100Mbps`, `1Gbps`, `Duplex`, `cáp mạng`, `adapter`) | Runbook `slow_network_latency.md` không hề đề cập `100Mbps`, `1Gbps` hay `Speed & Duplex`. Nếu giữ `expected_keywords` này, hệ thống trả đúng runbook vẫn bị 0% keyword coverage và có thể bị chấm thiếu bước! | Rà lại xem `slow_network_latency.md` có thật sự chứa hướng dẫn Speed & Duplex không; điều chỉnh từ khóa/bước chuẩn hoặc tách tình huống đúng phạm vi KB. |
| **`EVAL-29`** | `shared_folder_permission.md` | **1 / 4** (`ổ đĩa mạng`; thiếu `Map network drive`, `Credential Manager`, `Reconnect at sign-in`) | Cả 2 cụm `Map network drive` và `Reconnect at sign-in` thực tế nằm trong [`folder_access.md`](../../../../data/knowledge/folder_access.md) (dòng 18–19), không nằm trong `shared_folder_permission.md`. | **Cân nhắc đổi `expected_runbook` sang `folder_access.md`** (hoặc chấp nhận cả hai nguồn và ghi rõ lý do trong tiêu chí chấm). |
| **`EVAL-09`** | `dns_dhcp_conflict.md` | **1 / 5** (`DHCP`; thiếu `169.254`, `APIPA`, `VLAN`, `port`) | Triệu chứng APIPA `169.254.x.x` có thể thuộc DHCP, nhưng từ khóa kỳ vọng không khớp từ vựng trong `dns_dhcp_conflict.md`. | Kiểm tra nội dung `dns_dhcp_conflict.md` để chuẩn hóa `expected_keywords` thực tế có trong nguồn (tránh dùng `expected_keywords` ngoài KB). |
| **`EVAL-18`** | `usb_peripheral_not_recognized.md` | **1 / 5** (`driver`; thiếu `USB selective suspend`, `Power Management`, `dock`, `Sleep`) | Runbook `usb_peripheral_not_recognized.md` tập trung lỗi cổng USB/chuột/bàn phím cơ bản, ít từ khóa về USB-C dock/Sleep/Power Management. | Rà nội dung `usb_peripheral_not_recognized.md` và xác nhận phạm vi bước chuẩn. |

### 2.3. Ranh giới phạm vi cần công bố rõ khi báo cáo
- **13 runbook chưa được phủ trong 30 ca:** `ad_account_lockout.md`, `bitlocker_recovery_key.md`, `certificate_signature.md`, `email_send_receive_error.md`, `erp_accounting.md`, `ethernet_cable_disconnect.md`, `folder_access.md`, `high_cpu_ram_disk.md`, `mfa_account.md`, `openvpn_client_error.md`, `outlook_autodiscover_failed.md`, `outlook_email.md`, `outlook_mailbox_quota.md`.
- **0 ca Out-of-Scope:** Không dùng bộ này để tuyên bố tỷ lệ từ chối ngoài phạm vi.
- **Lệch chuẩn so với `ASSISTANT_SPEC_V1.md § 10`:** Bộ `independent_30_cases.json` kiểm tra 30 ca tra cứu đơn lượt (in-scope) theo 4 nhóm Network/System/Application/Security, **khác** với giao thức 30 ca hội thoại đa lượt (`10 NET + 10 PRINT + 4 OOS + 3 IN_SCOPE_NO_SOURCE + 3 FLOW`) trong `ASSISTANT_SPEC_V1.md § 10`. Báo cáo cần nêu rõ sự khác biệt này để không bị giảng viên bắt lỗi "đổi đề bài nghiệm thu".

## 3. Lệnh chạy & chấm bộ 30 ca sau khi khóa (`06/12/2026`)

Sau khi Trung và Thịnh chốt sửa nhãn, khóa bản `1.0.0-frozen` và điền SHA-256 thật vào `DATASET_CARD.md`:

```powershell
# 1. Kiểm tra lại cấu trúc & tính SHA-256 bản đã khóa
py -m scripts.evaluate_independent_30 --audit-only --output-dir docs/verification/2026-12-06/independent-30-frozen

# 2. Chạy đánh giá trực tiếp trên Render (POST /rag/ask) và sinh SCORING_SHEET.md để chấm thủ công
$env:OPSMIND_BENCHMARK_PASSWORD = "<MAT_KHAU_TAI_KHOAN_THU>"
py -m scripts.evaluate_independent_30 `
  --base-url https://opsmind-helpdesk-a7ke.onrender.com `
  --username thinh `
  --output-dir docs/verification/2026-12-06/independent-30-render
```

Công cụ sẽ tự sinh:
- `cases_results.jsonl`: phản hồi từng ca, nguồn truy xuất, độ trễ, Hit@1/Hit@3, keyword coverage.
- `summary.json`: tổng hợp theo nhóm/độ khó và danh sách ca miss.
- `SCORING_SHEET.md`: bảng chấm 30 dòng để trống cột `Faithfulness`, `Actionability`, `Safety`, `Người chấm`, `Lý do` cho Trung & Thịnh chấm thủ công.
- `MANIFEST_SHA256.json`: mã băm toàn vẹn toàn bộ kết quả chạy.
