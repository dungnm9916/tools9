# Bộ cài sạch Elixir 2.0 + Pchanger EXP1 R4 Extended — Galaxy S9 Exynos starlte

Bộ cài chỉ dành cho Galaxy S9 Exynos `starlte`. Không dùng cho S9 Snapdragon hoặc S9+. Nền ROM EXP1 R4 đã từng vào Home trên S9; bản Extended tích hợp mới chưa được kiểm tra boot trên S9; hoạt động đầy đủ của Pchanger và mọi chức năng phần cứng chưa được xác nhận.

## Cài đặt

1. Sao lưu dữ liệu và ROM hiện tại ra PC hoặc microSD. **Luồng CaiDatSach/Install/CleanInstall đều Format Data: xóa ứng dụng, cấu hình và toàn bộ bộ nhớ trong.**
2. Chạy `BoCai/KiemTraBoCai.bat` để kiểm tra checksum. Chế độ này không kết nối hay ghi vào điện thoại.
3. Kết nối một S9 qua USB. Máy cần TWRP hoạt động; ở Android cần bật và cấp quyền USB debugging. Không bật ADB sideload trong TWRP.
4. Chạy `BoCai/CaiDatSach.bat`. Nhập `CAI-EXP1`, rồi `FORMAT-DATA` khi script yêu cầu. `-Mode Install` và chạy script không chỉ định Mode đều cài sạch.
5. Script kiểm tra thiết bị `starlte` trong TWRP, Format Data rồi reboot recovery ngay (bỏ lệnh wipe cache gây timeout), và xác nhận recovery đã khởi động lại. Sau đó chọn English, chép ROM và kiểm tra SHA-256 trên điện thoại trước khi flash.
6. Sau khi recovery xác nhận flash hoàn tất, script ghi khóa ADB công khai của PC đang cài vào phân vùng data mới, với quyền và nhãn SELinux phù hợp. Không khôi phục khóa của PC khác hay dữ liệu cũ. PC dùng khóa ADB mặc định (`.android/adbkey.pub`); nếu có cấu hình `ADB_VENDOR_KEYS`, script dừng trước Format Data.
7. Script bắt buộc reboot Android, chờ tối đa 15 phút, hoàn tất trạng thái thiết lập, tắt Setup Wizard của user 0, đánh thức màn hình và mở Launcher. Chỉ báo **SUCCESS** khi Android boot xong, boot animation dừng và Launcher được xác nhận hiện ổn định qua ba lần kiểm tra liên tiếp.

Nếu không xác nhận được Home, script trả mã lỗi và lưu log trong `BoCai/Logs`; không tự Format Data hoặc flash lần nữa. Tùy chọn `-NoReboot` đã bỏ. Giữ USB kết nối đến khi script báo SUCCESS; nếu máy vẫn yêu cầu quyền USB, đồng ý trên điện thoại.

## Các công cụ đi kèm

- `BoCai/LayLogRecovery.bat`: lấy recovery.log khi máy ở TWRP.
- `BoCai/TiengAnhTWRP.bat`: chỉ đổi ngôn ngữ TWRP sang English.
- `BoCai/VeHomeSauChanger.bat`: sửa trạng thái thiết lập và xác nhận Home sau khi Change Info. Chạy khi Android đã boot; không cài ROM hoặc Format Data.
- `Odin`: Odin 3.14.1 và `S9-TWRP.tar`. Nếu cần flash recovery, dùng AP trên đúng S9 Exynos đã mở khóa bootloader, tắt Auto Reboot và Re-Partition; vào thẳng recovery sau khi Odin báo PASS.

## ROM và kiểm tra

ROM: `BoCai/RomInstall/Pchanger.zip` — Elixir 2.0 Android 12.1, Pchanger EXP1 R4 Extended (đã gộp ngày cài/cập nhật, bước chân và GPS bổ sung).
SHA-256: `8dc72a383e412d3f94d5eb8f99d6db1f677a15151009b103d052ee178a96d220`.
`SHA256SUMS.json` kiểm tra từng file của bộ cài, không gồm bản thân manifest hay log phát sinh.

Nếu tự flash ZIP từ microSD/USB OTG trong TWRP, script PC không được chạy: cần tự Format Data và thực hiện các bước khởi động/kiểm tra Home. Kiểm tra Home tự động ở trên áp dụng cho luồng cài bằng script.

Sau cài, dùng Pchanger 4.4 có sẵn và kiểm tra màn hình, cảm ứng, Wi-Fi, SIM, âm thanh, camera và độ ổn định qua reboot.

