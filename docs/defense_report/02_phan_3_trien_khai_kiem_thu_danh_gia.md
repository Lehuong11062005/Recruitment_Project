# PHẦN 3: TRIỂN KHAI, KIỂM THỬ VÀ ĐÁNH GIÁ HỆ THỐNG

> **Hướng dẫn:** Copy trực tiếp nội dung dưới đây vào **PHẦN 3** của file [Báo Cáo.docx](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/B%C3%A1o%20C%C3%A1o.docx) (thay thế hoặc bổ sung đầy đủ các mục `3.1 → 3.5`). Toàn bộ số liệu kiểm thử, thời gian phản hồi và kết quả đánh giá AI đều là số liệu thực thi trực tiếp trên hệ thống.

---

## 3.1. Kiến trúc triển khai và Môi trường thực thi

Hệ thống **Smart Recruitment Platform** được triển khai theo kiến trúc **3 dịch vụ độc lập (3 Services)** chạy cục bộ không dùng Docker, kết hợp cơ sở dữ liệu NoSQL **MongoDB** và giao diện đơn trang **ReactJS**:

```mermaid
flowchart TB
    FE["Frontend ReactJS 19 + Vite (:5173)<br/>Ocean Blue UI (#155EEF, #142B4A, #F5F8FC)"]
    GW["API Gateway (:8000)<br/>FastAPI + HTTPX + WebSocket Proxy + JWT AI Check"]
    CORE["Core Service (:8001)<br/>FastAPI + Beanie ODM/Motor + PyJWT + ReportLab + SMTP"]
    AI["AI Engine Service (:8002)<br/>FastAPI + PyMuPDF + Sentence-BERT (MiniLM-L12-v2)"]
    DB[("MongoDB (:27017)<br/>recruitment_db — 8 Collections")]
    FS[("Local Private CV Storage<br/>services/core-service/uploads/cvs/")]

    FE -->|"HTTP REST + Bearer JWT"| GW
    FE <-->|"WebSocket /ws/chat/{id}?token=JWT"| GW
    GW -->|"Proxy REST /api/v1/* (trừ /ai/*)"| CORE
    GW -->|"Proxy WS /ws/*"| CORE
    GW -->|"JWT Verified Proxy /api/v1/ai/*"| AI
    CORE -->|"HTTPX /parse-cv, /match, /embed"| AI
    CORE <-->|"Motor Async + Beanie ODM"| DB
    CORE <-->|"Lưu & stream PDF theo quyền"| FS
```

### Bảng 3.1: Cấu hình các thành phần triển khai thực tế

| Thành phần | Công nghệ / Thư viện chính | Cổng (Port) | Vai trò & Trách nhiệm thực tế |
|---|---|---:|---|
| **Frontend Client** | React 19, Vite 8, React Router, Axios, CSS Ocean Blue | `5173` | Giao diện cho 3 vai trò (`CANDIDATE`, `RECRUITER`, `ADMIN`), `PdfPreviewer`, `ChatPage` 2 cột, cấu hình trọng số AI. |
| **API Gateway** | FastAPI, HTTPX, `python-jose`, `websockets` | `8000` | Điểm vào duy nhất: xử lý CORS, proxy HTTP xuống Core/AI, kiểm tra JWT cho `/api/v1/ai/*` và chuyển tiếp WebSocket `/ws/chat/{id}`. |
| **Core Service** | FastAPI, Beanie ODM, Motor, Bcrypt, PyJWT, ReportLab, `smtplib` | `8001` | Xử lý Auth/RBAC, CRUD Profile/Company/Job, Pipeline 5 trạng thái, Notification + Email `BackgroundTasks`, Chat REST/WS, Export PDF, Admin Statistics. |
| **AI Engine Service** | FastAPI, PyMuPDF (`fitz`), `sentence-transformers`, PyTorch, scikit-learn | `8002` | Bóc tách PDF đa bố cục, trích xuất kỹ năng theo từ điển chuẩn, sinh vector 384 chiều, tính điểm Hybrid Matching. |
| **Cơ sở dữ liệu** | MongoDB `recruitment_db` | `27017` | Lưu 8 collections: `users`, `companies`, `job_postings`, `applications`, `skills_taxonomy`, `notifications`, `conversations`, `messages`. |

---

## 3.2. Triển khai và Tối ưu Module AI Engine

Module AI Engine tại [services/ai-service/](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/services/ai-service) được tối ưu qua 4 kỹ thuật cốt lõi nhằm giải quyết các bài toán thực tế của CV ứng viên Việt Nam và song ngữ:

