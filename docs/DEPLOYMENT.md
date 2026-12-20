# Cài đặt và chạy prototype

Tài liệu này hướng dẫn chạy demo trên máy cá nhân. Cấu hình trong repository chưa phải hướng dẫn triển khai production; không mở trực tiếp dịch vụ ra Internet.

## Chạy local trên Windows

Yêu cầu Python 3.11 trở lên. Từ thư mục gốc repository:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py -m uvicorn app.main:app --reload
```

Mở `http://127.0.0.1:8000`; health check tại `/health` và OpenAPI UI tại `/docs`. Lưu ý: Trong mã nguồn `app/config.py`, `DEMO_MODE` mặc định là `false` để đảm bảo an toàn. Khi muốn chạy chế độ demo trên máy cá nhân, hãy gán `$env:DEMO_MODE = "true"`. Khi `DEMO_MODE=true`, trên DB mới ứng dụng sẽ tạo ba tài khoản demo `user/user`, `agent/agent`, `admin/admin`. Chỉ dùng dữ liệu giả.

Nếu muốn đặt secret cố định trong phiên PowerShell local:

```powershell
$env:SECRET_KEY = (py -c "import secrets; print(secrets.token_urlsafe(48))")
```

Secret demo ngẫu nhiên mới được tạo khi mỗi lần khởi động nếu biến này không đặt; phiên JWT cũ có thể mất hiệu lực sau restart.

## Chạy bằng Docker Compose

Build context loại `.env`, `.env.*` ở mọi cấp (kể cả `.env.example`), SQLite trong `data`, attachment, thư mục `runtime` và log. Truyền cấu hình khi chạy qua môi trường/Compose; không sao chép secret vào source hoặc thêm vào Dockerfile. `.gitignore` không thay thế `.dockerignore`. Nội dung KB mặc định và `data/rag_dictionary.json` vẫn cần trong image.

Kiểm chứng chính sách bằng Docker BuildKit với dữ liệu giả: `python -m pytest tests/test_docker_context.py -q -rs`. Test build một image `FROM scratch`, xuất filesystem rồi kiểm tra tệp bị loại và tài nguyên cần giữ; không khởi động ứng dụng hoặc đọc `.env` thật. Test tự bỏ qua khi không có Docker CLI; khi có CLI nhưng daemon/build lỗi thì test thất bại.

Yêu cầu Docker Engine/Desktop và Docker Compose:

```powershell
docker compose up --build -d
docker compose logs -f helpdesk
```

Mở `http://127.0.0.1:8000`. Compose chạy PostgreSQL 16 cho ứng dụng và chỉ bind web/API vào loopback. Hai named volume lưu PostgreSQL (`postgres-data`) và tệp runtime/attachment (`helpdesk-runtime`); nội dung KB nằm trong database. `docker compose down` giữ dữ liệu; không chạy `docker compose down -v` nếu muốn giữ các volume.

Trong `app/config.py`, `DEMO_MODE` có giá trị `false`; riêng `docker-compose.yml` ghi đè cục bộ `DEMO_MODE=${DEMO_MODE:-true}` (cùng `PUBLIC_BASE_URL=${PUBLIC_BASE_URL:-}` và Mailpit SMTP cổng `1025`, `SMTP_USE_TLS=false`) để stack dev/demo local khởi động được khi chưa có tệp `.env`, và mật khẩu PostgreSQL fallback chỉ dành cho demo local. Với mọi môi trường non-demo hoặc máy chia sẻ, phải đặt tường minh `DEMO_MODE=false` cùng `SECRET_KEY` mạnh, `POSTGRES_PASSWORD` mạnh, `PUBLIC_BASE_URL=https://...`, nhà cung cấp email có TLS và bootstrap admin theo phần bên dưới. Non-demo thiếu `SECRET_KEY` hoặc cấu hình email/HTTPS không hợp lệ sẽ dừng khởi động. Có thể đặt `DATABASE_URL` để ứng dụng kết nối PostgreSQL bên ngoài; giá trị URI cần URL-encode thông tin đăng nhập có ký tự đặc biệt. Compose vẫn khởi động service PostgreSQL cục bộ.

Đối với **database mới** ở chế độ non-demo, đặt `DEMO_MODE=false`, secret riêng, username Admin bootstrap và mật khẩu duy nhất ít nhất 12 ký tự:

```powershell
$env:DEMO_MODE = "false"
$env:SECRET_KEY = (py -c "import secrets; print(secrets.token_urlsafe(48))")
$env:INITIAL_ADMIN_USERNAME = "itadmin"
$securePassword = Read-Host "Initial Admin password (12+ characters)" -AsSecureString
$env:INITIAL_ADMIN_PASSWORD = [System.Net.NetworkCredential]::new("", $securePassword).Password
docker compose up --build -d
```

