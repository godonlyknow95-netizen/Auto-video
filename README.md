# StyleCut 1.5 – Android build

StyleCut xử lý tư liệu cục bộ trên thiết bị. Bản 1.5 bổ sung:
- Lưu video xuất và bản sao lưu vào `Download/StyleCut` qua Android MediaStore theo từng khối.
- Sao lưu dự án đầy đủ gồm Style, âm thanh, ảnh/video và thiết lập.
- Lịch âm lượng nhạc được lên lịch trước, không cập nhật gain liên tục theo từng khung hình.
- Chống treo khi video không giải mã/không trả khung hình tiếp theo.
- Danh sách ảnh/video thu gọn dạng hàng mở rộng.

## Build APK
1. Tải gói `StyleCut-Android-1.5-GitHub-Build.zip` từ cuộc trò chuyện này.
2. Tải ZIP lên thư mục gốc repository, cùng cấp với README.
3. Mở **Actions → Build StyleCut APK → Run workflow**.
4. Khi hoàn tất, tải artifact `stylecut-apk`.

Workflow tự giải nén ZIP, kiểm tra cú pháp JavaScript, tạo Android project, đăng ký native Downloads saver và build APK.

## Lưu ý
- Native save yêu cầu Android 10 trở lên; file nằm trong `Bộ nhớ trong/Download/StyleCut`.
- Nếu chạy trong trình duyệt thay vì APK, trình duyệt có thể không xác nhận việc tải file.
- Bản nháp dùng IndexedDB cục bộ. Xóa dữ liệu ứng dụng có thể xóa bản nháp; hãy xuất sao lưu định kỳ.
- MP4/WebM tùy codec MediaRecorder của Android WebView. Cần thử trên thiết bị thật sau khi build.
