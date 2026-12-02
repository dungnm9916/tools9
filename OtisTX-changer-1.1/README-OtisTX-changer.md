# OtisTX changer 1.1 — bộ cài và tool

Giải nén toàn bộ ZIP ra một thư mục trên Windows 64-bit. Java đã đi kèm; không chạy trực tiếp trong cửa sổ xem ZIP.

1. Mở **Mo-OtisTX-changer.cmd** để chạy tool 1.1.
2. Bộ cài ROM nằm trong **OtisTX-S9-EXP1/CaiDatSach.bat**. Đọc **OtisTX-S9-EXP1/README-CAI-DAT.md** trước khi cài. Cài sạch dành cho Galaxy S9 Exynos starlte có TWRP và sẽ xóa dữ liệu điện thoại.
3. **Thu-Thap-Thong-Tin-May.bat** mở công cụ thu thập thông tin thiết bị.

Đã tích hợp bản sửa Backup Full Data tại B7 ngày 23/10/2026: cảnh báo mount /preload không còn làm dừng nhầm backup Data đã hoàn tất; lỗi thật vẫn bị từ chối và log ghi nguyên nhân gốc. Các bản sửa Change tương thích ROM/View, nhãn danh bạ Di động, một ô link Shopee và xử lý nền chống đứng giao diện vẫn có sẵn. Nhập một link bên dưới thông tin trước Change rồi bấm biểu tượng Shopee trên đúng thẻ máy.

Change đã bổ sung dọn các thuộc tính org.elixir.* và ro.elixir.* trong build.prop, kể cả product, trước khi commit và reboot. Máy đã Change bằng bản cũ cần chạy Change bằng bản mới để áp dụng việc dọn này. Điều kiện kiểm tra ROM dùng API 32 cùng các hash framework/native đã xác minh.

Mapping hãng SoC dựa trên platform: sm8475 trả Qualcomm thay vì hãng điện thoại asus. Wallpaper mặc định dùng đường dẫn /product/etc/wallpaper.png; ảnh giữ nguyên. Change di chuyển asset cũ và cập nhật tham chiếu trong giao dịch có snapshot. Không thay các khóa chọn driver/HAL.

Gói gồm tool, thư viện, ADB, View, Java, APK và bộ cài ROM. Không chứa log cũ, cookie, Wi-Fi đã lưu, link đã nhập, lịch sử thiết bị hoặc backup cá nhân. Các thư mục log/backup trống sẽ được tool dùng khi chạy. Danh bạ vẫn là dữ liệu sinh ngẫu nhiên, không xác minh thuê bao.

Giữ nguyên cấu trúc thư mục. **SHA256SUMS.json** ghi checksum của các file; checksum toàn ZIP nằm cạnh file ZIP ở thư mục phát hành. Việc kiểm tra đóng gói không chạy cài ROM, Change hoặc format thiết bị.

Tất cả sửa lỗi đã tích hợp sẵn; không cần bản vá rời. Bộ cài ROM chỉ đọc **OtisTX-S9-EXP1/ROM-SHA256SUMS.json**, không cần APK hoặc XAPK để cài ROM. Thư mục **apk/** là ứng dụng đi kèm cho nhu cầu sử dụng sau này. Giải nén vào thư mục mới, không chép manifest thủ công từ gói cũ.