Nhập mật khẩu riêng tại prompt; không lưu secret vào Git hoặc gõ mật khẩu rõ vào lệnh trong shell dùng chung. Ứng dụng từ chối khởi động non-demo nếu DB còn hash mật khẩu demo mặc định; không đổi mode trên DB demo rồi kỳ vọng tự chuyển đổi. Hệ thống hỗ trợ tự đổi mật khẩu (`POST /auth/change-password`), quên/đặt lại mật khẩu qua liên kết Email (`POST /auth/forgot-password`, `POST /auth/reset-password`) và Admin đặt lại mật khẩu kèm cờ `force_password_change`.

## Cấu hình

| Biến | Mặc định | Ghi chú |
|---|---|---|
| `DEMO_MODE` | `false` | Mặc định trong code là `false` để an toàn. Cần gán tường minh `true` khi chạy demo local để tự tạo tài khoản mẫu trên DB mới rỗng. |
| `ALLOW_DEMO_CREDENTIALS` | `false` | CỜ NGOẠI LỆ THỬ NGHIỆM: Chỉ cho phép tài khoản demo khi chuyển đổi hoặc kiểm thử local ở chế độ non-demo; tuyệt đối tắt (`false`) trên production. |
| `SECRET_KEY` | Sinh ngẫu nhiên khi demo; bắt buộc non-demo | Đặt secret mạnh, ổn định và quản lý ngoài source control nếu muốn phiên JWT còn hiệu lực qua restart. |
| `DATABASE_URL` | Rỗng | PostgreSQL connection URI; khi rỗng, ứng dụng dùng SQLite tại `HELPDESK_DB_PATH`. Compose mặc định trỏ tới service PostgreSQL `postgres`. |
| `POSTGRES_PASSWORD` | Mật khẩu demo trong Compose | Mật khẩu service PostgreSQL của Compose; bắt buộc thay trước khi dùng ngoài máy demo. |
| `HELPDESK_DB_PATH` | `data/helpdesk.sqlite3` | Đường dẫn SQLite khi không cấu hình `DATABASE_URL`. |
| `HELPDESK_STORAGE_PATH` | `data` | Thư mục lưu attachment; Compose đặt trong named volume runtime. |
| `INITIAL_ADMIN_USERNAME` | Rỗng | Dùng bootstrap Admin khi tạo DB non-demo rỗng. |
| `INITIAL_ADMIN_PASSWORD` | Rỗng | Bootstrap password tối thiểu 12 ký tự và không trùng username. |
| `TOKEN_EXPIRE_MINUTES` | `60` | Thời hạn JWT; phải là số nguyên dương. |

PostgreSQL được khởi tạo lặp lại an toàn cho schema của prototype. Không có công cụ chuyển dữ liệu SQLite cũ sang PostgreSQL hoặc migration tổng quát cho cơ sở dữ liệu PostgreSQL production sẵn có; sao lưu/export và lên kế hoạch migration riêng trước khi chuyển backend. PostgreSQL volume, attachment và Knowledge Base là ba đơn vị persistence riêng, nên cần sao lưu nhất quán cả database **và** hai file volume. Repository chưa có chức năng backup/restore.

## Kiểm tra và chẩn đoán

```powershell
py -m ruff check app tests scripts
node --check app/static/app.js
node --check app/static/i18n.js
node tests/test_i18n.js
py -m compileall -q app tests scripts
py -m pytest --cov=app --cov-report=term-missing
py -m scripts.evaluate_rag
```

- `GET /health` trả lỗi khi database backend không sẵn sàng; xem log server/container và xác minh `DATABASE_URL`, kết nối PostgreSQL hoặc quyền ghi SQLite.
- Nếu thiếu module, xác nhận virtual environment đang hoạt động rồi cài `requirements.txt`.
- Nếu user bootstrap không xuất hiện, kiểm tra DB path thực tế, trạng thái `DEMO_MODE` và log khởi động; seed chỉ tạo tài khoản khi bảng user rỗng.
- Nếu retrieval không thấy tài liệu vừa nạp, xác nhận tệp Markdown hợp lệ; thử thao tác re-index của Admin.

## Giới hạn vận hành

SQLite và file storage cục bộ chỉ dành cho development/demo đơn máy. Compose cung cấp PostgreSQL persistent, nhưng cấu hình hiện tại vẫn là demo: chưa cấu hình HTTPS/reverse proxy, rate limiting, email/WebSocket notifications, task queue, object storage, malware scan, backup tự động, monitoring, HA, thử tải hoặc quy trình nâng cấp production. Không đưa dữ liệu ticket/người dùng thật vào môi trường này.


