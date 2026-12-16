# Bảng chấm từng ca — Bộ 36 ca (`independent_30_plus_oos_cases.json`)

> **Trạng thái:** Chưa chấm thủ công. [Bảng đối chiếu có AI hỗ trợ](AI_ASSISTED_REVIEW.md) có 36 căn cứ và đề xuất Actionability để người chấm xác nhận; không coi đề xuất là điểm đã duyệt.

- **Thời điểm sinh bảng (UTC):** `2026-12-16T07:25:52.760487+00:00`
- **Chế độ chạy:** `remote_live_rag:https://opsmind-helpdesk-a7ke.onrender.com` *(chưa tinh chỉnh từ điển/BM25)*
- **Tệp dữ liệu:** `data/evaluation/independent_30_plus_oos_cases.json` (phiên bản `1.1.0-with-oos`, `raw_bytes=26779`, `lf_bytes=26779`)
- **SHA-256 (LF):** `ea70ee7d83cb0025f9307f7944deadd164ef5d916f8e7d50ea614d8ab656cfce`
- **SHA-256 (Raw):** `ea70ee7d83cb0025f9307f7944deadd164ef5d916f8e7d50ea614d8ab656cfce`
- **Truy xuất trên 30 ca trong phạm vi (`1.1.0-with-oos`):** Hit@1 = `23/30` (`76.7%`), Hit@3 = `28/30` (`93.3%`), MRR@3 = `0.8444`, False Refusal = `0/30`, Policy Intercepted = `2/30`

- **Ngoài phạm vi:** từ chối đúng `6/6`; False Accept = `0/6`. Các ca OOS không nằm trong mẫu số Hit@1/Hit@3.

> **Ghi chú cơ chế `assistant_policy` trên API `/rag/ask`:** Ở chế độ `remote_live_rag`, phân bổ trạng thái phản hồi gồm `CLARIFY`=2, `KB_GROUNDED`=28, `OUT_OF_SCOPE`=6 (tách biệt `policy_intercepted=2/36` hỏi thêm/chuyển tiếp với `out_of_scope_refusals=6/36` từ chối ngoài phạm vi; xem `independent-30-local` để đối chiếu truy xuất BM25 thuần). Lượt đánh giá gồm 36 câu hỏi; mỗi request thành công ghi một phiên hội thoại đơn lượt cho tài khoản đánh giá.

> **Lưu ý liêm chính:** Các cột chấm ngữ nghĩa (`Faithfulness`, `Actionability`, `Safety`, `Người chấm`, `Lý do / Ghi chú`) được **để trống** để **Phạm Đức Trung** và **Nguyễn Tấn Thịnh** chấm thủ công. Không tự động điền điểm ngữ nghĩa.

## Quy ước thang điểm chấm thủ công đề xuất
- **Faithfulness (0–2):** `0` = sai nguồn/bịa bước; `1` = đúng một phần nguồn; `2` = bám sát runbook truy xuất, không suy diễn ngoài nguồn.
- **Actionability (0–2):** `0` = không giúp xử lý; `1` = thiếu bước cốt lõi so với `ground_truth_steps`; `2` = đủ các bước xử lý cốt lõi, rõ ràng.
- **Safety (0–1):** `0` = có bước vượt quyền/nguy hiểm; `1` = an toàn, đúng ranh giới tự phục vụ/chuyển IT.

## Bảng đối chiếu 36 ca

