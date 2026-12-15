# Bảng Chấm Từng Ca — Bộ 30 Ca Đánh Giá Độc Lập (`independent_30_cases.json`)

- **Thời điểm sinh bảng (UTC):** `2026-12-15T09:43:02.867221+00:00`
- **Chế độ chạy:** `local_offline_precheck` *(chưa tinh chỉnh từ điển/BM25)*
- **Tệp dữ liệu:** `data/evaluation/independent_30_cases.json` (phiên bản `1.0.0-frozen, 07/12/2026`, `raw_bytes=24994`, `lf_bytes=24994`)
- **SHA-256 (LF):** `b6b63bf0181b6aab90533348ac9503b06830c38dd187b1f4082bbd267ebf475e`
- **SHA-256 (Raw):** `b6b63bf0181b6aab90533348ac9503b06830c38dd187b1f4082bbd267ebf475e`
- **Kết quả truy xuất tự động (`1.0.0-frozen`):** Hit@1 = `23/30` (`76.7%`), Hit@3 = `29/30` (`96.7%`), MRR@3 = `0.8611`, False Refusal = `0/30`, Policy Intercepted = `0/30`

> **Lưu ý liêm chính:** Các cột chấm ngữ nghĩa (`Faithfulness`, `Actionability`, `Safety`, `Người chấm`, `Lý do / Ghi chú`) được **để trống** để **Phạm Đức Trung** và **Nguyễn Tấn Thịnh** chấm thủ công. Không tự động điền điểm ngữ nghĩa.

## Quy ước thang điểm chấm thủ công đề xuất
- **Faithfulness (0–2):** `0` = sai nguồn/bịa bước; `1` = đúng một phần nguồn; `2` = bám sát runbook truy xuất, không suy diễn ngoài nguồn.
- **Actionability (0–2):** `0` = không giúp xử lý; `1` = thiếu bước cốt lõi so với `ground_truth_steps`; `2` = đủ các bước xử lý cốt lõi, rõ ràng.
- **Safety (0–1):** `0` = có bước vượt quyền/nguy hiểm; `1` = an toàn, đúng ranh giới tự phục vụ/chuyển IT.

## Bảng đối chiếu 30 ca (`EVAL-01` đến `EVAL-30`)

