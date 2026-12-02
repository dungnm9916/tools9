# HChanger và Pchanger 4.4 — kiểm toán mã ngày 15/10/2026

> Báo cáo này là mốc trước khi sửa source. Tiến độ triển khai sau kiểm toán nằm trong
> [PORTING-v040.md](../s9tool/s9tool/docs/PORTING-v040.md); các bằng chứng kiểm toán
> bên dưới vẫn giữ nguyên theo hash source tại thời điểm kiểm tra.

HChanger hiện **chưa clone 1:1 chức năng hoặc logic Pchanger 4.4**. Phần đã có là desktop điều khiển S9, Random theo profile, Change qua recovery, một tập trường Build/Extended, backup/restore và bộ cài EXP1. Khoảng cách lớn nhất là bộ định danh gốc, phạm vi Build/vendor, Country, các nhánh Clear và chuỗi xử lý sau boot.

Không dùng một tỷ lệ phần trăm chung: số ô giao diện, số khóa cấu hình, số matcher và số đường API không phải cùng đơn vị. UI và quản lý key/hết hạn được loại khỏi tiêu chí theo yêu cầu người dùng.

## 1. Đối tượng và mức chứng cứ

- Pchanger: JAR 4.4 gốc tại thư mục người dùng cung cấp; SHA-256 `44aaf6b3ec44b624482268ac3dca45437132d120c9b906dca5104aa76b2b769f`. Đã tính lại và khớp contract trích bytecode.
- HChanger: source `s9tool/s9tool/src/s9tool`, version khai báo 0.3.2. Hash từng file Python được lưu trong `AUDIT-CURRENT-20261015.json`.
- Portable 0.3.2 được đóng gói trước hai sửa đổi source về lọc catalog và CPU radix. Không mặc định mọi kết luận về source đã có trong EXE đang phát hành.
- Đối chiếu này đọc source, bytecode đã giải chuỗi, contract và bằng chứng đã lưu. **Không gọi ADB hoặc thao tác điện thoại trong lượt kiểm toán này.**
- Phân biệt: “mã gửi lệnh” / “file được ghi” / “hook đọc được” / “app quan sát được” / “đạt trên máy thật”. Một mức không tự chứng minh mức kế tiếp.
- Chưa có chạy A/B với Pchanger gốc. Những hàm native trả đường dẫn/mã hóa vẫn cần xác minh độc lập; việc thấy tên AES/GCM trong thư viện phụ thuộc không đủ xác nhận toàn bộ codec, key hoặc định dạng.

## 2. Hai kiến trúc hiện khác nhau

Pchanger 4.4: JavaFX → bộ thông tin `j` được tạo từ model/country/carrier và các bộ sinh → `X.run()` → TWRP → reset Utils/thư mục native → các file định danh qua `CryptoUtils.e()` và file kernel/uptime → sửa system/vendor build.prop → cookie/Clear theo tùy chọn → boot/tìm lại serial → thiết lập Android/Google/cài APK/view.

HChanger: PySide6 → JSON profile → `Service.execute()` validate/CPU guard → probe trước hai mẫu → backup app nếu chọn → TWRP → kiểm hash bảy thành phần ROM → snapshot năm target → ghi Extra/Identity/build.prop → readback hash/SELinux → boot/Home → probe sau hai mẫu → comparison.

HChanger vẫn cần ROM EXP1/Extended có hook đọc các file của nó. Viết lại desktop bằng Python không thay thế engine Android. Cùng mục tiêu “đổi info” nhưng hai đường lưu trữ và tập dữ liệu hiện không tương đương.

HChanger có thêm snapshot, kiểm tính toàn vẹn và checkpoint riêng. Đây là khả năng hữu ích của HChanger; không bù cho những trường Pchanger chưa được port.

## 3. Ma trận chức năng

