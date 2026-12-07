# Khởi tạo dự án và yêu cầu — Focus Pomodoro

> Ngày tạo: 07/12/2026 · Người thực hiện: Trần Hồng Ngọc · Học phần CSE3045

## 1. Ý tưởng (brainstorm) và lý do chọn đề tài

| Ý tưởng đã cân nhắc | Ưu điểm | Nhược điểm | Kết luận |
|---|---|---|---|
| Web hẹn giờ Pomodoro cá nhân hóa | Bản thân là người dùng thật; luồng rõ; có giao diện nháp | Nhiều app tương tự | **Chọn** |
| Quản lý thời khóa biểu + GPA | Hữu ích cho sinh viên | Ít liên quan đến mục tiêu cải thiện tập trung; nhiều nhập liệu | Hoãn — đưa vào hướng phát triển |

**Vấn đề:** sinh viên dễ mất tập trung khi tự học (điện thoại, mạng xã hội, trì hoãn). Các app Pomodoro phổ biến dùng chung một khung 25/5 cho mọi người, trong khi người mới tập trung kém khó theo được 25 phút ngay từ đầu.

**Ý tưởng:** web Pomodoro **đánh giá mức tập trung ban đầu** của người dùng, **gợi ý lộ trình** thời lượng phù hợp (ví dụ 10/3 cho người mới), lưu từng phiên học kèm mục tiêu và tự đánh giá, rồi dùng thống kê, huy hiệu, lịch thi đếm ngược và email nhắc nhở để người dùng quay lại học đều đặn.

**Điểm khác biệt so với app đã dùng thử:** lộ trình không cố định mà có thể điều chỉnh theo kết quả các phiên thật; gắn việc học với kỳ thi sắp tới.

## 2. Người dùng và bên liên quan

| Bên liên quan | Vai trò / mong đợi |
|---|---|
| Sinh viên (người dùng chính) | Học tập trung hơn, biết hôm nay nên học gì, thấy được tiến bộ |
| Người thực hiện (Trần Hồng Ngọc) | Phân tích, thiết kế, lập trình, kiểm thử, triển khai, báo cáo |
| Giảng viên học phần | Đánh giá quá trình, sản phẩm, hồ sơ và báo cáo |
| Người dùng thử | Bạn bè cùng lớp — dùng thử và góp ý |

## 3. Mục tiêu, phạm vi, ràng buộc

**Mục tiêu:** trong thời gian thực hiện, hoàn thành một luồng chạy trọn: đăng ký → đánh giá → nhận lộ trình → học theo Pomodoro → phiên được lưu → xem thống kê và huy hiệu; có lịch thi đếm ngược và email nhắc; triển khai trên VPS của trường.

**Trong phạm vi:** tài khoản; bài đánh giá và lộ trình; hẹn giờ Pomodoro; lưu phiên (mục tiêu, đánh giá sao, số lần xao nhãng); thống kê; huy hiệu; lịch thi; email nhắc nhở.

**Ngoài phạm vi (phiên bản này):** thời khóa biểu, quản lý GPA, thông báo khi mở máy tính, ứng dụng di động, chặn website gây xao nhãng, đăng nhập Google.

**Ràng buộc:**
- Thời gian: thực hiện từ 07/12/2026 đến 10/12/2026 (4 ngày), một người làm.
- Công nghệ: stack đã học — HTML/CSS/JavaScript, FastAPI, SQLAlchemy (ORM), SQLite, Nginx trên VPS.
- Hạ tầng: VPS của trường truy cập qua VJU vLab theo block thời gian.
- Không đưa mật khẩu, khóa bí mật hay dữ liệu cá nhân thật lên repo.

**Tiêu chí thành công:** người dùng mới hoàn thành luồng chính không cần hướng dẫn; dữ liệu còn nguyên sau khi tải lại trang và sau khi khởi động lại dịch vụ; link demo mở được từ thiết bị khác.

## 4. User story (MoSCoW)

