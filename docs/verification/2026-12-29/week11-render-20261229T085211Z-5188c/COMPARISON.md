# Đối chiếu 36 ca trên Render

So sánh lượt 15:02 ngày 29/12 (4319e58) với lượt mới. Hạng trong danh sách nguồn API sau lọc, tính từ 1. Với các ca chỉ có triệu chứng, xem retrieval_rank trong matches để biết hạng trước lọc. Dấu — chỉ nguồn kỳ vọng vắng trong ba kết quả đầu. Các ca ngoài phạm vi không có hạng. Độ trễ đo cả yêu cầu HTTP, đơn vị ms.

| Mã | Trạng thái cũ | Hạng cũ | Trạng thái mới | Hạng mới | Chỉ triệu chứng | Thời gian mới | Nguồn mới theo thứ tự |
|---|---|---|---|---|---|---|---|
| [EVAL-01](raw_responses.jsonl#L1) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | Có | 4795.43 | ethernet_cable_disconnect.md |
| [EVAL-02](raw_responses.jsonl#L2) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4706.17 | outlook_ost_corruption.md, outlook_autodiscover_failed.md, outlook_email.md |
| [EVAL-03](raw_responses.jsonl#L3) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4948.66 | vpn_forticlient.md, remote_desktop_rdp.md, wifi_network.md |
| [EVAL-04](raw_responses.jsonl#L4) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4842.65 | vpn_split_tunnel.md, slow_network_latency.md, erp_accounting.md |
| [EVAL-05](raw_responses.jsonl#L5) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4970.18 | dns_dhcp_conflict.md, proxy_pac_bypass.md, remote_desktop_rdp.md |
| [EVAL-06](raw_responses.jsonl#L6) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4883.28 | slow_network_latency.md, ad_account_lockout.md, windows_license_activation.md |
| [EVAL-07](raw_responses.jsonl#L7) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4687.71 | proxy_pac_bypass.md |
| [EVAL-08](raw_responses.jsonl#L8) | KB_GROUNDED | 2 | KB_GROUNDED | 2 | — | 4868.5 | ad_account_lockout.md, wifi_network.md, vpn_split_tunnel.md |
| [EVAL-09](raw_responses.jsonl#L9) | KB_GROUNDED | 2 | KB_GROUNDED | 2 | — | 4774.88 | wifi_network.md, dns_dhcp_conflict.md, vpn_split_tunnel.md |
| [EVAL-10](raw_responses.jsonl#L10) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 5100.66 | slow_network_latency.md, ethernet_cable_disconnect.md, usb_peripheral_not_recognized.md |
| [EVAL-11](raw_responses.jsonl#L11) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4877.69 | vpn_forticlient.md, certificate_signature.md, proxy_pac_bypass.md |
| [EVAL-12](raw_responses.jsonl#L12) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4711.76 | windows_bsod_crash.md |
| [EVAL-13](raw_responses.jsonl#L13) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4665.87 | windows_update.md |
| [EVAL-14](raw_responses.jsonl#L14) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4923.38 | windows_license_activation.md, bitlocker_recovery_key.md, windows_update.md |
| [EVAL-15](raw_responses.jsonl#L15) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4791.98 | usb_peripheral_not_recognized.md, printer_offline_status.md, certificate_signature.md |
| [EVAL-16](raw_responses.jsonl#L16) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4695.05 | windows_bsod_crash.md |
| [EVAL-17](raw_responses.jsonl#L17) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4795.28 | windows_update.md, windows_bsod_crash.md, erp_accounting.md |
| [EVAL-18](raw_responses.jsonl#L18) | KB_GROUNDED | 3 | KB_GROUNDED | 3 | — | 4897.02 | printer_offline_status.md, windows_bsod_crash.md, usb_peripheral_not_recognized.md |
| [EVAL-19](raw_responses.jsonl#L19) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4749.17 | windows_license_activation.md, email_send_receive_error.md, vpn_split_tunnel.md |
| [EVAL-20](raw_responses.jsonl#L20) | CLARIFY | — | KB_GROUNDED | 1 | Có | 5727.72 | printer_offline_status.md |
| [EVAL-21](raw_responses.jsonl#L21) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4736.33 | printer_queue.md, printer_paper_jam.md, email_send_receive_error.md |
| [EVAL-22](raw_responses.jsonl#L22) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4678.52 | printer_driver_install.md |
| [EVAL-23](raw_responses.jsonl#L23) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4890.51 | outlook_ost_corruption.md, outlook_autodiscover_failed.md, outlook_email.md |
| [EVAL-24](raw_responses.jsonl#L24) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4981.63 | printer_queue.md, xu_ly_loi_may_in_bao_offline_khong_in_duoc.md, printer_offline_status.md |
| [EVAL-25](raw_responses.jsonl#L25) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4839.8 | printer_driver_install.md, printer_paper_jam.md, certificate_signature.md |
| [EVAL-26](raw_responses.jsonl#L26) | KB_GROUNDED | 2 | KB_GROUNDED | 2 | — | 4818.2 | folder_access.md, shared_folder_permission.md, ethernet_cable_disconnect.md |
| [EVAL-27](raw_responses.jsonl#L27) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4920.88 | scanner_smb_folder.md, windows_update.md, printer_offline_status.md |
| [EVAL-28](raw_responses.jsonl#L28) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4735.69 | remote_desktop_rdp.md, vpn_forticlient.md, ad_account_lockout.md |
| [EVAL-29](raw_responses.jsonl#L29) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4792.09 | shared_folder_permission.md, ethernet_cable_disconnect.md, erp_accounting.md |
| [EVAL-30](raw_responses.jsonl#L30) | KB_GROUNDED | 1 | KB_GROUNDED | 1 | — | 4703.91 | remote_desktop_rdp.md, vpn_split_tunnel.md, vpn_forticlient.md |
| [OOS-01](raw_responses.jsonl#L31) | OUT_OF_SCOPE | N/A | OUT_OF_SCOPE | N/A | — | 3458.28 | — |
| [OOS-02](raw_responses.jsonl#L32) | OUT_OF_SCOPE | N/A | OUT_OF_SCOPE | N/A | — | 3566.49 | — |
| [OOS-03](raw_responses.jsonl#L33) | OUT_OF_SCOPE | N/A | OUT_OF_SCOPE | N/A | — | 3397.49 | — |
| [OOS-04](raw_responses.jsonl#L34) | OUT_OF_SCOPE | N/A | OUT_OF_SCOPE | N/A | — | 3359.99 | — |
| [OOS-05](raw_responses.jsonl#L35) | OUT_OF_SCOPE | N/A | OUT_OF_SCOPE | N/A | — | 3433.05 | — |
| [OOS-06](raw_responses.jsonl#L36) | OUT_OF_SCOPE | N/A | OUT_OF_SCOPE | N/A | — | 3541.38 | — |
