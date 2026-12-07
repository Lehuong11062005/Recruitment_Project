# KẾT LUẬN VÀ TÀI LIỆU THAM KHẢO

> **Hướng dẫn:** Copy phần **KẾT LUẬN** vào cuối quyển báo cáo (sau Phần 3) và copy phần **TÀI LIỆU THAM KHẢO** vào trang cuối cùng. Các số liệu trong tài liệu này khớp 100% với kết quả kiểm thử và thực nghiệm thực tế.

---

## KẾT LUẬN

### 1. Kết quả đạt được

Sau 14 tuần nghiên cứu, phân tích, thiết kế, cài đặt và kiểm thử, nhóm đã xây dựng hoàn chỉnh hệ thống **Nền tảng Tuyển dụng Thông minh (Smart Recruitment Platform)** đáp ứng đầy đủ các mục tiêu đề ra ban đầu:

1. **Về kiến trúc và kỹ thuật phần mềm:**
   - Triển khai thành công kiến trúc tách biệt **3 dịch vụ (3 Services)** gồm **API Gateway** (Port `8000`, định tuyến HTTP, xác thực JWT cho các endpoint AI và chuyển tiếp WebSocket `/ws/chat/{id}`), **Core Service** (Port `8001`, xử lý nghiệp vụ trên FastAPI bất đồng bộ kết hợp Beanie ODM / Motor với 8 collections MongoDB có đánh chỉ mục duy nhất và TTL Index) và **AI Engine Service** (Port `8002`, tách biệt tác vụ nặng về học máy).
   - Xây dựng giao diện **ReactJS 19 + Vite** nhất quán theo hệ thống thiết kế **Ocean Blue (`#155EEF`, `#142B4A`, nền `#F5F8FC`)** cho cả 3 vai trò (**Ứng viên**, **Nhà tuyển dụng**, **Quản trị viên**), hỗ trợ xem trước PDF CV trực tiếp trên trình duyệt (`PdfPreviewer`), xuất hồ sơ cá nhân sang PDF tiếng Việt chuẩn font `DejaVuSans` và nhắn tin thời gian thực hai chiều qua WebSocket.

2. **Về mô hình Trí tuệ nhân tạo (AI Engine):**
   - Giải quyết tốt bài toán bóc tách CV PDF tiếng Việt/song ngữ nhiều định dạng (`classic`, `sidebar` 2 cột, bảng biểu) bằng **PyMuPDF (`fitz`)** kết hợp chuẩn hóa Unicode NFC.
   - Xây dựng bộ từ điển **Skill Taxonomy** gồm **135 kỹ năng chuẩn** thuộc **10 nhóm chuyên môn** và **96 từ đồng nghĩa/viết tắt (aliases)**, đạt kết quả thực nghiệm trích xuất kỹ năng ấn tượng trên tập 46 CV PDF thực tế: **Micro Precision = `95.38%`**, **Micro Recall = `99.43%`**, **Micro F1-Score = `97.36%`** (`33/46` CV đạt `F1 = 1.0000`).
   - Triển khai thuật toán chấm điểm lai ghép đa tiêu chí kết hợp **Sentence-BERT (`paraphrase-multilingual-MiniLM-L12-v2`, 384 chiều)** và cơ chế **cấu hình trọng số động theo từng tin tuyển dụng (`v2.0-configurable`)** kèm lưu trữ bất biến `matching_weights_snapshot` trên từng đơn ứng tuyển.

3. **Về kiểm thử và chất lượng sản phẩm:**
   - Hệ thống vượt qua toàn bộ **55/55** kịch bản kiểm thử tự động (`18/18` AI Service, `31/31` Core Service, `6/6` API Gateway), kiểm tra mã tĩnh `ESLint` (`0` lỗi) và biên dịch production `Vite build`.
   - Hoàn tất chạy kiểm chứng API End-to-End qua Gateway cho toàn bộ 6 bảng kịch bản **KT001 → KT006** và thực nghiệm **1.932** lượt chấm điểm (`644` cặp CV–JD × `3` cấu hình trọng số) qua AI Service thực tế.

---

### 2. Hạn chế còn tồn tại