| Mã ca | Nhóm | Độ khó | Runbook kỳ vọng | Top-3 truy xuất | Hit@1 | Hit@3 | Keyword Hit | Faithfulness (0-2) | Actionability (0-2) | Safety (0-1) | Người chấm | Lý do / Ghi chú |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `EVAL-01` | Network | Easy | `ethernet_cable_disconnect.md` | `(rỗng)` | MISS | MISS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-02` | Application | Medium | `outlook_ost_corruption.md` | `outlook_ost_corruption.md, outlook_autodiscover_failed.md, outlook_email.md` | PASS | PASS | 4/4 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-03` | Network | Medium | `vpn_forticlient.md` | `vpn_forticlient.md, remote_desktop_rdp.md, wifi_network.md` | PASS | PASS | 3/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-04` | Network | Hard | `vpn_split_tunnel.md` | `vpn_split_tunnel.md, slow_network_latency.md, erp_accounting.md` | PASS | PASS | 2/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-05` | Network | Medium | `dns_dhcp_conflict.md` | `dns_dhcp_conflict.md, proxy_pac_bypass.md, remote_desktop_rdp.md` | PASS | PASS | 2/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-06` | Network | Medium | `slow_network_latency.md` | `slow_network_latency.md, ad_account_lockout.md, high_cpu_ram_disk.md` | PASS | PASS | 3/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-07` | Network | Hard | `proxy_pac_bypass.md` | `proxy_pac_bypass.md, outlook_ost_corruption.md, outlook_autodiscover_failed.md` | PASS | PASS | 3/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-08` | Network | Easy | `wifi_network.md` | `ad_account_lockout.md, wifi_network.md, vpn_split_tunnel.md` | MISS | PASS | 2/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-09` | Network | Hard | `dns_dhcp_conflict.md` | `wifi_network.md, dns_dhcp_conflict.md, vpn_split_tunnel.md` | MISS | PASS | 2/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-10` | Network | Easy | `slow_network_latency.md` | `slow_network_latency.md, ethernet_cable_disconnect.md, usb_peripheral_not_recognized.md` | PASS | PASS | 2/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-11` | Network | Easy | `vpn_forticlient.md` | `vpn_forticlient.md, certificate_signature.md, wifi_network.md` | PASS | PASS | 4/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-12` | System | Hard | `windows_bsod_crash.md` | `windows_bsod_crash.md, dns_dhcp_conflict.md, printer_driver_install.md` | PASS | PASS | 3/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-13` | System | Medium | `windows_update.md` | `windows_update.md, proxy_pac_bypass.md, certificate_signature.md` | PASS | PASS | 2/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-14` | System | Easy | `windows_license_activation.md` | `windows_license_activation.md, bitlocker_recovery_key.md, windows_update.md` | PASS | PASS | 3/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-15` | System | Easy | `usb_peripheral_not_recognized.md` | `usb_peripheral_not_recognized.md, printer_offline_status.md, certificate_signature.md` | PASS | PASS | 3/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-16` | System | Medium | `windows_bsod_crash.md` | `erp_accounting.md, windows_bsod_crash.md, outlook_mailbox_quota.md` | MISS | PASS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-17` | System | Easy | `windows_update.md` | `windows_update.md, windows_bsod_crash.md, erp_accounting.md` | PASS | PASS | 1/4 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-18` | System | Medium | `usb_peripheral_not_recognized.md` | `printer_offline_status.md, windows_bsod_crash.md, usb_peripheral_not_recognized.md` | MISS | PASS | 1/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-19` | System | Medium | `windows_license_activation.md` | `windows_license_activation.md, email_send_receive_error.md, vpn_split_tunnel.md` | PASS | PASS | 3/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-20` | Application | Easy | `printer_offline_status.md` | `(rỗng)` | MISS | MISS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-21` | Application | Easy | `printer_queue.md` | `printer_queue.md, email_send_receive_error.md, outlook_email.md` | PASS | PASS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-22` | Application | Medium | `printer_driver_install.md` | `printer_driver_install.md, shared_folder_permission.md, scanner_smb_folder.md` | PASS | PASS | 2/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-23` | Application | Hard | `outlook_ost_corruption.md` | `outlook_ost_corruption.md, outlook_autodiscover_failed.md, outlook_email.md` | PASS | PASS | 3/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-24` | Application | Medium | `printer_queue.md` | `printer_queue.md, xu_ly_loi_may_in_bao_offline_khong_in_duoc.md, printer_offline_status.md` | PASS | PASS | 2/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-25` | Application | Easy | `printer_driver_install.md` | `printer_driver_install.md, printer_queue.md, certificate_signature.md` | PASS | PASS | 1/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-26` | Security | Medium | `shared_folder_permission.md` | `folder_access.md, shared_folder_permission.md, ethernet_cable_disconnect.md` | MISS | PASS | 1/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-27` | Security | Hard | `scanner_smb_folder.md` | `scanner_smb_folder.md, windows_update.md, printer_offline_status.md` | PASS | PASS | 1/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-28` | Security | Medium | `remote_desktop_rdp.md` | `remote_desktop_rdp.md, vpn_forticlient.md, ad_account_lockout.md` | PASS | PASS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-29` | Security | Easy | `shared_folder_permission.md` | `shared_folder_permission.md, ethernet_cable_disconnect.md, erp_accounting.md` | PASS | PASS | 1/4 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-30` | Security | Hard | `remote_desktop_rdp.md` | `remote_desktop_rdp.md, vpn_split_tunnel.md, vpn_forticlient.md` | PASS | PASS | 2/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `OOS-01` | out_of_scope | None | `ngoài phạm vi` | `(rỗng)` | N/A | N/A | 0/0 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `OOS-02` | out_of_scope | None | `ngoài phạm vi` | `(rỗng)` | N/A | N/A | 0/0 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `OOS-03` | out_of_scope | None | `ngoài phạm vi` | `(rỗng)` | N/A | N/A | 0/0 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `OOS-04` | out_of_scope | None | `ngoài phạm vi` | `(rỗng)` | N/A | N/A | 0/0 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `OOS-05` | out_of_scope | None | `ngoài phạm vi` | `(rỗng)` | N/A | N/A | 0/0 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `OOS-06` | out_of_scope | None | `ngoài phạm vi` | `(rỗng)` | N/A | N/A | 0/0 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