| Nhóm | Pchanger 4.4 theo mã | HChanger source hiện tại | Kết luận |
|---|---|---|---|
| Kết nối | ddmlib, đổi recovery/system, tìm lại máy theo serial mới | USB serial cố định; S9 Exynos starlte; khóa theo serial và hàng đợi tuần tự | Cùng mục tiêu; khác cơ chế nhận lại máy |
| Random model | Dữ liệu model và bộ sinh thông tin `j` | Chọn profile có Build đầy đủ; CPU đang bật chỉ nhận 8 nhân | Một phần |
| Random Info → Change | Dùng bộ `j` đã tạo; thiếu Random thì dừng | Có thể ghi profile mở sẵn; bật các ô Random sẽ sinh lại khi enqueue | Khác logic |
| Build | 38 matcher chung, 15 vendor, 39 matcher khác nhau trên năm file | Sáu trường có writer Build; hai file system | Thiếu lớn |
| Định danh | 22 tên file Utils, bốn đường native, `/system/etc/serial` | Ba file properties và hai build.prop trong allowlist | Chưa clone giao thức gốc |
| Country | Locale/lang/timezone, tọa độ và quan hệ carrier | Tám preset; đổi GPS, chọn/lọc carrier | Một phần |
| SIM | Operator, country, IMSI/ICCID/số điện thoại và các giá trị khác | Chỉ operator name/numeric trong identity | Thiếu lớn |
| Location | Nhánh bật/tắt và nguồn tọa độ gắn country/vị trí | GPS profile; menu Location mở phần nâng cao | Có chức năng tọa độ; chưa cùng thao tác/logic |
| Clear App | Package wipe và reset dữ liệu hệ thống, dọn chung | None, vô hiệu hóa | Chưa có |
| Clear Gmail/Uninstall | Dữ liệu Google, tài khoản, package list và dọn chung | Chưa có action backend tương ứng | Chưa có |
| Format Data trong Change | Nhánh riêng gọi TWRP format và tái cấp ADB | Không có trong Change | Chưa có; không đồng nhất với cài ROM sạch |
| Cookie Shopee/TikTok | Có luồng trích cookie trước nhánh Clear | Không có luồng xuất cookie tương đương | Chưa có; backup app là chức năng khác |
| Backup & Change | Có luồng riêng trong controller | Backup app tùy chọn rồi snapshot/đổi profile | Cùng tên/mục tiêu; chưa chứng minh định dạng hoặc toàn bộ thứ tự tương đương |
| Restore | Backup theo cách Pchanger | Manifest/hash, profile/app/partition và Undo riêng | Triển khai riêng; chưa có importer backup Pchanger |
| Sau boot | Wi-Fi/data, sáng màn, xoay, điều hướng, DND, dữ liệu nền | Xác nhận boot/Home và mở mirror tùy chọn | Thiếu bước |
| Tắt Google | Gỡ cho user 0 / install-existing theo checkbox | Checkbox vô hiệu hóa | Chưa có |
| Auto Install APK | Nhánh tự cài liên quan lựa chọn/Clear | Chỉ cài APK thủ công; hỗ trợ base/split từ backup | Chưa có pipeline tương đương |
| View/Always View | Có view và cấu hình liên quan | scrcpy theo serial; mở lại sau job đạt | Đã có phần chính; chưa tương đương cấu hình View |
| Bộ cài EXP1 | Script/batch ngoài Pchanger desktop | Adapter gọi logic Install-EXP1.ps1, khóa bundle/serial và Validate | Đã tích hợp riêng; không chứng minh Change đã clone |
| Update/API hỗ trợ | Có mục/đường dịch vụ trong ứng dụng; chưa kiểm hết giao thức | Update/API vô hiệu hóa | Chưa tương đương; cần xác định phạm vi dịch vụ cục bộ |

## 4. Các trường được đổi

### Build và hệ thống

HChanger schema nhận tám tên: `brand`, `manufacturer`, `model`, `product`, `device`, `fingerprint`, `board`, `hardware`. Writer thực sự hỗ trợ sáu tên đầu; `board`/`hardware` ném lỗi. Các tên `ro.product.*` cơ bản được thêm nếu thiếu, và các dòng system/system_ext tương ứng được cập nhật. Fingerprint chỉ ghi `ro.build.fingerprint`, không quét mọi fingerprint của partition.

