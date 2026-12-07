# BÁO CÁO AUDIT BAN ĐẦU (PHASE 0 — REPOSITORY, DATASET & AI SERVICE AUDIT)
## Smart Recruitment Platform — Triển khai Tuần 12 & Tuần 13 (Hưởng — Team Leader)

- **Ngày thực hiện:** 27/11/2026
- **Thư mục làm việc:** `f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project - Copy`
- **Phạm vi kiểm toán:** Git Repository, Bộ dữ liệu thực nghiệm (46 CV & 14 JD + Ground Truth), AI Service (`:8002`), Core Service (`:8001`), API Gateway (`:8000`), Frontend (`:5173`), MongoDB (`:27017`) và Tài liệu báo cáo hiện có.
- **Trạng thái can thiệp mã nguồn:** **Chưa chỉnh sửa bất kỳ file code hay dữ liệu gốc nào** (tuân thủ nghiêm ngặt quy tắc Giai đoạn 0).

---

## 1. Kiểm Tra Repository & Hiện Trạng Hệ Thống (Mục 0.1)

### 1.1. Trạng thái Git & Lịch sử Commit
- **Nhánh hiện tại (`git branch --show-current`):** `main`
- **Commit `HEAD` hiện tại:** `559ae0403acddec306f47a60e460851a7c363229` (`559ae04` — đồng bộ 100% với `origin/main`).
- **Trạng thái Working Tree (`git status -sb -uall`):**
  - **File đã theo dõi bị sửa đổi (`Modified`):** `0` file (cây mã nguồn theo dõi hoàn toàn sạch).
  - **File chưa theo dõi (`Untracked`):** `1` file tài liệu ở thư mục gốc (`?? Phan_tich_Use_Case_CareerAI.docx`).
  - Các file `.env` và thư mục `uploads/` nằm trong [.gitignore](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/.gitignore) nên được giữ nguyên an toàn trên máy cục bộ.
- **12 Commit gần nhất trên nhánh `main`:**
  ```text
  559ae04 (HEAD -> main, origin/main) feat: complete week 10-11 recruitment pipeline, notifications, chat and admin portal
  c680bca Merge pull request #27 from Lehuong11062005/feat/application-status
  add3b42 (origin/feat/application-status) add button
  5c9dc0e Merge pull request #26 from Lehuong11062005/feat/application-status
  9285b19 update
  65474a5 update
  2586c4f feat/application-status
  4a2f5ae Merge pull request #25 from Lehuong11062005/feature/cuong-week8-9
  c028a41 (origin/feature/cuong-week8-9) merge: main into feature/cuong-week8-9
  de8b99d feat: notifications + email (task 9.3), chat REST + websocket (task 10.3)
  ae49c51 Merge pull request #24 from Lehuong11062005/nam/tuan-10-11
  a5c3c32 (origin/nam/tuan-10-11) feat: hoàn thiện phân hệ quản trị tuần 10 và 11
  ```
- **Rà soát toàn bộ nhánh Git (`git branch -a` & `.git/objects/pack`):** Đã kiểm tra cây thư mục của tất cả các nhánh cục bộ và nhánh từ xa (`main`, `ai-parser-match`, `improve`, `jd`, `jd3`, `feature/cuong-week8-9`, `nam/tuan-10-11`, `fix/week9-audit-updates`, v.v.) cùng packfile lịch sử Git: xác nhận bộ dữ liệu 46 CV / 14 JD và các file `.csv` Ground Truth **chưa từng được commit lên Git repository**.