| Mã | Ưu tiên | User story | Tiêu chí chấp nhận |
|---|---|---|---|
| US1 | Must | Là sinh viên, tôi muốn đăng ký và đăng nhập để dữ liệu học của tôi được lưu riêng. | Email trùng bị từ chối; sai mật khẩu báo lỗi rõ; tải lại trang vẫn đăng nhập; người khác không xem được dữ liệu của tôi. |
| US2 | Must | Là người dùng mới, tôi muốn làm bài đánh giá ngắn để nhận lộ trình Pomodoro phù hợp. | 8 câu; kết quả gồm mức 1–5 và thời lượng tập trung/nghỉ; có nút bỏ qua (dùng 25/5). |
| US3 | Must | Là sinh viên, tôi muốn chạy hẹn giờ theo lộ trình của mình. | Tự chuyển tập trung → nghỉ ngắn → nghỉ dài; tạm dừng, đặt lại, bỏ qua hoạt động; có âm báo hết giờ. |
| US4 | Must | Là sinh viên, tôi muốn ghi mục tiêu trước phiên và tự đánh giá sau phiên để học có chủ đích. | Phiên lưu vào CSDL với mục tiêu, số phút, hoàn thành hay bỏ dở, số sao 1–5. |
| US5 | Must | Là sinh viên, tôi muốn xem thống kê để thấy mình tiến bộ. | Hiện chuỗi ngày liên tiếp, phút học từng ngày trong tuần, trung bình/ngày, tổng tích lũy — tính từ dữ liệu thật. |
| US6 | Should | Là sinh viên, tôi muốn nhận huy hiệu khi đạt mốc để có động lực. | Huy hiệu tự mở khi đạt điều kiện; mỗi huy hiệu chỉ nhận một lần. |
| US7 | Should | Là sinh viên, tôi muốn thêm lịch thi và xem đếm ngược. | Thêm/sửa/xóa kỳ thi; hiện số ngày, giờ còn lại; kỳ thi đã qua không hiện ở mục sắp tới. |
| US8 | Should | Là sinh viên, tôi muốn nhận email nhắc trước kỳ thi. | Email gửi trước 3 ngày và 1 ngày; mỗi mốc gửi đúng một lần; có thể tắt nhắc nhở. |
| US9 | Could | Là sinh viên, tôi muốn app đề xuất tăng/giảm thời lượng theo kết quả thật. | Dựa trên 5 phiên gần nhất; người dùng đồng ý thì mới đổi. |
| US10 | Could | Là sinh viên, tôi muốn bấm nhanh khi bị xao nhãng để biết mình hay mất tập trung thế nào. | Số lần xao nhãng lưu theo phiên và hiện trong thống kê. |

## 5. Yêu cầu chức năng

| Mã | Yêu cầu | Liên quan |
|---|---|---|
| F1 | Đăng ký bằng email, mật khẩu (≥ 6 ký tự), tên hiển thị; đăng nhập trả token | US1 |
| F2 | Chấm điểm bài đánh giá, xếp mức 1–5, cập nhật lộ trình của người dùng | US2 |
| F3 | Cho phép tự chỉnh thời lượng tập trung, nghỉ ngắn, nghỉ dài, mục tiêu phút/ngày | US2, US3 |
| F4 | Tạo phiên khi bắt đầu, cập nhật khi kết thúc (phút thực tế, hoàn thành, số sao, xao nhãng) | US3, US4, US10 |
| F5 | Tính thống kê theo tuần và chuỗi ngày liên tiếp từ các phiên đã lưu | US5 |
| F6 | Kiểm tra và trao huy hiệu sau mỗi phiên | US6 |
| F7 | CRUD lịch thi của người dùng | US7 |
| F8 | Tác vụ định kỳ gửi email nhắc kỳ thi qua SMTP | US8 |

## 6. Yêu cầu phi chức năng

| Mã | Nhóm | Yêu cầu |
|---|---|---|
| N1 | Bảo mật | Mật khẩu băm bằng bcrypt; API cần token JWT; mỗi người chỉ đọc/sửa dữ liệu của mình; khóa bí mật nằm trong `.env`, không có trong Git |
| N2 | Tin cậy | Dữ liệu lưu trong CSDL, còn sau khi tải lại trang và khởi động lại dịch vụ; dịch vụ trên VPS tự chạy lại khi lỗi (systemd) |
| N3 | Khả năng sử dụng | Dùng được trên điện thoại (màn hình ≥ 360px); thông báo lỗi bằng tiếng Việt, dễ hiểu |
| N4 | Hiệu năng | Mỗi API phản hồi dưới 500 ms với dữ liệu thử |
| N5 | Vận hành | README đủ để cài đặt và chạy lại trên máy khác hoặc VPS mới |
| N6 | Bảo trì | Mã định dạng và kiểm lỗi bằng ruff; commit theo quy ước trong `PLAN.md` |

## 7. Tiêu chí nghiệm thu (tổng hợp)

1. Đăng ký → đánh giá → nhận lộ trình → chạy một phiên → phiên xuất hiện trong thống kê.
2. Tải lại trang và khởi động lại dịch vụ, dữ liệu vẫn còn.
3. Gọi API khi chưa đăng nhập trả 401; dữ liệu sai trả 422 với thông báo rõ.
4. Thêm kỳ thi, thấy đếm ngược đúng; email nhắc được gửi (có bằng chứng).
5. Link demo trên VPS mở được từ thiết bị khác.

## 8. Phần tự thực hiện và nguồn tái sử dụng

- Giao diện hẹn giờ (3 tab Hẹn giờ / Thống kê / Huy hiệu): bản nháp có sẵn từ trước khi bắt đầu dự án; trong dự án được chỉnh sửa giao diện và nối với backend.
- Thư viện: FastAPI, SQLAlchemy, Pydantic, PyJWT, bcrypt, Uvicorn (xem `backend/pyproject.toml`).
- Công cụ AI: Claude (Anthropic) dùng để hỗ trợ lập kế hoạch, gợi ý cấu trúc hồ sơ, hướng dẫn từng bước và giải thích code backend. Mọi đoạn code đều được tự chạy, kiểm thử và có thể giải thích.
