# PROJECT — Pomoruby

> Khởi tạo dự án và yêu cầu · CSE3045 Dự án cá nhân cuối kỳ
> Tạo ngày: 11/12/2026 · Cập nhật lần cuối: 11/12/2026

## 1. Ý tưởng và lý do chọn đề tài

**Pomoruby** là web giúp sinh viên tổ chức thời gian học theo phương pháp **Pomodoro**: học tập trung một khoảng ngắn, rồi nghỉ ngắn.
Slogan: *"Cùng nhau tiến về phía trước"*.

**Vấn đề thực tế:** sinh viên khó giữ tập trung lâu, lịch học/bài tập/ngày thi nằm rải rác nên dễ quên hạn nộp. Các ứng dụng Pomodoro hiện có (ví dụ Pomofocus) dùng một mức 25/5 phút cho mọi người, giao diện tiếng Anh, không gắn với thời khóa biểu và hạn bài tập của sinh viên Việt Nam.

**Các hướng đã cân nhắc (brainstorm):**

| Ý tưởng | Ưu | Nhược | Chọn? |
|---|---|---|---|
| Web quản lý chi tiêu sinh viên | Dữ liệu rõ | Nhiều app tốt sẵn, ít điểm mới | Không |
| Web đặt phòng tự học | Thực tế | Cần dữ liệu phòng thật của trường | Không |
| **Web Pomodoro cá nhân hóa + thời gian biểu** | Dùng hằng ngày, đủ luồng đăng nhập → dữ liệu → thống kê → email, làm được trong thời gian ngắn | Phải xử lý hẹn giờ và thông báo trên trình duyệt | **Có** |

**Điểm khác biệt:** bài trắc nghiệm 10 câu để đánh giá mức tập trung, từ đó **gợi ý thời lượng phiên phù hợp từng người**; thống kê có chuỗi ngày học và danh hiệu; email nhắc hạn bài tập; tiện ích Chrome.

## 2. Người dùng và bên liên quan

| Vai trò | Mô tả | Nhu cầu chính |
|---|---|---|
| Người dùng (sinh viên) | Đăng ký tài khoản, dùng đồng hồ và thời gian biểu | Tập trung tốt hơn, không quên hạn |
| Quản trị viên (Admin) | Quản lý hệ thống | Xem và khóa/mở tài khoản, xem thống kê toàn hệ thống |
| Giảng viên chấm | Bên liên quan đánh giá | Chạy được demo, đọc được hồ sơ |

## 3. Mục tiêu và tiêu chí thành công

- M1: Người dùng mới đi trọn luồng **Đăng ký → Trắc nghiệm → Gợi ý → Chạy 1 phiên Pomodoro → Xem thống kê** trong dưới 5 phút.
- M2: Thời gian tập trung được lưu đúng (sai lệch dưới 1 phút) và hiển thị theo ngày/tuần/tháng/năm.
- M3: Email nhắc bài tập được gửi đúng 2 lần (trước 3 ngày và trước 24 giờ).
- M4: Web chạy công khai trên VPS và có tiện ích Chrome kết nối được.

## 4. Phạm vi

**Trong phạm vi:** đăng ký/đăng nhập (2 vai trò), trắc nghiệm tập trung, đồng hồ Pomodoro, thông báo hết giờ, thống kê và chuỗi ngày học, thời gian biểu (thời khóa biểu trường, ghi chú tuần, đếm ngược ngày thi, nhắc bài tập qua email), cài đặt, trang quản trị, tiện ích Chrome.

**Ngoài phạm vi:** lấy thời khóa biểu tự động từ hệ thống của trường (người dùng nhập tay), ứng dụng di động, đăng nhập Google, đưa tiện ích lên Chrome Web Store.

**Ràng buộc:** 1 người làm trong 2 ngày; dùng stack của môn (Python/FastAPI, SQLAlchemy, HTML/CSS/JS); chạy trên VPS được cấp; email gửi qua Gmail SMTP (giới hạn khoảng 500 mail/ngày).

