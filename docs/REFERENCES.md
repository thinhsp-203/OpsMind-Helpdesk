# Danh Mục Tài Liệu Tham Khảo (Có Đánh Dấu Tài Liệu Ngoại Ngữ — TC4)

- **Ngày tổng hợp:** `04/12/2026`
- **Quy ước đánh dấu:** Các tài liệu tiếng Anh / nước ngoài được đánh dấu rõ bằng **`[Ngoại ngữ]`** ở đầu mục để phục vụ kiểm tra tiêu chí **TC4 Mức 5** (*"Sử dụng và vận dụng được ≥ 5 tài liệu ngoại ngữ chất lượng: sách chuyên khảo, bài báo khoa học, tiêu chuẩn ISO/IEEE, tài liệu kỹ thuật chính thức"*).
- **Tổng số tài liệu tham khảo:** **`14`** tài liệu (trong đó **`12`** tài liệu ngoại ngữ chất lượng cao — 4 bài báo/sách khoa học kinh điển, 2 tiêu chuẩn bảo mật/giao thức RFC & OWASP, 6 tài liệu kỹ thuật chính thức từ nhà cung cấp công nghệ).

---

## A. Bài báo khoa học, Sách chuyên khảo & Chuẩn mực học thuật

1. **`[Ngoại ngữ]`** Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., Yih, W., Rocktäschel, T., Riedel, S., & Kiela, D. (2020). *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*. Advances in Neural Information Processing Systems (NeurIPS 2020), 33, 9459–9474. https://arxiv.org/abs/2005.11401  
   - **Vận dụng trong OpsMind:** Cơ sở lý thuyết kiến trúc tách biệt bước truy xuất ngữ cảnh có nguồn (Retriever) và bước tổng hợp câu trả lời có ràng buộc bằng chứng (Generator + fallback tĩnh) tại `app/rag.py`.

2. **`[Ngoại ngữ]`** Robertson, S., & Zaragoza, H. (2009). *The Probabilistic Relevance Framework: BM25 and Beyond*. Foundations and Trends in Information Retrieval, 3(4), 333–389. https://doi.org/10.1561/1500000019  
   - **Vận dụng trong OpsMind:** Cơ sở toán học cho bộ chấm điểm từ vựng BM25 (`k1`, `b`, IDF, chuẩn hóa độ dài đoạn và title-term boost) tại `app/rag.py` và đánh giá Hit@1, Hit@3, MRR@3 tại `scripts/evaluate_rag.py`.

3. **`[Ngoại ngữ]`** Brooke, J. (1996). *SUS: A "Quick and Dirty" Usability Scale*. In P. W. Jordan, B. Thomas, B. A. Weerdmeester, & I. L. McClelland (Eds.), Usability Evaluation in Industry (pp. 189–194). Taylor & Francis.  
   - **Vận dụng trong OpsMind:** Công cụ và công thức chuẩn hóa 10 câu hỏi Likert đo chỉ số khả năng sử dụng hệ thống (SUS 0–100) trong kế hoạch thực nghiệm người dùng (`docs/KE_HOACH_THUC_NGHIEM.md`, Mục 4–5).

4. **`[Ngoại ngữ]`** AXELOS. (2019). *ITIL Foundation: ITIL 4 Edition*. TSO (The Stationery Office).  
   - **Vận dụng trong OpsMind:** Chuẩn hóa quy trình quản lý sự cố CNTT (Incident Management), phân cấp ưu tiên P1–P4 gắn cam kết SLA (2h/8h/24h/48h), luồng chuyển cấp (Escalation) và vòng đời tri thức (`docs/SRS.md`, `app/store.py`).

