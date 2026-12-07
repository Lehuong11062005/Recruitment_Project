# KỊCH BẢN LIVE DEMO 5 PHÚT — BUỔI BẢO VỆ ĐỒ ÁN

## 1. Chuẩn Bị Trước Giờ Bảo Vệ (Checklist 2 phút)

### 1.1. Khởi chạy 4 tiến trình (Windows PowerShell — không dùng Docker)
Đảm bảo dịch vụ **MongoDB (`127.0.0.1:27017`)** đang chạy, sau đó mở 4 cửa sổ PowerShell tại thư mục gốc dự án:

```powershell
# Cửa sổ 1 — AI Service (Port 8002)
cd services\ai-service
python -m uvicorn app.main:app --host 127.0.0.1 --port 8002

# Cửa sổ 2 — Core Service (Port 8001)
cd services\core-service
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001

# Cửa sổ 3 — API Gateway (Port 8000)
cd services\api-gateway
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

# Cửa sổ 4 — Frontend (Port 5173, đã tắt mock auth trong frontend/.env)
cd frontend
npm run dev -- --host 127.0.0.1 --port 5173
```

### 1.2. Nạp dữ liệu mẫu sạch trước buổi bảo vệ
Chờ AI Service (`:8002`) báo `"Nạp mô hình thành công!"`, sau đó chạy tại `services\core-service`:
```powershell
python -m scripts.seed_dev --with-ranking
```
Lệnh này đảm bảo DB có đúng **135 kỹ năng chuẩn**, 6 tin `[DEV]` có sẵn `job_embedding_vector`, 18 hồ sơ xếp hạng mẫu, 1 công ty `[DEV] Pending Startup Tech` (`PENDING`), 1 cuộc hội thoại mẫu và hồ sơ sẵn sàng cho `candidate@example.com` (chưa nộp vào `[DEV] Backend Python Developer` để nộp trực tiếp lúc demo).

### 1.3. Tài khoản mẫu & Chuẩn bị trình duyệt
Mở sẵn **2 cửa sổ trình duyệt** (1 cửa sổ thường + 1 cửa sổ Ẩn danh/Profile khác) ở `http://127.0.0.1:5173/login`, chuẩn bị sẵn 1 file CV PDF mẫu trên Desktop (ví dụ `cv_001_IT.pdf` hoặc `seed-candidate-cv.pdf`).

| Vai trò | Email | Mật khẩu | Mục đích trong Demo |
|---|---|---|---|
| **Candidate** | `candidate@example.com` | `CandidateDev123!` | Xem Top 5 AI gợi ý, xuất Profile PDF, tìm việc, nộp CV chấm điểm AI, nhận thông báo & chat |
| **Recruiter (HR)** | `recruiter@example.com` | `RecruiterDev123!` | Đăng/sửa JD kèm trọng số AI, xem Bảng xếp hạng + PDF Previewer, đổi Pipeline & Chat |
| **Admin** | `admin@example.com` | `AdminDev123!` | Duyệt công ty `PENDING` (`[DEV] Pending Startup Tech`), xem Dashboard thống kê AI |

---

## 2. Kịch Bản Diễn Tập Chi Tiết (Tổng 05:00)

### Phút 0:00 – 0:45 | Cửa sổ 1 (Candidate): Gợi ý AI & Xuất Hồ sơ PDF
1. Đăng nhập tài khoản **`candidate@example.com`** / `CandidateDev123!`.
2. Tại **Dashboard Ứng viên (`/candidate`)**: Chỉ vào khối **Top 5 Việc làm AI Gợi ý (`RecommendedJobs`)** — nêu rõ hệ thống so khớp vector `candidate_embedding` và `job_embedding_vector` bằng Cosine Similarity (`Backend Python Developer` hiện ở top với danh sách kỹ năng khớp).
3. Vào **Hồ sơ cá nhân (`/candidate/profile`)**: Nhấn nút **Xuất hồ sơ PDF** → mở nhanh file `ho-so-ung-vien.pdf` vừa tải về cho Hội đồng thấy xuất tiếng Việt chuẩn (`DejaVuSans`, Ocean Blue). *(Không cần upload lại CV nếu muốn tiết kiệm thời gian, hoặc chỉ nhanh nút Upload CV PDF có trích xuất kỹ năng).*

### Phút 0:45 – 1:45 | Cửa sổ 1 (Candidate): Tìm việc & Nộp CV chấm điểm AI
1. Vào **Tìm việc làm (`/candidate/jobs`)**, gõ từ khóa `Python` → mở chi tiết tin **`[DEV] Backend Python Developer`**.
2. Bấm **Ứng tuyển ngay**, chọn file CV PDF mẫu (hoặc dùng CV có sẵn trong hồ sơ) → hệ thống gọi Gateway `:8000` → Core `:8001` → AI `:8002` và trả về ngay điểm **`ai_match_score`**, `score_breakdown` (`Skill`, `Semantic`, `Experience`), `Matched Skills`, `Missing Skills` và lời khuyên AI.
3. Mở **Đơn ứng tuyển của tôi (`/candidate/applications`)** cho thấy đơn mới ở bước đầu tiên **`Đã nộp (APPLIED)`** trên thanh tiến trình (Stepper).

