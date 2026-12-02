**Wi-Fi portable khi chuy?n PC:** b? hi?n t?i ?? chuy?n c?u h?nh c? sang ??nh d?ng kh?ng g?n t?i kho?n Windows. Khi mang tool ?i, ch?p c? th? m?c `data/extended/wifi`, g?m `portable.key` v? c?c file c?u h?nh c?ng b?.

# Pchanger 4.4 Extended — bộ chạy tối giản

Mở `Mo-Pchanger-Extended.cmd` để chạy tool. Máy tính cần Liberica JDK 11 Full tại `C:\Program Files\BellSoft\LibericaJDK-11-Full`; có thể sửa đường dẫn Java trong launcher khi cần.

## ROM đã tích hợp Extended

ROM `BoCai/RomInstall/Pchanger.zip` trong bộ cài S9 đã chứa framework, services, Wi-Fi, bốn thư viện runtime 32/64-bit và hai bản hồ sơ mặc định. Đã đối chiếu nội dung ADDON và kiểm tra 51 checksum payload. Cài ROM tích hợp này rồi chạy JAR đi kèm; không cần ADDON, ROLLBACK hoặc chép thêm file vào điện thoại. Bản ROM mới đã sửa vòng lặp UID gây treo logo Elixir; chưa flash thử bản sửa trong lần dọn bộ chạy này.

JAR, thư viện Java/native, ADB, bộ xem màn hình và dữ liệu cấu hình cần dùng được giữ lại. Kho model nằm sẵn trong JAR: 1.022/1.136 hồ sơ đủ tham chiếu. Bộ chọn và Random đã loại các hồ sơ thiếu mẫu CPU/DPI. Lựa chọn cũ bị loại chuyển sang model hợp lệ đầu tiên; cấu hình ghi đè thiếu dữ liệu bị chặn trước khi ghi. Các hồ sơ Extended sử dụng được sinh khi ChangeInfo; phần cứng bám model, dữ liệu sử dụng được ngẫu nhiên cho từng lần Change.

## Các file mở trực tiếp

- `Mo-Pchanger-Extended.cmd`: giao diện Pchanger.
- `Mo-Cau-Hinh-Extended.cmd`: cửa sổ cấu hình Extended.
- `Thu-Thap-Thong-Tin-May.bat`: thu báo cáo, đối chiếu 7 thành phần ROM và hồ sơ/API; máy chưa boot xong hoặc TWRP thì thu log đọc được và bỏ qua app. Hướng dẫn chi tiết ở `tools/device-info/HUONG-DAN.md`.

## APK và dữ liệu phát sinh

APK ứng dụng đã được chuyển ra `D:\Pchanger-APK` theo lựa chọn tối giản. Thư mục `apk` để trống. Bỏ chọn **Auto Install APK** khi không muốn cài ứng dụng; muốn dùng lại thì chép APK cần cài vào `apk` rồi bật tùy chọn này. Bộ thu thập giữ APK probe riêng trong `tools/device-info` để đo API.

Các thư mục `backup` và `apk` có thể trống. Khi dùng tool, lịch sử/hồ sơ/log được tạo lại trong `data/extended`; báo cáo máy ở `BaoCao-May`. Đây là dữ liệu sử dụng, không cần tạo trước. `SHA256SUMS.json` ghi checksum bộ chạy tại thời điểm đóng gói, trước khi phát sinh dữ liệu mới.

## Sửa RAM và kernel — 12/10/2026

Kernel Java dùng setter nội bộ của Android cho `os.version`, có kiểm tra đọc lại và khôi phục khi tắt. RAM danh nghĩa lấy từ dung lượng đơn nghĩa trong tham chiếu model, áp dụng khi app nhận `ActivityManager.MemoryInfo`; available RAM và các ngưỡng được scale cùng tỷ lệ. Không thay RAM vật lý, kernel thật, CPU thô, Camera HAL hay đặc tính driver. Thiếu tham chiếu RAM đơn nghĩa thì giữ dữ liệu thật. Cần cài ROM tích hợp mới và chạy ChangeInfo bằng JAR cùng bản để có khóa `memory.*`. Bản sửa đã kiểm thử trên PC; chưa kiểm chứng boot/API trên điện thoại.

