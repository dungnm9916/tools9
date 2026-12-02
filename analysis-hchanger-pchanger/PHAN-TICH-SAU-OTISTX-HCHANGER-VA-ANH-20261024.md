# OtisTX 1.1 + ROM EXP1 so với HChanger RC10: nguyên lý và điểm tương đồng

Ngày 24/10/2026. Phạm vi: phân tích tĩnh mã HChanger, bytecode chọn lọc OtisTX, script JAR/installer, manifest ROM, đối chiếu boot image và ảnh người dùng cung cấp. Không gọi ADB, không chạy Change/Backup/Restore hoặc nghiệm thu máy thật trong lượt này. Việc OtisTX đã được mở trước đó chỉ xác nhận UI có hiển thị.

Bằng chứng và hash chi tiết nằm trong `DOI-CHIEU-OTISTX-HCHANGER-20261024.md` cùng các tệp trích tĩnh cạnh báo cáo. Không dịch ngược đầy đủ toàn bộ DEX/native của ROM hay mọi lớp JAR; các phần chưa kiểm chứng được ghi riêng.

## 1. Kết luận

OtisTX là một bộ desktop + ROM phối hợp: desktop chuẩn bị và ghi hồ sơ; ROM chứa framework/native đã sửa để cung cấp thông tin theo hồ sơ tại một số đường đọc. HChanger là bộ điều phối triển khai riêng, dùng chung nhiều hợp đồng/profile của họ Pchanger Extended, cộng engine Java/NIO riêng cho CPU/SIM. Không thể chỉ so hai giao diện để kết luận giống nhau về hiệu lực.

Điểm đánh giá tĩnh cho HChanger so với OtisTX: **6,45/10, làm tròn 6,5/10** theo trọng số mục 8. Đây là nhận định có cấu trúc của người phân tích, không phải phần trăm test pass, tỷ lệ mã giống nhau, hay xác suất ứng dụng chấp nhận máy.

Mức tương thích trực tiếp HChanger RC10 với đúng ROM OtisTX đang cung cấp còn có điểm chặn đã xác định: services.jar mới và metadata Elixir bị dọn sau Change. Không thể coi hai bộ hoán đổi tự do.

## 2. Ba sản phẩm cần tách rõ

| Thành phần | Vai trò | Không thể suy từ đó |
|---|---|---|
| Desktop OtisTX | UI JavaFX, chọn máy/hồ sơ, điều khiển ADB, recovery, backup và công việc sau boot | Máy đã mang phần cứng của model được chọn |
| ROM OtisTX | Android 12.1/API32 Elixir EXP1 starlte, overlay framework/native, boot/recovery và branding | Mọi API/syscall/shell/HAL đều đã giả lập |
| HChanger RC10 | UI Qt, job queue, hồ sơ, giao dịch/snapshot, backup/import, runtime update và công việc sau boot | Tương thích mọi phiên bản ROM OtisTX hoặc đúng từng byte như backend gốc |

## 3. Nguyên lý hoạt động của OtisTX desktop

### 3.1. Khởi động

`Mo-OtisTX-changer.cmd` gọi `Start-OtisTX-changer.ps1`; launcher chọn Java đóng gói, đặt root/working directory, nạp JAR cùng thư viện ở `data/lib`, khởi động `OriginalLauncher` và chuyển stdout/stderr/JVM crash log sang thư mục log.

Các lớp controller/UI nền Pchanger vẫn có; OtisTX thay branding/CSS và sửa nhiều lớp, thêm worker/helper. Chỉ có lớp async chưa chứng minh mọi thao tác nặng đều rời UI thread. Tình huống cửa sổ nằm ngoài màn hình trước đó là vấn đề vị trí cửa sổ; không chứng minh lỗi ADB hay engine.

### 3.2. Random và chuẩn bị profile

UI cung cấp Brand/Model/Country/SIM, tùy chọn clear/backup và nhóm Extended. Backend giữ các lớp model/generator cũ và PreparedProfile/AutoChange. Profile chứa các nhóm bật/tắt và giá trị để ROM tiêu thụ.

HChanger có schema/validate, preview được cố định và hash của kế hoạch; native bridge/generator và một số công thức đã đối chiếu ở các bản trước. Không có bằng chứng toàn bộ chuỗi RNG, toàn bộ catalog server và mọi giá trị mặc định của OtisTX trùng HChanger. Một model trong danh sách là dữ liệu tham chiếu, không phải bằng chứng firmware model đó đã có trên S9.

### 3.3. Change

Từ bytecode và script đã đọc, có các giai đoạn: chuẩn bị hồ sơ → kiểm ROM trước ghi → làm việc trong TWRP → snapshot/giao dịch → ghi profile và Build/identity → kiểm readback/metadata → commit → Android/post-boot.

