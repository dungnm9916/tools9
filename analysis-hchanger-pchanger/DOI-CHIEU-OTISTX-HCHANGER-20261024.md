# Phân tích OtisTX changer 1.1, ROM EXP1, Pchanger và HChanger

Ngày: 24/10/2026. Phân tích tĩnh tại workspace; không mở ứng dụng, không gọi ADB, không cài APK, không flash, không thay mã hay đóng gói lại sản phẩm. Các script trong bundle chỉ được đọc, không thực thi. `javap` của JDK đã có trong workspace chỉ dùng đọc bytecode.

## 1. Đối tượng và mức bằng chứng

- Báo cáo đầu vào: `C:/Users/dungl/Downloads/REPORT.md`, phân tích Shopee 3.61.28, không phải báo cáo kiểm thử OtisTX.
- OtisTX: `OtisTX-changer-1.1`, launcher + Java runtime + JAR ứng dụng + ADB/View + bộ cài ROM + bộ thu thập thông tin + ứng dụng đi kèm.
- Pchanger Extended: `Pchanger-4.4-Extended/Pchanger-4.4-Extended.jar`.
- ROM tham chiếu: `[12]-BoCaiRomPchanger-Elixir-EXP1-[S9]/[12]-BoCaiRomPchanger-Elixir-EXP1-[S9]/BoCai/RomInstall/Pchanger.zip`.
- HChanger: mã nguồn `s9tool/s9tool`, gói RC10 và tài liệu phát hành. Đây là chương trình Python/PySide6 riêng, không phải chính JAR Pchanger đổi tên.
- Các tuyên bố chạy máy thật trong BUILD-REPORT là lịch sử do gói cung cấp; lượt phân tích này không tái nghiệm thu.

## 2. Kết quả quan trọng nhất: RC10 chưa tương thích toàn bộ ROM OtisTX mới

### 2.1. services.jar đã thay đổi

SHA-256 thực tế của services.jar trong ZIP OtisTX:

`92518a063045940ef1d6ae375e371578617ea602f241a19dd234da35013d721c`

HChanger `rom.HASHES` vẫn ghim:

`50189effb34bdb24200b79e5782967c1b3e9b407c653fb53e66118ec59864328`

`device_identity.rom_identity_hashes()` dùng hash này cho nhận diện dự phòng; `Rom.mount()` cũng dùng để kiểm tra trước ghi. `runtime_patch.accepted_hashes()` chỉ mở rộng hai target core-oj/framework, không mở rộng services.jar.

Vì vậy có hai điểm có thể bị chặn: nhận diện khi không có bootloader/device tree gốc, và kiểm tra ROM trong TWRP ngay cả khi nhận diện S9 đã thành công. RC10 mở rộng tên họ ROM chưa giải quyết thay đổi binary này.

Script `pchanger-extra/apply-profile.sh` thực tế trong JAR OtisTX chấp nhận cả hai hash services trước/sau bản sửa. Không nên sửa HChanger bằng cách bỏ mọi kiểm tra hash; cần quản lý tập thành phần tương thích đã xác minh theo phiên bản.

### 2.2. HChanger còn phụ thuộc metadata mà OtisTX xóa

Bytecode `RecoveryTransaction` chứa bước commit xóa các thuộc tính `org.elixir.*` và `ro.elixir.*` trên system, system_ext, vendor và product; có snapshot/readback trong giao dịch.

HChanger vẫn:

- Dùng `org.elixir.version.display` để đi vào nhận diện ROM dự phòng.
- Bắt buộc `org.elixir.version=2.0` tại `Rom.mount()`.
- Kiểm tra `org.elixir.version` trong bộ nhập backup Pchanger.

Sau Change bằng OtisTX mới, các điều kiện này có thể không còn đạt. Đây là bất tương thích hợp đồng giữa hai công cụ, không chứng minh phần cứng không phải S9 hoặc ROM hỏng. Cần tách metadata hiển thị khỏi bằng chứng tương thích; không đề xuất thêm cơ chế che giấu thông tin để né kiểm tra ứng dụng khác.

## 3. OtisTX có phải chỉ đổi thương hiệu?

Không. Kết quả đọc ZIP JAR:

| Mục | OtisTX 1.1 | Pchanger Extended tham chiếu |
|---|---|---|
| SHA-256 JAR | `7096eaef9ee367568e49c7274113249a4b7aba042023d408be1ff6134cf584c9` | `590a226a63ddb206d12de44c9820d7fdcfddd490f6e58bba70bbb55130bb482e` |
| Mục trong JAR | 247 | 178 |