### 1.2. Hiện trạng các Module Kiến trúc & Môi trường Chạy
| Thành phần | Thư mục / Nguồn | Cấu hình Port | Trạng thái tiến trình lúc Audit | Ghi chú kỹ thuật phát hiện thực tế |
|---|---|---:|---|---|
| **MongoDB** | `mongodb://localhost:27017/recruitment_db` | `27017` | **ĐANG CHẠY (`LISTENING`)** | Gồm 8 collections chuẩn: `users` (13), `companies` (5), `job_postings` (9), `applications` (3), `skills_taxonomy` (147), `conversations` (0), `messages` (0), `notifications` (0). |
| **API Gateway** | [main.py](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/services/api-gateway/app/main.py) | `8000` | Đang tắt (chưa mở port) | Route gốc `GET /` trả `{"messager": "Api-gateway is running"}`. Forward `/api/v1/ai/{path}` → `:8002`, `/ws/{path}` → `ws://localhost:8001/ws/{path}`, và `/{path}` → `:8001` (nhờ vậy `GET /health` qua `:8000` sẽ proxy xuống `:8001/health`). Lưu ý: [security.py](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/services/api-gateway/app/core/security.py) chưa được gắn vào router của Gateway; việc xác thực JWT và RBAC đang do Core Service đảm nhiệm, còn `/api/v1/ai/*` đi qua Gateway không yêu cầu JWT. |
| **Core Service** | [main.py](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/services/core-service/app/main.py) | `8001` | Đang tắt (chưa mở port) | Đầy đủ 11 nhóm router (`auth`, `users`, `skills`, `jobs`, `applications`, `companies`, `ai_analysis`, `notifications`, `chat`, `ws_router`, `admin`). Giới hạn upload CV ở Core là `CV_MAX_SIZE_MB=5` (trong `.env`), thấp hơn giới hạn `MAX_PDF_SIZE_MB=10` của AI Service. |
| **AI Service** | [main.py](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/services/ai-service/app/main.py) | `8002` | Đang tắt (chưa mở port) | Mô hình `paraphrase-multilingual-MiniLM-L12-v2` đã có sẵn trong HuggingFace cache cục bộ. Chạy `pytest services/ai-service/tests` đạt **5/5 PASSED** (`64.13s` trên CPU). |
| **Frontend** | [App.jsx](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/frontend/src/App.jsx), [env.js](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/frontend/src/config/env.js) | `5173` | Đang tắt (chưa mở port) | React 19 + Vite 8 trỏ `VITE_API_URL=http://localhost:8000`. **Cảnh báo cấu hình quan trọng:** Trong `frontend/.env` hiện đang đặt `VITE_MOCK_AUTH=true` (hiển thị nút đăng nhập giả lập không qua backend). Khi chạy E2E Validation và bảo vệ đồ án bắt buộc phải kiểm tra/chuyển `VITE_MOCK_AUTH=false`. |

### 1.3. Kiểm tra Tài liệu Phân công & Báo cáo Hiện có
1. **Trong repository (`docs/reports/` & thư mục gốc):**
   - [week10_week11_audit_report.md](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/docs/reports/week10_week11_audit_report.md), [week10_week11_final_audit.md](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/docs/reports/week10_week11_final_audit.md), [week10_week11_git_integrity_report.md](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/docs/reports/week10_week11_git_integrity_report.md), [admin_layout_final_verification.md](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/docs/reports/admin_layout_final_verification.md): Tài liệu kiểm toán và nghiệm thu các chức năng Tuần 10–11.
   - [Phan_tich_Use_Case_CareerAI.docx](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/Phan_tich_Use_Case_CareerAI.docx): Tài liệu Mục 2 (Mô hình hóa chức năng Use Case 2.4.1 → 2.4.18).
2. **Trong thư mục môn học liền kề trên máy (`F:/MonHoc/Do_an_chuyen_nganh/` & `Downloads`):**
   - `Cấu Trúc Báo Cáo.docx`: Đề cương tổng thể 3 Phần của nhóm, xác nhận vị trí chính xác của **Mục 3.4** thuộc **PHẦN 3: TRIỂN KHAI, KIỂM THỬ VÀ ĐÁNH GIÁ HỆ THỐNG** (ngay sau `3.3. Kịch bản thử nghiệm và Kiểm thử chức năng phần mềm`):
     - `3.1. Triển khai hệ thống phần mềm`
     - `3.2. Triển khai Module AI Engine`
     - `3.3. Kịch bản thử nghiệm và Kiểm thử chức năng phần mềm`
     - `3.4. Kịch bản thử nghiệm và Đánh giá hệ thống AI (AI Evaluation & Testing)`
   - `Tuan_8_9_Bao_cao_Phan_3_Nam.docx`: Bản thảo Phần 3 của Nam hiện mới có mục `3.1` và `3.2` (cũng ghi rõ ở cuối mục 3.2: *"Việc đánh giá chất lượng mô hình cần một tập CV và JD có điểm đối chiếu riêng"*).
   - `Bao_Cao_Muc_2_3_Nghien_Cuu_AI_Smart_Recruitment.docx`: Bản viết Mục `2.3` mô tả thiết kế lý thuyết bộ dữ liệu 46 CV (`cv_metadata.csv`), 14 JD (`jd_metadata.csv`, `jd_01`..`jd_14`) và 644 cặp đối sánh.