1. **Khởi động nóng mô hình (Model Warm-up):** Trong [model_loader.py](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/services/ai-service/app/core/model_loader.py), mô hình `paraphrase-multilingual-MiniLM-L12-v2` (384 chiều) được nạp một lần duy nhất vào bộ nhớ kèm cơ chế `Lock` thread-safe và chạy `warm_up()` ngay khi service khởi động, giúp các lượt suy luận thực tế sau đó đạt thời gian phản hồi dưới 2 giây (đo thực tế trên API `/api/v1/applications`: ~`1.42s` gồm cả parse PDF + match + ghi DB).
2. **Bóc tách PDF đa bố cục (2 cột & bảng biểu) bằng PyMuPDF:** Trong [cv_parser.py](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/services/ai-service/app/services/cv_parser.py):
   - Hàm `_page_text_blocks()` trích xuất dữ liệu bảng qua `page.find_tables()` (nối ô bằng `" | "`) và loại bỏ text block chồng lấp diện tích $\ge 50\%$ để tránh lặp chữ.
   - Hàm `_order_page_blocks()` tự động nhận diện bố cục 2 cột (`sidebar`) dựa trên trục giữa trang `midpoint = page_width / 2`, tách các tiêu đề trải ngang (`spanning >= 0.62 * page_width`) rồi đọc tuần tự hết cột trái trước cột phải trong từng phân vùng, khắc phục triệt để lỗi trộn chữ ngang hàng của `get_text()` mặc định.
   - Hàm `clean_text()` chuẩn hóa Unicode `NFC`, giữ lại ký tự kỹ thuật đặc thù (`+`, `#`, `.`, `-`, `/`) phục vụ nhận diện `C++`, `C#`, `.NET Core`, `ASP.NET`, `CI/CD`, đồng thời trả `HTTP 422` nếu PDF là bản scan không có lớp văn bản.
