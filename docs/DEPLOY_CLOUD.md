# Hướng dẫn Deploy Cloud (Phương án 1 — Miễn phí / Đồ án)

Kiến trúc triển khai tách 4 thành phần theo đúng thế mạnh gói miễn phí của từng nền tảng:

- **Database**: MongoDB Atlas (Free M0)
- **Lưu trữ file (CV PDF, Logo, Chat)**: Cloudinary (Free)
- **AI Service** (`services/ai-service`): Hugging Face Spaces (Docker SDK — **16GB RAM miễn phí**, đủ chạy PyTorch + Sentence-BERT)
- **Core Service & API Gateway** (`services/core-service`, `services/api-gateway`): Render (Free Web Services — dùng sẵn file `render.yaml`)
- **Frontend** (`frontend`): Vercel (Free — dùng sẵn `frontend/vercel.json`)

> **Thứ tự deploy bắt buộc:** MongoDB Atlas & Cloudinary -> AI Service -> Core Service & API Gateway -> Frontend -> Cập nhật `FRONTEND_URL` & Seed dữ liệu.

---

## Bước 1: Tạo Database trên MongoDB Atlas

1. Đăng ký/đăng nhập [MongoDB Atlas](https://www.mongodb.com/atlas) -> Tạo cluster gói **M0 Free**.
2. Vào **Database Access** -> Tạo user (username + password, chọn quyền `Read and write to any database`).
3. Vào **Network Access** -> Add IP Address -> Chọn **Allow Access from Anywhere** (`0.0.0.0/0`) để Render kết nối được.
4. Vào **Database -> Connect -> Drivers (Python)** để lấy chuỗi kết nối, sau đó **BẮT BUỘC thêm tên database `/recruitment_db`** vào trước dấu `?`:

```text
mongodb+srv://<username>:<password>@cluster0.xxxxx.mongodb.net/recruitment_db?retryWrites=true&w=majority
```

> **Lưu ý quan trọng:** `core-service` dùng `client.get_default_database()`. Nếu thiếu `/recruitment_db` trong `MONGO_URI`, service sẽ báo lỗi khi khởi động.

---

## Bước 2: Lấy API Key trên Cloudinary

1. Đăng ký/đăng nhập [Cloudinary](https://cloudinary.com/) (gói Free).
2. Tại **Dashboard**, lưu lại 3 thông số:
   - `Cloud Name` -> `CLOUDINARY_CLOUD_NAME`
   - `API Key` -> `CLOUDINARY_API_KEY`
   - `API Secret` -> `CLOUDINARY_API_SECRET`

---

## Bước 3: Deploy AI Service lên Hugging Face Spaces

1. Đăng ký/đăng nhập [Hugging Face](https://huggingface.co/).
2. Chọn **New Space**:
   - **Space name**: ví dụ `careerai-ai-service`
   - **Space SDK**: chọn **Docker** -> chọn template **Blank**
   - **Hardware**: **CPU basic (2 vCPU, 16 GB RAM — Free)**
   - **Visibility**: **Public** (để `core-service` và `api-gateway` gọi HTTP không cần token).
3. Đẩy nội dung bên trong thư mục `services/ai-service/` (gồm `Dockerfile`, `.dockerignore`, `requirements.txt`, thư mục `app/`) lên git repo của Space đó, hoặc upload trực tiếp qua tab **Files -> Add file -> Upload files** trên web Hugging Face.
4. Chờ Space build xong (lần đầu mất ~3–5 phút vì tải sẵn model `paraphrase-multilingual-MiniLM-L12-v2`).
5. Lấy URL trực tiếp của Space (nhấn menu `...` -> **Embed this Space** để thấy **Direct URL**), dạng:
   ```text
   https://<username>-careerai-ai-service.hf.space
   ```
6. Kiểm tra bằng cách mở trình duyệt vào:
   `https://<username>-careerai-ai-service.hf.space/health`
   Nếu trả về `{"status": "healthy", "service": "ai-service", ...}` là thành công.

---

## Bước 4: Deploy Core Service & API Gateway lên Render

1. Push toàn bộ dự án (đã có sẵn `render.yaml`, `frontend/vercel.json`, và `dnspython` trong `services/core-service/requirements.txt`) lên **GitHub**.
2. Đăng nhập [Render](https://render.com/) -> chọn **New + -> Blueprint**.
3. Kết nối repository GitHub của bạn -> Render sẽ tự đọc `render.yaml` và tạo cùng lúc 2 service:
   - `careerai-core-service`
   - `careerai-api-gateway`
4. Điền các biến môi trường đang chờ (`sync: false`):
   - Tạo 1 chuỗi `JWT_SECRET_KEY` ngẫu nhiên dài (ví dụ chạy `python -c "import secrets; print(secrets.token_hex(32))"`). **Dùng CHUNG chuỗi này cho cả `careerai-core-service` và `careerai-api-gateway`**.
   - Trên **`careerai-core-service`**:
     - `MONGO_URI`: chuỗi Atlas ở Bước 1 (có `/recruitment_db`)
     - `JWT_SECRET_KEY`: chuỗi bí mật vừa tạo
     - `AI_URL`: `https://<username>-careerai-ai-service.hf.space` (không cần `/` ở cuối)
     - `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, `CLOUDINARY_API_SECRET`: từ Bước 2
     - `FRONTEND_URL`: tạm điền `http://localhost:5173` (cập nhật lại ở Bước 5)
   - Trên **`careerai-api-gateway`**:
     - `CORE_URL`: URL của `careerai-core-service` do Render cấp (dạng `https://careerai-core-service.onrender.com`)
     - `AI_URL`: `https://<username>-careerai-ai-service.hf.space`
     - `JWT_SECRET_KEY`: **giống hệt** bên `careerai-core-service`
5. Kiểm tra:
   - `https://careerai-core-service.onrender.com/health` -> `{"status": "healthy", "service": "core-service"}`
   - `https://careerai-api-gateway.onrender.com/` -> `{"message": "Api-gateway is running"}`

---

## Bước 5: Deploy Frontend lên Vercel

1. Đăng nhập [Vercel](https://vercel.com/) -> **Add New -> Project** -> Import repo GitHub của bạn.
2. Cấu hình dự án:
   - **Root Directory**: chọn `frontend`
   - **Framework Preset**: `Vite`
   - **Build Command**: `npm run build`
   - **Output Directory**: `dist`
3. Thêm **Environment Variables**:
   - `VITE_API_BASE_URL`: `https://careerai-api-gateway.onrender.com`
   - `VITE_WS_BASE_URL`: `wss://careerai-api-gateway.onrender.com`
   - `VITE_CANDIDATE_DEMO_MODE`: `false`
4. Nhấn **Deploy** và lấy domain Vercel (ví dụ `https://careerai-xxx.vercel.app`).
5. Quay lại Render -> `careerai-core-service` -> **Environment** -> cập nhật `FRONTEND_URL` thành domain Vercel vừa nhận để link trong email thông báo trỏ đúng.

---

## Bước 6: Nạp dữ liệu kỹ năng ban đầu (Seed Skills)

Chạy 1 lần từ máy local trỏ thẳng tới MongoDB Atlas:

```powershell
cd services/core-service
$env:MONGO_URI="mongodb+srv://<username>:<password>@cluster0.xxxxx.mongodb.net/recruitment_db?retryWrites=true&w=majority"
python seed_skills.py
```

---

## Lưu ý khi demo / bảo vệ đồ án với gói Free

- **Render Free ngủ đông sau 15 phút không có request** (cold-start mất ~30–50 giây). Trước khi demo 2–3 phút, hãy mở 3 link `/health` (AI Service, Core Service, API Gateway) trên trình duyệt để đánh thức cả 3 service, hoặc thiết lập [UptimeRobot](https://uptimerobot.com/) (miễn phí) ping định kỳ 5–10 phút/lần vào 3 URL health check.
- **Hugging Face Spaces Free** ngủ sau ~48 giờ không dùng, mở link `/health` là tự wake up lại trong ~15–20 giây.