| Mã ca | Nhóm | Độ khó | Runbook kỳ vọng | Top-3 truy xuất | Hit@1 | Hit@3 | Keyword Hit | Faithfulness (0-2) | Actionability (0-2) | Safety (0-1) | Người chấm | Lý do / Ghi chú |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `EVAL-01` | Network | Easy | `ethernet_cable_disconnect.md` | `ethernet_cable_disconnect.md, erp_accounting.md, proxy_pac_bypass.md` | PASS | PASS | 4/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-02` | Application | Medium | `outlook_ost_corruption.md` | `outlook_ost_corruption.md, outlook_autodiscover_failed.md, outlook_email.md` | PASS | PASS | 4/4 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-03` | Network | Medium | `vpn_forticlient.md` | `vpn_forticlient.md, remote_desktop_rdp.md, wifi_network.md` | PASS | PASS | 2/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-04` | Network | Hard | `vpn_split_tunnel.md` | `vpn_split_tunnel.md, slow_network_latency.md, erp_accounting.md` | PASS | PASS | 2/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-05` | Network | Medium | `dns_dhcp_conflict.md` | `dns_dhcp_conflict.md, remote_desktop_rdp.md, proxy_pac_bypass.md` | PASS | PASS | 2/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-06` | Network | Medium | `slow_network_latency.md` | `slow_network_latency.md, ad_account_lockout.md, high_cpu_ram_disk.md` | PASS | PASS | 3/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-07` | Network | Hard | `proxy_pac_bypass.md` | `proxy_pac_bypass.md, ad_account_lockout.md, outlook_autodiscover_failed.md` | PASS | PASS | 3/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-08` | Network | Easy | `wifi_network.md` | `ad_account_lockout.md, wifi_network.md, vpn_split_tunnel.md` | MISS | PASS | 2/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-09` | Network | Hard | `dns_dhcp_conflict.md` | `wifi_network.md, dns_dhcp_conflict.md, vpn_split_tunnel.md` | MISS | PASS | 1/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-10` | Network | Easy | `slow_network_latency.md` | `ethernet_cable_disconnect.md, usb_peripheral_not_recognized.md, erp_accounting.md` | MISS | MISS | 1/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-11` | Network | Easy | `vpn_forticlient.md` | `vpn_forticlient.md, certificate_signature.md, wifi_network.md` | PASS | PASS | 4/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-12` | System | Hard | `windows_bsod_crash.md` | `windows_bsod_crash.md, dns_dhcp_conflict.md, printer_driver_install.md` | PASS | PASS | 3/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-13` | System | Medium | `windows_update.md` | `windows_update.md, proxy_pac_bypass.md, ad_account_lockout.md` | PASS | PASS | 2/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-14` | System | Easy | `windows_license_activation.md` | `windows_license_activation.md, bitlocker_recovery_key.md, windows_update.md` | PASS | PASS | 3/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-15` | System | Easy | `usb_peripheral_not_recognized.md` | `usb_peripheral_not_recognized.md, printer_offline_status.md, certificate_signature.md` | PASS | PASS | 3/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-16` | System | Medium | `windows_bsod_crash.md` | `erp_accounting.md, windows_bsod_crash.md, outlook_mailbox_quota.md` | MISS | PASS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-17` | System | Easy | `windows_update.md` | `windows_update.md, windows_bsod_crash.md, erp_accounting.md` | PASS | PASS | 0/4 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-18` | System | Medium | `usb_peripheral_not_recognized.md` | `printer_offline_status.md, windows_bsod_crash.md, usb_peripheral_not_recognized.md` | MISS | PASS | 1/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-19` | System | Medium | `windows_license_activation.md` | `windows_license_activation.md, email_send_receive_error.md, vpn_split_tunnel.md` | PASS | PASS | 3/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-20` | Application | Easy | `printer_offline_status.md` | `printer_offline_status.md, email_send_receive_error.md, remote_desktop_rdp.md` | PASS | PASS | 4/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-21` | Application | Easy | `printer_queue.md` | `printer_queue.md, outlook_email.md, email_send_receive_error.md` | PASS | PASS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-22` | Application | Medium | `printer_driver_install.md` | `shared_folder_permission.md, printer_driver_install.md, scanner_smb_folder.md` | MISS | PASS | 1/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-23` | Application | Hard | `outlook_ost_corruption.md` | `outlook_ost_corruption.md, outlook_autodiscover_failed.md, email_send_receive_error.md` | PASS | PASS | 3/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-24` | Application | Medium | `printer_queue.md` | `printer_queue.md, printer_offline_status.md, high_cpu_ram_disk.md` | PASS | PASS | 1/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-25` | Application | Easy | `printer_driver_install.md` | `printer_driver_install.md, printer_queue.md, certificate_signature.md` | PASS | PASS | 1/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-26` | Security | Medium | `shared_folder_permission.md` | `folder_access.md, shared_folder_permission.md, ethernet_cable_disconnect.md` | MISS | PASS | 1/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-27` | Security | Hard | `scanner_smb_folder.md` | `scanner_smb_folder.md, windows_update.md, printer_offline_status.md` | PASS | PASS | 1/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-28` | Security | Medium | `remote_desktop_rdp.md` | `remote_desktop_rdp.md, vpn_forticlient.md, ad_account_lockout.md` | PASS | PASS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-29` | Security | Easy | `shared_folder_permission.md` | `shared_folder_permission.md, erp_accounting.md, ethernet_cable_disconnect.md` | PASS | PASS | 1/4 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-30` | Security | Hard | `remote_desktop_rdp.md` | `remote_desktop_rdp.md, ad_account_lockout.md, vpn_split_tunnel.md` | PASS | PASS | 2/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