Hai bản `PchangerExtra.properties` là primary/protected; script kiểm schema, stage `.new`, kiểm SHA-256, chủ sở hữu/quyền/SELinux, rồi rename và readback. Khi ghi profile thất bại có rollback về bản trước trong phạm vi profile.

`RecoveryTransaction` mở rộng phạm vi snapshot/commit cho nhiều property file, identity và migration wallpaper. Có marker pending/applied.sha/commit. Việc có rollback không thể khôi phục dữ liệu người dùng đã Format Data; đây là hai loại tác động khác nhau.

Script thực tế kiểm API32, recovery starlte, nguồn mount SYSTEM và các hash framework/native. OtisTX chấp nhận hai phiên bản services.jar đã ghim. Không phải chỉ kiểm tên model.

### 3.4. Clear và việc sau boot

Clear app, clear dữ liệu rộng và Format Data cần tách thành từng tác vụ có phạm vi. Một nhánh format không được suy là tương đương một nhánh clear app. FinishSetup/workflow có thể cần hoàn tất setup, ngôn ngữ, múi giờ, cài ứng dụng và View.

HChanger thực hiện job bằng Service, ghi checkpoint từng stage, kiểm engine trước Change, tạo bản sao trước đổi nếu chọn backup-change và ghi cảnh báo riêng khi bước sau boot thất bại. `api_verification=not-requested` được dùng khi không yêu cầu probe; hoàn tất Change không được diễn giải là mọi API đã đo thành công.

### 3.5. Backup/Restore

OtisTX kế thừa cấu trúc App/Gmail/Full và có sửa RestoreFlow/BackupOutput. Full Data đặc biệt xử lý cảnh báo mount preload nhưng vẫn đòi marker kết thúc và kết quả lệnh, không bỏ mọi lỗi.

HChanger có session manifest, `note/file/full`, profile snapshot, archive dữ liệu theo phạm vi, TWRP Data, kiểm checksum/nội dung và journal khôi phục. Backup người dùng và snapshot kỹ thuật được phân biệt. Restore có cơ chế giữ telephony đích, kiểm dữ liệu và trạng thái tiếp tục.

Khác định dạng nội bộ hoặc số bước không tự chứng minh khác kết quả, nhưng cũng không đủ chứng minh tương đương. Cần fixture hai chiều, bao gồm UID/SELinux/account, archive split, thiếu dung lượng, mất USB và lỗi trước/sau clear. Các fixture runtime liên tool chưa có trong bộ bằng chứng này.

## 4. ROM tác động vào lớp nào?

### 4.1. Cài ROM

Updater trong ZIP chạy base block OTA rồi ghi overlay theo manifest đường dẫn/quyền/SELinux, xử lý recovery riêng, kiểm checksum và theo dõi stage. Installer trên PC có preflight/resume, kiểm đúng máy, chuyển TWRP, quản lý cài sạch và kiểm trạng thái Home/visual sau boot.

Điều này khác Change: cài ROM có thể ghi SYSTEM/VENDOR/BOOT/RECOVERY; Change chủ yếu chỉnh profile/thuộc tính và trạng thái dữ liệu. Không nên mô tả việc cài engine hay thay model là flash kernel.

### 4.2. Các lớp thay đổi

| Lớp | Bằng chứng trong bộ | Giới hạn |
|---|---|---|
| Properties/Build | Các build.prop system/system_ext/vendor; profile/identity | Đổi chuỗi không thay SoC hay HAL thật |
| Framework | framework.jar, services.jar, telephony-common.jar, Wi-Fi framework | Phải kiểm đúng API/call path, không suy toàn bộ binder/native |
| Native runtime | libandroid_runtime, libpchanger_rt/JNI 32/64-bit; overlay Bionic/linker | Có binary trong overlay chưa chứng minh mọi syscall/read được can thiệp |
| Java/libcore | Collector mô tả kernel/uptime và CPU Java; HChanger có NIO redirection cụ thể | Không đồng nghĩa process con chạy uname/cat bị thay |
| Driver/HAL/kernel | Boot và vendor nền S9; image boot trùng ROM tham chiếu | Không có bằng chứng biến driver/panel/camera/SoC thành model chọn |

Với GPU, có thể cung cấp chuỗi vendor/renderer/version theo profile qua đường runtime được vá. Điều đó không thay driver và extension/capability thực. Với RAM, giá trị danh nghĩa trong API không phải RAM vật lý. Với display, kích thước logic không phải thay panel. Với GPS, getter/probe kiểm soát không phải xác nhận tín hiệu định vị ngoài đời.