3. **Từ điển Kỹ năng chuẩn (`skill_taxonomy.json`) & Regex nhận biết ngữ cảnh:**
   - Bộ từ điển gồm **135 kỹ năng chuẩn** phân vào **10 nhóm chuyên môn** cùng **96 từ đồng nghĩa/viết tắt (aliases)** được đồng bộ 100% giữa AI Service và collection `skills_taxonomy` trên MongoDB (qua `seed_dev.py`).
   - Áp dụng bộ lọc ngữ cảnh riêng cho các kỹ năng 1 ký tự như `"C"` và `"R"` trong cả [cv_parser.py](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/services/ai-service/app/services/cv_parser.py#L175-L179) và [similarity.py](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/services/ai-service/app/services/similarity.py#L125-L140), ngăn chặn hiện tượng khớp nhầm `"Công ty CP"` thành ngôn ngữ `"C"`.
4. **Công thức chấm điểm Lai ghép có Trọng số cấu hình (`v2.0-configurable`):**
   - Mỗi tin tuyển dụng (`JobPosting`) cho phép HR cấu hình bộ trọng số $(w_{\text{skill}}, w_{\text{semantic}}, w_{\text{exp}})$ thỏa mãn $w_i \in [0, 1]$ và $\sum w_i = 1.0$ (mặc định `0.50 / 0.35 / 0.15`):
     $$\text{ai\_match\_score} = \text{round}\left(w_{\text{skill}} \cdot S_{\text{skill}} + w_{\text{semantic}} \cdot S_{\text{semantic}} + w_{\text{exp}} \cdot S_{\text{exp}},\ 1\right)$$
   - Giá trị trọng số tại thời điểm ứng tuyển được lưu bất biến vào `applications.matching_weights_snapshot`, đảm bảo điểm số lịch sử của ứng viên không bị thay đổi khi HR chỉnh sửa trọng số tin tuyển dụng sau này.

---

## 3.3. Kết quả kiểm thử chức năng phần mềm

### 3.3.1. Tổng hợp kết quả Kiểm thử Tự động (Automated Test Suites & Build)

| Phân hệ kiểm thử | Lệnh thực thi thực tế | Kết quả | Thời gian |
|---|---|---|---:|
| **AI Service Unit & API Tests** | `python -m pytest services/ai-service/tests -o pythonpath=services/ai-service -v` | **18 / 18 PASSED** | `14.67s` |
| **Core Service Integration Tests** | `python -m pytest services/core-service/tests -o pythonpath=services/core-service -v` | **31 / 31 PASSED** | `9.75s` |
| **API Gateway Proxy & Auth Tests** | `python -m pytest services/api-gateway/tests -o pythonpath=services/api-gateway -v` | **6 / 6 PASSED** | `0.52s` |
| **Frontend Static Lint & Build** | `npm run lint` (`eslint .`) & `npm run build` (`vite build`) | **PASS (`0` lỗi, `132` modules)** | `620ms` (build) |

---

### 3.3.2. Các bảng Kịch bản Kiểm thử Chức năng (`KT001 → KT006`)

Toàn bộ 23 kịch bản E2E dưới đây đã được thực thi trực tiếp qua **API Gateway (`http://127.0.0.1:8000` / `ws://127.0.0.1:8000`)** kết nối đồng thời Core Service (`:8001`), AI Service (`:8002`) và MongoDB (`:27017`), kết hợp kết quả kiểm thử đơn vị/tích hợp trên từng module.

#### Bảng 3.2 (KT001): Kiểm thử Xác thực, API Gateway & Hồ sơ Ứng viên

| Mã TC | Tên kịch bản kiểm thử | Đầu vào / Thao tác thực hiện | Kết quả mong đợi | Kết quả thực tế (Status / Latency) | Trạng thái |
|---|---|---|---|---|---|
| **KT001-01** | Kiểm tra API Gateway hoạt động | Gửi `GET /` tới Gateway `:8000` | Trả HTTP `200`, JSON `{"message": "Api-gateway is running"}` | HTTP `200`, trả đúng JSON (`9.2ms`) | **PASS** |
| **KT001-02** | Đăng ký tài khoản Ứng viên | `POST /api/v1/auth/register` với email mới, `user_type="CANDIDATE"` | Trả HTTP `201`, mật khẩu băm Bcrypt, khởi tạo `CandidateProfile` | HTTP `201`, tạo user mới trong `users` (`679.7ms`) | **PASS** |
| **KT001-03** | Chặn đăng nhập sai mật khẩu | `POST /api/v1/auth/login` với mật khẩu sai | Từ chối HTTP `401`, không cấp JWT | HTTP `401`, `"Email hoặc mật khẩu không đúng"` (`634.4ms`) | **PASS** |
| **KT001-04** | Đăng nhập đúng cấp phát JWT | `POST /api/v1/auth/login` với tài khoản hợp lệ | Trả HTTP `200` kèm `access_token` và claim `role` | HTTP `200`, nhận JWT hợp lệ (`607.8ms`) | **PASS** |
| **KT001-05** | Cập nhật Hồ sơ & Kỹ năng chuẩn | `PUT /api/v1/users/me/profile` kèm 3 `ObjectId` kỹ năng (`Python`, `FastAPI`, `MongoDB`), kinh nghiệm, học vấn | Lưu đầy đủ vào `users.profile`, trả HTTP `200` | HTTP `200`, lưu đủ 3 skills (`849.2ms`) | **PASS** |
| **KT001-06** | Bảo vệ JWT trên AI Proxy Gateway | Gọi `POST /api/v1/ai/embed` không token và có token JWT | Không token trả `401`; có token trả `200` kèm vector | Không token: `401`; Có token: `200` (`489.2ms`) | **PASS** |

#### Bảng 3.3 (KT002): Kiểm thử Quản lý Doanh nghiệp & Tin tuyển dụng (HR Portal)

| Mã TC | Tên kịch bản kiểm thử | Đầu vào / Thao tác thực hiện | Kết quả mong đợi | Kết quả thực tế (Status / Latency) | Trạng thái |
|---|---|---|---|---|---|
| **KT002-01** | Tạo hồ sơ doanh nghiệp mới | Recruiter gửi `POST /api/v1/companies` | Tạo bản ghi `companies` với `verification_status = "PENDING"`, HTTP `201` | HTTP `201`, `verification_status == "PENDING"` (`430.5ms`) | **PASS** |
| **KT002-02** | Đăng tin tuyển dụng kèm trọng số & Embedding | Recruiter gửi `POST /api/v1/jobs/managed` kèm `matching_weights` `(0.60, 0.25, 0.15)` | Lưu `job_postings`, gọi AI `/embed` sinh `job_embedding_vector`, HTTP `201` | HTTP `201`, lưu `matching_weights.skill_weight = 0.6` & vector (`915.0ms`) | **PASS** |
| **KT002-03** | Kiểm tra ràng buộc trọng số sai & phân quyền (Unit/Integration) | Gửi tổng trọng số $\neq 1.0$, giá trị âm hoặc `CANDIDATE` gọi tạo tin | Từ chối trọng số sai `422`; chặn `CANDIDATE` với `403` | Đạt trong `test_configurable_weights.py` (`422` / `403`) | **PASS** |

#### Bảng 3.4 (KT003): Kiểm thử Upload CV PDF & Nộp đơn tích hợp AI Matching

| Mã TC | Tên kịch bản kiểm thử | Đầu vào / Thao tác thực hiện | Kết quả mong đợi | Kết quả thực tế (Status / Latency) | Trạng thái |
|---|---|---|---|---|---|
| **KT003-01** | Chặn tải lên file không phải PDF | `POST /api/v1/users/me/cv` với file `not_pdf.txt` (`text/plain`) | Từ chối HTTP `400`, không lưu file | HTTP `400`, `"Chỉ nhận file CV định dạng PDF"` (`469.4ms`) | **PASS** |
| **KT003-02** | Upload CV PDF hợp lệ & AI gợi ý kỹ năng | `POST /api/v1/users/me/cv` với CV PDF chứa `Python, FastAPI, MongoDB, Git` | HTTP `200`, `extraction.status = "DONE"`, lưu `candidate_embedding` & gợi ý 4 skills | HTTP `200`, `status = "DONE"`, `suggested_skills = 4` (`893.4ms`) | **PASS** |
| **KT003-03** | Nộp đơn ứng tuyển & AI chấm điểm CV–JD | `POST /api/v1/applications` (`job_id` + file PDF) | HTTP `201`, tạo `Application` ở `APPLIED`, trả `ai_match_score` & `score_breakdown` | HTTP `201`, `ai_match_score = 77.5` (`1419.2ms`) | **PASS** |
| **KT003-04** | Chống nộp trùng hồ sơ vào cùng 1 tin | `POST /api/v1/applications` lần 2 cùng `candidate_id` & `job_id` | Bắt Unique Index `unique_job_candidate_application`, trả HTTP `409` | HTTP `409`, `"Bạn đã ứng tuyển vị trí này rồi"` (`466.8ms`) | **PASS** |

#### Bảng 3.5 (KT004): Kiểm thử Xếp hạng Ứng viên, Pipeline & Thông báo

| Mã TC | Tên kịch bản kiểm thử | Đầu vào / Thao tác thực hiện | Kết quả mong đợi | Kết quả thực tế (Status / Latency) | Trạng thái |
|---|---|---|---|---|---|
| **KT004-01** | Xếp hạng ứng viên theo điểm AI giảm dần | Recruiter gọi `GET /api/v1/jobs/{job_id}/applications` | HTTP `200`, sắp xếp giảm dần theo `ai_match_score`, kèm `matched_skills`/`missing_skills` | HTTP `200`, trả danh sách đúng điểm `77.5` (`426.7ms`) | **PASS** |
| **KT004-02** | Chuyển Pipeline sang `INTERVIEW` kèm lịch & ghi chú (không cần SMTP) | `PATCH /api/v1/applications/{id}/status` với `INTERVIEW`, `interview_schedule`, `recruiter_note` khi SMTP để trống | HTTP `200`, ghi thêm mục mới vào `status_history`, không lỗi dù SMTP chưa cấu hình | HTTP `200`, `pipeline_status = "INTERVIEW"`, `history_len = 2` (`453.3ms`) | **PASS** |
| **KT004-03** | Ứng viên nhận thông báo In-App tự động | Candidate gọi `GET /api/v1/notifications` sau khi HR đổi trạng thái | HTTP `200`, xuất hiện thông báo cập nhật trạng thái & lịch phỏng vấn | HTTP `200`, `notif_count = 1` (`437.6ms`) | **PASS** |
| **KT004-04** | Tính bất biến `matching_weights_snapshot` khi sửa tin | HR sửa trọng số JD sang tỷ lệ khác; kiểm tra lại đơn đã nộp trước đó | Điểm cũ & `matching_weights_snapshot` không bị thay đổi | Xác nhận trong `test_configurable_weights.py` | **PASS** |

#### Bảng 3.6 (KT005): Kiểm thử Tìm kiếm, Gợi ý AI, PDF Previewer & Chat Realtime

| Mã TC | Tên kịch bản kiểm thử | Đầu vào / Thao tác thực hiện | Kết quả mong đợi | Kết quả thực tế (Status / Latency) | Trạng thái |
|---|---|---|---|---|---|
| **KT005-01** | Tìm kiếm việc làm đang mở | `GET /api/v1/jobs?keyword=Python&limit=6` | Chỉ trả tin `OPEN`, `deleted_at == null` thuộc công ty `VERIFIED` | HTTP `200`, `total = 5` tin phù hợp (`434.1ms`) | **PASS** |
| **KT005-02** | Gợi ý Top 5 việc làm bằng Vector Cosine | Candidate gọi `GET /api/v1/jobs/recommendations` | HTTP `200`, trả tối đa 5 việc làm kèm `match_score` giảm dần | HTTP `200`, `items = 5`, `top1_score = 76.9` (`431.6ms`) | **PASS** |
| **KT005-03** | Xem trước file CV PDF gốc có phân quyền | HR gọi `GET /api/v1/applications/{id}/cv` kèm JWT | HTTP `200`, stream `application/pdf` (`inline`), bắt đầu bằng `%PDF-` | HTTP `200`, `936` bytes PDF hợp lệ (`439.1ms`) | **PASS** |
| **KT005-04** | Chat Realtime 2 chiều qua WebSocket Gateway | Tạo phòng `POST /api/v1/conversations`; kết nối 2 socket `ws://127.0.0.1:8000/ws/chat/{id}?token=...`; HR gửi `"Hello from KT005"` | Nâng cấp `101 Switching Protocols`; cả HR và Candidate nhận JSON `event="message"` tức thì | Kết nối thành công (`101`), cả 2 phía nhận tin nhắn tức thì (`4566.1ms` gồm tạo phòng + bắt tay WS) | **PASS** |

#### Bảng 3.7 (KT006): Kiểm thử Phân hệ Admin & Xuất Hồ sơ PDF

| Mã TC | Tên kịch bản kiểm thử | Đầu vào / Thao tác thực hiện | Kết quả mong đợi | Kết quả thực tế (Status / Latency) | Trạng thái |
|---|---|---|---|---|---|
| **KT006-01** | Xuất hồ sơ cá nhân thành file PDF | Candidate gọi `GET /api/v1/users/me/profile/export-pdf` | HTTP `200`, `application/pdf`, dung lượng hợp lệ chứa font tiếng Việt | HTTP `200`, PDF hợp lệ `23,881` bytes (`436.2ms`) | **PASS** |
| **KT006-02** | Admin duyệt doanh nghiệp `PENDING → VERIFIED` | Admin gọi `PATCH /api/v1/admin/companies/{id}/verify` | HTTP `200`, cập nhật `verification_status = "VERIFIED"` | HTTP `200`, `verification_status == "VERIFIED"` (`435.6ms`) | **PASS** |
| **KT006-03** | Admin xem thống kê tổng hợp & phân bố điểm AI | Admin gọi `GET /api/v1/admin/statistics` | HTTP `200`, trả đủ số lượng user/company/job/application và `ai_matching.score_distribution` | HTTP `200`, `total_jobs = 10`, `total_scored = 22` (`430.1ms`) | **PASS** |
| **KT006-04** | Admin xóa mềm tin tuyển dụng | Admin gọi `PATCH /api/v1/admin/jobs/{id}/status` với `{"status": "DELETED"}` | HTTP `200`, đặt `status = "HIDDEN"` và gán `deleted_at` (ẩn khỏi tìm kiếm ứng viên) | HTTP `200`, `status == "HIDDEN"` (`427.8ms`) | **PASS** |

---

## 3.4. Thực nghiệm và Đánh giá mô hình AI

### 3.4.1. Bộ dữ liệu thực nghiệm (`CV_JD`)
Bộ dữ liệu kiểm định thực tế đặt tại [CV_JD-20261127T160544Z-1-001.zip](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/CV/CV_JD-20261127T160544Z-1-001.zip) và được đánh giá tự động qua script [evaluate_ai.py](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/scripts/evaluate_ai.py) gọi trực tiếp vào AI Service (`:8002`):
- **46 CV PDF** thuộc **6 ngành nghề** (`IT`: 19, `Marketing`: 8, `Sales`: 7, `Kế toán`: 4, `Nhân sự`: 4, `Thiết kế`: 4) và **3 kiểu bố cục** (`classic`, `sidebar` 2 cột, `minimal`); kiểm tra toàn vẹn đạt **46/46** file đọc thành công, `0` file lỗi, `0` file trùng SHA-256.
- **14 JD tiếng Việt (.txt)** tương ứng 6 nhóm ngành, ghép chéo toàn phần thành **$46 \times 14 = 644$ cặp CV–JD**.
- **Nhãn chuẩn (`cv_metadata.csv`, `jd_metadata.csv`):** 100% kỹ năng chuẩn khớp với **135 kỹ năng** trong `skill_taxonomy.json` (`0` kỹ năng ngoài từ điển). Theo `README.md` của bộ dữ liệu, cột `skills_ground_truth` chỉ gắn nhãn từ mục *"Kỹ năng"* của CV (nên `cv_035_KeToan.pdf` và `cv_036_KeToan.pdf` có nhãn rỗng).

### 3.4.2. Đánh giá Bài toán Trích xuất Kỹ năng (`POST /api/v1/ai/parse-cv`)
Kết quả chạy thực tế trên toàn bộ 46 CV PDF (lưu tại [evaluation_summary.json](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/docs/ai_matching/evaluation_results/evaluation_summary.json) và [skill_extraction_metrics.csv](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/docs/ai_matching/evaluation_results/skill_extraction_metrics.csv)):

#### Bảng 3.8: Kết quả đánh giá trích xuất kỹ năng trên 46 CV PDF

| Phương thức tổng hợp | Tổng TP | Tổng FP | Tổng FN | Precision | Recall | F1-Score |
|---|---:|---:|---:|---:|---:|---:|
| **Micro-average (toàn bộ 46 CV)** | **351** | **17** | **2** | **95.38%** (`0.9538`) | **99.43%** (`0.9943`) | **97.36%** (`0.9736`) |
| **Macro-average (44 CV có GT $\neq \emptyset$)** | — | — | — | **95.63%** (`0.9563`) | **99.55%** (`0.9955`) | **97.11%** (`0.9711`) |
| **Macro-average (toàn bộ 46 CV, gồm 2 CV GT rỗng)** | — | — | — | **91.47%** (`0.9147`) | **95.23%** (`0.9523`) | **92.89%** (`0.9289`) |

- **33 / 46 CV (`71.74%`)** đạt điểm tuyệt đối **`F1 = 1.0000`** trên cả 3 loại bố cục (`classic`, `sidebar`, `minimal`).
- Toàn tập chỉ phát sinh **2 False Negatives** trên tổng 353 nhãn kỹ năng thật (`Recall = 99.43%`).

### 3.4.3. Thực nghiệm So sánh 3 Cấu hình Trọng số trên 644 cặp CV–JD (`1.932` lượt gọi AI)
Chạy trực tiếp qua `POST /api/v1/ai/match` trong `138.39s` trên 3 cấu hình trọng số (lưu tại [weight_configs_644_pairs.csv](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/docs/ai_matching/evaluation_results/weight_configs_644_pairs.csv) và [per_jd_ranking_comparison.csv](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/docs/ai_matching/evaluation_results/per_jd_ranking_comparison.csv)):

#### Bảng 3.9: So sánh phân bố điểm và độ ổn định thứ hạng của 3 cấu hình trọng số (644 cặp CV–JD)

| Cấu hình trọng số | Tỷ lệ (`Skill – Semantic – Exp`) | Điểm TB (`Mean ± SD`) | Khoảng điểm (`Min – Max`) | Cặp `>= 80` | Cặp `60 – <80` | Cặp `< 60` | Trùng Top-5 TB vs Baseline | Spearman $\rho$ TB vs Baseline |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **Baseline** | `50% – 35% – 15%` | `36.38 ± 16.24` | `4.7 – 94.7` | 26 | 31 | 587 | `5.00 / 5` | `1.0000` |
| **Config A** *(Ưu tiên Kỹ năng)* | `60% – 25% – 15%` | `33.75 ± 18.03` | `3.4 – 96.2` | 33 | 24 | 587 | `4.93 / 5` | `0.9917` |
| **Config B** *(Ưu tiên Kinh nghiệm)* | `40% – 20% – 40%` | `50.48 ± 15.45` | `2.7 – 97.0` | 37 | 74 | 533 | `4.71 / 5` | `0.9388` |

- **Ghi nhận minh bạch về `MAE` và `Precision@5`:** Bộ dữ liệu chuẩn `CV_JD` hiện tại chưa có bảng chấm điểm thủ công (`human_score`) và nhãn phù hợp (`relevant`) của chuyên gia HR cho 644 cặp CV–JD. Tuân thủ nghiêm ngặt nguyên tắc khoa học không tự tạo nhãn giả, hai chỉ số **`MAE`** và **`Precision@5`** đối chiếu chuyên gia chưa được tính toán trong giai đoạn này (được nêu rõ trong mục Hạn chế và Hướng phát triển; script `evaluate_ai.py` đã hỗ trợ sẵn cờ `--pair-gt` để tính ngay khi có dữ liệu chấm tay).

### 3.4.4. Phân tích Lỗi (Error Analysis — 7 trường hợp thực tế)

#### Bảng 3.10: Phân tích 7 ca sai lệch / đáng chú ý từ kết quả thực nghiệm thật

| STT | Mẫu dữ liệu (`CV` / `Cặp CV–JD`) | Kết quả thực tế của AI | Nhãn / Kỳ vọng chuẩn | Nguyên nhân gốc rễ (Root Cause) | Hướng khắc phục |
|---:|---|---|---|---|---|
| **1** | `cv_008_IT.pdf` *(QA Automation, layout `sidebar`)* | Bỏ sót `Automation Testing` (**FN = 1**, `Recall = 92.86%`) | Có `Automation Testing` trong GT | Bố cục 2 cột `sidebar` hẹp làm cụm từ ghép `"Automation Testing"` bị ngắt xuống dòng khi PyMuPDF tách block. | Bổ sung bước nối dòng mềm (soft-hyphen / newline join) trong vùng cột hẹp trước khi khớp regex. |
| **2** | `cv_020_Marketing.pdf` *(Digital Marketing, layout `sidebar`)* | Bỏ sót `Email Marketing` (**FN = 1**, `Recall = 87.50%`) | Có `Email Marketing` trong GT | Tương tự ca #1: cột `sidebar` hẹp ngắt dòng giữa `"Email"` và `"Marketing"`. | Chuẩn hóa nối các dòng ngắn liền kề trong danh sách kỹ năng của cột `sidebar`. |
| **3** | `cv_001_IT.pdf` *(Backend Java, layout `classic`)* | Trích 14 skills: thêm `JUnit`, `Oracle`, `Scrum` (**FP = 3**, `Precision = 78.57%`) | GT chỉ có 11 skills | 3 kỹ năng trên **có xuất hiện thật** trong phần *Kinh nghiệm / Dự án* của CV, nhưng `skills_ground_truth` theo quy ước `README.md` chỉ gán nhãn từ mục *"Kỹ năng"*. | Đây là khác biệt phạm vi gán nhãn; ở bài toán thực tế việc quét cả phần Dự án giúp không bỏ sót kinh nghiệm thật. |
| **4** | `cv_007_IT.pdf` *(Mobile Flutter, layout `classic`)* | Trích thêm `React` (**FP = 1**, `Precision = 91.67%`) | GT có `React Native` (11 skills) | Trong nội dung dự án có nhắc từ khóa `"React"` độc lập hoặc song song với `"React Native"`, khiến từ điển khớp cả 2 mục. | Phân tách ngữ cảnh khi `"React Native"` đứng gần `"React"` nếu chỉ nói về mobile cross-platform. |
| **5** | `cv_035_KeToan.pdf` & `cv_036_KeToan.pdf` | Trích thêm `Excel` (**FP = 1**, `Precision = 0.0%`) | `skills_ground_truth` rỗng | 2 CV Kế toán không lập mục kỹ năng công cụ riêng nhưng trong mô tả công việc có dùng `"Excel"`. | Đồng nhất quy ước trích xuất toàn CV khi phục vụ HR lọc ứng viên thực tế. |
| **6** | `jd_05_AI_Engineer_NLP_LLM.txt` × `cv_039_NhanSu.pdf` *(IT Recruiter)* | `S_skill = 14.3`, **`S_sem = 64.0`**, `S_exp = 100.0` → **`44.5` điểm (Hạng #3 Baseline)** | CV là HR IT Recruiter, không phải Kỹ sư AI | CV của IT Recruiter mô tả nhiều dự án tuyển dụng kỹ sư AI/Python/Java nên SBERT đánh giá độ gần ngữ nghĩa rất cao (`64.0`). | Khuyến nghị HR dùng **Config A (`60/25/15`)** khi tuyển vị trí kỹ thuật sâu để kéo giảm điểm nhóm trái ngành (`44.5 → 39.6`). |
| **7** | `jd_09_Digital_Marketing_Performance.txt` × `cv_026_Marketing.pdf` *(Fresher 0 năm)* | Baseline: `55.5` (**Hạng #4**) → Config B: **`38.6` (Hạng #44)** | JD yêu cầu *Từ 2 năm kinh nghiệm* (`Exp = 0.0`) | Với Baseline (`W_exp = 15%`), điểm ngữ nghĩa cao (`73.0`) kéo thực tập sinh lên Top 4 dù thiếu hẳn kinh nghiệm. | Sử dụng **Config B (`40/20/40`)** đưa `cv_026` tụt 40 bậc xuống `#44`, nhường Top 5 cho `cv_023_Marketing.pdf` (`Exp=100`, `#6 → #5`). |

---

## 3.5. Danh sách ảnh chụp màn hình cần chèn vào Báo cáo

Sinh viên chạy hệ thống theo hướng dẫn ở tài liệu Live Demo và chụp **15 ảnh màn hình** thực tế dưới đây để chèn tương ứng vào Mục `3.1` – `3.4`:

| Ký hiệu hình | Đường dẫn màn hình (Route) | Nội dung & Chú thích đề xuất trong Báo cáo |
|---|---|---|
| **Hình 3.1** | `/login` & `/register` | Giao diện Đăng nhập và Đăng ký phân vai trò (Ocean Blue `#155EEF`, nền `#F5F8FC`). |
| **Hình 3.2** | `/candidate` | Dashboard Ứng viên với khối **Top 5 Việc làm AI Gợi ý (`RecommendedJobs`)** kèm `% Phù hợp` và kỹ năng khớp. |
| **Hình 3.3** | `/candidate/profile` | Trang Hồ sơ cá nhân, Upload PDF CV (gợi ý kỹ năng tự động) và nút **Xuất hồ sơ PDF**. |
| **Hình 3.4** | PDF viewer ngoài trình duyệt | Kết quả file `ho-so-ung-vien.pdf` xuất tiếng Việt chuẩn font `DejaVuSans`. |
| **Hình 3.5** | `/candidate/jobs` | Trang Tìm kiếm & Lọc việc làm theo từ khóa, địa điểm, cấp bậc, mức lương. |
| **Hình 3.6** | `/candidate/jobs/{jobId}` | Chi tiết tin tuyển dụng và hộp **Xem trước điểm AI / Nộp đơn (`MatchResultBox`)** với `score_breakdown`. |
| **Hình 3.7** | `/candidate/applications` & Modal Chuông | Trang theo dõi đơn ứng tuyển (Stepper `PipelineProgress`, lịch phỏng vấn) và danh sách thông báo trên `NotificationBell`. |
| **Hình 3.8** | `/recruiter/company-profile` | Trang quản lý hồ sơ doanh nghiệp của Nhà tuyển dụng (trạng thái `PENDING` / `VERIFIED`). |
| **Hình 3.9** | `/recruiter/jobs` | Modal Tạo/Sửa tin tuyển dụng tích hợp khối **Cấu hình tiêu chí đánh giá AI (`matching_weights`)** và thanh kiểm tra tổng `100%`. |
| **Hình 3.10** | `/recruiter/jobs/{jobId}/applications` | Bảng xếp hạng ứng viên theo `ai_match_score` giảm dần kèm **PDF Previewer** xem CV trực tiếp trên web. |
| **Hình 3.11** | `/recruiter/jobs/{jobId}/applications` *(Chi tiết)* | Bảng phân tích điểm thành phần nhân trọng số snapshot (`Skill × W%`, `Semantic × W%`, `Exp × W%`), `Matched/Missing Skills` và cập nhật Pipeline `INTERVIEW`. |
| **Hình 3.12** | `/candidate/chat` & `/recruiter/chat` | Giao diện **Chat Realtime 2 cột** qua WebSocket hiển thị đồng bộ hai phía (`Đã kết nối realtime`). |
| **Hình 3.13** | `/admin` | **Admin Dashboard** hiển thị 4 thẻ thống kê và 3 biểu đồ phân bố (Tiến độ tuyển dụng, Phân bố điểm AI `<50%`, `50–75%`, `>75%`). |
| **Hình 3.14** | `/admin/companies` & `/admin/users` | Giao diện Admin phê duyệt doanh nghiệp `PENDING → VERIFIED` và quản lý khóa/mở khóa tài khoản. |
| **Hình 3.15** | Terminal / Console | Ảnh chụp kết quả chạy `pytest` (`55/55 PASSED`) và `scripts/evaluate_ai.py`. |