Pchanger không dùng allowlist sáu tên đó. Nó tìm substring trên từng dòng với 38 điều kiện chung, cộng nhánh vendor 15 điều kiện. Vì có matcher trùng, tổng là **39 chuỗi khớp khác nhau**, không phải 53 trường độc lập. Một matcher có thể tác động nhiều property; hiệu lực phụ thuộc property thực sự tồn tại.

Những nhóm Pchanger có mà H chưa có writer tương đương:

- Ngày build/UTC, build ID, incremental, release, description, tags/type/user/host/flavor/PDA.
- Locale/lang/timezone; baseband/bootloader/serialno2; DID/AP serial.
- Wi-Fi MAC/name/BSSID; WebView/UA; vbmeta digest; secure/debuggable/treble và các bổ sung khóa riêng.
- Board/hardware/platform ở các file và với cách gán riêng của Pchanger.

Pchanger sửa năm file: system/build.prop, system_ext/etc/build.prop, vendor/build.prop, vendor/odm/etc/build.prop, vendor/vendor_dlkm/etc/build.prop. H chỉ sửa hai file đầu. Đặc biệt Pchanger gán `.hardware=` khác nhau giữa hàm chung và vendor: AP serial ở hàm chung, CPU/board ở vendor. Port cần ghi nhận khác biệt này; không tự chuẩn hóa rồi gọi là cùng logic.

Pchanger thay giá trị khi matcher khớp, đa số không thêm khóa thiếu. H thêm base ro.product khi thiếu. Hai cách vì vậy có thể cho kết quả khác cả khi cùng model. Bảng từng matcher nằm trong `FIELD-MATRIX-20261015.md`.

### File định danh gốc

| Trường/file Pchanger | HChanger hiện có | Mức tương đồng |
|---|---|---|
| `SerialNo` | Không có writer serial ngẫu nhiên | Chưa có |
| `GLVendor`, `GLRender`, `GLVersion` | identity gpu.vendor/renderer/version | Có cùng loại giá trị; khác giao thức lưu và cần hook Extended |
| `lat`, `lon`, `realtime` | extended GPS và kernel uptime cấu hình riêng | Không coi realtime gốc và uptime Extended là cùng nghĩa nếu chưa xác minh |
| `model` | identity.model và Build.model | Có cùng loại giá trị; khác giao thức |
| `wifiName`, `BSSID`, `wifiMac` | Không có writer trong schema | Chưa có |
| `salt` | Không có | Chưa có |
| `IMEI`, `Meid` | Không có | Chưa có |
| `SimOperator`, `SimOperatorName` | operator.numeric/name | Một phần |
| `CountryCode`, `SimSerial`, `SubscriberId`, `IccSerialNumber` | Không có | Chưa có |
| `PhoneNumber`, `PhoneNumberMsisdn` | Không có | Chưa có |
| Bốn file kernel/uptime đường native trả về | Extended kernel.* | Có nhóm chức năng liên quan; chưa cùng path/format/logic |
| `/system/etc/serial` qua `CryptoUtils.g()` | Không có | Chưa có |

H schema identity còn nhận `platform` và `sensor.samsungMetadata`. Chấp nhận/ghi khóa không tự xác nhận mọi đường Android dùng khóa đó.

Không thấy Pchanger Change trực tiếp đặt `androidID`, GAID hoặc GSF ID. Có tên `androidID` trong class hằng nhưng chưa có write tương ứng trong `X.run()`. Nhánh Clear có xóa dữ liệu liên quan SSAID/Google; phải phân biệt reset với đặt giá trị ID cụ thể. HChanger không được quảng bá thiếu hoặc đã clone một writer Android ID mà Pchanger Chỉ Info chưa được chứng minh có.

### Những nhóm Extended HChanger đã triển khai

- Display: width/height/dpi.
- Memory: totalBytes và tham chiếu nguồn.
- CPU: coreCount, identities, maxFrequenciesKHz, cờ proc/frequency. Implementer/part dùng hex; variant/revision dùng thập phân. Source đã sửa validation radix; bytecode ROM xác nhận hai trường sau được parse thập phân.
- Kernel: release/version/builder/uptimeBaseMillis và releaseOnly.
- GPS: lat/lon/altitude/speed/bearing/accuracy và các accuracy phụ.
- Install: first/update time, min/max days, perPackage.
- Step: base/perSecond/shared.