Đối với CPU, tài liệu collector OtisTX nói rõ `Runtime.availableProcessors`, CPU online và native không mặc nhiên đổi. `expected-build.json` ghi `cpuNativeViewChanged=false`. Đây là giới hạn được khai báo, không phải phép kiểm native mới của lượt này.

### 4.3. Engine riêng của HChanger

HChanger vá core-oj/framework bằng bộ nhị phân đã ghim, sinh các file `HChangerRuntime/cpuinfo`, possible/present, xung từng nhân và active.properties. `HChangerNio` chỉ chuyển hướng những đường đọc trong danh sách và UID ứng dụng; không chuyển hướng các chế độ ghi hay UID hệ thống theo điều kiện code.

Do đó ứng dụng Java được xử lý có thể thấy dữ liệu khác shell/root/system service/native. Đây là phạm vi thiết kế, không phải giả lập toàn máy. Service còn chặn profile có số nhân khác máy thật vì chưa mô phỏng đồng nhất topology/Runtime. Không thể giải quyết giới hạn này bằng đổi một chuỗi hoặc bỏ guard.

## 5. Tương thích OtisTX ROM với RC10: hai chốt cụ thể

1. OtisTX services.jar thực tế là `92518a...d721c`; HChanger ghim `50189e...64328`. Fallback nhận diện và preflight mount đều bị ảnh hưởng. Hash đầy đủ ở báo cáo đối chiếu trước.
2. OtisTX có commit dọn `org.elixir.*`/`ro.elixir.*`, còn HChanger dùng các key đó cho fallback nhận diện, Rom.mount và nhập backup. Sau Change có thể thiếu điều kiện, dù thư viện/framework vẫn còn.

RC10 mới mở rộng tên biến thể Elixir, chưa giải quyết hai khác biệt trên. Trạng thái hợp lý: **tương thích chưa đầy đủ**, không phải đã port 100% hay hỏng phần cứng.

## 6. Phân tích ảnh người dùng gửi

Ảnh đưa ra: getprop khoảng 7,5/10; xét kernel/proc/sysfs/process/HAL thì 4/10. Ví dụ trong ảnh khai báo Xiaomi/MediaTek nhưng phía dưới vẫn Samsung/Exynos/Samsung HAL/Mali.

### Đồng ý với điều gì?

- Một dump property không đại diện mọi cách quan sát thiết bị.
- Nếu mục tiêu là đồng nhất toàn bộ model/SoC trên mọi lớp, các bằng chứng Exynos còn tồn tại phải được tính đến.
- Phải phân biệt property mô tả với khóa chọn driver/HAL; đổi các khóa chọn phần cứng chỉ để giống model khác có thể phá tính đúng đắn của hệ thống.

### Cần chỉnh nhận định gì?

- Không có dump gốc/command-index/trace, nên chưa xác minh ví dụ là trạng thái của chính máy đang dùng OtisTX hay HChanger.
- Samsung HAL là hợp lý trên phần cứng Samsung. Nếu mục tiêu của ROM là hoạt động ổn định trên S9, giữ HAL đúng phần cứng có thể là yêu cầu đúng, không phải điểm trừ.
- Mali không độc quyền Samsung; chỉ chữ Mali không đủ chứng minh mâu thuẫn. Cần đúng renderer/driver/capability và tham chiếu model tương ứng.
- `/proc/cpuinfo` và sysfs được app Java đọc không nhất thiết bằng dữ liệu process `cat` hoặc native đọc. Cần ghi người đọc, UID, cách gọi và thời điểm.
- Nhãn property Xiaomi/MediaTek khác kernel S9 cho thấy bề mặt khác nhau nếu dump thật xác nhận; không tự xác định nguyên nhân chặn tài khoản hay giao dịch.

### Đánh giá các con số trong ảnh

7,5/10 và 4/10 có thể dùng như cảm nhận sơ bộ của tác giả, nhưng chưa là phép đo tái lập: thiếu tiêu chí, trọng số, số mẫu và cách xử lý mục chưa đo. Không thể chuyển hai số đó sang điểm OtisTX/HChanger chỉ bằng nhìn ảnh.

Vì vậy tôi đánh giá nhận xét định tính là hữu ích, còn hai điểm số là **chưa đủ bằng chứng để xác nhận**. Không tạo điểm consistency toàn hệ thống mới khi chưa có dữ liệu thực tế.

## 7. Cách đánh giá consistency đúng phạm vi

Tách ba câu hỏi:

1. **Tính đúng đắn hệ thống S9:** boot, radio, Wi-Fi, camera, audio, sensor/HAL có làm việc với phần cứng thật không? Không trừ điểm chỉ vì chúng vẫn thuộc Samsung.
2. **Tính nhất quán mô phỏng trong phạm vi công bố:** những API/file mà engine cam kết xử lý có khớp cùng profile, revision và thời điểm không?
3. **Mức giống thiết bị mục tiêu trên mọi lớp:** là tiêu chí rộng hơn nhiều; cần cả shell/native/driver/capability. Hai bộ chưa được chứng minh đạt tiêu chí này.