## 5. User story

Mức ưu tiên: **P1** = bắt buộc cho luồng cốt lõi · **P2** = nên có · **P3** = có thì tốt.

| ID | Là… | Tôi muốn… | Để… | Ưu tiên |
|---|---|---|---|---|
| US01 | Khách | đăng ký tài khoản bằng email | lưu dữ liệu học của mình | P1 |
| US02 | Người dùng | đăng nhập, hoặc bấm nút tài khoản demo | vào hệ thống nhanh | P1 |
| US03 | Người dùng mới | làm bài 10 câu về mức tập trung | được gợi ý thời lượng phù hợp | P1 |
| US04 | Người dùng | chạy đồng hồ Tập trung / Nghỉ ngắn / Nghỉ dài, tăng giảm hoặc gõ số phút | học theo nhịp của mình | P1 |
| US05 | Người dùng | nhận thông báo nhỏ ở góc phải dưới khi hết giờ | biết lúc nào cần nghỉ | P1 |
| US06 | Người dùng | bấm thông báo để chuyển sang giờ nghỉ; nếu không bấm thì thời gian vẫn tính là tập trung | không mất thời gian đã học thêm | P1 |
| US07 | Người dùng | xem thống kê theo ngày/tuần/tháng/năm | theo dõi tiến bộ | P1 |
| US08 | Người dùng | có chuỗi ngày học và danh hiệu | có động lực duy trì | P2 |
| US09 | Người dùng | nhập thời khóa biểu trên trường theo tuần | xem lịch học cạnh lịch tự học | P2 |
| US10 | Người dùng | viết ghi chú cho từng tuần | ghi việc cần làm trong tuần | P2 |
| US11 | Người dùng | thêm ngày thi và thấy đếm ngược | chuẩn bị kịp | P2 |
| US12 | Người dùng | thêm bài tập (ngày giờ hạn + nội dung) và nhận email nhắc | không trễ hạn | P1 |
| US13 | Người dùng | đổi hình nền, đổi mật khẩu, chỉnh âm lượng | dùng thoải mái hơn | P2 |
| US14 | Admin | xem danh sách người dùng, khóa/mở tài khoản, xem thống kê chung | quản lý hệ thống | P2 |
| US15 | Người dùng | mở đồng hồ ngay từ thanh tiện ích Chrome | không phải mở web | P3 |
| US16 | Người dùng | làm lại bài trắc nghiệm | cập nhật gợi ý khi đã tiến bộ | P3 |

## 6. Luồng sử dụng chính

```
[Trang đăng nhập] ─ đăng ký/đăng nhập ─▶ chưa làm trắc nghiệm? ─ có ─▶ [10 câu hỏi] ─▶ [Kết quả + gợi ý] ─┐
                                              │ không                                                     │
                                              └─────────────────────▶ [Trang chủ: Thời gian tập trung] ◀──┘
[Thời gian tập trung] ─ hết giờ ─▶ thông báo góc phải ─ bấm ─▶ bắt đầu nghỉ (lưu phiên)
                                                     └ không bấm ─▶ tiếp tục đếm "giờ học thêm", cộng vào thống kê
```

## 7. Yêu cầu chức năng (FR)