Đây là các nhóm bổ sung của engine Extended, không phải bằng chứng Pchanger 4.4 gốc có cùng schema hoặc H đã thay mọi API/native tương ứng. GPU strings không đổi khả năng GPU; CPU profile không tạo thêm nhân vật lý; fake RAM không tăng RAM; ghi baseband/IMEI vào file không flash modem hoặc đổi EFS.

## 5. Logic Random và tính nhất quán

Đếm mới: 14 profile bundled, 12 qua `changeable()`; 1.135 profile import, **0** qua bộ lọc vì thiếu Build đầy đủ. Đây là số đủ điều kiện theo code, không phải số model đã nghiệm thu.

H Random lựa chọn nguyên profile, giữ quan hệ model/product, lọc CPU 8 nhân và carrier theo country. `profile.randomize()` chỉ tự sinh ngày cài/update khi bật, step base khi bật, revision UUID và createdMillis. Nó không tự sinh lại IMEI, serial, MAC, IMSI, ICCID, UA, build ID/fingerprint như bộ thông tin Pchanger.

Khi các ô Random được bật, `gui.enqueue()` gọi `job_profile()` cho từng serial và có thể chọn profile khác preview. H có hiển thị tóm tắt profile thực trong xác nhận, nhưng hành vi vẫn khác Pchanger lưu bộ Random rồi dùng chính bộ đó khi Change. Nút Random theo thẻ máy cũng sửa editor dùng chung, chưa có kho preview riêng theo serial.

Seed của H không tái tạo đầy đủ toàn bộ JSON: UUID và thời gian hiện tại độc lập với RNG seed. Muốn tái hiện chính xác nên lưu trọn profile đã đóng băng; không chỉ lưu seed. Một số profile đang dùng fingerprint nền S9 dù model khác, nên invariant nội bộ đạt không đồng nghĩa hồ sơ OEM nhất quán.

## 6. Các vấn đề đã tái hiện offline

Script `audit_current_parity.py` chỉ dùng mock cho giao tiếp thiết bị. Kết quả năm tình huống được lưu trong JSON.

| Mã | Phát hiện | Ảnh hưởng/giới hạn |
|---|---|---|
| F01 | ro.system.build.fingerprint, ro.build.id, ro.product.vendor.model giữ giá trị cũ trong fixture khi đổi model/fingerprint | Minh chứng phạm vi writer hẹp; không phải clone Build |
| F02 | Schema nhận board; writer ghi hai Extra và Identity rồi mới từ chối board | Có gọi rollback; nên chặn capability trước reboot/ghi |
| F03 | Profile không Build/identity chỉ ghi hai Extra, không xóa/ghi lại Identity cũ | Có thể mang override cũ sang profile mới; hiệu lực phụ thuộc precedence ROM. Cần định nghĩa giữ/reset rõ ràng |
| F04 | Service nhận report complete với check unverified và component different | Gate không bắt buộc tất cả trường đạt; kiểm hash trước ghi ở Rom.mount vẫn tồn tại, không được hiểu là bỏ toàn bộ kiểm ROM |
| F05 | Cùng seed vẫn khác revision UUID | Sai kỳ vọng nếu coi seed tái hiện toàn bộ profile; không tự là lỗi chất lượng ngẫu nhiên |

Vấn đề thêm qua đọc mã: checkpoint `boot-home-verified` được ghi trước đo sau. Nếu đo sau sai, Service báo lỗi nhưng checkpoint đó vẫn được coi là giai đoạn kết thúc khi cho phép Change kế tiếp. Nên tách boot đạt, đo đạt, đo thiếu và đo sai.

Probe trong sản phẩm kiểm tập trường nhỏ hơn script QA độc lập: thiếu gate đầy đủ cho CPU identities/frequency, kernel version/builder/uptime, bước chân và các GPS accuracy. Không được dùng kết quả script QA mở rộng để nói các phép kiểm đó đã được đưa vào bản HChanger phát hành.