## CPU Java — 12/10/2026

Bổ sung `/proc/cpuinfo`, `/sys/devices/system/cpu/possible`, `present` và `cpuN/cpufreq/cpuinfo_max_freq` cho app Java/libcore khi hồ sơ có tham chiếu. Số thứ tự nhân là mô phỏng cố định theo cụm; các xung GHz làm tròn trong báo cáo công khai được ghi rõ, không phải bản chụp sysfs của OEM. Không tự sinh Features, BogoMIPS hoặc xung hiện tại. Cả kho có 1130 hồ sơ có danh tính nhân ARM được hỗ trợ và 1134 hồ sơ có cụm xung nhất quán; các phần thiếu giữ dữ liệu thật và báo chưa xác minh. Native syscall, Runtime.availableProcessors, online CPU, sysfs policy alias và thư mục CPU vẫn là dữ liệu thật. Không khẳng định TikTok/Shopee chỉ đọc được dữ liệu mô phỏng. Cần cài ROM mới và dùng JAR cùng bản, sau đó ChangeInfo và thu báo cáo mới; không cần addon. Chưa kiểm thử trên điện thoại.

ROM đã đối chiếu: SHA-256 `8dc72a383e412d3f94d5eb8f99d6db1f677a15151009b103d052ee178a96d220`.


## Wi-Fi ? 14/10/2026

C?c n?t thi?t b? ?? chia hai h?ng, Wi-Fi ? cu?i h?ng d??i. V?o Options ? Wi-Fi chung cho m?i m?y? ?? nh?p m?ng m?t l?n v? l?u, k? c? ch?a c?m ?i?n tho?i. M?y m?i t? d?ng c?u h?nh chung; b?m Wi-Fi ?? k?t n?i. Chu?t ph?i c? Wi-Fi ri?ng cho m?y n?y? khi c?n m?ng kh?c, v? D?ng Wi-Fi chung ?? b? ph?n ??t ri?ng. Gi? nguy?n d?u c?ch trong SSID/m?t kh?u; m?ng m? ch?n Kh?ng m?t kh?u. C?u h?nh chung v? ri?ng m? h?a portable; kh?a portable.key ?i c?ng th? m?c data/extended/wifi. L?u v? k?t n?i c?c m?y ?p d?ng cho c?c m?y ?ang d?ng chung, gi? nguy?n m?y ??t ri?ng.

Android l?u m?ng ?? t? k?t n?i l?i. Khi d?ng t? k?t n?i c?a tool sau boot/Format Data, c?n tool ?ang ch?y v? ?i?n tho?i c? ADB. WPA3/OWE/WEP t?y kh? n?ng ROM; EAP/ch?ng ch?/??ng nh?p web d?ng C?i ??t Android. ?? qua ki?m th? gi? l?p v? render, ch?a th? router th?t. Xem WIFI-20261014.md.


### B?m Wi-Fi sau khi m?y kh?i ??ng l?i / ??i serial ADB

B?n s?a 14/10/2026: b?m Wi-Fi t? l?m m?i danh s?ch thi?t b?, ??c ADB hi?n t?i, n?p m?ng chung/ri?ng ?? l?u r?i k?t n?i. Kh?ng c?n t? b?m Reload Devices ho?c b?m L?u v? k?t n?i l?i. C? b?m trong l?c qu?t n?n ???c x?p ch?. Ch? m? c?u h?nh khi th?c s? ch?a l?u m?ng. M?y ???c x?c ??nh b?ng key c? ??nh qua API c?c b?, d?ng ??ng tr??ng adb tr? v? k? c? khi c?m nhi?u ?i?n tho?i. ?? x?c nh?n k?t n?i Wi-Fi tr?n ?i?n tho?i th?t b?ng c?u h?nh ?? l?u. ??ng tool c? r?i m? l?i Mo-Pchanger-Extended.cmd ?? nh?n b?n s?a.


### X?c ??nh ADB theo key c? ??nh qua API

