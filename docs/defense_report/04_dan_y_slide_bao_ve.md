# DÀN Ý SLIDE BẢO VỆ ĐỒ ÁN CHUYÊN NGÀNH (22 SLIDES)

- **Chủ đề:** Xây dựng Nền tảng Tuyển dụng Thông minh (Smart Recruitment Platform)
- **Thời lượng thuyết trình dự kiến:** 10–12 phút thuyết trình + 5 phút Live Demo + Hỏi đáp Hội đồng
- **Phong cách thiết kế Slide:** Tông màu đồng bộ với giao diện sản phẩm **Ocean Blue** (`#155EEF` Primary, `#142B4A` Navy Text, nền `#F5F8FC` / Trắng, không dùng gradient rối mắt).

---

## Cấu Trúc Chi Tiết 22 Slides

| Slide | Tiêu đề Slide | Nội dung trọng tâm & Số liệu cần đưa lên Slide | Gợi ý trực quan |
|---:|---|---|---|
| **1** | **Trang bìa** | Tên đề tài: *Xây dựng Nền tảng Tuyển dụng Thông minh (Smart Recruitment Platform)*; GVHD; Danh sách thành viên nhóm; Khoa/Trường; Tháng 12/2026. | Logo hệ thống + tông Ocean Blue |
| **2** | **Nội dung trình bày** | 5 phần: (1) Đặt vấn đề & Mục tiêu; (2) Phân tích & Thiết kế hệ thống; (3) Kiến trúc & Công nghệ lõi; (4) AI Matching & Kết quả thực nghiệm; (5) Kiểm thử, Live Demo & Kết luận. | Danh sách 5 bước có icon |
| **3** | **Bối cảnh & Đặt vấn đề** | Nỗi đau tuyển dụng thủ công: HR tốn thời gian lọc hàng trăm CV PDF đa bố cục; lọc từ khóa cứng bỏ sót từ đồng nghĩa/song ngữ; ứng viên không biết mức độ phù hợp và thiếu minh bạch tiến trình. | Sơ đồ đối chiếu Trước ↔ Sau |
| **4** | **Mục tiêu & Phạm vi đề tài** | 3 trụ cột: (1) Nền tảng Web 3 vai trò (Candidate, Recruiter, Admin); (2) AI Engine trích xuất & chấm điểm CV–JD có trọng số cấu hình; (3) Quy trình tuyển dụng khép kín (Pipeline, Email/In-app Notification, Realtime Chat). | 3 thẻ cột ngang |
| **5** | **Các tác nhân & Use Case tổng quát** | 4 tác nhân: **Candidate** (UC-C1→C8 + 2 UC bổ sung), **Recruiter** (UC-R1→R7), **Admin** (UC-A1→A4), **AI Engine** (UC-AI1, AI2). | Biểu đồ Use Case tổng quát |
| **6** | **Kiến trúc Microservices (3 Services)** | API Gateway (`:8000` — HTTP/WS Proxy, CORS, JWT AI Proxy) → Core Service (`:8001` — FastAPI, Beanie/Motor, Auth/RBAC, Business) + AI Service (`:8002` — PyMuPDF, SBERT) + MongoDB (`:27017`) + ReactJS (`:5173`). | Sơ đồ kiến trúc 3 Services |
| **7** | **Thiết kế Cơ sở dữ liệu (8 Collections)** | Mô hình hóa `users`, `companies`, `job_postings`, `applications`, `skills_taxonomy`, `notifications`, `conversations`, `messages`. Nhấn mạnh trường vector (`candidate_embedding`, `job_embedding_vector`), `matching_weights_snapshot` & Unique Index. | Sơ đồ ERD / Collection relationships |
| **8** | **Luồng nghiệp vụ Ứng viên (End-to-End)** | Đăng ký/Login → Tạo hồ sơ & Upload CV (gợi ý skill tự động) hoặc Xuất Profile PDF → Xem Top 5 AI Gợi ý → Tìm việc & Xem trước điểm AI / Nộp đơn → Theo dõi Stepper & Chat. | Flowchart 5 bước + ảnh nhỏ |
| **9** | **Luồng nghiệp vụ HR & Admin** | **HR:** Tạo Công ty (`PENDING`) → Đăng JD (tự sinh vector & cấu hình trọng số) → Xếp hạng ứng viên theo điểm AI + Xem CV PDF (`PdfPreviewer`) → Chuyển Pipeline (`INTERVIEW`) & Chat. **Admin:** Duyệt công ty, khóa User, ẩn Job, xem Thống kê AI. | Swimlane HR & Admin |
| **10** | **Module AI (1): Xử lý PDF đa bố cục & Skill Taxonomy** | PyMuPDF `_page_text_blocks()` + `_order_page_blocks()` xử lý bảng biểu và CV 2 cột (`sidebar`), chuẩn hóa Unicode NFC. Từ điển `skill_taxonomy.json`: **135 kỹ năng chuẩn**, **10 nhóm**, **96 aliases**, regex ngữ cảnh cho `C`/`R`/`C#`/`C++`. | Minh họa PDF 2 cột → Text chuẩn |
| **11** | **Module AI (2): Sentence-BERT & Hybrid Matching** | Mô hình `paraphrase-multilingual-MiniLM-L12-v2` (384 chiều). Công thức `v2.0-configurable`: $S = w_s S_{\text{skill}} + w_m S_{\text{semantic}} + w_e S_{\text{exp}}$ (mặc định `50% / 35% / 15%`), lưu snapshot bất biến trên từng đơn ứng tuyển. | Công thức + sơ đồ khối Matching |
| **12** | **Tính năng nổi bật: Trọng số AI cấu hình & Bất biến lịch sử** | HR tùy chỉnh trọng số từng JD (`ManageJobs.jsx`); ứng viên không thể can thiệp từ client; đơn cũ giữ nguyên `matching_weights_snapshot` khi JD đổi trọng số sau đó. | Ảnh `ManageJobs` + `CandidateRanking` |
| **13** | **Giao diện Hệ thống thực tế (Ứng viên & HR)** | Trình bày ảnh chụp màn hình: Candidate Dashboard (Top 5 AI Gợi ý), Job Detail (MatchResultBox), HR Candidate Ranking + `PdfPreviewer` xem trực tiếp CV PDF. | 3–4 ảnh màn hình thực tế |
| **14** | **Giao diện Hệ thống thực tế (Chat Realtime & Admin)** | Trình bày ảnh chụp màn hình: `ChatPage.jsx` 2 cột WebSocket realtime, Admin Dashboard (4 KPI cards + biểu đồ phân bố điểm AI `<50%`, `50–75%`, `>75%`). | 2–3 ảnh màn hình thực tế |
| **15** | **Thiết kế Bộ dữ liệu Thực nghiệm AI (`CV_JD`)** | **46 CV PDF** (6 ngành: IT 19, Marketing 8, Sales 7, Kế toán 4, Nhân sự 4, Thiết kế 4; 3 bố cục: `classic`, `sidebar`, `minimal`) × **14 JD TXT** = **644 cặp CV–JD**; `skill_taxonomy.json` (135 kỹ năng). | Biểu đồ phân bố ngành & layout |
| **16** | **Kết quả Thực nghiệm (1): Trích xuất Kỹ năng** | Thực thi trên 46 CV PDF qua `/api/v1/ai/parse-cv`: **TP = 351, FP = 17, FN = 2**. **Micro Precision = `95.38%`**, **Recall = `99.43%`**, **F1-Score = `97.36%`**; `33/46` CV đạt `F1 = 1.0000`. | Bảng số liệu + biểu đồ Precision/Recall/F1 |
| **17** | **Kết quả Thực nghiệm (2): So sánh 3 Cấu hình Trọng số (644 cặp)** | Baseline (`50/35/15`): TB `36.38 ± 16.24` · Config A (`60/25/15`): TB `33.75 ± 18.03`, cặp `>=80` tăng `26→33`, Spearman `0.9917` · Config B (`40/20/40`): TB `50.48 ± 15.45`, lọc tốt ứng viên thiếu kinh nghiệm (`cv_026` tụt `#4 → #44`). | Bảng so sánh 3 cấu hình |
| **18** | **Phân tích lỗi (Error Analysis) & Minh bạch Giới hạn** | Trình bày 5–7 ca sai lệch tiêu biểu (ngắt dòng 2 cột `Automation Testing`/`Email Marketing`; khác biệt phạm vi nhãn phần Dự án; IT Recruiter `cv_039` có semantic cao `64.0` với JD AI). Ghi nhận trung thực `MAE` & `Precision@5` cần bổ sung nhãn chấm tay chuyên gia HR. | Bảng Error Analysis tóm tắt |
| **19** | **Kết quả Kiểm thử Phần mềm (KT001 → KT006 & Pytest)** | **55/55** automated tests PASS (`18` AI, `31` Core, `6` Gateway); ESLint `0` lỗi; Vite build PASS; **23/23** kịch bản API/WS End-to-End qua Gateway PASS cho 6 bảng **KT001 → KT006**. | Bảng tổng hợp Pass/Fail |
| **20** | **Kết quả đạt được & Hạn chế** | Tổng kết giá trị mang lại của nền tảng; nêu thẳng 4 hạn chế (chưa có nhãn `human_score` cặp CV–JD cho `MAE`/`Precision@5`, chưa có OCR PDF scan, ngắt dòng 2 cột, WS in-memory). | 2 cột: Đạt được / Hạn chế |
| **21** | **Hướng phát triển** | (1) Thu thập Ground Truth chuyên gia đo `MAE`, `Precision@5` & fine-tune SBERT; (2) Tích hợp OCR & LLM giải thích sâu; (3) Redis Pub/Sub cho WS + Queue bất đồng bộ + Vector DB. | Roadmap 3 giai đoạn |
| **22** | **Live Demo & Q&A** | Chuyển sang trình duyệt chạy kịch bản **Live Demo 5 phút** (Candidate → AI Matching → HR Ranking/Pipeline → Chat Realtime → Admin Dashboard) và cảm ơn Hội đồng. | Slide kết nối Demo |
