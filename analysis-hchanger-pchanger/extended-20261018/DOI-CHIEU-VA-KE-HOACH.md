# Đối chiếu HChanger với đúng Pchanger 4.4 Extended

Ngày: 2026-10-18. Bản tham chiếu: `Pchanger-4.4-Extended/Pchanger-4.4-Extended.jar`.
SHA-256: `590a226a63ddb206d12de44c9820d7fdcfddd490f6e58bba70bbb55130bb482e`.

## Trạng thái thực tế

- Đã kiểm kê JAR, trích bytecode 34 class bổ sung và 12 class bị sửa so với 4.4 gốc; trích FXML/CSS và 131 control khai báo trong FXML. Control được tạo bằng code Extended cần kiểm kê thêm từ bytecode và quan sát cửa sổ thực tế.
- Chưa thao tác/test bản Extended trên thiết bị trong phiên đối chiếu này. Phiên điều khiển Windows đã bị người dùng dừng bằng Escape trước khi chuyển sang bản tham chiếu mới.
- Các bằng chứng thử HChanger Format Data dưới đây không được trình bày thành bằng chứng Pchanger Extended đã đạt.
- Ngoại lệ theo phạm vi trước đó: quản lý key bản quyền/hết hạn. Khóa kết nối ADB là một cơ chế riêng, phải tự xử lý ở mỗi PC.

## Ma trận cần hoàn tất

| Nhóm | Bằng chứng trong Extended | HChanger hiện tại | Công việc còn lại và tiêu chí nghiệm thu |
|---|---|---|---|
| Cửa sổ chính, màu sắc, icon, vị trí control | FXML/CSS + Oa và itemDevice bị sửa | Giao diện Qt riêng | Đo từng cửa sổ, port bố cục/control/state, kiểm tra 100/150/200% DPI và nhiều kích thước |
| Thẻ thiết bị và nút chức năng | itemDevice + DeviceWifiUi.attach | Thẻ Qt, sáu nút, chưa có đủ nút Extended | Khớp hai hàng nút, tooltip, menu chuột phải, enable/disable, refresh và trạng thái tác vụ |
| Brand/Model/Country/SIM/Random | com.package + SupportedModels, ModelHardware, AutomaticProfiles | Bộ mẫu mặc định và cầu nối dữ liệu gốc tùy chọn | So đúng model đủ tham chiếu, trường sinh, seed và liên kết model; không coi kho mẫu nhỏ là ngang kho tham chiếu |
| Cấu hình Extended | ExtendedUi, Profiles, PreparedProfile | Các trường profile có backend, chưa có cửa sổ tương đương | Port toàn bộ checkbox/date/step/GPS/kernel/display/per-package/shared, preview/save/load/apply/automatic và lỗi |
| Change và trạng thái dở dang | AutoChange, RecoveryTransaction, ChangeDiagnostics | Snapshot/readback và chặn giao dịch chưa hoàn tất | Đối chiếu lưu lịch sử pending, snapshot mới, rollback và lỗi từng bước; không xóa bằng chứng để mở khóa |
| Clear: Chỉ Info | X/Ha | Có | Kiểm tra file đánh dấu app/shared và cấu hình trước/sau ở cả hai tool |
| Clear App | X/Ha + packageWipe | Có, package tường minh | Thử ứng dụng fixture CE/DE/cache/shared, SSAID/system state, tên file có dấu cách; ghi khác biệt phạm vi |
| Clear Gmail & Apps & Uninstall | X/Ha + packageWipe/packageUninstall | Có cleanup/relocation/uninstall với các khác biệt được ghi | Thử trên fixture, không tài khoản thật; kiểm dữ liệu Google, đổi đường APK, gỡ app và khôi phục |
| Format Data và ADB PC | X + Ia | Đã sửa tách bước; tự lấy key PC trong worker | Không hỏi file key; tự khởi tạo ADB ở PC mới; không lưu đường dẫn key PC vào profile/job; test reboot/ủy quyền |
| Hoàn tất thiết lập Android | FinishSetup.complete/script | Mới phân biệt Setup Wizard với lỗi boot; chưa port tự hoàn tất | Port script đặt user_setup_complete/device_provisioned, mở Home và kiểm kết quả; không coi Setup Wizard là lỗi profile |
| Backup App | V/Ha và Z note | Profile + Apps theo định dạng riêng | So nội dung APK/split/CE/DE/perms/profile, note và khôi phục được; fixture phải chạy lại và có marker ban đầu |
| Backup Gmail | V/Ha và Z note | Chưa có lựa chọn tương đương độc lập | Port phạm vi Gmail/Google và liên kết profile, kiểm restore và lỗi archive |
| Backup Full Data | V, TWRP Data và full/file/note | Có backup phân vùng riêng; chưa đồng nhất một lượt Backup & Change | Port lựa chọn và bundle/giao dịch thống nhất; xác định rõ bộ nhớ trong có/không nằm trong backup |
| Restore App/Gmail/Full | RestoreFlow, T, RecoveryIdentity | Native restore và nhập Pchanger chỉ profile; Full nhập chưa replay | Khớp lựa chọn, metadata/ngày/lượt restore, kiểu dữ liệu, readback/boot, lỗi và rollback; thử restore thật từng kiểu |
| Bảng backup và menu | FXML/controller + RestoreFlow | Bảng Qt riêng | Tìm/lọc/đổi tên/đếm lượt/xóa/mở thư mục/chọn restore đúng ngữ cảnh; thử nút và menu |
| Wi-Fi chung/riêng | DeviceWifiUi, DeviceWifi, AdbWifiConnection | Chưa có đầy đủ tính năng tương đương | Port cấu hình chung, từng máy, dùng lại mặc định, kết nối/thử lại sau boot/đổi serial, mở Android Settings |
| Wi-Fi portable | WifiProfileStore (AES-GCM, portable.key) | Chưa có kho tương đương | Lưu/đọc/migrate/backup file; mang cả thư mục qua PC khác; không gắn DPAPI CurrentUser; không ghi mật khẩu vào log |
| Nhận dạng sau đổi serial | DeviceApi, LiveDeviceLookup, RecoveryIdentity | USB handover có xác minh | So key cố định và serial hiện tại trên nhiều thiết bị; cấm chọn nhầm điện thoại khi có nhiều ADB |
| View Phone và bố cục viewer | Vysor/scrcpy + chỉnh view | Có scrcpy | Khớp mở/đóng/nhiều máy/kích thước/auto-view và phối hợp worker |
| APK và Auto Install | Controller + thư mục apk | Có cài APK/split/workflow | So chọn file, thư mục mặc định, thứ tự sau boot, lỗi/cancel và không cài khi tắt |
| Gói/bộ cài EXP1 và chẩn đoán | Launcher, tools/device-info | Đã tích hợp bộ cài; collector riêng | Đối chiếu launcher, dependency, báo cáo API, lỗi TWRP/Android, log và gói portable sạch |

