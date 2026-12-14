# Đối chiếu bản triển khai của lượt Render v2 — bổ sung ngày 14/12/2026

## Kết quả đối chiếu

Lịch sử Render cho thấy bản sửa policy `8084241661cb5e5de4b687c071cf8b4923cc2e83`, deploy ID `dep-dce143gae00c73frq940`, đã Live trước khi lượt `independent-30-render-v2` sinh kết quả. Bản `a6e84fd` đang Live tại thời điểm kiểm tra được triển khai sau thời điểm sinh kết quả; không dùng bản này làm SHA đã đo.

Đây là bằng chứng đối chiếu hồi cứu từ Dashboard, thu thập ngày **14/12/2026**. Ảnh không phải ảnh chụp trong lúc chạy đánh giá ngày 11/12.

## Chuỗi thời gian

Tất cả thời gian bên dưới theo GMT+7 (Việt Nam).

| Mốc | Thời gian ngày 11/12/2026 | Bằng chứng |
|---|---|---|
| Trường `DEPLOYED` của bản sửa policy | 22:09:02 | [Ảnh deploy 8084241](render-deploy-8084241.png), SHA đầy đủ tại liên kết Source trên Dashboard |
| Log `Your service is live` của bản sửa policy | 22:09:49 | Cùng ảnh deploy 8084241 |
| Sinh summary sau khi chạy xong 30 ca | 22:14:07.426851 | [`summary.json`](../../2026-12-11/independent-30-render-v2/summary.json): `generated_at_utc=2026-12-11T15:14:07.426851+00:00` |
| Trường `DEPLOYED` của bản công bố kết quả a6e84fd | 22:15:32 | [Ảnh Live a6e84fd](render-live-a6e84fd.png) |
| Log `Your service is live` của a6e84fd | 22:16:33 | Cùng ảnh Live a6e84fd |

Script [`evaluate_independent_30.py`](https://github.com/thinhsp-203/OpsMind-Helpdesk/blob/8084241661cb5e5de4b687c071cf8b4923cc2e83/scripts/evaluate_independent_30.py) gọi `summarize_results` sau khi `evaluate_remote` trả về. Do đó `generated_at_utc` là mốc sinh tổng hợp sau lượt chạy, không phải giờ bắt đầu hoặc dấu thời gian từng request. Trường `DEPLOYED` của Dashboard được ghi riêng với log báo Live để tránh nhầm thời điểm khởi tạo deploy với lúc dịch vụ sẵn sàng.

## Định danh và ảnh minh chứng

- Dịch vụ: `srv-db4a69h42hec73al2a1g`, URL: <https://opsmind-helpdesk-a7ke.onrender.com>.
- Bản lịch sử phù hợp với thời điểm chạy: SHA `8084241661cb5e5de4b687c071cf8b4923cc2e83`, deploy `dep-dce143gae00c73frq940`. [Mở deploy trên Render](https://dashboard.render.com/web/srv-db4a69h42hec73al2a1g/deploys/dep-dce143gae00c73frq940).
- Bản Live tại lúc thu thập bằng chứng: SHA `a6e84fd8520fb3d4042067003445061fac90c969`, deploy `dep-dce1750ae00c73fs0hqg`. [Mở deploy trên Render](https://dashboard.render.com/web/srv-db4a69h42hec73al2a1g/deploys/dep-dce1750ae00c73fs0hqg).
- [Ảnh danh sách deploy](render-deploy-history.png) ghi chuỗi `b664a10` → `8084241` → `a6e84fd`; không có deploy xen giữa hai bản sau trong danh sách quan sát được.
- [Dữ liệu đối chiếu](deployment.json) lưu SHA đầy đủ, deploy ID, mốc thời gian và mã băm của dữ liệu gốc. Các liên kết Dashboard cần tài khoản có quyền xem; ảnh trong hồ sơ giúp người đọc đối chiếu mà không cần đăng nhập.

![Deploy 8084241: ID, Source, trạng thái thành công và log báo Live](render-deploy-8084241.png)

![Bản Live khi kiểm tra: a6e84fd, ID và thời gian triển khai sau lượt chạy](render-live-a6e84fd.png)

![Lịch sử deploy của dịch vụ OpsMind](render-deploy-history.png)

## Kiểm tra Git và giới hạn kết luận

`git diff --name-only 8084241661cb5e5de4b687c071cf8b4923cc2e83 a6e84fd8520fb3d4042067003445061fac90c969` chỉ liệt kê bảy tệp minh chứng trong `docs/verification/2026-12-11/independent-30-render-v2/`. Hai commit có cùng mã runtime trong kho Git; điều này không chứng minh cấu hình hoặc cơ sở dữ liệu trên Render không thay đổi.

Bằng chứng lịch sử hỗ trợ gắn lượt Render v2 với deploy `8084241`. Hồ sơ gốc chưa lưu dấu thời gian từng request và SHA/deploy ID trước–sau lượt chạy, nên không tuyên bố đã xác thực đương thời từng request thuộc cùng deploy. Không dựng lại các xác nhận còn thiếu từ ảnh chụp hiện tại.

Lần bổ sung này không chạy lại bộ 30 ca, không sửa kết quả, bảng chấm hay manifest lịch sử. Kết quả v2 giữ nguyên: Hit@1 `17/30`, Hit@3 `22/30`, `KB_GROUNDED=22`, `CLARIFY=8`.

## Kiểm tra toàn vẹn phần bổ sung

[`MANIFEST_SHA256.json`](MANIFEST_SHA256.json) chứa SHA-256 và dung lượng byte thực của `README.md`, `deployment.json` và ba ảnh PNG trong thư mục này. Manifest chỉ áp dụng cho phần bổ sung, không thay thế manifest của lượt chạy ngày 11/12.