Một bộ ổn định trên S9 có thể có mức mô phỏng hạn chế; một dump property trông rất đồng nhất chưa chắc ROM ổn định. Hai tính chất không thay thế nhau.

Bảng ghi nhận đề xuất: requested value → file readback → API app thử → process shell → native app thử → physical reference. Các ô không đo ghi chưa xác minh, không tự tính như đã đạt hoặc như lỗi. Điểm pass chỉ có nghĩa trong mẫu/tiêu chí đã đo; không phải đánh giá khả năng giao dịch của app bên thứ ba.

## 8. Bảng điểm tương đồng tĩnh HChanger so với OtisTX

Rubric: 0 = chưa có tương đương quan sát được; 5 = cùng nhóm chức năng nhưng khác hợp đồng/thiếu bằng chứng; 8 = phần lớn hành vi dự kiến tương ứng, còn ngoại lệ; 10 = tương đương đã chứng minh trên phạm vi rõ ràng. Chấm điểm do phân tích, không chạy test mới. Chỉ xét phạm vi chức năng changer chung, không tính quản lý key/hết hạn và các tiện ích app riêng ngoài phạm vi.

| Hạng mục | Trọng số | Điểm /10 | Lý do |
|---|---:|---:|---|
| UI/UX và cấu trúc thao tác | 10% | 6 | Có Change/Backup, chọn máy và nhóm tương ứng; widget/layout, worker và dialog khác |
| Luồng Change/clear/post-boot | 20% | 8 | Cùng ý tưởng profile, recovery, snapshot, commit, reboot; chưa kiểm cùng mọi nhánh |
| Random/profile và dữ liệu model | 20% | 7 | Cùng nhóm dữ liệu/hợp đồng; chưa giống catalog server, RNG và mọi giá trị mặc định |
| Backup/Restore và liên thông | 15% | 6 | Có App/Gmail/Full và note/file/full; còn khác xử lý và thiếu fixture liên tool |
| Runtime/framework và phạm vi giả lập | 10% | 7 | Chung nền Extended, thêm engine riêng; CPU/native/topology chưa đồng nhất |
| Log/journal/báo cáo | 10% | 7 | Cả hai có chẩn đoán/giao dịch; cách trình bày và bằng chứng API khác |
| Tương thích chính ROM OtisTX mới | 10% | 3 | Có hai điểm chặn cụ thể; chưa chấp nhận services/metadata mới xuyên luồng |
| Installer và bộ đóng gói ROM | 5% | 5 | Cùng họ EXP1, nhưng adapter/manifest và phát hành không phải cùng bộ |

Tổng = (6×10 + 8×20 + 7×20 + 6×15 + 7×10 + 7×10 + 3×10 + 5×5) / 100 = **6,45/10**.

Điểm cao ở một hạng mục không chứng nhận chất lượng, tốc độ, độ an toàn hoặc khả năng đặt hàng. Điểm thấp ở tương thích binary không có nghĩa mọi nhóm chức năng đều thiếu. Vì phân tích chọn lọc và chưa nghiệm thu nên nên hiểu tổng là xấp xỉ **6–7/10**, không phải độ chính xác hai chữ số thập phân.

Không chấm điểm consistency runtime cho riêng OtisTX hay HChanger: chưa có bộ đo chung. Không chấm mức an toàn bản vá bảo mật services chỉ bằng manifest/README.

## 9. Việc nên làm trước khi tuyên bố tương đương

1. Sửa hợp đồng nhận diện và preflight ROM theo bộ thành phần/ABI đã xác minh, không bỏ kiểm tra để ép chạy.
2. Kiểm backup/import độc lập với metadata hiển thị có thể mất; đối chiếu các nhánh lỗi/resume bằng fixture chung.
3. Chuẩn hóa trạng thái hoàn tất: đã ghi profile, đã boot, post-boot đạt, API đã đo và API chưa đo phải tách riêng.
4. Lập coverage theo đường đọc để công bố đúng phạm vi engine, giữ đúng driver/HAL cho phần cứng S9.
5. Nghiệm thu chức năng bằng app thử và dữ liệu mẫu được phép; dùng cùng ROM/bản engine và ghi rõ revision.

Đây là kế hoạch tương thích và QA. Không tự port cơ chế thay đổi policy bảo mật hoặc đề xuất cách né hệ thống kiểm tra của ứng dụng khác. Không sửa sản phẩm trong lượt phân tích này.