| ID | Yêu cầu | Story |
|---|---|---|
| FR01 | Đăng ký với họ tên, email (không trùng), mật khẩu ≥ 6 ký tự; **xác nhận email bằng mã OTP 6 số** (hiệu lực 10 phút, tối đa 5 lần sai, gửi lại sau 60 giây) – chưa xác nhận thì không đăng nhập được | US01 |
| FR01b | Quên mật khẩu: nhận OTP qua email để đặt lại mật khẩu | US01 |
| FR02 | Đăng nhập email + mật khẩu; 2 nút "Tài khoản demo": Admin, Người dùng (tự điền form) | US02 |
| FR03 | Tài khoản bị khóa không đăng nhập được, có báo lỗi rõ | US14 |
| FR04 | Sau khi đăng nhập, người dùng chưa có kết quả trắc nghiệm được chuyển đến trang trắc nghiệm | US03 |
| FR05 | 10 câu, mỗi câu 5 mức; tính điểm tập trung 1–5 theo quy tắc ở `DESIGN.md §5`; hiển thị gợi ý (phút tập trung / nghỉ ngắn / nghỉ dài) và nút "Áp dụng" | US03 |
| FR06 | Thanh điều hướng: Thời gian tập trung · Thống kê · Thời gian biểu · Cài đặt (+ Quản trị nếu là Admin) | — |
| FR07 | Đồng hồ 3 chế độ: Tập trung / Nghỉ ngắn / Nghỉ dài; nút Bắt đầu, Tạm dừng, Đặt lại; nút +/− và ô nhập số phút (1–120) | US04 |
| FR08 | Sau mỗi 4 phiên tập trung, tự đề xuất Nghỉ dài | US04 |
| FR09 | Hết giờ: phát âm thanh, hiện hộp thông báo ở góc phải dưới trang và thông báo của trình duyệt (nếu được cấp quyền) | US05 |
| FR10 | Bấm thông báo → mở/đưa tab web lên trước, lưu phiên tập trung, bắt đầu giờ nghỉ | US06 |
| FR11 | Không bấm → đồng hồ chuyển sang đếm "+mm:ss học thêm"; khi người dùng bấm, toàn bộ thời gian (gồm phần học thêm) được lưu | US06 |
| FR12 | Thống kê: tổng phút và biểu đồ cột theo ngày/tuần/tháng/năm | US07 |
| FR13 | Chuỗi: một ngày được tính khi tập trung ≥ 25 phút; quá 24 giờ kể từ phiên cuối mà không có phiên mới thì chuỗi về 0; danh hiệu theo `DESIGN.md §6` | US08 |
| FR14 | Thời khóa biểu cố định hằng tuần (Thứ 2–CN × Sáng/Chiều/Tối), thêm/sửa/xóa buổi học; bắt buộc tên môn, thứ, ca, giờ bắt đầu–kết thúc (chọn bằng khung giờ), tiết, phòng; không bắt buộc mã HP, giảng viên | US09 |
| FR14b | Đánh dấu riêng từng tuần cho một buổi học: Nghỉ / Học online / ghi chú; tuần sau tự về lịch bình thường | US09 |
| FR15 | Ghi chú theo tuần (lưu theo ngày đầu tuần) | US10 |
| FR16 | Thêm/xóa kỳ thi, hiển thị đếm ngược ngày-giờ | US11 |
| FR17 | Thêm/sửa/xóa/đánh dấu xong bài tập (hạn ngày giờ bắt buộc + nội dung); đếm ngược từng bài | US12 |
| FR18 | Hệ thống tự gửi email nhắc mỗi bài tập chưa xong: 1 lần khi còn ≤ 3 ngày, 1 lần khi còn ≤ 24 giờ; không gửi trùng; bài tạo sát hạn (vd còn 10 phút) được gửi ngay khi tạo; **gửi mail xác nhận ngay khi thêm bài tập** và **mail “đã đến hạn” đúng giờ hạn nộp** | US12 |
| FR19 | Cài đặt: hình nền (chọn mẫu hoặc màu), âm lượng 0–100, thời lượng mặc định, đổi mật khẩu (cần mật khẩu cũ **và mã OTP gửi về email**; gửi mail thông báo sau khi đổi), làm lại trắc nghiệm | US13, US16 |
| FR20 | Admin chỉ dùng trang Quản trị (không có chức năng người dùng): tổng quan + biểu đồ hoạt động 14 ngày + top 5 tuần; quản lý người dùng (tìm kiếm, xem chi tiết, khóa/mở, đặt lại mật khẩu gửi qua email, đổi vai trò, xóa); nhật ký email, gửi thông báo toàn hệ thống, chạy nhắc bài tập ngay. Không tự thao tác trên tài khoản của chính mình | US14 |
| FR21 | Tiện ích Chrome: popup có đồng hồ, đăng nhập bằng tài khoản web, lưu phiên lên server, thông báo khi hết giờ | US15 |