B?n hi?n t?i d?ng GET http://127.0.0.1:8080/dev/{key}/device cho t?ng m?y, ki?m tra key v? status r?i k?t n?i ??ng adb tr? v?. ?p d?ng cho b?m Wi-Fi, t? k?t n?i sau boot v? m? C?i ??t Android. ?? b? c?ch ?o?n m?y theo s? ADB ?ang online trong lu?ng s? d?ng th? thi?t b?. Tr?ng th?i m?y v? c?u h?nh Wi-Fi ri?ng m?i ???c gi? theo key c? ??nh. Wi-Fi chung ?? l?u ti?p t?c d?ng ???c. ?? ki?m tra JAR truy?n ??ng key v? th? k?t n?i th?t qua API b?ng key 60218da3445467d.


### Khi Options kh?ng n?p ???c Wi-Fi c?

B?n s?a v?n m? c?a s? ?? nh?p Wi-Fi m?i v? hi?n th? c?nh b?o trong c?a s?. File c? kh?ng b? thay khi ch? m? Options. Khi b?m L?u, ch? thay sau khi m? h?a th?nh c?ng v? gi? b?n sao file c? v?i ?u?i .previous. Th?ng b?o l?i m? h?a ?? ph?n lo?i thao t?c v? lo?i l?i, thay cho vi?c quy m?i l?i v? t?i kho?n Windows. ?? th? javaw.exe ??c file th?t v? m? Options c? ?i?n s?n m?ng; ch?a t?i hi?n ???c nguy?n nh?n c?a l?n l?i trong ?nh. ??ng tool c? r?i m? l?i ?? nh?n b?n s?a.


### S?a tri?t ?? l?i Wi-Fi khi ch?p tool sang PC kh?c

Nguy?n nh?n c?a b?n c? l? DPAPI CurrentUser g?n kh?a v?i t?i kho?n Windows/m?y g?c. B?n m?i d?ng AES-GCM v?i kh?a ng?u nhi?n portable.key trong th? m?c Wi-Fi; kh?ng d?ng PowerShell hay t?i kho?n Windows khi ??c/l?u ??nh d?ng m?i. ?? chuy?n c? 2 c?u h?nh Wi-Fi hi?n c? v? gi? nguy?n n?i dung, ??ng th?i gi? b?n sao DPAPI c?. Ch?p to?n b? th? m?c tool ho?c g?i Cap-Nhat-WiFi-Portable.zip sang m?y kia, g?m JAR m?i v? nguy?n th? m?c data/extended/wifi. Kh?ng tr?n portable.key c?a b? kh?c. Kh?a ?i c?ng th? m?c n?n ng??i c? to?n b? th? m?c c?ng c? th? s? d?ng/gi?i m? m?ng ?? l?u. ??ng tool c? tr??c khi thay b?n v? m? l?i sau khi ch?p.


## Test Restore bản 14/10/2026

Đã thay JAR mới, kiểm tra file trước thao tác thiết bị, tạo thư mục trước push, bắt lỗi shell, tra ADB theo key API và chờ boot trước báo thành công. Mở Mo-Pchanger-Extended.cmd. Log mỗi phiên tại data/extended/logs: restore-*.log, launcher-*.stdout.log, launcher-*.stderr.log và latest-session.json. Lỗi JVM có file launcher-*.jvm.log nếu xảy ra. Xem RESTORE-20261014.md. Chưa xác nhận Restore Full thành công trên điện thoại thật.


## Test Restore bản 14/10/2026

Đã thay JAR mới, kiểm tra file trước thao tác thiết bị, tạo thư mục trước push, bắt lỗi shell, tra ADB theo key API và chờ boot trước báo thành công. Mở Mo-Pchanger-Extended.cmd. Log mỗi phiên tại data/extended/logs: restore-*.log, launcher-*.stdout.log, launcher-*.stderr.log và latest-session.json. Lỗi JVM có file launcher-*.jvm.log nếu xảy ra. Xem RESTORE-20261014.md. Chưa xác nhận Restore Full thành công trên điện thoại thật.
