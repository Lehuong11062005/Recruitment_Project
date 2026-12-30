# CareerAI — Smart Recruitment Platform

> **Nền tảng Tuyển dụng Thông minh** ứng dụng kiến trúc **Microservices (3 Services)** kết hợp mô hình xử lý ngôn ngữ tự nhiên **Sentence-BERT (`paraphrase-multilingual-MiniLM-L12-v2`)** hỗ trợ bóc tách CV PDF đa bố cục, chấm điểm tương thích CV – JD theo trọng số linh hoạt (`v2.0-configurable`), gợi ý việc làm bằng vector ngữ nghĩa và nhắn tin thời gian thực qua WebSocket.

![React](https://img.shields.io/badge/Frontend-React%2019%20%2B%20Vite%208-155EEF?logo=react&logoColor=white)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI%20%2B%20Beanie%20ODM-009688?logo=fastapi&logoColor=white)
![MongoDB](https://img.shields.io/badge/Database-MongoDB%20(8%20Collections)-47A248?logo=mongodb&logoColor=white)
![AI](https://img.shields.io/badge/AI%20Engine-Sentence--BERT%20%2B%20PyMuPDF-FF6F00?logo=pytorch&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-55%2F55%20Pytest%20PASSED-brightgreen)

---

## Mục lục

- [Tổng quan & Kiến trúc hệ thống](#tổng-quan--kiến-trúc-hệ-thống)
- [Tính năng chính theo vai trò](#tính-năng-chính-theo-vai-trò)
- [Module AI Engine](#module-ai-engine)
- [Công nghệ sử dụng](#công-nghệ-sử-dụng)
- [Cấu trúc thư mục](#cấu-trúc-thư-mục)
- [Hướng dẫn cài đặt & khởi chạy cục bộ](#hướng-dẫn-cài-đặt--khởi-chạy-cục-bộ)
- [Kiểm thử hệ thống](#kiểm-thử-hệ-thống)
- [Triển khai Cloud](#triển-khai-cloud)
- [Nhóm thực hiện](#nhóm-thực-hiện)

---

## Tổng quan & Kiến trúc hệ thống

Hệ thống được thiết kế theo mô hình **3 dịch vụ backend độc lập** kết nối **MongoDB** và giao diện đơn trang **ReactJS**:

```mermaid
flowchart TB
    FE["Frontend Client (React 19 + Vite)<br/>Port 5173 — Ocean Blue UI"]
    GW["API Gateway (FastAPI + HTTPX)<br/>Port 8000 — Routing, JWT Auth, WS Proxy"]
    CORE["Core Service (FastAPI + Beanie/Motor)<br/>Port 8001 — Nghiệp vụ, RBAC, Chat, Export PDF"]
    AI["AI Engine Service (FastAPI + PyMuPDF + SBERT)<br/>Port 8002 — Parse CV, Embedding 384d, Hybrid Match"]
    DB[("MongoDB<br/>recruitment_db — 8 Collections")]
    ST[("CV & Media Storage<br/>Cloudinary / Local Private Storage")]

    FE -->|"HTTP REST + Bearer JWT"| GW
    FE <-->|"WebSocket /ws/chat/{id}?token=JWT"| GW
    GW -->|"Proxy /api/v1/* (trừ /ai/*)"| CORE
    GW -->|"Proxy WS /ws/*"| CORE
    GW -->|"JWT Verified /api/v1/ai/*"| AI
    CORE -->|"HTTPX /parse-cv, /embed, /match"| AI
    CORE <-->|"Motor Async + Beanie ODM"| DB
    CORE <-->|"Upload & Authorized Stream"| ST
```

**8 Collections chuẩn hóa trên MongoDB:** `users`, `companies`, `skills_taxonomy`, `job_postings`, `applications`, `notifications`, `conversations`, `messages`.

---

## Tính năng chính theo vai trò

### 1. Ứng viên (Candidate)
- **Xác thực & Hồ sơ cá nhân:** Đăng ký/Đăng nhập JWT, quản lý thông tin cá nhân và chọn kỹ năng qua `SkillPicker` (Autocomplete trên **135 kỹ năng chuẩn** + tạo mới).
- **Upload CV PDF & Gợi ý kỹ năng tự động:** Kiểm tra định dạng (`400`) và dung lượng tối đa 5 MB (`413`); AI tự bóc tách CV (1 cột & 2 cột) để gợi ý kỹ năng và tạo vector hồ sơ.
- **Xuất hồ sơ cá nhân sang PDF:** Tải file `Ho_So_<Ten>.pdf` chuẩn tiếng Việt (font `DejaVuSans`, dựng bằng ReportLab).
- **Tìm kiếm, Lọc & Gợi ý việc làm AI:** Tìm kiếm theo từ khóa, địa điểm, cấp bậc, mức lương; hiển thị **Top 5 việc làm AI gợi ý** dựa trên Cosine Similarity.
- **Ứng tuyển & Chấm điểm AI tức thì:** Xem điểm `% AI Match`, `score_breakdown`, `Matched / Missing Skills`; chống nộp trùng bằng Unique Index (`409 Conflict`).
- **Theo dõi Pipeline, Thông báo & Chat Realtime:** Stepper 5 trạng thái (`APPLIED → SCREENING → INTERVIEW → HIRED / REJECTED`), xem lịch phỏng vấn, chuông thông báo In-App và nhắn tin trực tiếp qua WebSocket.

### 2. Nhà tuyển dụng (Recruiter / HR)
- **Quản lý Hồ sơ Doanh nghiệp:** Tạo/cập nhật thông tin và logo công ty với cơ chế duyệt mềm (`PENDING → VERIFIED`).
- **Quản lý Tin tuyển dụng & Trọng số AI động (`v2.0-configurable`):** Đăng/Sửa/Đóng tin tuyển dụng, tự động sinh vector nhúng JD và cho phép kéo thanh trượt cấu hình tỷ trọng **(Kỹ năng – Ngữ nghĩa – Kinh nghiệm)** tự cân bằng tổng `100%` riêng cho từng vị trí; tự động đóng tin khi tuyển đủ `hiring_quantity`.
- **Xếp hạng ứng viên & PDF Previewer:** Xếp hạng tự động theo `ai_match_score` giảm dần, lọc theo trạng thái Pipeline; xem CV PDF gốc trực tiếp trên trình duyệt (`inline blob`, có kiểm tra phân quyền JWT) kèm bảng giải trình điểm AI.
- **Pipeline, Lịch phỏng vấn & Chat Realtime:** Cập nhật trạng thái hồ sơ, gửi lịch phỏng vấn (tự động tạo thông báo In-App + gửi email `BackgroundTasks`), lưu lịch sử `status_history` và mở hội thoại realtime với ứng viên.

### 3. Quản trị viên (Admin)
- **Dashboard Thống kê (`UC-A4`):** Theo dõi tổng quan Người dùng, Doanh nghiệp, Tin tuyển dụng, Đơn ứng tuyển, tiến độ Pipeline và biểu đồ phân bố điểm AI (`<50%`, `50–75%`, `>75%`).
- **Quản lý Tài khoản (`UC-A1`):** Tìm kiếm/lọc tài khoản, xem chi tiết, khóa (`BANNED`) / mở khóa (`ACTIVE`), tự động chặn Admin tự khóa tài khoản đang đăng nhập (`409`).
- **Kiểm duyệt Doanh nghiệp & Tin tuyển dụng (`UC-A2`, `UC-A3`):** Phê duyệt / Từ chối hồ sơ doanh nghiệp; Ẩn / Hiện lại (`HIDDEN ↔ OPEN`) hoặc xóa mềm tin tuyển dụng.

---

## Module AI Engine

Đặt tại [`services/ai-service/`](services/ai-service/):

1. **Bóc tách PDF đa bố cục bằng PyMuPDF (`fitz`):** Tự động nhận diện bố cục 2 cột (`sidebar`) và bảng biểu (`find_tables()` + `_order_page_blocks()`), chuẩn hóa Unicode `NFC`, chặn PDF dạng ảnh scan không có lớp văn bản (`HTTP 422`).
2. **Từ điển Kỹ năng chuẩn (`skill_taxonomy.json`):** Gồm **135 kỹ năng chuẩn** thuộc **10 nhóm chuyên môn** và **96 từ đồng nghĩa/viết tắt (aliases)**, tích hợp Regex nhận biết ngữ cảnh (chống khớp nhầm các kỹ năng 1 ký tự như `C`, `R`).
   - Kết quả thực nghiệm trên tập **46 CV PDF** thực tế (6 ngành nghề, 3 dạng bố cục): **Micro Precision `95.38%`**, **Micro Recall `99.43%`**, **Micro F1-Score `97.36%`**, thời gian phản hồi thực tế `< 2 giây/CV`.
3. **Mô hình Ngữ nghĩa Sentence-BERT:** Sử dụng `paraphrase-multilingual-MiniLM-L12-v2` (vector 384 chiều, hỗ trợ song ngữ Anh – Việt, chạy mượt trên CPU với cơ chế `warm_up()` nạp sẵn vào RAM).
4. **Công thức Chấm điểm Lai ghép (`v2.0-configurable`):**
   $$\text{ai\_match\_score} = \text{round}\left(w_{\text{skill}} \cdot S_{\text{skill}} + w_{\text{semantic}} \cdot S_{\text{semantic}} + w_{\text{exp}} \cdot S_{\text{exp}},\ 1\right)$$
   - Mặc định: `50%` Kỹ năng · `35%` Ngữ nghĩa · `15%` Kinh nghiệm (tổng = `100%`).
   - Lưu bất biến `matching_weights_snapshot` trên từng đơn ứng tuyển để điểm lịch sử không thay đổi khi HR chỉnh sửa tin về sau.

---

## Công nghệ sử dụng

| Thành phần | Công nghệ / Thư viện | Cổng |
|---|---|---:|
| **Frontend** | React 19, Vite 8, React Router 7, Axios, CSS Ocean Blue | `5173` |
| **API Gateway** | FastAPI, HTTPX, `python-jose`, `websockets` | `8000` |
| **Core Service** | FastAPI, Beanie ODM, Motor, Bcrypt, PyJWT, ReportLab, Cloudinary | `8001` |
| **AI Engine Service** | FastAPI, PyMuPDF (`fitz`), `sentence-transformers`, PyTorch, scikit-learn | `8002` |
| **Database** | MongoDB (Local / MongoDB Atlas) | `27017` |

---

## Cấu trúc thư mục

```text
.
├── frontend/                   # Ứng dụng React 19 + Vite (Candidate, Recruiter, Admin)
├── services/
│   ├── api-gateway/            # Cổng định tuyến HTTP & WebSocket Proxy (:8000)
│   ├── core-service/           # Dịch vụ nghiệp vụ chính + MongoDB Beanie ODM (:8001)
│   └── ai-service/             # Dịch vụ AI: PyMuPDF + Skill Taxonomy + SBERT (:8002)
├── scripts/                    # Kịch bản đánh giá mô hình AI (evaluate_ai.py)
├── docs/                       # Tài liệu kiến trúc, triển khai cloud & báo cáo
└── render.yaml                 # Cấu hình deploy tự động trên Render
```

---

## Hướng dẫn cài đặt & khởi chạy cục bộ

### Yêu cầu môi trường
- **Python** `3.11+`
- **Node.js** `20+`
- **MongoDB** đang chạy cục bộ (`mongodb://127.0.0.1:27017`) hoặc MongoDB Atlas URI

### 1. Cấu hình biến môi trường (`.env`)
Sao chép file mẫu và điền thông tin tương ứng:
- `services/core-service/.env` (tham khảo [`services/core-service/.env.example`](services/core-service/.env.example)): cấu hình `MONGO_URI`, `JWT_SECRET_KEY`, `AI_URL=http://127.0.0.1:8002`, tùy chọn `CLOUDINARY_*` và `SMTP_*`.
- `services/api-gateway/.env`: cấu hình `CORE_URL=http://127.0.0.1:8001`, `AI_URL=http://127.0.0.1:8002`, `JWT_SECRET_KEY` (khớp với Core Service).
- `frontend/.env` (tham khảo [`frontend/.env.example`](frontend/.env.example)): cấu hình `VITE_API_URL=http://127.0.0.1:8000`.

### 2. Cài đặt thư viện
```bash
# Backend (chạy trong từng thư mục service hoặc 1 venv chung)
pip install -r services/ai-service/requirements.txt
pip install -r services/core-service/requirements.txt
pip install -r services/api-gateway/requirements.txt

# Frontend
cd frontend && npm install
```

### 3. Nạp dữ liệu mẫu & 135 kỹ năng chuẩn
```bash
cd services/core-service
python -m scripts.seed_dev --with-ranking
```

### 4. Khởi chạy 4 tiến trình (mở 4 cửa sổ terminal)
```bash
# Terminal 1 — AI Engine Service (:8002)
cd services/ai-service
python -m uvicorn app.main:app --host 127.0.0.1 --port 8002

# Terminal 2 — Core Service (:8001)
cd services/core-service
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001

# Terminal 3 — API Gateway (:8000)
cd services/api-gateway
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

# Terminal 4 — Frontend Client (:5173)
cd frontend
npm run dev -- --host 127.0.0.1 --port 5173
```

Truy cập ứng dụng tại: `http://127.0.0.1:5173` (Swagger API docs tại `http://127.0.0.1:8001/docs` và `http://127.0.0.1:8002/docs`).

---

## Kiểm thử hệ thống

```bash
# Kiểm thử AI Engine Service (18 tests)
python -m pytest services/ai-service/tests -o pythonpath=services/ai-service -v

# Kiểm thử Core Service (31 tests)
python -m pytest services/core-service/tests -o pythonpath=services/core-service -v

# Kiểm thử API Gateway (6 tests)
python -m pytest services/api-gateway/tests -o pythonpath=services/api-gateway -v

# Kiểm tra lint & build Frontend
cd frontend && npm run lint && npm run build
```

---

## Triển khai Cloud

Dự án hỗ trợ triển khai tách biệt:
- **Frontend:** Vercel (`frontend/vercel.json`)
- **API Gateway & Core Service:** Render ([`render.yaml`](render.yaml))
- **Database:** MongoDB Atlas

Xem hướng dẫn chi tiết từng bước tại [`docs/DEPLOY_CLOUD.md`](docs/DEPLOY_CLOUD.md).

---

## Nhóm thực hiện

**Đồ án Chuyên ngành — Trường Công nghệ Thông tin và Truyền thông, Trường Đại học Công nghiệp Hà Nội (HaUI)**
- **Giảng viên hướng dẫn:** Nguyễn Bá Nghiễn
- **Nhóm 12 — K18:**
  - Lê Bá Hưởng *(Leader)*
  - Hoàng Trọng Cường
  - Nguyễn Thanh Hùng
  - Đỗ Văn Mạnh
  - Đặng Hải Nam