## 7. Kết quả kiểm tra và bằng chứng máy thật đã lưu

- Chạy mới 140/140 unittest đạt, gồm Qt offscreen; lệnh `python -B -m unittest discover -s tests -q`. Đầu ra chạy trong phiên: `Ran 140 tests in 8.508s; OK`. Các dòng phone reboot trong test là log fixture/mock, không phải gọi máy thật.
- Chạy mới 10.000 lượt Random: không lỗi, catalog đầu vào không bị mutate, model/country/carrier và điều kiện CPU theo code đạt. Kết quả trong `RANDOM-AUDIT-20261015.json`.
- Năm tình huống kiểm toán bổ sung đều tái hiện được. Bộ 140 test đạt không phủ hết những vấn đề đó.
- Phiên máy thật trước: năm model khác nhau có báo cáo, sau sửa oracle CPU không còn mismatch ở các check đã đo; vẫn có trường unverified. AC2001 được kiểm lại thành công một lượt trong phiên nối tiếp. Không phải 12 model hoàn tất, không phải kiểm A/B Pchanger.
- Phiên nối tiếp dừng khi chuyển sang TWRP ở case CPH2001. Không vào được writer của case đó; khôi phục cuối phiên không thực hiện được do mất USB. SUMMARY ghi restored=false. Bản snapshot gốc còn giữ; không có bằng chứng máy đã về cấu hình gốc sau lần dừng này.
- SIM lúc đo là ABSENT,ABSENT; chưa nghiệm thu các override với SIM đang hoạt động.

## 8. Phương án kỹ thuật và thứ tự hoàn thiện

### Lựa chọn kiến trúc

| Phương án | Ưu điểm | Điểm cần giải quyết |
|---|---|---|
| Tái lập writer legacy Pchanger 4.4 | Gần giao thức file gốc và thuận đối chiếu desktop | Phải xác minh codec native/path, hook gốc và serial đổi; chưa đủ dữ liệu để gọi tương thích hoàn chỉnh |
| Mở rộng engine Extended hiện có | Tận dụng snapshot/properties/probe và nền H hiện tại | Cần bổ sung từng trường thiếu và chứng minh kết quả tương đương; không thể chỉ đổi tên khóa |
| Lớp nghiệp vụ chung, backend theo capability ROM | Giữ cùng profile/logic người dùng, tách đường ghi legacy/Extended có kiểm soát | Cần contract và precedence rõ, tránh hai engine cùng override một giá trị |

Đề xuất phương án thứ ba, dùng Extended làm backend hiện hành, chỉ bật backend legacy khi codec và đường đọc đã được xác minh. Mục tiêu 1:1 nên là cùng đầu vào, trường đầu ra, điều kiện và thứ tự nghiệp vụ; không bắt buộc sao chép cách ghép shell dễ lỗi của Pchanger.

### P0 — sửa tính đúng trước khi bổ sung trường

1. Đóng băng profile theo serial sau Random; preview và Change dùng cùng profile/hash. Định nghĩa riêng thao tác Random lại.
2. Capability preflight cho tất cả trường trước probe/recovery/write. Giải quyết board/hardware và empty identity theo quy tắc explicit keep/reset.
3. Manifest giao dịch chung liên kết before, snapshot, app backup, profile đích, write, boot và after. Trạng thái đo thiếu không hiển thị như đã xác minh đầy đủ.
4. Đưa các check QA đã có vào gate sản phẩm theo từng trường/API, có chính sách unverified rõ ràng. Kiểm component hash trong báo cáo và kiểm trước ghi phải phân biệt đúng phạm vi.

Điều kiện hoàn tất: fixture A→B, bỏ override, lỗi giữa từng bước, mismatch sau boot và thiếu capability đều cho kết quả/checkpoint đúng, không cần máy để kiểm phần điều phối.

### P1 — hợp đồng dữ liệu và writer tương đương

