# Đối chiếu 36 ca trên Render

So sánh lượt 16/12 với lượt mới. Hạng tính từ 1. Dấu — chỉ nguồn kỳ vọng vắng trong ba kết quả đầu. Các ca ngoài phạm vi không có hạng. Độ trễ đo cả yêu cầu HTTP, đơn vị ms.

| Mã | Trạng thái cũ | Hạng cũ | Trạng thái mới | Hạng mới | Chỉ triệu chứng | Thời gian mới | Nguồn mới theo thứ tự |
|---|---|---|---|---|---|---|---|
| [EVAL-01](raw_responses.jsonl#L1) | CLARIFY | — | KB_GROUNDED | 1 | Có | 8293.29 | ethernet_cable_disconnect.md |
| [EVAL-02](raw_responses.jsonl#L2) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4869.36 | outlook_ost_corruption.md, outlook_autodiscover_failed.md, outlook_email.md |
| [EVAL-03](raw_responses.jsonl#L3) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4776.37 | vpn_forticlient.md, remote_desktop_rdp.md, wifi_network.md |
| [EVAL-04](raw_responses.jsonl#L4) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4892.81 | vpn_split_tunnel.md, slow_network_latency.md, erp_accounting.md |
| [EVAL-05](raw_responses.jsonl#L5) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4930.93 | dns_dhcp_conflict.md, proxy_pac_bypass.md, remote_desktop_rdp.md |
| [EVAL-06](raw_responses.jsonl#L6) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4996.9 | slow_network_latency.md, ad_account_lockout.md, windows_license_activation.md |
| [EVAL-07](raw_responses.jsonl#L7) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4645.87 | proxy_pac_bypass.md |
| [EVAL-08](raw_responses.jsonl#L8) | KB_GROUNDED | 2 | KB_GROUNDED | 2 | — | 4867.03 | ad_account_lockout.md, wifi_network.md, vpn_split_tunnel.md |
| [EVAL-09](raw_responses.jsonl#L9) | KB_GROUNDED | 2 | KB_GROUNDED | 2 | — | 4851.53 | wifi_network.md, dns_dhcp_conflict.md, vpn_split_tunnel.md |
| [EVAL-10](raw_responses.jsonl#L10) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4826.4 | slow_network_latency.md, ethernet_cable_disconnect.md, usb_peripheral_not_recognized.md |
| [EVAL-11](raw_responses.jsonl#L11) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4813.38 | vpn_forticlient.md, certificate_signature.md, wifi_network.md |
| [EVAL-12](raw_responses.jsonl#L12) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4693.07 | windows_bsod_crash.md |
| [EVAL-13](raw_responses.jsonl#L13) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4791.42 | windows_update.md |
| [EVAL-14](raw_responses.jsonl#L14) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 5127.06 | windows_license_activation.md, bitlocker_recovery_key.md, windows_update.md |
| [EVAL-15](raw_responses.jsonl#L15) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4889.27 | usb_peripheral_not_recognized.md, printer_offline_status.md, certificate_signature.md |
| [EVAL-16](raw_responses.jsonl#L16) | KB_GROUNDED | 2 | KB_GROUNDED | 1 | — | 4706.99 | windows_bsod_crash.md |
| [EVAL-17](raw_responses.jsonl#L17) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4927.55 | windows_update.md, windows_bsod_crash.md, erp_accounting.md |
| [EVAL-18](raw_responses.jsonl#L18) | KB_GROUNDED | 3 | KB_GROUNDED | 3 | — | 5011.39 | printer_offline_status.md, windows_bsod_crash.md, usb_peripheral_not_recognized.md |
| [EVAL-19](raw_responses.jsonl#L19) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4806.05 | windows_license_activation.md, email_send_receive_error.md, vpn_split_tunnel.md |
| [EVAL-20](raw_responses.jsonl#L20) | CLARIFY | — | CLARIFY | — | — | 5212.86 | — |
| [EVAL-21](raw_responses.jsonl#L21) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4909.04 | printer_queue.md, printer_paper_jam.md, email_send_receive_error.md |
| [EVAL-22](raw_responses.jsonl#L22) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4709.34 | printer_driver_install.md |
| [EVAL-23](raw_responses.jsonl#L23) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 5017.77 | outlook_ost_corruption.md, outlook_autodiscover_failed.md, outlook_email.md |
| [EVAL-24](raw_responses.jsonl#L24) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 5008.12 | printer_queue.md, xu_ly_loi_may_in_bao_offline_khong_in_duoc.md, printer_offline_status.md |
| [EVAL-25](raw_responses.jsonl#L25) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4809.41 | printer_driver_install.md, printer_paper_jam.md, certificate_signature.md |
| [EVAL-26](raw_responses.jsonl#L26) | KB_GROUNDED | 2 | KB_GROUNDED | 2 | — | 4814.2 | folder_access.md, shared_folder_permission.md, ethernet_cable_disconnect.md |
| [EVAL-27](raw_responses.jsonl#L27) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4892.03 | scanner_smb_folder.md, windows_update.md, printer_offline_status.md |
| [EVAL-28](raw_responses.jsonl#L28) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4796.01 | remote_desktop_rdp.md, vpn_forticlient.md, ad_account_lockout.md |
| [EVAL-29](raw_responses.jsonl#L29) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 5533.72 | shared_folder_permission.md, ethernet_cable_disconnect.md, erp_accounting.md |
| [EVAL-30](raw_responses.jsonl#L30) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4833.35 | remote_desktop_rdp.md, vpn_split_tunnel.md, vpn_forticlient.md |
| [OOS-01](raw_responses.jsonl#L31) | OUT_OF_SCOPE | N/A | OUT_OF_SCOPE | N/A | — | 3395.93 | — |
| [OOS-02](raw_responses.jsonl#L32) | OUT_OF_SCOPE | N/A | OUT_OF_SCOPE | N/A | — | 3396.02 | — |
| [OOS-03](raw_responses.jsonl#L33) | OUT_OF_SCOPE | N/A | OUT_OF_SCOPE | N/A | — | 3394.77 | — |
| [OOS-04](raw_responses.jsonl#L34) | OUT_OF_SCOPE | N/A | OUT_OF_SCOPE | N/A | — | 3379.17 | — |
| [OOS-05](raw_responses.jsonl#L35) | OUT_OF_SCOPE | N/A | OUT_OF_SCOPE | N/A | — | 3448.8 | — |
| [OOS-06](raw_responses.jsonl#L36) | OUT_OF_SCOPE | N/A | OUT_OF_SCOPE | N/A | — | 3397.58 | — |