5. **`[Ngoại ngữ]`** Cohen, J. (1960). *A Coefficient of Agreement for Nominal Scales*. Educational and Psychological Measurement, 20(1), 37–46. https://doi.org/10.1177/001316446002000104  
   - **Vận dụng trong OpsMind:** Thiết kế ngưỡng đồng thuận liên người gán nhãn (Inter-Annotator Agreement, Cohen's Kappa `≥ 0.80`) cho quy thức tập đánh giá độc lập tương lai tại `data/evaluation/DATASET_CARD.md`.

---

## B. Tiêu chuẩn Giao thức & Bảo mật Quốc tế (IETF / OWASP / NIST)

6. **`[Ngoại ngữ]`** Jones, M., Bradley, J., & Sakimura, N. (2015). *JSON Web Token (JWT) — RFC 7519*. Internet Engineering Task Force (IETF). https://datatracker.ietf.org/doc/html/rfc7519  
   - **Vận dụng trong OpsMind:** Cơ chế xác thực không trạng thái Bearer JWT kết hợp trường `session_epoch` để thu hồi phiên tức thì sau đổi mật khẩu/đăng xuất tại `app/dependencies.py` và `app/store.py`.

7. **`[Ngoại ngữ]`** OWASP Foundation. (2021–2025). *OWASP Top 10 Web Application Security Risks & Server-Side Request Forgery (SSRF) Prevention Cheat Sheet*. https://owasp.org/Top10/ và https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html  
   - **Vận dụng trong OpsMind:** Cơ chế kiểm chứng URL chống SSRF (`_is_safe_url()` trong `app/notifications.py`), chống XSS (`textContent` thay `innerHTML`), chống User Enumeration ở `/auth/forgot-password`, và giới hạn tốc độ trượt lưu DB (`rate_limit_attempts`).

8. **`[Ngoại ngữ]`** NIST. (2024). *Digital Identity Guidelines: Authentication and Lifecycle Management (NIST SP 800-63B)*. National Institute of Standards and Technology. https://pages.nist.gov/800-63-3/sp800-63b.html  
   - **Vận dụng trong OpsMind:** Chính sách độ dài mật khẩu tối thiểu `12` ký tự (`MIN_PASSWORD_LENGTH = 12`), không tự cắt khoảng trắng mật khẩu (`AUD-24`), băm PBKDF2-SHA256 `180,000` vòng và token khôi phục dùng một lần.

---

## C. Tài liệu Kỹ thuật Chính thức (Backend, Cơ sở dữ liệu & Kho tri thức CNTT)

9. **`[Ngoại ngữ]`** Ramírez, S. (2024–2026). *FastAPI Official Documentation — Dependencies, Security & Testing*. https://fastapi.tiangolo.com/  
   - **Vận dụng trong OpsMind:** Kiến trúc phân tách `APIRouter` (`app/routers/*`), xác thực Pydantic v2 (`app/schemas.py`), offload handler đồng bộ (`AUD-10`) và kiểm thử tích hợp với `TestClient`.

10. **`[Ngoại ngữ]`** Varrazzo, D. (2024–2026). *Psycopg 3 & `psycopg_pool` Official Documentation — Connection Pooling, PgBouncer Compatibility & `conninfo`*. https://www.psycopg.org/psycopg3/docs/  
    - **Vận dụng trong OpsMind:** Triển khai `ConnectionPool` (`app/postgres.py`), cấu hình `prepare_threshold=None` tương thích Neon PgBouncer (`52348e8`), `ConnectionPool.check_connection` (`7acbede`), và `psycopg.conninfo.make_conninfo()` (`a9ba417`).

11. **`[Ngoại ngữ]`** Microsoft Learn. (2024–2026). *Windows Client Troubleshooting Documentation (Network, Print Spooler, Windows Update, BitLocker, Active Directory, Outlook OST/Autodiscover)*. https://learn.microsoft.com/en-us/troubleshoot/windows-client/  
    - **Vận dụng trong OpsMind:** Nguồn tham chiếu kỹ thuật chính thức khi biên soạn và rà soát an toàn (`AUD-18`) nhóm runbook Windows, Print Spooler, Outlook và Active Directory trong `data/knowledge/`.

12. **`[Ngoại ngữ]`** Fortinet Documentation Library. (2024–2026). *FortiClient SSL-VPN Administration & Troubleshooting Guide*. https://docs.fortinet.com/  
    - **Vận dụng trong OpsMind:** Nguồn kỹ thuật cho các runbook xử lý lỗi SSL-VPN (`vpn_forticlient.md`, `vpn_split_tunnel.md`) trong `data/knowledge/`.

---

## D. Tài liệu & Quy định Trong nước

13. Khoa Công nghệ Thông tin — Trường Đại học Sư phạm Kỹ thuật TP.HCM (HCMUTE). (2026). *Rubric Chấm Điểm Đồ Án Môn Học — Ngành Công nghệ Phần mềm (Phiên bản v2)*. Website: `https://projects-fit.hcmute.edu.vn`.  
    - **Vận dụng trong OpsMind:** Chuẩn hóa cấu trúc hồ sơ minh chứng Mục 8, quy trình kiểm soát AI (TC2.3), tiêu chí chất lượng mã nguồn/kiểm thử/CI-CD và nguyên tắc liêm chính học thuật (Mục 6–7).

14. Bộ Thông tin và Truyền thông / TCVN ISO/IEC 27001. *Hệ thống quản lý an toàn thông tin — Các yêu cầu cơ bản trong vận hành hệ thống CNTT nội bộ*.  
    - **Vận dụng trong OpsMind:** Định hướng phân quyền theo nguyên tắc đặc quyền tối thiểu (`user`/`agent`/`admin`), tách biệt thao tác tự phục vụ với thao tác quản trị hệ thống trong `data/knowledge/` và bảo vệ thông tin nhận dạng cá nhân (PII) khi xóa tài khoản.

---

## E. Phiếu theo dõi Kiểm tra Trùng lặp Luận văn (TC4)

- **Ngưỡng Rubric CNPM v2 (TC4):** Mức 5 `≤ 20%` | Mức 4 `≤ 25%` | Mức 3 `≤ 30%` *(không tính trích dẫn hợp lệ & danh mục TLTK)*.
- **Trạng thái hiện tại:** **CHỜ CHẠY CÔNG CỤ CHÍNH THỨC CỦA TRƯỜNG (Turnitin / iThenticate / DoIT) TRÊN BẢN THẢO LUẬN VĂN HOÀN CHỈNH.** *(Tuyệt đối không điền tỉ lệ % giả theo quy tắc V4.)*

| Trường thông tin | Giá trị xác thực (Chờ điền từ báo cáo chính thức) |
|---|---|
| Tên bản thảo luận văn kiểm tra | `[Trống — chờ nộp bản thảo hoàn chỉnh]` |
| Công cụ & Mã bài nộp (Submission ID) | `[Trống]` |
| Ngày giờ kiểm tra | `[YYYY-MM-DD HH:MM +07:00]` |
| Tỉ lệ trùng lặp (Similarity Index) | `[Trống %]` *(mục tiêu ≤ 20%)* |
| Đường dẫn tệp PDF báo cáo gốc & SHA-256 | `[docs/verification/plagiarism/<ten_file>.pdf]` / `[Trống]` |
| Xác nhận của GVHD | `[Trống]` |