---

## 2. Audit Bộ Dữ Liệu Thực Nghiệm & Ground Truth (Mục 0.2)

### 2.1. Bảng Kiểm Kê Thực Tế
| Thành phần | Số lượng kỳ vọng | Số lượng thực tế (trong Repo) | Trạng thái | Ghi chú kiểm chứng thực tế |
|---|---:|---:|---|---|
| **CV PDF chuẩn** (`cv_001`..`cv_046`) | 46 | **0** *(ngoài bộ chuẩn có 5 file upload rời rạc, chỉ tương đương 2 CV thật bị trùng + 1 file rỗng)* | **MISSING (BLOCKER)** | Không có thư mục dataset 46 CV trong repo hay trên ổ đĩa (`C:\`, `F:\`). Trong `Downloads` chỉ có duy nhất 1 file lẻ `cv_001_IT.pdf` (`48,810` bytes). |
| **JD chuẩn** (`jd_01`..`jd_14`) | 14 | **0** *(trong MongoDB chỉ có 9 `job_postings` dev/demo)* | **MISSING (BLOCKER)** | Không tồn tại 14 file `.txt` JD chuẩn (`jd_01`..`jd_14`). 9 tin trong `recruitment_db.job_postings` là 6 tin `[DEV]` từ `seed_dev.py` và 3 tin nhập tay thử nghiệm (`Backend Developer`, `Bai tuyen dung`, `Tiểu Tester`). |
| **CV metadata** (`cv_metadata.csv`) | 46 dòng | **0** | **MISSING (BLOCKER)** | File `cv_metadata.csv` không tồn tại ở bất kỳ đâu trong workspace, lịch sử Git hay ổ đĩa cục bộ. |
| **JD metadata** (`jd_metadata.csv`) | 14 dòng | **0** | **MISSING (BLOCKER)** | File `jd_metadata.csv` không tồn tại ở bất kỳ đâu trong workspace, lịch sử Git hay ổ đĩa cục bộ. |
| **Ground Truth kỹ năng** (`skills_ground_truth`) | 46 mẫu CV | **0** | **MISSING (BLOCKER)** | Không có `cv_metadata.csv` hoặc `expected_skills.json` chứa nhãn kỹ năng chuẩn đã được con người xác nhận. |
| **Ground Truth matching score & relevance** (cặp CV–JD) | Theo cặp CV–JD (tối đa 644 cặp) | **0** | **MISSING (BLOCKER)** | Không tồn tại bảng điểm Human Ground Truth hay nhãn mức độ phù hợp (relevance) do Cường/nhóm chấm thủ công trong repo, MongoDB hay ổ đĩa cục bộ. |

### 2.2. Kiểm tra Chi Tiết 5 File PDF Đang Tồn Tại Trong `services/core-service/uploads/cvs/`
Để đảm bảo không bỏ sót dữ liệu sẵn có, đã kiểm tra trực tiếp từng file bằng `PyMuPDF` (`fitz`), băm `SHA-256` và chạy hàm trích xuất thực tế của `CVParserService`:

| STT | Đường dẫn tương đối trong `uploads/cvs/` | Dung lượng | SHA-256 (16 ký tự đầu) | Đọc được PDF? | Số trang / Số ký tự | Phân loại & Phát hiện trùng lặp |
|---:|---|---:|---|---|---:|---|
| 1 | `6acfd68431affcedf75929da/1090c21107ef49e7824f1c9cab90277f.pdf` | 48,810 B | `c3f19f9840f2efb5` | Có (`%PDF-`) | 1 trang / 1,032 ký tự | Trùng mã băm 100% với file `cv_001_IT.pdf` (`Nguyễn Minh Khôi`). AI bóc tách được 14 kỹ năng. |
| 2 | `6acfd68431affcedf75929da/33a53dc8f77e4c3b991ee776f564d733.pdf` | 48,810 B | `c3f19f9840f2efb5` | Có (`%PDF-`) | 1 trang / 1,032 ký tự | **Bản sao trùng lặp 100%** với file số 1 (do upload/apply nhiều lần). |
| 3 | `6acfd68431affcedf75929da/e2fd02e589a645e0b56d9cc5fc49b52a.pdf` | 113,136 B | `9b26c0186e442014` | Có (`%PDF-`) | 1 trang / 3,194 ký tự | CV cá nhân dùng thử nghiệm (`Le Ba Huong`), không thuộc tập 46 CV ẩn danh chuẩn. |
| 4 | `6acfd68431affcedf75929da/f1f3c125b37b4a708683de4d72a9388a.pdf` | 113,136 B | `9b26c0186e442014` | Có (`%PDF-`) | 1 trang / 3,194 ký tự | **Bản sao trùng lặp 100%** với file số 3. |
| 5 | `6b085077d0bd65cacb9422b3/e2e_cv.pdf` | 104 B | `5236797959035136` | Header `%PDF-` nhưng 0 trang | 0 trang / 0 ký tự | File stub rỗng từ quá trình test E2E (bị `parse_pdf_full` từ chối `422` do văn bản rỗng). |

**Kết luận kiểm kê dữ liệu (0.2):**
- Bộ dữ liệu chuẩn 46 CV PDF, 14 JD, `cv_metadata.csv`, `jd_metadata.csv`, `skills_ground_truth` và bảng Ground Truth điểm/relevance CV–JD **hiện hoàn toàn chưa có mặt trong repository và máy cục bộ**.
- Theo đúng Nguyên tắc bắt buộc (Phần II.1): **Tuyệt đối không tự tạo dữ liệu giả thay thế, không tự sinh Ground Truth để chạy lấy số liệu giả lập**.

---

## 3. Audit Chi Tiết AI Service (Mục 0.3)

Đã đọc trực tiếp toàn bộ mã nguồn của AI Service tại `services/ai-service/app/` và đối chiếu với tầng tích hợp tại Core Service (`services/core-service/app/`).

### 3.1. Danh sách Endpoints & Hợp đồng Dữ liệu (Response Schema)
1. **`GET /health`** ([main.py](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/services/ai-service/app/main.py#L25-L31)):
   - Trả về: `{"status": "healthy", "service": "ai-service", "model": "paraphrase-multilingual-MiniLM-L12-v2"}`.
2. **`POST /api/v1/ai/parse-cv`** ([ai_matching.py](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/services/ai-service/app/routers/ai_matching.py#L18-L25)):
   - Input: `multipart/form-data` với trường `file` (`UploadFile`).
   - Output (`ParseCVResponse` — [matching.py](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/services/ai-service/app/schemas/matching.py#L5-L11)):
     ```json
     {
       "status": "success",
       "filename": "cv_001_IT.pdf",
       "parsed_text": "...",
       "skills": ["Java", "Spring Boot", "..."],
       "extracted_skills": ["Java", "Spring Boot", "..."],
       "embedding_vector": [0.0123, -0.0456, "... (384 floats)"]
     }
     ```
3. **`POST /api/v1/ai/match`** ([ai_matching.py](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/services/ai-service/app/routers/ai_matching.py#L28-L36)):
   - Input (`MatchingRequest` JSON):
     - `cv_text: str` (bắt buộc không rỗng, nếu rỗng trả `400`)
     - `jd_text: str` (bắt buộc không rỗng, nếu rỗng trả `400`)
     - `candidate_skills: List[str] = []`
     - `required_skills: List[str] = []`
     - `candidate_experience_years: float = 0.0`
     - `job_experience_required: float = 0.0`
   - Output (`MatchingResponse` — [matching.py](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/services/ai-service/app/schemas/matching.py#L23-L37)):
     ```json
     {
       "ai_match_score": 89.6,
       "matching_version": "v1.0-SBERT",
       "embedding_vector": ["... (384 floats của CV)"],
       "ai_analysis": {
         "matched": ["Java", "Spring Boot"],
         "missing": ["PostgreSQL"],
         "matched_skills": ["Java", "Spring Boot"],
         "missing_skills": ["PostgreSQL"],
         "score_breakdown": {
           "skill_score": 87.5,
           "experience_score": 100.0,
           "semantic_score": 88.2,
           "skill_match": 87.5,
           "semantic_match": 88.2,
           "experience_match": 100.0
         },
         "recommendation": "Hồ sơ rất phù hợp với vị trí (điểm 89.6/100)..."
       }
     }
     ```
4. **`POST /api/v1/ai/match-cv`** ([ai_matching.py](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/services/ai-service/app/routers/ai_matching.py#L39-L74)):
   - Input: `multipart/form-data` kết hợp trực tiếp `file` PDF + `jd_text` + `required_skills` (JSON array hoặc chuỗi phân tách dấu phẩy) + `candidate_experience_years` + `job_experience_required`, trả về cùng `MatchingResponse`.
5. **`POST /api/v1/ai/embed`** ([ai_matching.py](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/services/ai-service/app/routers/ai_matching.py#L77-L86)):
   - Input: `{"text": "..."}` → Output: `{"embedding": [...384 floats...], "model_version": "paraphrase-multilingual-MiniLM-L12-v2"}`.

### 3.2. Phân tích Logic Bên Trong & Xử lý Lỗi PDF
1. **Xử lý PDF & Bố cục 2 cột ([cv_parser.py](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/services/ai-service/app/services/cv_parser.py#L51-L159)):**
   - Kiểm tra kích thước `> 10MB` → trả `HTTP 413`.
   - Kiểm tra 5 byte đầu `!= b"%PDF-"` → trả `HTTP 400`.
   - Lỗi giải mã cấu trúc PDF của PyMuPDF → trả `HTTP 400`.
   - Đọc bảng qua `page.find_tables()` (nếu có) nối bằng `" | "` và lọc chồng lấp diện tích `>= 50%` với text blocks thường; phát hiện bố cục 2 cột (`has_two_columns`) dựa trên `midpoint = page_width / 2` và tách vùng theo các khối tiêu đề trải ngang (`spanning >= 0.62 * page_width`) để đọc hết cột trái trước cột phải trong từng phân vùng.
   - Chuẩn hóa Unicode `NFC` qua `clean_text()`, giữ lại các dấu kỹ thuật `+#.-/(),:;@_%&'"!?`. Nếu sau khi làm sạch văn bản rỗng (ví dụ PDF scan ảnh thuần) → trả `HTTP 422`.
2. **Trích xuất kỹ năng ([cv_parser.py](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/services/ai-service/app/services/cv_parser.py#L160-L187) & [skill_taxonomy.json](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/services/ai-service/app/core/skill_taxonomy.json)):**
   - Từ điển chuẩn thực tế gồm **135 kỹ năng chuẩn (canonical skills)** chia làm **10 nhóm ngành** với tổng cộng **96 aliases** *(lưu ý: bản nháp báo cáo Mục 2.3 ghi "12 nhóm ngành" là chưa khớp với 10 nhóm thực tế trong `skill_taxonomy.json`)*.
   - Với `"C"` và `"R"`: dùng regex có phân biệt hoa thường `(?:(?<=[:,\n•;(\s])|^)(C|R)(?=[,;\n)\s/]|$)(?!\s*(?:CP|TNHH|Level))`.
   - Với các kỹ năng và alias còn lại: dùng regex `(?<![\w#+])<escaped_term>(?![\w#+])` kèm `re.IGNORECASE`.
3. **Tính điểm Matching ([similarity.py](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/services/ai-service/app/services/similarity.py#L48-L149)):**
   - Vector hóa `clean_text(cv_text)` và `clean_text(jd_text)` bằng `SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")` với `normalize_embeddings=True` → `semantic_score = round(clamp(dot(u, v) * 100, 0, 100), 1)`.
   - Nếu `payload.required_skills` rỗng, hệ thống tự động trích xuất kỹ năng từ `jd_text` làm `required_skills`. Nếu vẫn rỗng (`len(required_skills) == 0`), `skill_score = 100.0` *(lưu ý: chi tiết này trong code khác với công thức `S_skill = S_semantic` viết trong Mục 2.3 của báo cáo nháp)*.
   - **Phát hiện kỹ thuật đáng chú ý trong `similarity.py` dòng 85–93:** Khi kiểm tra lại các alias của kỹ năng bắt buộc trực tiếp trên `cv_text`, hàm `evaluate_cv_jd` dùng chung mẫu `(?<![\w#+])term(?![\w#+])` với `re.IGNORECASE` mà không áp dụng bộ lọc ngữ cảnh riêng cho `"C"` và `"R"` như `CVParserService.extract_skills()`. Nếu JD yêu cầu ngôn ngữ `"C"` hoặc `"R"`, nhánh fallback này có thể khớp nhầm chữ `"C"`/`"c"` đơn lẻ trong văn bản (ví dụ `"Công ty CP"`).
   - Công thức tổng hợp thực tế: `final_score = round(0.50 * skill_score + 0.35 * semantic_score + 0.15 * experience_score, 1)`.
4. **Dependencies & Model Version ([requirements.txt](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/services/ai-service/requirements.txt), [config.py](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/services/ai-service/app/core/config.py)):**
   - `MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"`, vector `384` chiều.
   - `MATCHING_VERSION = "v1.0-SBERT"`.
   - Thư viện trên môi trường Python `3.13.9`: `fastapi`, `uvicorn`, `pymupdf` (`fitz`), `sentence-transformers`, `torch`, `scikit-learn`, `pydantic-settings`.

### 3.3. Trả Lời 5 Câu Hỏi Trọng Tâm Của Mục 0.3
1. **AI trả về danh sách kỹ năng ở dạng nào?**
   - Trả về dưới dạng `List[str]` chứa **tên kỹ năng chuẩn hóa (Canonical Skill Name)** theo `skill_taxonomy.json` tại cả 2 trường `skills` và `extracted_skills` của `ParseCVResponse` (và `matched`/`matched_skills`, `missing`/`missing_skills` trong `MatchingResponse.ai_analysis`). Khi lưu qua Core Service, Core mới ánh xạ sang `ObjectId` / `SkillRef` (`{id, name, category}`).
2. **Điểm matching nằm ở field nào?**
   - Nằm ở trường gốc `ai_match_score` (`float`) của `MatchingResponse` (từ `/api/v1/ai/match` và `/api/v1/ai/match-cv`). Điểm thành phần nằm tại `ai_analysis.score_breakdown` (`skill_score`, `semantic_score`, `experience_score`). Riêng API gợi ý việc làm ở Core Service (`GET /api/v1/jobs/recommendations`) tính Cosine thuần giữa 2 vector nhúng và trả ở trường `match_score`.
3. **Điểm có miền giá trị `0–1` hay `0–100`?**
   - Miền giá trị thực tế là **`0–100`** (`float`, làm tròn 1 chữ số thập phân tại AI Service, ví dụ `89.6`; Core Service chặn biên `[0.0, 100.0]`).
4. **Ranking đang sắp xếp theo trường nào?**
   - **Xếp hạng ứng viên cho Nhà tuyển dụng (`GET /api/v1/jobs/{job_id}/applications` — [application_service.py](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/services/core-service/app/services/application_service.py#L526-L529)):** Sắp xếp giảm dần theo `{"ai_match_score": -1, "applied_at": -1}` trong MongoDB Aggregation Pipeline.
   - **Gợi ý Top-5 việc làm cho Ứng viên (`GET /api/v1/jobs/recommendations` — [job_service.py](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/services/core-service/app/services/job_service.py#L85-L90)):** Sắp xếp giảm dần theo `cosine` giữa `candidate_embedding` và `job_embedding_vector` (chỉ xét công ty `VERIFIED` và tin `OPEN`), lấy Top 5.
5. **Có sử dụng `matching_version` không?**
   - **Có.** AI Service luôn gắn `matching_version: "v1.0-SBERT"`. Core Service lưu giá trị này vào `applications.matching_version` và thống kê theo phiên bản tại API `GET /api/v1/admin/statistics` (`by_matching_version`).

### 3.4. Phát hiện Lệch Nhỏ Giữa `skill_taxonomy.json` và Collection `skills_taxonomy` Trong MongoDB
- File `services/ai-service/app/core/skill_taxonomy.json` (và `scripts/seed_dev.py`) chuẩn hóa đúng **135** kỹ năng.
- Tuy nhiên, trong `recruitment_db` hiện tại có **147** bản ghi `skills_taxonomy` do trước đây từng chạy thêm [seed_skills.py](file:///f:/MonHoc/Do_an_chuyen_nganh/Recruitment_project%20-%20Copy/services/core-service/seed_skills.py) chèn thêm 12 tên khác chuẩn (`ReactJS`, `NodeJS`, `VueJS`, `TailwindCSS`, `HTML/CSS`, `C#/.NET`, `CI/CD`, `Data Analysis`, `Teamwork`, `Communication`, `Problem Solving`, `English`). Khi đánh giá AI Service trực tiếp theo chuẩn `skill_taxonomy.json` (135 kỹ năng), cần bám sát `skill_taxonomy.json` làm nguồn chuẩn duy nhất; đồng thời lưu ý chi tiết này khi kiểm thử E2E tạo JD trên Core Service.

---

## 4. Tổng Hợp Blocker & Điều Kiện Chuyển Sang Phase 1–4

### 4.1. Danh sách Blocker Thực Tế
| Mã Blocker | Mức độ | Mô tả chi tiết | Ảnh hưởng tới các Task Tuần 12–13 |
|---|---|---|---|
| **BLK-01** | **CRITICAL (BLOCKED)** | Thiếu bộ **46 file CV PDF chuẩn** (`cv_001`..`cv_046`) và **`cv_metadata.csv`** (kèm trường `skills_ground_truth`). | Chặn trực tiếp **Task 11.2** (chạy thực nghiệm trích xuất kỹ năng, tính Precision/Recall/F1), **Task 11.5** (Error Analysis trên mẫu thật) và **Task 12.1** (số liệu thực nghiệm Mục 3.4). |
| **BLK-02** | **CRITICAL (BLOCKED)** | Thiếu bộ **14 bản JD chuẩn** (`jd_01`..`jd_14`) và **`jd_metadata.csv`** (kèm `required_skills`, `experience_required`). | Chặn trực tiếp **Task 11.2** (thực nghiệm Matching 46 CV × 14 JD), **Task 11.5** và **Task 12.1**. |
| **BLK-03** | **CRITICAL (BLOCKED)** | Thiếu **Bảng Ground Truth điểm Matching CV–JD và nhãn Relevance** đã được con người (Cường/nhóm) xác nhận. | Chặn trực tiếp phép tính **MAE** (Mục 4.3) và **Precision@5** (Mục 4.4) theo quy tắc bắt buộc *"Không lấy chính AI score làm Ground Truth, không tự sinh Ground Truth"*. |

### 4.2. Điều Kiện Để Chuyển Sang Phase 1 (Evaluation Design & Implementation)
Để tháo gỡ `BLK-01`, `BLK-02`, `BLK-03` và chuyển sang **PHASE 1 → PHASE 6** đúng thứ tự bắt buộc mà không vi phạm nguyên tắc chống giả lập số liệu:
1. Cung cấp (copy vào thư mục dự án, ví dụ `data/benchmark/` hoặc chỉ rõ đường dẫn) bộ dữ liệu chuẩn gồm:
   - 46 file PDF CV + `cv_metadata.csv` (có `skills_ground_truth`).
   - 14 file JD (`.txt` / dữ liệu JD chuẩn) + `jd_metadata.csv`.
   - File Ground Truth điểm đánh giá thủ công & nhãn phù hợp (relevance) cho các cặp CV–JD do Cường phối hợp xây dựng (nếu bảng Ground Truth chỉ chấm trên một tập con các cặp CV–JD hoặc dùng thang điểm `0–10` / `0–100` hay nhãn phân bậc, pipeline sẽ kiểm kê và chuẩn hóa minh bạch đúng theo dữ liệu thật được cung cấp).
2. Xác nhận nếu một phần Ground Truth (ví dụ điểm chấm tay toàn bộ 644 cặp) chưa có đủ từ nhóm để thống nhất phạm vi báo cáo hạn chế trung thực theo đúng quy định của Phần II & Phần IV.
