# LỜI CẢM ƠN & LỜI MỞ ĐẦU

> **Hướng dẫn:** Copy trực tiếp phần **LỜI CẢM ƠN** vào đầu quyển báo cáo (cập nhật tên Giảng viên hướng dẫn và tên các thành viên nhóm) và copy phần **LỜI MỞ ĐẦU** ngay trước **PHẦN 1: TỔNG QUAN ĐỀ TÀI**.

---

## LỜI CẢM ƠN

Lời đầu tiên, nhóm chúng em xin gửi lời cảm ơn chân thành và sâu sắc nhất tới **[Thầy/Cô: Họ và tên Giảng viên hướng dẫn]** — người đã trực tiếp định hướng đề tài, tận tình chỉ bảo, góp ý chuyên môn và theo sát tiến độ của nhóm trong suốt 14 tuần thực hiện Đồ án Chuyên ngành. Những nhận xét quý báu của Thầy/Cô về kiến trúc hệ thống, xử lý bài toán Trí tuệ nhân tạo và phương pháp kiểm thử thực nghiệm đã giúp nhóm khắc phục nhiều thiếu sót để hoàn thiện sản phẩm một cách chỉn chu nhất.

Nhóm cũng xin trân trọng cảm ơn quý Thầy/Cô Khoa Công nghệ Thông tin – Trường **[Tên Trường]** đã trang bị nền tảng kiến thức vững chắc về Công nghệ phần mềm, Cơ sở dữ liệu, Mạng máy tính và Học máy/Xử lý ngôn ngữ tự nhiên trong suốt quá trình học tập.

Cuối cùng, xin cảm ơn gia đình, bạn bè và toàn thể các thành viên trong nhóm đã luôn đồng hành, hỗ trợ, phối hợp ăn ý từ khâu phân tích nghiệp vụ, xây dựng tập dữ liệu CV–JD đến lập trình, kiểm thử và hoàn thiện tài liệu báo cáo. Dù đã nỗ lực hết mình, đồ án khó tránh khỏi những hạn chế nhất định về mặt thời gian và phạm vi dữ liệu thực nghiệm. Nhóm rất mong nhận được những ý kiến đóng góp từ quý Thầy/Cô trong Hội đồng để đề tài tiếp tục được hoàn thiện hơn nữa.

Xin trân trọng cảm ơn!

*Thành phố Hồ Chí Minh, tháng 12 năm 2026*  
**Nhóm thực hiện đồ án**

---

## LỜI MỞ ĐẦU

Trong bối cảnh chuyển đổi số mạnh mẽ của thị trường lao động và lĩnh vực công nghệ nhân sự (HR-Tech), mỗi tin tuyển dụng phổ biến trên các nền tảng trực tuyến thường thu hút hàng chục đến hàng trăm hồ sơ ứng viên dưới nhiều định dạng trình bày khác nhau. Tuy nhiên, quy trình sàng lọc hồ sơ truyền thống tại nhiều doanh nghiệp hiện nay vẫn phụ thuộc lớn vào việc đọc – đối chiếu thủ công hoặc lọc từ khóa cứng nhắc, dẫn đến tiêu tốn nhiều thời gian, dễ bỏ sót ứng viên tiềm năng do khác biệt cách diễn đạt (đồng nghĩa, song ngữ Anh – Việt) và thiếu cơ chế xếp hạng minh bạch theo từng vị trí công việc.

Xuất phát từ nhu cầu thực tế đó, nhóm thực hiện đề tài **"Xây dựng Nền tảng Tuyển dụng Thông minh (Smart Recruitment Platform)"** ứng dụng kiến trúc Microservices kết hợp mô hình xử lý ngôn ngữ tự nhiên **Sentence-BERT (`paraphrase-multilingual-MiniLM-L12-v2`)**. Hệ thống hướng tới mục tiêu giải quyết trọn vẹn bài toán hai chiều: hỗ trợ **Ứng viên** quản lý hồ sơ, trích xuất kỹ năng tự động từ CV PDF, xuất hồ sơ chuẩn hóa sang PDF và nhận gợi ý việc làm phù hợp nhất; đồng thời hỗ trợ **Nhà tuyển dụng (HR)** đăng tin với bộ trọng số đánh giá linh hoạt theo từng vị trí, tự động chấm điểm – xếp hạng ứng viên kèm giải trình chi tiết (`Matched Skills`, `Missing Skills`, `Score Breakdown`), xem trước CV trực tiếp, quản lý tiến trình tuyển dụng (Pipeline) và trao đổi thời gian thực qua WebSocket.

Quyển báo cáo được tổ chức thành 3 phần chính:
- **Phần 1: Tổng quan đề tài** — Trình bày lý do chọn đề tài, mục tiêu, phạm vi nghiên cứu và cơ sở lý thuyết về các công nghệ sử dụng (ReactJS, FastAPI, API Gateway, MongoDB Beanie/Motor, PyMuPDF, Sentence-BERT).
- **Phần 2: Trình bày bài toán và Thiết kế hệ thống** — Phân tích yêu cầu nghiệp vụ, mô hình hóa các Use Case (`UC-C1` đến `UC-A4` và 2 Use Case mở rộng), nghiên cứu bài toán AI Matching, thiết kế kiến trúc 3 services, cơ sở dữ liệu 8 collections và giao diện người dùng.
- **Phần 3: Triển khai, Kiểm thử và Đánh giá hệ thống** — Trình bày kiến trúc triển khai thực tế, kỹ thuật tối ưu Module AI Engine, kết quả kiểm thử chức năng qua 6 bộ Test Case (`KT001 → KT006`), kết quả thực nghiệm đánh giá mô hình AI trên tập dữ liệu thực tế cùng phân tích lỗi (Error Analysis).