Có thay đổi ở controller/UI, Location, AutoChange, Wi-Fi, FinishSetup, nhận dạng, giao dịch recovery, Restore và script áp profile. Có thêm các lớp UiTasks, AsyncProfiles, BackupOutput, ViewProcess, SyntheticContacts, ProfileApplicationReport và các lớp luồng Shopee. Việc có lớp chưa chứng minh mọi nút/nhánh đã chạy đúng.

Launcher dùng `OriginalLauncher`, property `pchanger.root`, thư viện JNI và namespace cũ. Đây là dấu hiệu kiến trúc kế thừa Pchanger Extended; không phải chứng cứ về quyền sở hữu hay giấy phép. Chưa đánh giá quyền phân phối của các thành phần.

## 4. So sánh chức năng và kiến trúc

| Hạng mục | Pchanger Extended tham chiếu | OtisTX 1.1 kiểm tra tĩnh | HChanger RC10 |
|---|---|---|---|
| Công nghệ UI | Java/JavaFX, lớp gốc làm rối + extension | Giữ nền JavaFX, branding riêng, thêm worker/UI helper | Python/PySide6, triển khai riêng |
| Random/Change | Logic gốc + Extended profile | Kế thừa và sửa thêm giao dịch/metadata | Port theo hợp đồng, một số công thức đối chiếu; chưa chứng minh giống toàn bộ RNG JVM |
| Profile/GPU/SIM | Dựa vào ROM/framework/native tương ứng | Cùng tệp PchangerExtra/Identity, hash kiểm tra ROM | Cùng họ profile, thêm HChangerRuntime và bản vá riêng |
| Nhận diện ROM | Có kiểm tra trong luồng ghi | Script kiểm API32, S9 recovery và hash; nhận cả hai services | Tên biến thể được mở rộng nhưng thiếu hash services mới và còn phụ thuộc metadata Elixir |
| Full Data Backup | Luồng gốc + extension kiểm kết quả | Có BackupOutput xử lý riêng cảnh báo preload | TWRP Data, marker hoàn tất + kiểm archive; logic không đồng nhất từng nhánh |
| Restore App/Gmail/Full | Cấu trúc note/file/full gốc | Giữ backend và có thay đổi RestoreFlow | Bộ chuyển đổi/import-export riêng, fixture thật liên tool vẫn còn thiếu |
| APK/XAPK | Không suy từ bản gốc ra mọi định dạng | Có ApkDirectoryInstaller; chưa xác minh đầy đủ mọi biến thể XAPK/OBB | Có APK, split/XAPK và dữ liệu package có giới hạn; cần nghiệm thu liên tool |
| Wi-Fi | Extended có lưu cấu hình và kết nối | Có sửa các lớp Wi-Fi | Có lưu AES-GCM portable, JSON riêng; cùng envelope không đồng nghĩa nhập qua lại được |
| View | Cấu hình viewer/tiến trình | Thêm ViewProcess; ROM có sửa services theo README | scrcpy, tùy chọn đã giới hạn; không suy ra tương đương policy ROM |
| Log/báo cáo | Có chẩn đoán Extended | OtisTXLog, ProfileApplicationReport, collector | Menu Logs, snapshot/journal/probe; chưa cùng mô hình báo cáo từng dòng |
| Cài ROM | Bundle EXP1 riêng | Tích hợp ROM/recovery/branding, AutoInstall có resume kiểm điều kiện | Adapter tới installer EXP1 đã ghim, chưa mặc nhiên dùng được installer OtisTX |
| CPU/kernel | Giả lập ở những lớp được vá | Collector tự ghi CPU native chưa đổi | Java/NIO và runtime payload; native/topology chưa đồng nhất toàn bộ |
| Danh bạ/luồng app | Phải xét từng bản Extended | Có SyntheticContacts và lớp luồng Shopee; chưa chạy | Chưa thấy lớp tương đương trong lượt đối chiếu; không đánh dấu là yêu cầu tự động port |
| Catalog | Không có export server đầy đủ để chứng minh | Không thấy export đầy đủ trong data/info; chưa kiểm mọi nguồn nhúng/động | 1.135 profile tương thích và 1.135 reference; không phải 1.135 Build OEM/server đã xác thực |

Không quy đổi bảng này thành phần trăm tương đương: chưa có cùng bộ tiêu chí và kết quả runtime cho cả ba.