## 8. Yêu cầu phi chức năng (NFR)

| ID | Loại | Yêu cầu |
|---|---|---|
| NFR01 | Bảo mật | Mật khẩu băm bằng bcrypt; API dùng token JWT; người dùng chỉ đọc/sửa dữ liệu của mình; API quản trị chỉ cho Admin |
| NFR02 | Bảo mật | Không đưa mật khẩu SMTP hay khóa bí mật vào Git (dùng tệp `.env`) |
| NFR03 | Khả dụng | Toàn bộ giao diện tiếng Việt; dùng được trên màn hình từ 360px |
| NFR04 | Hiệu năng | API phản hồi < 500 ms với dữ liệu demo |
| NFR05 | Chính xác | Đồng hồ tính theo mốc thời gian thực (`Date.now()`), không lệch khi tab chạy nền |
| NFR06 | Vận hành | Chạy lại được trên VPS theo hướng dẫn trong README |

## 9. Tiêu chí chấp nhận (nghiệm thu)

| ID | Tiêu chí | Liên quan |
|---|---|---|
| AC01 | Đăng ký email mới → vào trang trắc nghiệm; đăng ký email trùng → báo "Email đã tồn tại" | FR01, FR04 |
| AC02 | Bấm nút demo "Người dùng" → form được điền → đăng nhập thành công | FR02 |
| AC03 | Trả lời đủ 10 câu → thấy điểm 1–5 và gợi ý; thiếu câu → không cho nộp | FR05 |
| AC04 | Đặt 1 phút, bấm Bắt đầu → sau 1 phút có âm thanh và hộp thông báo góc phải dưới | FR07, FR09 |
| AC05 | Bấm thông báo → chế độ chuyển sang Nghỉ ngắn, thống kê hôm nay tăng 1 phút | FR10, FR12 |
| AC06 | Không bấm thông báo trong 2 phút rồi mới bấm → thống kê tăng khoảng 3 phút | FR11 |
| AC07 | Người dùng A không xem/sửa được bài tập của người dùng B (API trả 404) | NFR01 |
| AC08 | Tạo bài tập hạn sau 2 ngày → nhận email "còn 3 ngày"; hạn sau 20 giờ → nhận email "còn 24 giờ"; mỗi loại chỉ 1 lần | FR18 |
| AC09 | Tài khoản Người dùng gọi API quản trị → 403 | NFR01 |
| AC10 | Admin khóa tài khoản → tài khoản đó đăng nhập bị từ chối | FR03, FR20 |
| AC11 | Web mở được qua địa chỉ công khai của VPS | M4 |
| AC13 | Nhập giờ học sai/thiếu, tiết bắt đầu > tiết kết thúc hoặc thiếu phòng → báo lỗi, không lưu | FR14 |
| AC14 | Đánh dấu một buổi “Nghỉ” tuần này → tuần sau buổi đó hiển thị bình thường | FR14b |
| AC15 | Tạo bài tập hạn sau 10 phút → nhận email ngay (≤ 1 phút) | FR18 |
| AC16 | Đăng ký → nhận mail OTP; nhập sai → báo lỗi còn x lần; nhập đúng → vào trang trắc nghiệm | FR01 |
| AC17 | Đổi mật khẩu không có / sai OTP → từ chối; đúng → đổi được và nhận mail thông báo | FR19 |
| AC18 | Bài tập đến hạn mà chưa xong → nhận đúng 1 mail “ĐÃ ĐẾN HẠN” | FR18 |
| AC12 | Tiện ích Chrome đăng nhập được, chạy phiên và phiên xuất hiện trong thống kê web | FR21 |