## AUD-09 — Render: attachment trên persistent disk

`render.yaml` hiện là cấu hình đề xuất **trả phí**: `starter`, một instance,
disk `opsmind-runtime` 1 GB mount tại `/app/runtime`, và
`HELPDESK_STORAGE_PATH=/app/runtime`. Attachment đi vào
`/app/runtime/attachments`; metadata vẫn dùng Neon qua `DATABASE_URL`.
`HELPDESK_DB_PATH` trên disk chỉ là đường SQLite dự phòng, không tự migration
Neon/SQLite. Phải kiểm tra DATABASE_URL trước triển khai.

Render mặc định dùng filesystem tạm; chỉ dữ liệu dưới mount path được giữ.
Disk cần dịch vụ trả phí, giới hạn một instance và làm deploy có gián đoạn.
Xem [Render disks](https://render.com/docs/disks) và
[Blueprint reference](https://render.com/docs/blueprint-spec).
Thay đổi repository chưa tạo disk, nâng gói hay triển khai cloud.

### Chuyển dữ liệu và nghiệm thu trước khi đóng AUD-09

1. Trước **mọi** thao tác gây restart/redeploy (kể cả nâng gói/gắn disk),
   tạm dừng upload và sao lưu attachment đang có từ instance còn sống cùng
   metadata DB tại cùng mốc. Giữ nguyên tên file UUID lưu trong metadata,
   không đổi sang tên hiển thị. Kiểm số lượng, kích thước và SHA-256.
   Nếu instance hiện tại không cho xuất file, phải giải quyết việc xuất trước;
   không redeploy để thử lấy lại file. File đã mất không thể tái tạo từ metadata.
2. Kiểm tra Blueprint bằng Render CLI/API chính thức, rà soát chi phí và lịch
   gián đoạn trước khi áp dụng. Không áp dụng trực tiếp vào production khi chưa
   có bản sao lưu đã kiểm tra và cửa sổ bảo trì.
3. Sau khi mount, kiểm tra đường storage và quyền ghi dưới đúng UID/GID
   `10001:10001` của Dockerfile bằng runtime shell. Chown trong image không
   chứng minh quyền trên volume được mount. Không đổi ứng dụng sang root để
   bỏ qua lỗi quyền. Disk không có ở build/pre-deploy, nên kiểm ở runtime.
4. Khôi phục file vào `/app/runtime/attachments`, giữ tên UUID, đối chiếu
   checksum và bản ghi DB. Chỉ mở lại upload sau khi kiểm tra hoàn tất.
5. Upload file giả qua API, ghi ticket/attachment ID và SHA-256. Download
   phải đúng bytes; kiểm quyền requester/agent/admin và ticket khác.
   Restart rồi redeploy **cùng disk**, đăng nhập lại, download ID cũ và so hash.
   Lưu bằng chứng mount, UID, timestamp, hash; không ghi secret/dữ liệu thật.
6. Sao lưu DB và file theo cùng mốc, giữ bản ngoài service và diễn tập restore
   vào môi trường cách ly. Snapshot disk không phải backup đồng bộ với Neon.
   Theo dõi dung lượng; 1 GB là cấu hình khởi đầu, chưa có quota/retention tự động.

Rollback code phải giữ disk, mount path và biến storage. Không detach/xóa disk
hoặc quay lại gói Free như một bước rollback. Nếu phục hồi dữ liệu, dừng ghi và
phục hồi DB + file theo cùng checkpoint đã kiểm tra. Chưa có migration/restore
tự động. Nếu cần nhiều instance hoặc giữ gói Free, cần thiết kế object storage;
cấu hình này chưa triển khai phương án đó.

Trạng thái: **IMPLEMENTED LOCAL; chờ Render validation, quyền volume thực và
kiểm tra restart/redeploy cloud**. Kiểm thử local không chứng minh độ bền disk Render.


## AUD-10 — kiểm chứng event loop

Chạy `python -m pytest tests/test_event_loop.py -q -s` từ repository.
Test khởi động Uvicorn một process/worker, không reload, cổng loopback ngẫu
nhiên; DB/storage/dữ liệu giả được cách ly trong pytest tmp. Client HTTP ở
process pytest riêng với process server. Không gọi LLM/email provider thật.
Mỗi ca giữ một thao tác đồng bộ chờ file release, gửi 8 HTTP health đồng thời
với timeout 1.5s và chỉ release sau khi nhận health; safety deadline tác vụ 8s.
Ghi p95 nearest-rank của 8 mẫu (chính là max); số mẫu nhỏ, không là benchmark tải.
Ca gồm generate_answer, DB list, PBKDF2 verify, notification, lưu KB file,
attachment metadata sau khi ghi file và xác thực DB trên async upload KB.
Test được pytest/CI thu thập tự động; Linux/CI chưa được xác nhận local.

LLM vẫn dùng timeout cấu hình `LLM_TIMEOUT_SECONDS` (mặc định 8s), SQLite
connection timeout 15s; không thay timeout hay thêm retry. Test giữ toàn bộ hàm
generate_answer, không đo provider thật. Cần đo lại staging với DB/provider
thật, nhiều request đồng thời, worker count và pool saturation trước khi chốt
p95/error budget production. PostgreSQL runtime và multi-worker còn chờ kiểm.


## AUD-11 — chuyển KB cũ sang nguồn DB

Upload Markdown không cần thư mục runbook có quyền ghi hoặc volume KB. Khi
DATABASE_URL là Neon, DB chứa nội dung và version; khi dùng SQLite, phải backup
file SQLite đúng quy trình nhất quán. Attachment vẫn cần disk theo AUD-09.
File runbook đóng gói chỉ dùng seed; API không import ngầm file thiếu DB.

Trước triển khai, giữ một bản DB nhất quán và bản sao các file KB cũ từ
instance còn sống, kèm checksum, nguồn, thời điểm và version code. Không
redeploy trước khi xuất file từ filesystem tạm. Giữ bản gốc để phục hồi;
không tự động xóa file hoặc sửa is_builtin/author hàng loạt.

1. Lập inventory slug/tên file, nội dung, checksum, DB status/author/is_builtin
   và versions. Phân biệt runbook gốc theo phiên bản repository đã dùng với
   tài liệu upload cũ; không suy đoán provenance chỉ từ vị trí thư mục.
2. File có bản ghi DB: DB là nguồn phục vụ. Nếu nội dung khác, review khác
   biệt rồi cập nhật qua editor để có version; không ghi đè bản published bằng
   bản file cũ. Helper cũ có thể thêm heading khi ghi file nên checksum file
   và raw content DB khác nhau không tự chứng minh tài liệu sai.
3. File không có bản ghi DB: API sẽ trả 404, kể cả reindex/delete. Sau khi
   duyệt nội dung, Admin nhập qua multipart (published) hoặc JSON editor ở
   trạng thái draft để review. Kiểm slug chuẩn hóa và trùng 409 trước khi
   chấp nhận mapping citation cũ/mới; không tự rename hoặc thêm hậu tố ngầm.
4. Bản ghi custom đã bị seed thành builtin, hoặc có tên trùng runbook gốc:
   giữ nguyên và đối chiếu bằng chứng trước khi sửa provenance bằng quy trình
   bảo trì có review. Bản vá không thể suy ra tác giả/thời điểm đã mất.
5. Kiểm list/get, version/author/is_builtin, truy vấn RAG, restart rồi kiểm lại.
   Khi xóa custom qua API, DB/version bị xóa, file cũ vẫn giữ offline và không
   xuất hiện lại qua GET. Chỉ dọn bản lưu cũ sau nghiệm thu backup/restore.

Rollback code phải xét lại việc bản cũ có thể phục vụ file lẻ; không dùng các
file chưa duyệt làm nguồn live. Nếu rollback dữ liệu, dừng ghi và phục hồi DB
theo checkpoint được kiểm tra. Chưa có migration/repair tự động, chưa chạy với
DB/file production. Kiểm local: `python -m pytest tests/test_knowledge_persistence.py -q`;
PostgreSQL còn hai case import/rollback chờ môi trường DATABASE_URL thử nghiệm.


## AUD-13 — vận hành outbox và đối soát notification

Upgrade thêm bảng notification_outbox/index bằng initializer idempotent; không
xóa dữ liệu cũ. Backup DB trước upgrade và kiểm quyền CREATE TABLE/INDEX trên
DB thử nghiệm. SQLite cần đường DB bền vững, Neon dùng DB hiện có. Outbox chỉ
có event từ phiên bản mới; không backfill ticket/SLA quá hạn lịch sử.

1. Trong staging, đặt target thử nghiệm Telegram và tạo ticket/chuyển
   cấp. Kiểm hai row chung event_id, snapshot đúng thời điểm, trạng thái tiến
   triển; accepted không là người đọc xác nhận. Không thử bằng dữ liệu thật.
2. Khi lỗi provider, xem admin GET /admin/notifications/deliveries?status=failed.
   Dùng limit tối đa 100 và before_id = id cuối trang để duyệt tiếp. Xem attempts,
   max_attempts, next_attempt_at, last_error (Unix seconds UTC). Các lỗi provider
   kể cả 4xx hiện được retry hữu hạn như nhau; sửa cấu hình trước retry thủ công.
3. not_configured không tự gửi backlog khi mới đặt kênh. config_changed chặn
   retarget sau đổi token/target. Review người nhận, nội dung snapshot và event
   trước POST /admin/notifications/deliveries/{id}/retry bằng admin; endpoint này
   cấp thêm 3 claim, ghi audit actor, không reset counter tổng. Không sửa SQL
   trực tiếp để bỏ fence hoặc đặt accepted khi chưa có bằng chứng.
4. Với lease_expired_delivery_unknown hoặc crash sau remote send: tìm event UUID
   trong kênh trước khi retry vì có thể đã gửi. Chưa lưu receipt ID của provider;
   đối soát cần bằng chứng ở kênh. Accepted không tự retry, tránh gửi lại kênh
   đã chấp nhận khi kênh khác lỗi. Theo dõi backlog pending/failed và đĩa DB.
5. Dừng/restart worker thử nghiệm sau claim, kiểm lease hết rồi recover. Kiểm
   hai worker chỉ có một claim còn hiệu lực, ack cũ không đổi trạng thái mới;
   kiểm 3 case PostgreSQL trong CI/staging. Local chưa có PostgreSQL/Docker.

Không có retention/purge outbox tự động hay monitoring/alert backlog ngoài
endpoint. Payload chứa snapshot ticket; phân quyền/retention/backup cần đưa
vào kế hoạch vận hành trước pilot. Soft archive ticket không hủy event đã xếp;
xóa vật lý ticket cascade outbox. Không có quy trình recall remote notification.
Timeout 10s là socket timeout của adapter, không chứng minh hard deadline tổng
gồm DNS/response streaming. Chưa benchmark saturation của threadpool dùng chung.

Rollback: dừng worker trước khi đổi code; giữ bảng và backup cùng DB ticket.
Không drop outbox để xử lý backlog. Bản cũ gửi trực tiếp và không enqueue nên
giai đoạn rollback có khoảng trống outbox; review event trước khi bật lại worker
để tránh gửi lặp. Chưa có exactly-once hay đồng bộ receipt provider tự động.
Chưa deploy, gửi provider thật hoặc diễn tập restore/cloud trong phiên local.


## AUD-15 — nâng cấp và vận hành thu hồi JWT

Backup DB trước upgrade. Migration additive thêm users.session_epoch và khởi
tạo giá trị cho tài khoản cũ; không log/export JWT, signing key hoặc nonce.
Với DB cũ, chạy một initializer và kiểm migration thành công trước khi mở
nhiều worker; chưa chứng minh concurrent ALTER TABLE trên SQLite legacy.
Tất cả JWT trước bản vá thiếu claim phải đăng nhập lại. Dừng/drain worker cũ
và rollout đồng bộ backend/frontend v9; không chạy lẫn worker cũ bỏ qua epoch
với worker mới. Reload tab cũ để nút logout gọi endpoint server. Client cũ chỉ
xóa localStorage không tự có semantics logout mới nếu tiếp tục dùng bundle cũ.

Staging cần kiểm cùng DB và SECRET_KEY ổn định: login hai client, logout một,
token đã chép ở client khác phải 401; login mới hợp lệ. Kiểm disable-enable và
role downgrade-upgrade không hồi sinh JWT, forced-password logout, no-op/profile
không ngắt phiên. Restart worker rồi kiểm token revoked vẫn 401. Bốn case PG
đã thêm (hai account cycle, concurrent CAS/idempotent init, atomic rollback)
chưa chạy local. Token cũ phải kiểm qua endpoint có auth; /health không có auth.

Logout DB lỗi/timeout không được coi là revoke thành công. Kiểm kết nối DB,
đăng nhập rồi logout lại khi có kết nối; nonce có thể đã rotate nếu response
mất sau commit, nên UI báo chưa xác nhận. Logout không reset password, thu hồi
reset link/email hay tắt tài khoản. Không có endpoint admin revoke-all riêng;
quản trị viên dùng khóa tài khoản/đổi mật khẩu theo policy để thu hồi khi cần.

Rollback về backend cũ bỏ qua epoch sẽ làm mất bảo đảm thu hồi, có thể nhận
lại JWT cùng signing key: không dùng rollback đó như một cách phục hồi auth.
Nếu restore DB snapshot cũ, epoch trước khi revoke có thể quay lại; phải phối
hợp xoay SECRET_KEY trên mọi worker và buộc đăng nhập lại. Không restore bảng
users riêng khỏi password/reset-token state mà không có kế hoạch nhất quán.
Chưa deploy/rotate key/account production hoặc diễn tập restore trong phiên local.

### AUD-23 — Gate migration version và kiểm concurrency (22/10/2026)

Chưa triển khai từ phiên audit. Trước khi nâng cấp: backup DB, dừng/drain worker
ghi và chạy SELECT document_id, version_number, COUNT(*) FROM knowledge_versions
GROUP BY document_id, version_number HAVING COUNT(*) > 1 trên bản sao trước.
Nếu có bản ghi: dừng rollout, export đầy đủ history/ID/content/tác giả/thời gian,
nhờ owner đối chiếu; không xóa, gộp hoặc renumber tự động. Initializer tạo unique
index mới và từ chối migration có duplicate với lỗi AUD-23. Nó không repair dữ liệu.
Tạo index trên DB lớn có thể khóa bảng; lên lịch bảo trì và kiểm thời gian staging.

Chạy một initializer, kiểm index tồn tại và version/count/content không đổi, sau
đó chạy tests/test_postgres.py trên PostgreSQL sandbox riêng (các test reset/truncate
DB, tuyệt đối không trỏ DATABASE_URL test vào DB thật). CI có PostgreSQL 16; phiên
local chưa có PG/Docker, không coi ca skip là pass. Chỉ mở lại workers khi gate đạt.
Reload frontend để tải app.js phiên AUD23 và gửi expected_status; 409 yêu cầu
refresh trước thao tác mới. Không chạy lẫn old writer không khóa với new writer.

Rollback code cũ làm mất bảo đảm serialize dù unique index còn bảo vệ số version.
Giữ backup và index; không tự drop index để cho writer cũ tiếp tục lỗi. Nếu phải
restore, dừng ghi và theo runbook restore/session-key hiện có, đối chiếu history
trước khi mở lại. Phiên này không chạy migration hay restore trên dữ liệu thật.

### AUD-16 bổ sung — Gate email worker và migration (22/10/2026)

Phiên này chưa deploy/gửi thư thật. Backup DB và drain mọi worker cũ trước upgrade;
không chạy lẫn router cũ gửi password/RAM BackgroundTasks với worker mới. Một
initializer tạo email_deliveries/indexes; không sửa password/hash/token lịch sử.
Kiểm API/Admin schema và quyền DB, sau đó khởi động workers dùng chung DB +
SECRET_KEY ổn định. Queue hash-only cần key để dựng link; backup key bảo mật tách
DB. Restore DB cũ phải theo runbook JWT key/epoch; không giả định các link/job đã
thu hồi vẫn an toàn nếu restore trạng thái credential cũ.

DEMO_MODE=true mới dùng EMAIL_PROVIDER=console/mock. SMTP disabled không fallback
mock; provider thiếu key/URL hoặc typo sẽ fail startup. Non-demo yêu cầu SMTP bật
với verified TLS (465 hoặc STARTTLS) hoặc Resend/Brevo key hoặc webhook HTTPS;
EMAIL_FROM hợp lệ và PUBLIC_BASE_URL HTTPS không userinfo/query/fragment. Đây là
validation cấu hình, không kiểm credentials/provider sender/domain thật bằng network.
Phải kiểm provider staging bằng địa chỉ thử được phép trước rollout; không bật
console/mock để né gate. Chọn EMAIL_PROVIDER rõ ràng để tránh auto-detect bất ngờ.

Kiểm pending restart (cả process mới), ack fencing, limit 3, fault rollback và token
one-use trên PostgreSQL sandbox riêng; tests/test_postgres.py reset/truncate DB nên
không trỏ DATABASE_URL vào production. 4 scenario PG mới chưa chạy local nếu không
có PG. GET /admin/email-deliveries cung cấp status metadata, provider accepted không
chứng nhận inbox. Nếu config đổi, terminal config_changed yêu cầu người dùng gửi
request mới; không tự retarget email hoặc replay link cũ. Không backfill thư lịch sử.

Trước nâng cấp/restore lập retention và quyền backup cho recipient/username/hash
metadata; chưa có auto purge/alert. Giữ app sống để poll; mất wake vẫn recover,
DNS/provider timeout có thể kéo dài nên lease hết hạn có thể duplicate mail. Rollback
code cũ bỏ queue và gửi password là regression; dừng ghi/delivery trước rollback,
giữ bảng/history, không drop để che mất pending jobs hoặc delivery unknown.

---

## Hồ sơ Pipeline CI/CD, lịch sử chạy & triển khai thực tế (04/12/2026 — TC2.6)

- **Link môi trường đã triển khai (Live URL):** `https://opsmind-helpdesk-a7ke.onrender.com` (Render Web Service `srv-db4a69h42hec73al2a1g`, gói `Free / Ohio`).
- **Tệp cấu hình pipeline & đóng gói:** [`.github/workflows/ci.yml`](../.github/workflows/ci.yml), [`Dockerfile`](../Dockerfile), [`docker-compose.yml`](../docker-compose.yml), [`render.yaml`](../render.yaml).
- **Lịch sử GitHub Actions trực tuyến:** `https://github.com/thinhsp-203/OpsMind-Helpdesk/actions` (dữ liệu gốc xuất từ GitHub API lưu tại [`docs/verification/2026-12-04/github-actions-runs.json`](verification/2026-12-04/github-actions-runs.json)).

### 1. Các chặng tự động trong `.github/workflows/ci.yml`
1. **Dependency Security Audit (`ubuntu-latest` + `windows-latest`):** `pip-audit==2.10.1` quét lockfile `requirements.txt`, upload artifact `dependency-audit-{os}.json`.
2. **Build & Hash Verification:** `pip install --require-hashes -r requirements.txt` và `pip check`.
3. **Static Analysis & Lint:** `ruff check app tests scripts` (gồm nhóm bảo mật Bandit `S`), `node --check app/static/app.js`, `app/static/i18n.js` và `app/static/modules/*.js`.
4. **Automated Tests + PostgreSQL 16 Service:** `node --test tests/test_*.js` (17 tệp, 24 subtests), `pytest --cov=app --cov-report=xml --junitxml=pytest-results.xml`, và suite PostgreSQL (`test_postgres.py`, `test_system_audit_regressions.py`, `test_postgres_pool.py`, `test_sla_alerts.py`, `test_notification_outbox.py`, `test_assignment_email.py`, `test_p1_alerts.py`, `test_p1_acknowledge.py`).

### Cấu hình bổ sung cho Thông báo Giao việc & Cảnh báo P1 (16/12/2026)
- `TELEGRAM_CRITICAL_CHAT_ID` *(tùy chọn)*: Nhóm Telegram riêng cho cảnh báo `p1_critical` và `p1_ack_reminder`; nếu bỏ trống hệ thống tự rơi về `TELEGRAM_CHAT_ID`.
- `P1_ACK_TIMEOUT_MINUTES` *(mặc định `15`)*: Số phút tối đa một ticket P1 mở chưa có nhân viên bấm **Đã tiếp nhận** trước khi `scan_sla_alerts()` đẩy tối đa 1 tin nhắc lại trên Telegram.
- **Khuyến nghị gửi email trên Render:** Ưu tiên dùng API HTTP (`BREVO_API_KEY` hoặc `RESEND_API_KEY`) thay cho SMTP truyền thống. Lưu ý gói **Render Free** tự ngủ khi không có truy cập nên worker nền chỉ tiếp tục xả `notification_outbox` khi dịch vụ thức dậy (không cam kết thời gian thực tuyệt đối).
5. **RAG Quality Gate:** `python -m scripts.evaluate_rag` (kiểm tra khóa SHA-256 dataset và ngưỡng Hit@1/Hit@3/MRR@3/OOS).
6. **Container Packaging & Auto-Deploy:** `docker build -t helpdesk-rag:${{ github.sha }} .`, upload artifact kiểm thử, và Render tự động deploy Docker image khi push lên `main` (trừ `[skip render]`).

### 2. Lịch sử chạy CI (trích xuất từ GitHub API ngày `04/12/2026`)
- **Tổng số lượt chạy:** **`108`** lượt (`Run #1`–`Run #116`). Trong 100 lượt gần nhất: `69` `success`, `31` `failure`.
- **15 lượt chạy gần nhất (`20/11`–`04/12`, Run #102 đến Run #116): `15 / 15` xanh (`100% success`)**, bao gồm:
  - Run #116 (`2026-12-04T07:13:02Z`, `main`, `63b90dd`, `push`) — **success**
  - Run #115 (`2026-12-03T04:31:08Z`, `main`, `166c569`, `push`) — **success**
  - Run #113 (`2026-12-03T03:50:55Z`, PR #24 `bcfbe54`, `pull_request`) — **success**
  - Run #111 (`2026-12-03T03:42:46Z`, `main`, `c5c0c64`, `push`) — **success**
  - Run #108 (`2026-11-30T07:03:12Z`, `main`, `e7869e3`, `push`) — **success**
  - Run #103 (`2026-11-20T10:15:59Z`, `main`, `f711427`, `push`) — **success**

### 3. Các mốc triển khai Render đã kiểm chứng

| Ngày | Commit | Deploy ID / Dấu vân tay | Hồ sơ kiểm chứng |
|---|---|---|---|
| `12/11/2026` | `a128aa7` | `dep-dbqplvbrjlhs73a3nvog` | [`docs/verification/2026-11-12/README.md`](verification/2026-11-12/README.md) (trước pool: `/health` ~`2.25 s`) |
| `20/11/2026` | `829abfa` | `dep-dbvvjhou01pc73b7afag` | Sau PR #18 (`psycopg_pool`, `/health` ~`1.09 s`) |
| `30/11/2026` | `e7869e3` | `Last-Modified: Mon, 30 Nov 2026 07:03:14 GMT` | [`docs/verification/2026-11-30/SUMMARY.md`](verification/2026-11-30/SUMMARY.md) (`112` request) |
| `03/12/2026` | `90ccb36` | `dep-dc6l6a3rjlhs73a6bo60` | PR #24 `bcfbe54` (`66` request công khai) |
| `03/12/2026` | `c5c0c64` | `dep-dc8eadcs728c73827ap0` | PR #24 `MC07` (ảnh Dashboard Live `10:42:45` VN) |
| `03–04/12/2026` | `166c569` | `Last-Modified: Thu, 03 Dec 2026 04:31:14 GMT` (`stable=true`) | [`docs/verification/2026-12-04/README.md`](verification/2026-12-04/README.md) (`158` request có xác thực, `0` lỗi 5xx) |
| `04/12/2026` | `63b90dd` | `[skip render]` (chỉ tài liệu/script) | CI Run #116 **success** |

- **Quản lý bí mật & Rollback:** Secret lưu trên Render Environment Variables (`0` secret thật trong repo); mỗi deploy gắn commit SHA cho phép Rollback trực tiếp trên Render Dashboard. Health check qua `GET/HEAD /health` (`SELECT 1` DB) và cảnh báo nghiệp vụ qua Telegram Outbox (chưa tích hợp Prometheus/Sentry bên ngoài).

### 4. Minh chứng Pipeline CI/CD trực tiếp, trạng thái LLM & các mốc kiểm chứng sau 04/12/2026

- **Tệp định nghĩa pipeline tự động:** [`.github/workflows/ci.yml`](../.github/workflows/ci.yml)
- **Lịch sử chạy GitHub Actions công khai:** `https://github.com/thinhsp-203/OpsMind-Helpdesk/actions`
- **Trạng thái bước tổng hợp LLM (làm rõ phạm vi RAG):** Hệ thống hỗ trợ đầy đủ cả tầng truy xuất (`BM25` + chuẩn hóa tiếng Việt + `data/rag_dictionary.json` + kiểm soát `assistant_policy.py`) và tầng tổng hợp bằng LLM tương thích OpenAI khi cấu hình biến môi trường. Khi không cấu hình API key LLM hoặc dịch vụ ngoài gián đoạn, hệ thống chủ động **fallback an toàn** về chế độ trả trích đoạn/runbook có nguồn (tránh bịa bước thao tác kỹ thuật).

| Ngày | Commit | Môi trường / Deploy ID | Nội dung kiểm chứng |
|---|---|---|---|
| `07/12/2026` | `e9a7a85` | Render (`dep-dcb2sq49v7es738ecaq0`) | Benchmark `158` request đọc ticket có xác thực (`p50` danh sách 10 ticket giảm `58,9%` xuống `2.493,53 ms`) & khóa bộ eval `1.0.0-frozen` |
| `15/12/2026` | `022d407` / `0144452` | Render (`dep-dcgj94rtqb8s73au2t20`) | Đo `36` ca trên Render (`docs/verification/2026-12-15/week10-render-36cases-live/`) |
| `16/12/2026` | `640566a` | Render live (`opsmind-helpdesk-a7ke.onrender.com`) | Đợt đo follow-up sau đồng bộ kho tri thức: `Hit@3 = 28/30 (93,33%)`, từ chối ngoài phạm vi `6/6 (100%)` (`docs/verification/2026-12-16/week10-render-followup/`) |
| `16/12/2026` | `f432f46` | `main` | Hoàn thiện cảnh báo SLA định kỳ, vá phân quyền Admin (`401/403`) cho `/admin/notifications/sla-scan` và sửa lint `ruff F401` |
| `19/12/2026` | `main` (kiểm chứng trước bảo vệ) | Local Windows (`pytest` + `node`) | Toàn bộ test suite đạt **`520 passed, 102 skipped (PostgreSQL), 0 failed`**; `test_i18n.js`, `test_queue.js`, `test_frontend_boot.js` đạt; `ruff check app tests` sạch |