## 5. Backup Full Data và cảnh báo preload

Đã đọc bytecode `BackupOutput.verifiedOutput`. Nhánh đặc biệt chỉ dành cho lệnh backup Data; yêu cầu marker lệnh thành công và marker BACKUP COMPLETED. Sau đó bỏ dòng cảnh báo mount preload đúng mẫu khỏi dữ liệu dùng kiểm lỗi và chuyển qua RestoreFlow. Nhánh khác giữ cơ chế kiểm kết quả thông thường.

Điểm đúng về thiết kế: không coi mọi chữ Failed là backup Data thất bại; cũng không được bỏ toàn bộ lỗi mount. Chưa chạy fixture để kiểm regex trên mọi dạng output thực tế. README gọi đây là sửa B7 ngày 23/10; chưa có log runtime đi kèm để tái xác nhận.

HChanger kiểm marker mới và archive/dung lượng, không có đúng helper này. Khác cách triển khai không tự đồng nghĩa HChanger lỗi; cần dùng cùng fixture output để xác định khác hành vi. Restore vẫn cần kiểm UID/SELinux/tài khoản bằng mẫu thử không chứa dữ liệu cá nhân.

## 6. ROM OtisTX khác ROM tham chiếu ở đâu?

Hash toàn ZIP OtisTX đã tính và khớp manifest:

`22bbb022fa341e9412e04471467118823de6ba856a92c28c032e173ffbf840fa`

- ROM OtisTX có 72 mục, ROM Pchanger tham chiếu có 68 mục.
- `boot.img` trùng SHA-256 giữa hai ZIP: `4894ce9785c19ae3a3e40c6f06fb53bc7c6c821bd115507a529257ada47a9dcc`.
- system/vendor block payload và transfer list trùng CRC/kích thước trong ZIP. Đây chưa phải phép hash độc lập toàn bộ hai block payload, không dùng cách diễn đạt mạnh hơn bằng chứng.
- Có overlay framework/native/profile, recovery, bootanimation và wallpaper. `framework.jar` và libpchanger_rt 32/64-bit được tính hash trong overlay, khớp các giá trị Extended HChanger đang dùng; services.jar khác như mục 2.
- Updater thực hiện base OTA rồi overlay. Vì thế base system/vendor giống không có nghĩa hệ thống cuối sau cài giống hoàn toàn.
- BUILD-REPORT nói recovery kernel/DTB giữ nguyên và thay XML/ảnh; lượt này chưa giải nén boot/recovery để tự xác minh từng thành phần kernel/DTB. Chỉ xác minh boot image trùng với ROM tham chiếu, không so với firmware Samsung nguyên bản.
- Installer có thể ghi SYSTEM, VENDOR, BOOT, RECOVERY. Change profile không đồng nghĩa flash kernel.

README còn mô tả bản sửa policy hiển thị dành riêng cho Shopee trong services.jar. Chưa dịch ngược DEX services trong lượt này để chứng minh phạm vi policy. Đây là thay đổi bảo mật/riêng tư cần đánh giá riêng, không tự đưa vào HChanger hoặc coi là điều kiện sửa lỗi đặt hàng.

## 7. Đánh giá REPORT.md về Shopee

Báo cáo nói về XAPK Shopee 3.61.28, hash `c2d639a32f909d508b1729dce5bb5dde428871d265c058f7ad54802ab3529191`. Manifest bundle OtisTX khai báo đúng hash này cho XAPK đi kèm; lượt này chưa tính lại hash hay dịch ngược XAPK đó.

### Những điểm lập luận hợp lý

- Phân biệt Build/property, API Android, Java file, process con và native; không suy rằng đổi Build là mọi lớp đều thay đổi.
- Phân biệt imported symbol/chuỗi/lời gọi trong mã với nhánh thực sự chạy, giá trị đọc được và dữ liệu gửi lên máy chủ.
- Không tự suy camera, sensor, GPU extensions hoặc mọi property đều được dùng để chặn giao dịch.
- Không suy lỗi M01/D01 là do một trường kernel/CPU cụ thể.
- Chỉ rõ phạm vi 12 APK, 17 DEX, ARM native và giới hạn JS/dynamic/server.

### Những gì chưa kiểm chứng độc lập được