## Bằng chứng HChanger đã thu trong lần chuẩn bị

Thư mục riêng: `s9tool/s9tool/Acceptance/ClearBackup-20261018T132908Z`.

1. Profile, Data TWRP và bộ nhớ trong đã sao lưu về PC. Archive Data đã được kiểm tra; TWRP Data không bao gồm media nên có bản sao media riêng.
2. Chuỗi cấp quyền cũ chạy đạt trên fixture riêng trong TWRP; không đủ bằng chứng kết luận lỗi cũ luôn do định dạng số quyền.
3. Trạng thái đọc được sau lần lỗi: hash và SELinux khớp, thư mục 1000:2000/2750, file adb_keys root:root/777. Máy đã boot sau lỗi nên không coi trạng thái này là chứng minh nguyên nhân tại thời điểm lỗi cũ.
4. Bài Format Data HChanger chạy lại có backup: format, mount, stage key, label, verify owner/mode/label/hash và sync đều đạt; không đổi profile.
5. PC đã tự nối lại ADB sau reboot bằng public key xuất từ private key cục bộ; không cần bấm cho phép USB trong lượt boot đó.
6. Android vào Setup Wizard; điều kiện Home cũ hết thời gian. Bản sửa đang có phân biệt trạng thái Android-ready/setup-wizard, không tự khẳng định đã hoàn tất thiết lập.
7. Đã cài và mở fixture `vn.local.hchanger.acceptance`, không đăng nhập tài khoản. Chưa chạy đủ Clear/Backup/Restore hai bên.

## Thứ tự triển khai và test

1. Chốt inventory toàn bộ cửa sổ/menu/control, chức năng tạo động và điều kiện enable/disable của đúng JAR Extended.
2. Port UI kèm bảng ánh xạ control → handler → backend → bài test, không chỉ đổi màu giao diện.
3. Hoàn thiện tự cấp quyền ADB trên PC mới, FinishSetup và nhận dạng nhiều máy; kiểm trên máy đang cắm trước các lượt dữ liệu.
4. Port ba lựa chọn Backup và Restore tương ứng; chứng minh phục hồi fixture trước khi thử các chế độ Clear.
5. Chạy ma trận bốn Clear × các Backup phù hợp, thêm lỗi/mất USB/đổi serial/rollback/queue/cancel; ghi rõ kết quả từng ô.
6. Port Wi-Fi/Extended/viewer/APK/collector; kiểm luồng được ủy quyền và dữ liệu mẫu. Tách “mã tương đương”, “test mô phỏng đạt”, “test một S9 đạt” và “PC thứ hai đạt”.
7. Full regression, build mới từ source đã kiểm, kiểm hash và mở EXE trên bản giải nén sạch. Chỉ kết luận tương đương cho những mục có bằng chứng; không gắn nhãn 100% cho phần còn chờ.

## Tài nguyên đối chiếu

- `REFERENCE-INVENTORY.json`: hash JAR và danh sách class khác biệt.
- `UI-CONTROLS.json`: control khai báo trong FXML.
- `EXTENDED-STRINGS.json`: chuỗi hằng của phần Extended; không có dữ liệu Wi-Fi người dùng.
- `bytecode/`: bytecode đọc bằng javap, không chạy controller/activation.
- `resources/`: FXML/CSS của bản tham chiếu.

Chưa tạo bản phát hành mới cho phạm vi clone Extended. Các bản EXE/ZIP dev10 và dev11 thử trước đó không được coi là đã có toàn bộ thay đổi trong source hiện tại.