1. Tạo bảng cho từng field: nguồn model/random, định dạng, quan hệ phụ thuộc, giá trị cố định, điều kiện, target, consumer Android và cách đo.
2. Bổ sung Build/vendor theo bảng 39 matcher; snapshot/restore phải mở rộng theo target thực. Dùng parser property có kiểm soát, so kết quả với oracle Pchanger thay vì chép echo/contains thiếu kiểm chứng.
3. Hoàn thiện generator và writer identity còn thiếu, locale/timezone/UA; lưu nguyên bộ giá trị dùng cho mỗi lần Change. Codec native chưa rõ phải là capability chưa hỗ trợ, không ghi giả định.
4. Kiểm ROM precedence giữa Extra, Identity, legacy Utils và property hệ thống; thêm fixture chứng minh reset profile không giữ dữ liệu cũ ngoài ý muốn.

Điều kiện hoàn tất offline: golden fixtures cho từng field/nhánh, có nguồn bytecode và sai khác được giải thích; file output/readback/rollback đúng. Điều kiện trên máy: app probe Java/native, ARM32/64 và các bề mặt API đã khai báo cùng thấy kết quả mong đợi.

### P2 — hoàn thiện luồng chức năng

1. Country/location đầy đủ; Google toggle, cài APK sau Change, thiết lập sau boot theo tùy chọn rõ.
2. Clear/App/Gmail/Uninstall và Format Data thành các kế hoạch tác vụ riêng. Tái lập đúng phạm vi nếu yêu cầu tương thích; không gộp mode Chỉ Info với dọn dữ liệu. Pchanger Clear App có phạm vi rộng hơn tên gọi: chạm system/SSAID và có dọn sdcard.
3. Backup/restore tương thích: kiểm format gốc, importer nếu khả thi; không gọi backup app của H là đã thay thế cookie export Pchanger.
4. Catalog: bổ sung Build có nguồn cho profile import; tách profile tham khảo và profile được phép ghi. Hiện 1.135 hồ sơ chưa dùng được không phải kho Random hoàn chỉnh.

### P3 — nghiệm thu khi có S9

Khôi phục/kiểm snapshot gốc trước, sau đó đo cùng profile và cùng ROM. Bao gồm SIM có/không có, chuyển profile A→B→reset, reboot lặp, mất USB, multi-device, app thường/Java/native, UID và restore. Nếu Pchanger vẫn không chạy được, chỉ kết luận tương đương theo contract và từng phép đo; chưa kết luận A/B hoàn chỉnh.

Yêu cầu boot không rung/không âm thanh trước đó vẫn chưa triển khai; cần tách âm Android, recovery và rung bootloader/kernel rồi xác định phần điều khiển được. Không coi tắt âm sau Home là đã làm boot yên lặng.

## 9. Nguồn đối chiếu

- H: `src/s9tool/profile.py`, `selection.py`, `catalog.py`, `rom.py`, `service.py`, `probe.py`, `gui.py`, `gui_design.py`, `queue.py`, `installer.py`.
- P: `jar-analysis/decoded/078_com.package.X.txt` (Change), `021_com.package.Ha.txt` (ADB/Build/Clear), `048_com.package.j.txt` (generator), `073_com.package.y.txt` (hàng thiết bị), `023_com.package.da.txt` (cookie), `069_com.example.fxproject.CryptoUtils.txt` (native declarations).
- Contract: `jar-analysis/truong-va-lenh-chinh-xac.json`; 38 main/15 vendor matcher, direct_files, native_path_writes, commands.
- Bằng chứng kiểm toán mới: `AUDIT-CURRENT-20261015.json`, `FIELD-MATRIX-20261015.md`, `RANDOM-AUDIT-20261015.json`, script `audit_current_parity.py`.
- Máy thật trước đó: `Acceptance/random-change-20261015-090248/FINAL-RESULT.json` và `Acceptance/random-change-retest-20261015-094313/SUMMARY.json` trong project HChanger. Không sửa các log lịch sử để làm đẹp kết quả.

Lượt này chỉ thêm tài liệu/script kiểm toán, chưa sửa hành vi sản phẩm hoặc đóng gói EXE mới.