Chi tiết quyền và nhãn ADB theo mã nguồn Android:
[ADB data directory](https://android.googlesource.com/platform/system/core/+/de4505f/adb/adbd.rc),
[Android 12 SELinux file contexts](https://android.googlesource.com/platform/system/sepolicy/+/refs/heads/android12-d1-s6-release/private/file_contexts).


## Extended đã gộp: chỉ cài một ZIP ROM

`BoCai/RomInstall/Pchanger.zip` đã chứa framework Extended và cấu hình mặc định tắt. Cài ZIP này một lần bằng luồng hiện có; **không cần cài ZIP ADDON riêng**. Script vẫn thực hiện Format Data theo luồng cài sạch gốc và giữ nguyên kiểm tra S9/TWRP, checksum và xác nhận Home.

Sau cài, mở `Mo-Pchanger-Extended.cmd`, chọn/random hồ sơ gốc và tọa độ rồi ChangeInfo; không cần tạo mẫu trước. Màn hình/DPI, kernel release và CPU/GPU strings được tra theo đúng brand/model/product; thiếu dữ liệu có nguồn sẽ dừng trước khi ghi. Chỉ dữ liệu sử dụng (ngày/bước/uptime/GPS) được sinh mới. DPI device-tree là cấu hình tham chiếu, chưa khẳng định mặc định ROM hãng. Phần cứng/native chưa được mô phỏng đầy đủ; xem `../pchanger-extended/MODEL-HARDWARE-20261012.md`. Hồ sơ mẫu chưa gắn model không áp kernel/màn hình. Bộ đếm bước vẫn cần sự kiện cảm biến thật, GPS cần nguồn Location.

Hướng dẫn đầy đủ: `../pchanger-extended/README.md`. Bản ROM trước khi gộp và metadata/trình cài gốc được lưu ngoài bộ cài ở `../pchanger-extended/backups/EXP1-before-merge/`. Bản mới đã kiểm tra toàn vẹn ZIP/payload trên PC; chưa xác nhận boot/SELinux/cảm biến trên S9.


## Lỗi chờ ADB sau khi đổi ngôn ngữ TWRP

Luồng cài không còn tự gọi `Set-TwrpEnglish`: bước này từng reboot recovery thêm lần nữa, làm mất kết nối ADB và dừng trước khi flash. Ngôn ngữ TWRP được giữ nguyên khi cài; công cụ đổi English riêng vẫn là thao tác tùy chọn. ResumeInstall đối chiếu boot ID hiện tại với boot ID đã ghi trước Format Data để bỏ qua reboot khi recovery đã khởi động lại. Checkpoint cũ thiếu boot ID chỉ được bổ sung từ log Format Data thành công cùng serial, chưa flash.

Nếu máy đã vào Android sau Format Data, `/data/system`, `/data/app`, `/data/user` có thể được tạo lại. ResumeInstall sẽ từ chối vì /data không còn ở trạng thái vừa format. Không xóa checkpoint hoặc bỏ kiểm tra để ép tiếp tục. Muốn bắt đầu một lần cài sạch mới, dùng `BoCai/CaiDatSach.bat` và xác nhận Format Data mới sau khi sao lưu dữ liệu cần giữ; đây sẽ là một lần xóa /data nữa, không phải ResumeInstall. Script không tự thực hiện việc này.


## xViewer chiếm kết nối USB sau reboot recovery

Đã xác nhận trực tiếp trong lần cài 16:39 ngày 05/10/2026: ADB bộ cài ở cổng 5037 không thấy máy, trong khi `xViewer/tools/adb.exe -P 5038 devices -l` thấy đúng serial `22c515347b0d7ece` ở recovery/starlte. Sau khi dừng ADB server cổng 5038, bộ cài cổng 5037 nhận lại TWRP và tiếp tục. Driver Samsung vẫn báo OK.

Đóng hoàn toàn xViewer trước khi cài ROM hoặc đổi ngôn ngữ TWRP. Script đã thêm kiểm tra tiến trình xViewer/ADB đi kèm trước bước chọn máy và mọi lệnh format/flash trong các chế độ CleanInstall, ResumeInstall, English; nếu còn chạy thì dừng và báo rõ nguyên nhân. Không tự đóng ứng dụng hoặc dừng các ADB server trong script. Nếu đã đóng xViewer nhưng ADB của nó vẫn chạy, có thể dừng riêng bằng `"C:\Program Files\xViewer\tools\adb.exe" -P 5038 kill-server` trong CMD.

Lần cài đã Format Data thành công: giữ máy ở TWRP, không bấm Reboot System và không chạy lại CaiDatSach. Nếu cửa sổ cài còn chờ, trả kết nối ADB cho cổng 5037 để nó tiếp tục; nếu cửa sổ đã báo STOP, đóng xViewer rồi dùng `TiepTucSauFormatData.bat`. Nếu đang bôi chọn chữ trong CMD, nhấn Esc để thoát chế độ chọn.


## Tiếp tục sau lỗi wipe cache

Log ngày 05/10/2026 xác nhận Format Data thành công nhưng lệnh `twrp wipe cache` không được recovery nhận và hết thời gian chờ 120 giây; ROM chưa được flash. Script đã bỏ bước wipe cache riêng, reboot recovery ngay sau Format Data, dùng ADB trực tiếp để reboot và chỉ kiểm tra mount /data thay cho gửi CLI mount sau install. `/data/dalvik-cache` đã bị xóa bởi Format Data.

Với lần cài đã Format Data thành công và chưa flash: giữ đúng S9 ở TWRP, chạy `BoCai/TiepTucSauFormatData.bat`. Chế độ ResumeInstall kiểm tra checkpoint/log Format Data thành công đúng serial, đúng hash ROM và /data đang mount, chưa có thư mục dữ liệu Android. Sau khi nhập `CAI-EXP1`, script chỉ reboot recovery nếu chưa xác nhận được máy đã reboot từ lần Format Data, rồi tiếp tục cài ZIP; **không hỏi FORMAT-DATA và không format lại**. Khi flash đã bắt đầu, checkpoint chặn việc tiếp tục tự động để tránh flash lặp ngoài ý muốn.

Kiểm tra điều kiện tiếp tục mà không reboot/flash: `powershell -NoProfile -ExecutionPolicy Bypass -File .\BoCai\Install-EXP1.ps1 -Mode CheckResume`. CheckResume chỉ đọc trạng thái điện thoại và ghi checkpoint/log trên PC. Đừng chạy lại CaiDatSach cho lần lỗi hiện tại vì đó là luồng Format Data mới.