### Phút 1:45 – 3:15 | Cửa sổ 2 (Recruiter): Cấu hình Trọng số, Xếp hạng & Đổi Pipeline
1. Đăng nhập tài khoản **`recruiter@example.com`** / `RecruiterDev123!` trên cửa sổ trình duyệt thứ 2.
2. Tại **Quản lý tin tuyển dụng (`/recruiter/jobs`)**: Mở form sửa hoặc tạo nhanh một tin để chỉ cho Hội đồng khối **Cấu hình tiêu chí đánh giá AI** (thanh kéo `Skill / Semantic / Experience` tự kiểm tra tổng `100%`).
3. Bấm **Xem ứng viên** tại tin **`[DEV] Backend Python Developer`** (`/recruiter/jobs/{id}/applications`):
   - Chỉ danh sách ứng viên tự động xếp hạng từ cao xuống thấp theo `ai_match_score`.
   - Click vào ứng viên vừa nộp (hoặc ứng viên đứng đầu): bên phải hiện **PDF Previewer** xem trực tiếp file CV gốc ngay trên web, kèm bảng điểm thành phần nhân trọng số (`matching_weights_snapshot`), `Matched Skills` (xanh) và `Missing Skills` (đỏ).
4. Đổi trạng thái đơn của `Development Candidate` sang **`Phỏng vấn (INTERVIEW)`**, nhập thời gian + link Google Meet + ghi chú nội bộ và bấm **Cập nhật**.

### Phút 3:15 – 4:15 | Song song 2 cửa sổ: Chuông thông báo & Chat Realtime WebSocket
1. Quay sang **Cửa sổ 1 (Candidate)**: Nhấn biểu tượng **Chuông thông báo (`NotificationBell`)** trên thanh header → thấy thông báo mới *"Cập nhật trạng thái: INTERVIEW"*; vào `/candidate/applications` thấy thanh Stepper nhảy sang **`INTERVIEW`** kèm dải lịch phỏng vấn.
2. Mở **Tin nhắn (`/candidate/chat` ở Cửa sổ 1 và `/recruiter/chat` ở Cửa sổ 2)**:
   - Tại Cửa sổ 2 (HR), chọn hội thoại với `Development Candidate` (trạng thái `Đã kết nối realtime` màu xanh).
   - Gửi 1 tin nhắn *"Mời bạn tham gia phỏng vấn lúc 09:30 ngày mai nhé!"* → Cửa sổ 1 nhận tin nhắn **ngay lập tức** không cần F5; Candidate nhắn lại *"Vâng, em đã nhận được lịch ạ!"* → Cửa sổ 2 hiện tức thì.

### Phút 4:15 – 5:00 | Cửa sổ 2 (Admin): Duyệt Doanh nghiệp & Thống kê Hệ thống
1. Đăng xuất HR và đăng nhập **`admin@example.com`** / `AdminDev123!`.
2. Tại **Admin Dashboard (`/admin`)**: Giới thiệu 4 thẻ thống kê tổng quan (`Người dùng`, `Doanh nghiệp`, `Tin tuyển dụng`, `Đơn ứng tuyển`) và 3 biểu đồ phân bố (`Tiến độ tuyển dụng`, `Phân bố điểm AI <50% / 50–75% / >75%`, `Phiên bản AI v2.0-configurable`).
3. Chuyển sang tab **Duyệt doanh nghiệp (`/admin/companies`)**: Lọc trạng thái `Chờ duyệt (PENDING)`, bấm **Phê duyệt (`VERIFIED`)** cho `[DEV] Pending Startup Tech`.
4. Kết thúc Demo, chuyển lại Slide cảm ơn và mời Hội đồng đặt câu hỏi.

---

## 3. Kế Hoạch Dự Phòng (Contingency Plan)
- **Nếu `candidate@example.com` đã lỡ nộp vào tin `[DEV] Backend Python Developer` lúc test thử trước giờ G:** Chuyển sang nộp vào tin `[DEV] Full Stack Engineer` (cùng thuộc `recruiter@example.com`), hoặc chạy lại lệnh reset/seed sạch trước khi vào phòng bảo vệ.
- **Nếu mạng/SMTP không gửi email được:** Nhấn mạnh hệ thống dùng kiến trúc `BackgroundTasks` chống nghẽn/chống lỗi — khi SMTP chưa cấu hình hoặc lỗi mạng, trạng thái Pipeline và Thông báo In-App vẫn lưu thành công 100%, không làm sập luồng tuyển dụng.
- **Nếu AI Service trên laptop tốn ~1–2 giây lần đầu:** Đã có sẵn cơ chế `ModelLoader.warm_up()` khi khởi động Uvicorn `:8002`, nên nên khởi động 3 services trước khi lên bảng ít nhất 1 phút.
