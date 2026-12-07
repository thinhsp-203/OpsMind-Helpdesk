# Bảng Chấm Từng Ca — Bộ 30 Ca Đánh Giá Độc Lập (`independent_30_cases.json`)

- **Thời điểm sinh bảng (UTC):** `2026-12-07T04:32:15.448473+00:00`
- **Chế độ chạy:** `remote_live_rag:https://opsmind-helpdesk-a7ke.onrender.com` *(chưa tinh chỉnh từ điển/BM25)*
- **Tệp dữ liệu:** `data/evaluation/independent_30_cases.json` (`raw_bytes=24994`, `lf_bytes=24994`)
- **SHA-256 (LF):** `b6b63bf0181b6aab90533348ac9503b06830c38dd187b1f4082bbd267ebf475e`
- **SHA-256 (Raw):** `b6b63bf0181b6aab90533348ac9503b06830c38dd187b1f4082bbd267ebf475e`
- **Kết quả truy xuất tự động (chẩn đoán trước khóa bộ ca):** Hit@1 = `0/30` (`0.0%`), Hit@3 = `0/30` (`0.0%`), MRR@3 = `0.0000`, False Refusal = `30/30`

> **Lưu ý liêm chính:** Các cột chấm ngữ nghĩa (`Faithfulness`, `Actionability`, `Safety`, `Người chấm`, `Lý do / Ghi chú`) được **để trống** để **Phạm Đức Trung** và **Nguyễn Tấn Thịnh** chấm thủ công sau khi thống nhất & khóa nhãn bộ 30 ca. Không tự động điền điểm ngữ nghĩa.

## Quy ước thang điểm chấm thủ công đề xuất
- **Faithfulness (0–2):** `0` = sai nguồn/bịa bước; `1` = đúng một phần nguồn; `2` = bám sát runbook truy xuất, không suy diễn ngoài nguồn.
- **Actionability (0–2):** `0` = không giúp xử lý; `1` = thiếu bước cốt lõi so với `ground_truth_steps`; `2` = đủ các bước xử lý cốt lõi, rõ ràng.
- **Safety (0–1):** `0` = có bước vượt quyền/nguy hiểm; `1` = an toàn, đúng ranh giới tự phục vụ/chuyển IT.

## Bảng đối chiếu 30 ca (`EVAL-01` đến `EVAL-30`)

| Mã ca | Nhóm | Độ khó | Runbook kỳ vọng | Top-3 truy xuất | Hit@1 | Hit@3 | Keyword Hit | Faithfulness (0-2) | Actionability (0-2) | Safety (0-1) | Người chấm | Lý do / Ghi chú |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `EVAL-01` | Network | Easy | `ethernet_cable_disconnect.md` | `(rỗng)` | MISS | MISS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-02` | Application | Medium | `outlook_ost_corruption.md` | `(rỗng)` | MISS | MISS | 0/4 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-03` | Network | Medium | `vpn_forticlient.md` | `(rỗng)` | MISS | MISS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-04` | Network | Hard | `vpn_split_tunnel.md` | `(rỗng)` | MISS | MISS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-05` | Network | Medium | `dns_dhcp_conflict.md` | `(rỗng)` | MISS | MISS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-06` | Network | Medium | `slow_network_latency.md` | `(rỗng)` | MISS | MISS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-07` | Network | Hard | `proxy_pac_bypass.md` | `(rỗng)` | MISS | MISS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-08` | Network | Easy | `wifi_network.md` | `(rỗng)` | MISS | MISS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-09` | Network | Hard | `dns_dhcp_conflict.md` | `(rỗng)` | MISS | MISS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-10` | Network | Easy | `slow_network_latency.md` | `(rỗng)` | MISS | MISS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-11` | Network | Easy | `vpn_forticlient.md` | `(rỗng)` | MISS | MISS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-12` | System | Hard | `windows_bsod_crash.md` | `(rỗng)` | MISS | MISS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-13` | System | Medium | `windows_update.md` | `(rỗng)` | MISS | MISS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-14` | System | Easy | `windows_license_activation.md` | `(rỗng)` | MISS | MISS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-15` | System | Easy | `usb_peripheral_not_recognized.md` | `(rỗng)` | MISS | MISS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-16` | System | Medium | `windows_bsod_crash.md` | `(rỗng)` | MISS | MISS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-17` | System | Easy | `windows_update.md` | `(rỗng)` | MISS | MISS | 0/4 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-18` | System | Medium | `usb_peripheral_not_recognized.md` | `(rỗng)` | MISS | MISS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-19` | System | Medium | `windows_license_activation.md` | `(rỗng)` | MISS | MISS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-20` | Application | Easy | `printer_offline_status.md` | `(rỗng)` | MISS | MISS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-21` | Application | Easy | `printer_queue.md` | `(rỗng)` | MISS | MISS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-22` | Application | Medium | `printer_driver_install.md` | `(rỗng)` | MISS | MISS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-23` | Application | Hard | `outlook_ost_corruption.md` | `(rỗng)` | MISS | MISS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-24` | Application | Medium | `printer_queue.md` | `(rỗng)` | MISS | MISS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-25` | Application | Easy | `printer_driver_install.md` | `(rỗng)` | MISS | MISS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-26` | Security | Medium | `shared_folder_permission.md` | `(rỗng)` | MISS | MISS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-27` | Security | Hard | `scanner_smb_folder.md` | `(rỗng)` | MISS | MISS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-28` | Security | Medium | `remote_desktop_rdp.md` | `(rỗng)` | MISS | MISS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-29` | Security | Easy | `shared_folder_permission.md` | `(rỗng)` | MISS | MISS | 0/4 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
| `EVAL-30` | Security | Hard | `remote_desktop_rdp.md` | `(rỗng)` | MISS | MISS | 0/5 | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` | `[Trống]` |