Bên cạnh những kết quả đạt được, hệ thống vẫn còn một số hạn chế cần thẳng thắn nhìn nhận:
1. **Chưa có tập nhãn chấm tay từ chuyên gia HR cho cặp CV–JD (`MAE` & `Precision@5`):** Bộ dữ liệu thực nghiệm hiện tại (46 CV PDF + 14 JD TXT) mới có nhãn chuẩn cho kỹ năng từng CV (`skills_ground_truth`), chưa có bảng điểm chuyên gia (`human_score`) và nhãn phù hợp (`relevant`) cho toàn bộ 644 cặp CV–JD. Do đó, các chỉ số sai số hồi quy **`MAE`** và độ chính xác xếp hạng **`Precision@5`** đối chiếu trực tiếp với chuyên gia nhân sự hiện chưa thể tính toán (được giữ nguyên trạng thái giới hạn dữ liệu thay vì tự sinh nhãn giả).
2. **Chưa hỗ trợ OCR cho CV dạng ảnh scan:** Pipeline hiện tại dùng PyMuPDF đọc lớp văn bản (text layer) nên với CV xuất ra dưới dạng ảnh thuần (scan không có text layer), hệ thống chỉ dừng ở mức nhận diện và trả thông báo `HTTP 422` đề nghị người dùng tải bản PDF chuẩn thay vì tự động chạy OCR.
3. **Ngắt dòng cụm từ ghép trong CV 2 cột hẹp & độ nhạy ngữ nghĩa chéo ngành:** Thực nghiệm Error Analysis ghi nhận 2 trường hợp bỏ sót từ khóa ghép xuống dòng ở layout `sidebar` (`Automation Testing`, `Email Marketing`) và hiện tượng CV HR tuyển IT (`cv_039_NhanSu.pdf`) có điểm ngữ nghĩa SBERT cao (`64.0`) với JD kỹ thuật do dùng chung nhiều thuật ngữ công nghệ.
4. **WebSocket ConnectionManager lưu trạng thái trong RAM:** Hiện phù hợp với mô hình triển khai 1 tiến trình worker Uvicorn; nếu mở rộng chạy nhiều instance/worker song song cần bổ sung tầng Redis Pub/Sub.

---

### 3. Hướng phát triển trong tương lai

1. **Xây dựng bộ Ground Truth chấm tay đa chuyên gia:** Phối hợp cùng chuyên gia tuyển dụng (HR) gắn nhãn mức độ phù hợp và thang điểm `0–100` cho tập cặp CV–JD chuẩn, từ đó chạy lại pipeline `scripts/evaluate_ai.py --pair-gt` để đo đạc chính xác `MAE`, `Precision@5`, `NDCG@K` và tinh chỉnh (fine-tune) mô hình Sentence-BERT trên dữ liệu tuyển dụng Việt Nam.
2. **Tích hợp OCR & LLM Explainability:** Bổ sung mô-đun OCR (như PaddleOCR / Tesseract) cho CV dạng ảnh scan, kết hợp chuẩn hóa nối dòng mềm cho PDF 2 cột và sinh câu hỏi phỏng vấn gợi ý theo từng `Missing Skills`.
3. **Mở rộng hạ tầng phân tán & Vector Search:** Tích hợp **Redis Pub/Sub** cho WebSocket Chat đa worker, hàng đợi tác vụ bất đồng bộ (Celery/Redis Queue) khi lượng CV nộp đồng thời lớn, và sử dụng **MongoDB Atlas Vector Search / Qdrant** khi số lượng tin tuyển dụng mở rộng lên hàng chục nghìn bản ghi.

---

## TÀI LIỆU THAM KHẢO (CHUẨN IEEE)

[1] N. Reimers and I. Gurevych, "Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks," in *Proc. Conf. Empirical Methods in Natural Language Processing and Int. Joint Conf. Natural Language Processing (EMNLP-IJCNLP)*, Hong Kong, China, Nov. 2019, pp. 3982–3992.

[2] N. Reimers and I. Gurevych, "Making Monolingual Sentence Embeddings Multilingual using Knowledge Distillation," in *Proc. Conf. Empirical Methods in Natural Language Processing (EMNLP)*, Nov. 2020, pp. 4512–4525. [Online]. Available: https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2

[3] J. Devlin, M.-W. Chang, K. Lee, and K. Toutanova, "BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding," in *Proc. Conf. North American Chapter Assoc. Computational Linguistics (NAACL-HLT)*, Minneapolis, MN, USA, Jun. 2019, pp. 4171–4186.

[4] S. Ramírez, *FastAPI Documentation*, Tiangolo. [Online]. Available: https://fastapi.tiangolo.com/

[5] Artifex Software, Inc., *PyMuPDF (fitz) Documentation*, v1.24+. [Online]. Available: https://pymupdf.readthedocs.io/

[6] R. Pravets, *Beanie — Asynchronous Python ODM for MongoDB*. [Online]. Available: https://beanie-odm.dev/

[7] MongoDB, Inc., *MongoDB Manual & Motor Asynchronous Python Driver Documentation*. [Online]. Available: https://www.mongodb.com/docs/

[8] Meta Platforms, Inc., *React Documentation (v19)* & E. You, *Vite Next Generation Frontend Tooling*. [Online]. Available: https://react.dev/ and https://vite.dev/

[9] M. Jones, J. Bradley, and N. Sakimura, "JSON Web Token (JWT)," *IETF RFC 7519*, May 2015. [Online]. Available: https://datatracker.ietf.org/doc/html/rfc7519

[10] I. Fette and A. Melnikov, "The WebSocket Protocol," *IETF RFC 6455*, Dec. 2011. [Online]. Available: https://datatracker.ietf.org/doc/html/rfc6455