- Các đường nguồn trỏ tới `D:/Pchanger-4.4-Extended/tools/shopee-audit/...`, không phải bằng chứng đã hiện diện trong thư mục cung cấp.
- Các file AUDIT.json, shell-calls.csv, native-symbols.json, EVIDENCE-SHA256.json không có cạnh REPORT.md ở Downloads tại thời điểm kiểm tra.
- Chưa xác minh số lớp/method, 411 vị trí giải chuỗi, 49 shell callsites hay từng offset native bằng cách tái chạy phân tích.
- Không có trace runtime hay luồng request/response chứng minh nguyên nhân từ chối đơn hàng.

Do đó đây là báo cáo phân tích tĩnh có phân loại mức chắc chắn tốt, nhưng chưa là chứng nhận đầy đủ của APK hay kết luận nguyên nhân M01/D01. Không dùng làm danh sách sửa ROM để vượt cơ chế kiểm tra của Shopee.

## 8. Khoảng trống hệ thống mà báo cáo gợi ra

| Lớp đọc | Có thể xác nhận từ cấu trúc hiện tại | Chưa được chứng minh |
|---|---|---|
| Build/property/profile file | Tool có ghi và readback | Giá trị tất cả API trong mọi app |
| Java kernel/CPU/RAM | Có hook/probe cho một số đường | Process shell/native nhận cùng giá trị |
| GPU vendor/renderer/version | Có runtime/profile tương ứng | Thay driver hoặc capability phần cứng |
| Camera/sensor/storage | Có khai báo/collector hoặc cấu hình từng nhóm | Tất cả characteristic, sensor event hay dung lượng vật lý đổi |
| Tài khoản/giao dịch máy chủ | Không có server logic trong bộ này | Profile được chấp nhận hay hạn chế tài khoản được xóa |

App probe riêng không thay thế phép đo của ứng dụng khác. Không có cơ sở bảo đảm đặt hàng hoặc gọi một profile là thiết bị vật lý mới.

## 9. Thứ tự xử lý đề xuất

1. Quản lý phiên bản tương thích ROM theo manifest các thành phần đã xác minh; giải quyết hai điểm chặn ở mục 2 trên mọi luồng, không bỏ chốt kiểm tra ghi.
2. Tách nhận diện phần cứng/ABI khỏi tên ROM và metadata có thể thay đổi. Trường hợp thiếu bằng chứng cần báo nguồn thiếu rõ ràng, không mặc định yêu cầu Restore.
3. Kiểm tra hợp đồng backup/import sau khi metadata Elixir thay đổi. Dùng fixture App/Gmail/Full và lỗi preload/thiếu marker/lỗi ghi thật để đối chiếu hai backend.
4. Cải thiện chẩn đoán: tệp ghi đúng, Java API, native API và phần cứng thực phải có trạng thái riêng; thiếu phép đo ghi chưa xác minh.
5. Chỉ sau đó nghiệm thu USB handover, cài engine, Change nhiều lần, Backup/Restore và resume bằng app thử. Trước mắt chưa sửa tool/ROM hay chạy máy thật theo yêu cầu phân tích này.

Các tính năng tự động hóa app, xử lý FLAG_SECURE và thay đổi nhằm né kiểm tra tài khoản không thuộc các bước sửa tương thích đề xuất.

## 10. Bằng chứng cục bộ của lượt phân tích

- `otistx-static-inventory.txt`: hash JAR/ROM, mục JAR đổi/thêm, danh sách ROM và updater đọc tĩnh.
- `otistx-compatibility.txt`: đối chiếu boot/base payload, preflight OtisTX và kiểm kê catalog.
- `otistx-apply-profile.sh.txt`: script nhúng được trích nguyên văn để đọc, không thực thi.
- `otistx-bytecode.txt`: bytecode chọn lọc RecoveryIdentity, BackupOutput, RecoveryTransaction, PreparedProfile, ProfileApplicationReport, V.
- `otistx-ui-bytecode.txt`: bytecode chọn lọc UiTasks, ApkDirectoryInstaller, NoKeyMode.
- `otistx-change-constants.txt`: constant pool/bytecode Ha và RecoveryTransaction, có bằng chứng bước xử lý metadata.

Manifest toàn bộ OtisTX kê 684 tệp; thư mục thực tế có 685 tệp, có thể bao gồm chính manifest. Chưa hash toàn bộ 684 mục, chưa xác nhận chữ ký nguồn phát hành. Checksum tự đóng gói chỉ chứng minh nhất quán khi đã kiểm tra, không thay bằng chứng nguồn tin cậy hay nghiệm thu.
