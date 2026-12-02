# Đối chiếu Pchanger và HChanger — code hiện có ngày 15/10/2026

> Báo cáo hiện hành sau khi có JAR gốc và rà lại source: [DOI-CHIEU-HIEN-TAI-20261015.md](DOI-CHIEU-HIEN-TAI-20261015.md).
> Tài liệu bên dưới giữ lại khảo sát ban đầu; các đoạn thiếu JAR, số test và trạng thái nghiệm thu không đại diện kết quả mới nhất.

> Cập nhật sau báo cáo: người dùng đã cung cấp bộ Pchanger 4.4 gốc tại
> `[12]-Pchanger-S9-4.4/[12]-Pchanger-S9-4.4`. JAR SHA-256 đã tính lại:
> `44aaf6b3ec44b624482268ac3dca45437132d120c9b906dca5104aa76b2b769f`.
> Đây không phải JAR Extended mà source cũ tham chiếu. Các ghi chú “thiếu JAR”
> bên dưới mô tả thời điểm khảo sát ban đầu. Source HChanger hiện đã lên 0.3.2
> để tích hợp bộ cài ROM; xem `docs/INSTALLER-EXP1.md` trong project để biết thay đổi.

HChanger 0.3.1 đã có nền điều khiển thiết bị, giao dịch đổi cấu hình, backup/restore và báo cáo khá rõ ràng. Tuy nhiên, bản hiện tại còn thiếu một số luồng thao tác của Pchanger, thiếu dữ liệu model đủ điều kiện sử dụng, và chưa kiểm chứng hết những trường nó cho phép ghi. Ưu tiên hoàn thiện nên là độ đúng của kết quả và khả năng phục hồi giao dịch, sau đó mới bổ sung Clear/Uninstall, tự cài ứng dụng và tiện ích giao diện.

## Phạm vi và mức bằng chứng

- Source được đọc: `s9tool/s9tool`, phiên bản trong pyproject là 0.3.1; Git HEAD `a37c511`, working tree không có thay đổi được Git theo dõi tại thời điểm khảo sát.
- Pchanger desktop: có bản trích FXML/CSS trong build; **không có Pchanger-4.4-Extended.jar/controller gốc trong thư mục hiện có**. FXML chứng minh có giao diện/chức năng được dự kiến, không chứng minh controller thực hiện đầy đủ hay đúng.
- Pchanger phía Android: trực tiếp đọc payload ROM, bảng chuỗi/tham chiếu method DEX và tài liệu nằm trong ZIP. Đây là khảo sát tĩnh, chưa phải phân tích toàn bộ bytecode/native hoặc chạy thử Pchanger desktop.
- Đã tính lại SHA-256: 7/7 thành phần ROM được HChanger ghim trong `rom.HASHES` khớp payload bộ ROM đang có. Điều này xác nhận tương thích với tập hash hiện tại; không xác nhận toàn bộ ROM hay mọi hook hoạt động.
- Chạy mới: **87/87 kiểm thử backend đạt**. Có **38 test trong test_gui.py chưa chạy** vì Python hiện tại thiếu PySide6. Con số 125 đạt trong tài liệu là bằng chứng phiên trước, không phải kết quả chạy mới của lần này.
- Không gọi ADB, không reboot, không ghi điện thoại. Các lỗi bổ sung được tái hiện bằng Mock, tách khỏi 87 test sẵn có.

Các tệp kèm báo cáo: `evidence.json` chứa hash, danh sách tài nguyên giao diện và DEX; `offline-tests.txt` chứa kết quả kiểm thử mới; `reproductions.json` chứa các tình huống lỗi đã tái hiện; `reproduce_findings.py` là script mô phỏng độc lập.

## Kiến trúc quyết định phạm vi hoàn thiện

Pchanger cần được nhìn thành hai phần: ứng dụng desktop chọn thông tin/điều phối tác vụ, và ROM Android chứa các hook thay đổi giá trị được trả về cho ứng dụng. Extended là lớp bổ sung lên nền đó.

HChanger thay phần desktop bằng Python/PySide6 và writer riêng. Nó vẫn sử dụng **ROM có hook Pchanger/Extended**: ghi PchangerExtra.properties, PchangerIdentity.properties và build.prop để các hook trong ROM đọc. Vì vậy “không chạy JAR Pchanger” là đúng, còn “hoạt động độc lập hoàn toàn với nền Pchanger” thì chưa đúng.

Hệ quả: bổ sung một ô nhập hoặc một khóa JSON không tự tạo ra chức năng mới. Mỗi chức năng cần chuỗi bằng chứng: đầu vào hợp lệ → writer → hook ROM có hỗ trợ → dữ liệu quan sát từ app → kết quả ổn định → khôi phục được.

Trong DEX của framework đã thấy các tham chiếu như applyBuild, applyLocation, applyPackageInfo, applyMemoryInfo, gpuString, wifiString, simForManager/simForSubscription; các helper PchangerCpu, PchangerKernel, PchangerDisplay. Tham chiếu method và chuỗi khóa xác nhận có thành phần liên quan; chưa đủ để suy ra toàn bộ nhánh thực thi, quyền truy cập và tính đúng trên máy thật.

## Ma trận chức năng desktop

| Chức năng Pchanger quan sát được | HChanger hiện tại | Khoảng cách cần xử lý |
|---|---|---|
| Reload Devices, thẻ serial và trạng thái | Có lọc USB, nhớ lựa chọn, nhận diện S9 Exynos/TWRP | Cần nghiệm thu 2 S9, cắm/rút và tranh chấp ADB thực tế |
| Brand/Model và Random từng lựa chọn | Có catalog, tìm kiếm, profile đồng bộ và seed | 1.135 hồ sơ nhập không có Build; chỉ 12 hồ sơ đi kèm đủ điều kiện bộ lọc |
| Random Info | Có tạo preview từ catalog và region | Preview dùng chung ở form; cần kiểm tra lại ý nghĩa thao tác theo từng thẻ máy khi nhiều máy |
| Change Info | Có đo trước/sau, snapshot, ghi và boot Home | Chưa bắt buộc mọi trường yêu cầu đều phải được đo/đạt |
| Country | Có 8 preset tọa độ GPS | Phạm vi hiện chỉ GPS; không có bằng chứng tương đương Country của Pchanger controller |
| Sim và Random Sim | Có operator.name/operator.numeric, chọn theo country | Chưa nghiệm thu trên máy có SIM; không phải thay toàn bộ định danh SIM |
| Option Clear | Chỉ None, vô hiệu hóa | Thiếu backend/preset và giao dịch rõ ràng |
| Add Packages: Clear và Uninstall | Chưa có editor tương đương | Pchanger FXML có Get Package, thêm/xóa package ở hai danh sách |
| Option Backup | Profile hoặc Profile + Apps | Cần định nghĩa trọn vẹn trước/sau đổi và liên kết các backup cùng lượt |
| Backup & Change | Có backup app tùy chọn rồi đổi profile | Chưa có một manifest giao dịch bao toàn bộ các bước |
| Restore, lịch sử backup, Last Restore/Total/Type/Size | Có backup profile/app/phân vùng, hash và lịch sử | Định dạng HChanger riêng; chưa có importer backup Pchanger |
| View Phone | Có scrcpy theo serial | Tham số cố định; chưa có hộp Chỉnh View tương đương |
| Always View | Có mở lại mirror sau thành công | Cần thử boot chậm/mirror lỗi và 2 máy |
| Install APK | Có một APK; có cài base/split từ backup | Chưa nhận trực tiếp XAPK/APKM hoặc tập APK tùy chọn |
| Auto Install Apk | Vô hiệu hóa | Thiếu kế hoạch package, kiểm tra đầu vào và pipeline sau Change |
| Tắt Google | Vô hiệu hóa | Thiếu danh sách package, snapshot trạng thái và bật lại |
| Location từ link Maps/tỉnh thành/tắt override | Có tọa độ thủ công/preset qua profile | Thiếu parser Maps, danh mục tỉnh/thành và hộp thoại chuyên dụng |
| Đổi đường dẫn backup | Có | Cần nghiệm thu ổ đầy, OneDrive và dữ liệu lớn |
| Update Tool | Vô hiệu hóa | Chưa có release feed và quy trình cập nhật |
| Help/API/Tele Admin/Copy Key | Help cục bộ; dịch vụ khác không có | FXML chỉ chứng minh có mục giao diện; không xác định API thực tế hoặc cơ chế cấp quyền |

Không chấm phần trăm “giống Pchanger”: thiếu controller gốc và tiêu chí trọng số nên một tỷ lệ sẽ tạo cảm giác chính xác không có cơ sở.

## Phân tích từng nhóm chức năng

### 1. Kết nối và nhận diện thiết bị

HChanger bỏ emulator/Wi-Fi, nhận diện phần cứng bằng vendor device hoặc bootloader, thay vì tin hoàn toàn vào model hệ thống có thể đã đổi. Đây là lựa chọn hợp lý cho S9. Khi ghi, có khóa theo serial trong process và khóa hệ điều hành dùng chung giữa các bản portable của cùng người dùng Windows.

Chờ Android kiểm tra boot_completed, boot animation và Launcher ổn định qua ba lần. Chờ recovery có xử lý gián đoạn kết nối do reboot. Giới hạn hiện tại là một nền starlte/API 32 và ROM được ghim hash; chưa thể suy từ đó ra hỗ trợ S9+, Snapdragon hay ROM khác.

Pchanger FXML có thẻ máy hợp lệ và thẻ Copy Key/Liên hệ admin. Chưa có controller để xác định cách cấp quyền hoặc số máy được chạy đồng thời. HChanger không cần sao chép phần dịch vụ đó để hoàn thiện chức năng cục bộ.

### 2. Catalog, Brand/Model và Random

Đã đếm trực tiếp: danh mục người dùng có **1.135 profile, 0 profile có nhóm Build, 0 profile qua selection.changeable()**. Bộ profiles đi kèm có **14 profile, 12 profile qua bộ lọc**. 12 là “đủ điều kiện theo code”, không có nghĩa mỗi model đã được chứng nhận đầy đủ.

Nguyên nhân là importer properties/JAR chỉ nhập tham chiếu phần cứng và identity, để build rỗng. Service chủ động chặn hardware.bound khi model/product chưa khớp Build; đây là chặn đúng. Vấn đề sản phẩm là danh sách vẫn trông như kho model có thể áp dụng.

Random chọn cả profile, giữ quan hệ các trường phần cứng; model CPU khác 8 nhân bị loại. Tuy nhiên điều kiện đủ hiện chỉ kiểm tra một phần quan hệ: chưa yêu cầu nguồn đáng tin cho toàn bộ manufacturer/device/fingerprint, chưa xác nhận quan hệ OS với fingerprint. Các hồ sơ QA còn chủ động dùng nhãn brand cho manufacturer và giữ fingerprint nền S9, nên không nên quảng bá như profile OEM đầy đủ.

Cần phân loại rõ: tham khảo / hợp lệ để ghi / đã đo từng trường / đã nghiệm thu theo phiên bản ROM. Hiển thị số model thực sự dùng được và lý do không dùng được. Giữ dữ liệu gốc cùng nguồn, phiên bản và hash; chỉ chuyển sang profile áp dụng sau khi bổ sung Build có bằng chứng.

### 3. Change Info và tính nhất quán của Build

Luồng hiện tại: validate → kiểm tra liên kết model/CPU → đo trước hai mẫu → backup app nếu chọn → vào TWRP → kiểm tra ROM → snapshot năm target → ghi Extra/Identity/build.prop → đọc lại hash/label → boot Home → đo sau hai mẫu → xuất comparison.

Writer build cập nhật base ro.product.* và system/system_ext. Không có writer board/hardware dù schema vẫn nhận hai khóa đó; lỗi chỉ xuất hiện sau khi đã bắt đầu ghi các file trước nó. Cần đưa kiểm tra capability vào giai đoạn chuẩn bị, trước reboot và ghi.

Rollback hiện xử lý lỗi trong vòng ghi. Boot lỗi giữ snapshot và không tự ghi lại. Nếu đo sau không đạt, Service báo lỗi nhưng checkpoint Change có thể đã là boot-home-verified; nên bổ sung trạng thái riêng cho đo đạt/đo thiếu/đo sai để lần chạy sau và UI không đánh đồng boot thành công với đổi thông tin thành công.

Mô phỏng model khác không thay đổi chip, camera, Android version, modem hay phần cứng thật. Fingerprint có thể mang Android khác API đang chạy; profile cần cho biết trường nào giữ nền S9 và nhóm nào chỉ là dữ liệu QA.

### 4. Display, DPI, RAM, GPU, CPU và kernel

| Nhóm | Code HChanger có | Đo hiện tại | Việc cần hoàn thiện |
|---|---|---|---|
| Display/DPI | width/height/dpi với giới hạn giá trị | getRealSize/getRealMetrics | Kiểm tra thêm nhiều context, xoay màn hình và reboot |
| RAM | totalBytes và nguồn tham chiếu | ActivityManager.MemoryInfo.totalMem | Ghi rõ phạm vi Java; kiểm tra tính hợp lý với available memory |
| GPU | vendor/renderer/version | GLES20 trong EGL context | Chưa có đối chiếu các đường API khác/capability; không đồng nghĩa đổi GPU |
| CPU | count/identities/max frequencies và flags | Gate chủ yếu Runtime.availableProcessors | Chưa đối chiếu đầy đủ identities/frequencies; không mô phỏng được nhân không tồn tại |
| Kernel | release/version/builder/uptime | Chủ yếu kernelRelease | Chưa gate version/builder/uptime; không xác nhận syscall native đã đổi |

Chính ROM cũng ghi rõ giới hạn GPU capabilities/extensions, cảm biến vật lý, modem và kernel thật. HChanger nên khai báo capability theo từng đường API thay vì một nhãn “đổi toàn bộ hardware”.

### 5. Ngày cài/cập nhật và bước chân

Schema có ngày cài/cập nhật, random trong khoảng ngày, chế độ perPackage; bước chân có base/perSecond/shared. Probe đo ngày của **chính APK probe**. Khi install.perPackage=true, kiểm tra ngày hiện bị đánh unverified.

Probe chỉ đăng ký sensor LIGHT/PROXIMITY, chưa đăng ký STEP_COUNTER/STEP_DETECTOR. Vì vậy step.enabled không có phép đo tự động tương ứng trong luồng chuẩn. Tài liệu ROM nêu bước phụ thuộc sự kiện cảm biến thật và clock; cần đo sự kiện, độ tăng và tính liên tục qua restart, không chỉ giá trị cấu hình.

Muốn hoàn thiện cần app fixture cố định cho ngày cài/cập nhật, oracle theo package và phép đo bước riêng. Trường nào chưa có oracle phải được công bố là chưa xác minh.

### 6. Country, Location và GPS

Pchanger FXML có dán link Maps, Lấy tọa độ, chọn tỉnh/thành, tắt fake location. Code HChanger có preset GPS của 8 nước và các trường tọa độ; Country không đổi IP, locale hay múi giờ.

Phép đo hiện tạo một Location với đầu vào kiểm soát rồi đọc getter. Nó kiểm tra được tác động của hook ở đường đó; **không chứng minh có GPS fix hoặc LocationManager callback thực tế ở vị trí đã chọn**. Trong các trường GPS được nhận, gate mới so latitude/longitude; altitude/speed/bearing/accuracy và các accuracy phụ chưa được so.

Kế hoạch: hộp Location chuyên dụng, parser tọa độ từ URL đầy đủ, preset có nguồn và preview; phân biệt getter/parcel/provider/callback trong báo cáo. Link rút gọn cần xử lý tách biệt vì phải truy cập mạng. Không gộp đổi IP thành một kết quả đã có.

### 7. SIM/operator và các định danh khác

HChanger ghi operator.name/operator.numeric, random trong cùng region khi có chọn region. Nó không có writer đã xác minh cho IMEI/IMSI/ICCID/số điện thoại/Android ID/MAC/serial mới.

Tài liệu đi kèm ROM nói khi mọi khe SIM được xác nhận ABSENT, hook giữ đường đọc gốc và không giả SIM READY. Do đó kết quả SIM rỗng trên máy không SIM phù hợp với thiết kế được mô tả; chưa đủ để kết luận writer sai. Nếu UI cho chọn carrier nhưng report báo không thay đổi, cần giải thích lý do “không SIM” thay vì chỉ báo lỗi chung.

Cần nghiệm thu máy có SIM, không SIM, SIM chưa sẵn sàng và dữ liệu subscription nếu hỗ trợ. Không suy ra khả năng đổi định danh nhạy cảm từ việc AOSP framework có các chuỗi IMEI/IMSI: những chuỗi đó tồn tại cả trong code Android thông thường. Muốn đối chiếu đầy đủ Pchanger ở nhóm này cần JAR/controller và đường đọc/ghi thực tế.

### 8. Option Clear, Add Packages và Uninstall

FXML gốc xác nhận có hai danh sách Clear/Uninstall, Get Package, thêm và xóa từng mục. HChanger mới vô hiệu hóa Option Clear, chưa có các service action tương ứng.

Chức năng này phải có mô hình cấu hình riêng: package nào chỉ xóa data, package nào gỡ, tác vụ áp dụng cho user nào, và thực hiện trước hay sau Change. Phải cho xem danh sách tác động trước khi chạy; dùng allowlist app người dùng, chặn package hệ thống thiết yếu, kiểm tra kết quả từng package.

Clear/Uninstall không nên âm thầm nằm trong ChangeInfo. Trong composite job có thể lựa chọn bước này, nhưng trạng thái và phạm vi xóa phải rõ. Backup trước xóa là một checkpoint riêng; restore dữ liệu app vẫn không đảm bảo Android Keystore hoặc phiên đăng nhập.

### 9. Backup & Change và Option Backup

HChanger có snapshot profile cho mọi lượt Change. Chọn Profile + Apps thì thu APK/private data trước, sau đó mới đổi profile. Đây là hai loại backup khác nhau với metadata riêng; tên “Backup” trên giao diện cần nói rõ nội dung.

Chưa có một manifest transaction liên kết before report, app backup, profile snapshot, profile đích, bước ghi và after report. Nếu app backup thành công rồi Change lỗi, người dùng phải lần theo nhiều thư mục để biết trạng thái tổng thể. Cần transaction ID chung và màn hình phục hồi theo giai đoạn, không thêm retry toàn bộ composite job.

### 10. Backup/restore app

Backend hiện thu base/split APK, CE/DE user 0 trong TWRP, inventory SHA-256 và SELinux labels; có profile snapshot đi cùng. Restore giới hạn cùng máy/API/đúng bytes APK, tạo safety backup trước khi thay dữ liệu. Đã có code remap UID/MCS/path thư viện dựa trên app hiện cài, không tính MCS bằng công thức UID.

Đây là triển khai thực, không chỉ nút giao diện. Tuy nhiên hồ sơ nghiệm thu hiện ghi restore UID mới **chưa tới bước ghi do mất USB**. Cùng UID và Undo Restore đã có bằng chứng cũ; không được suy thành UID mới đã đạt.

Đầu ra SHA/label được kiểm tra, nhưng ownership sau chown chưa được đọc lại độc lập. Chown đệ quy về một UID/GID cũng cần rà soát với app có cấu trúc ownership khác thường. Xác minh sau restore hiện chủ yếu xác nhận APK/UID/path và app chạy, chưa xác nhận ý nghĩa dữ liệu ứng dụng hoặc đăng nhập.

Cần nghiệm thu app fixture base/split sau uninstall/reinstall đổi UID; kiểm tra giá trị dữ liệu biết trước, UID/GID/label, cold boot và Undo Restore. App thật có thể giữ khóa trong Keystore/server nên việc giữ phiên phải đánh giá riêng từng app.

### 11. Backup/restore hệ thống

HChanger phân biệt TWRP archive với raw-gzip; không giả cờ V/E là Vendor/EFS. Có kiểm tra bố cục/serial/dung lượng, hash, boot header, marker TWRP, checkpoint và đọc lại raw image sau ghi. Đây là nền tốt để tiếp tục nghiệm thu.

Các giới hạn: Data không gồm shared storage; không có PIT/bootloader/modem; chỉ cùng máy; raw System/Vendor/EFS chưa có nghiệm thu hiện tại. Readback toàn block không áp dụng tương tự cho Data dạng file archive. Chế độ chỉ Verify sau restore xác nhận boot/Home, không thay thế kiểm chứng toàn bộ dữ liệu.

Trước raw backup nên xác định rõ mount/sync/unmount và tính nhất quán filesystem: Rom.mount hiện mount SYSTEM rw trước lúc thu image. Trước khi quảng bá “khôi phục hệ thống hoàn chỉnh”, cần một vòng backup → thay đổi có kiểm soát → restore → kiểm tra dữ liệu/boot/phần cứng trên S9 thử nghiệm và phương án cứu máy đã thử.

Không có đủ controller/backup mẫu Pchanger để kết luận định dạng backup thương mại tương đương hoặc có thể import trực tiếp.

### 12. View Phone, Always View và Chỉnh View

HChanger quản lý đúng process scrcpy do nó mở, theo serial; dừng mirror trước khi chạy queue và mở lại sau tác vụ thành công. Tuy nhiên max-size=1280 và no-audio đang cố định; chưa có editor Chỉnh View như menu Pchanger.

Nên bổ sung cấu hình lưu cục bộ: độ phân giải, bitrate/FPS, kích thước/vị trí cửa sổ và hành vi Always View. Mirror lỗi sau một giao dịch thành công phải là cảnh báo riêng, tránh khiến người dùng chạy lại phần ghi.

### 13. Cài APK và Auto Install

Cài APK đơn dùng adb install -r, không tự bật downgrade. Cài từ backup có install-multiple base/splits và kiểm tra lại hash/version. Hai luồng này có độ kiểm chứng khác nhau: APK đơn mới dựa trên phản hồi Success, chưa có bước xác minh package/version sau cài tương đương luồng backup.

XAPK đang có trong thư mục chưa được HChanger hỗ trợ. Muốn thêm cần phân tích manifest/ABI/density/splits và OBB nếu có; không chỉ đổi đuôi hoặc đưa tất cả file vào install-multiple. APKM cũng là yêu cầu riêng cần mẫu và quy tắc hỗ trợ rõ.

Auto Install nên nhận một kế hoạch package có thứ tự, kiểm tra trước Android API/ABI/dung lượng/package/signature/version, thực hiện sau boot Home, lưu kết quả từng gói. Không tự gỡ app cũ hoặc downgrade để ép cài.

### 14. Tắt Google

Pchanger có checkbox nhưng thiếu controller nên chưa biết danh sách package hoặc lệnh chính xác. HChanger chưa triển khai.

Nên bắt đầu bằng preset do người dùng chọn, lưu trạng thái enable/disable của từng package và có thao tác bật lại. Dùng package được xác định rõ, không wildcard tên chứa google. Nghiệm thu riêng khả năng boot, app phụ thuộc và khôi phục trạng thái; không suy ra đây là yêu cầu mặc định cho Change.

### 15. Backup table, báo cáo, cập nhật và dịch vụ

HChanger có bảng backup, lịch sử restore, verify hash và mở thư mục. Báo cáo before/after hai mẫu là một điểm đáng giữ và phát triển, nhưng bảng comparison chưa bao phủ mọi trường có thể ghi, ví dụ ngày cài/update, phần lớn GPS, step và CPU identities.

Update Tool hiện chưa có backend; có thể hoàn thiện sau các chức năng cốt lõi bằng manifest release có version/hash, tải staging, kiểm tra và giữ bản cũ. Pchanger Help/API/Tele Admin/Copy Key không có đủ bằng chứng để dựng lại giao thức. HChanger có thể cung cấp CLI/tài liệu riêng; không cần tích hợp dịch vụ không liên quan để đạt khả năng thao tác trên thiết bị.

## Các phát hiện cần ưu tiên sửa

| Mã / mức ưu tiên | Bằng chứng | Hệ quả | Cách xử lý đề xuất |
|---|---|---|---|
| F01 / P1 | service.execute chỉ chặn check different; mô phỏng nhận unverified và component different vẫn trả result | Có thể báo hoàn tất khi chưa chứng minh yêu cầu đạt | Lập danh sách trường bắt buộc từ execution plan; cần match cho tất cả, tách partial/unverified |
| F02 / P1 | Probe thiếu gate CPU identities/frequencies, step, kernel version/uptime, GPS phụ; perPackage unverified | Trường được ghi nhưng không có phép thử tương ứng | Capability matrix và oracle theo từng trường; khóa claim chưa đo được |
| F03 / P1 | Rom.apply không ghi/xóa identity khi identity và build rỗng; mô phỏng xác nhận chỉ ghi 2 file Extra | Chọn Current/rỗng trong ngữ cảnh này có thể giữ operator/GPU cũ trong file | Định nghĩa keep/set/reset riêng; reset phải tạo trạng thái file xác định, có snapshot/rollback |
| F04 / P1 | Adb.stream dùng subprocess.run trực tiếp, TimeoutExpired chưa được chuyển thành InfrastructureError; mô phỏng queue chạy tiếp máy b | Mất thời gian chờ khi stream không dừng queue theo quy tắc hạ tầng | Chuẩn hóa exception của stream; giữ dấu giao dịch chưa hoàn tất |
| F05 / P1 | 1.135/1.135 profile nhập thiếu Build; 0 qua changeable | Người dùng thấy nhiều model nhưng không sử dụng được | Phân loại catalog, bổ sung nguồn Build, chỉ hiển thị model hợp lệ trong chế độ áp dụng |
| F06 / P2 | validate nhận board/hardware, Rom.apply từ chối sau khi đã ghi các target trước | Giao dịch không cần thiết và phải rollback | Capability preflight trước mọi tác động thiết bị |
| F07 / P2 | queue.run clear các job chờ khi hủy/lỗi hạ tầng; chỉ lưu results đã chạy | Mất lịch sử job chưa chạy và lý do từng job | Lưu cancelled/blocked theo job, không xóa khỏi lịch sử |
| F08 / P2 | Checkpoint boot-home-verified được ghi trước API verification | Không phân biệt boot tốt và profile đo đạt | Trạng thái written → booted → measured → accepted/partial/failed |
| F09 / P2 | FEATURES/PROTOCOL/README còn giới hạn cũ trái với code mới | Khó xác định bản hiện tại thực sự có gì | Tạo tài liệu capability từ registry có version và evidence |
| F10 / P2 | restore app có chown nhưng chưa đọc lại ownership độc lập; UID mới chưa nghiệm thu | Chưa đủ bằng chứng cho restore sau cài lại | Bổ sung ownership/inventory verification và nghiệm thu UID mới |

F03 không có nghĩa baseline hiện tại hứa trả về danh tính nhà máy: baseline đã ghi “giữ danh tính hiện tại”. Vấn đề là API đang dùng sự vắng mặt của trường cho cả giữ nguyên và bỏ override, trong khi tài liệu SIM Current nói bỏ trường; cần làm rõ chính sách và hiện thực nhất quán. Khi có build.model thì identity sẽ được viết lại, nên lỗi tồn lưu phụ thuộc profile cụ thể.

F01 về component mismatch là mô phỏng riêng điều kiện hậu kiểm; gate hash trong Rom.mount vẫn đang bảo vệ giai đoạn ghi. Không diễn giải thành HChanger hiện có thể tự do ghi bất kỳ ROM nào.

## Kế hoạch hoàn thiện đề xuất

Các số phiên bản sau là mốc đề xuất để lập việc, chưa phải release đã tồn tại.

| Mốc | Công việc và đầu ra | Điều kiện hoàn tất |
|---|---|---|
| M0: chuẩn hóa baseline | Lưu version/source/ROM fingerprint; lập capability registry và feature inventory; tách bằng chứng lịch sử/hiện tại | Mọi chức năng có trạng thái implemented/tested/accepted và evidence tương ứng |
| M1: 0.3.2 — kết quả và phục hồi | Sửa F01/F03/F04/F06/F07/F08; plan trước ghi; reset rõ; journal đầy đủ | Mô phỏng mọi lỗi trên bị chặn đúng; không báo accepted khi thiếu phép đo; không chạy tiếp sau stream timeout |
| M2: 0.4.0 — catalog và probe | Sửa F02/F05/F09; chuẩn hóa profile; đo ngày/GPS/CPU/kernel/step theo capability; cải thiện preview | Ít nhất một bộ model đủ dữ liệu có nguồn, mọi trường được hỗ trợ có oracle và evidence, model thiếu bị giải thích rõ |
| M3: 0.4.1 — restore app | Hoàn thiện UID/GID/MCS/path, verify có ý nghĩa dữ liệu, undo, liên kết transaction | Base/split, cùng UID và UID mới đạt trên S9 thật; dữ liệu fixture và quyền khớp sau cold boot |
| M4: 0.5.0 — thao tác tương đương | Add Packages/Clear/Uninstall, Google toggle, Auto Install, Location dialog, Chỉnh View | Từng bước có preview, checkpoint, kết quả riêng và đường hoàn tác tương ứng |
| M5: 0.6.0 — nghiệm thu hệ thống và nhiều máy | Các phân vùng đã chọn, hai S9, USB/ổ đầy/OneDrive, portable release | Mọi phạm vi công bố đều có acceptance mới; các phạm vi chưa đạt được loại khỏi claim |

M1 và M2 phải đi trước M4. M3 cần chốt trước khi dùng Clear/Uninstall trong pipeline có cam kết phục hồi. Nghiệm thu partition không phải điều kiện để phát hành bản chỉ hỗ trợ Change/App, nhưng phải hoàn tất trước khi công bố restore hệ thống sẵn sàng dùng.

### Danh sách công việc cụ thể theo module

| Hạng mục | Module hiện tại / phần mới đề xuất | Acceptance chính |
|---|---|---|
| Capability registry | profile, probe, rom; thêm capabilities | Writer/oracle nhất quán, không nhận trường chưa ghi được |
| Execution plan | service; thêm plan/transaction | Xem trước toàn bộ tác động và chặn đầu vào trước reboot |
| Verdict | probe/reports/service | Request coverage đầy đủ; phân biệt accepted, partial, failed |
| Keep/Set/Reset | profile/rom/gui | Reset operator/GPU không giữ file cũ ngoài ý định; rollback đúng |
| Chuẩn hóa lỗi ADB | adb/queue | Timeout/disconnect ở run và stream đều dừng phần chờ theo chính sách |
| Journal giao dịch | queue/service/storage | Có ID chung, history mọi job, phục hồi theo checkpoint, không replay ghi tự động |
| Catalog | catalog/selection/gui | Reference không bị hiểu là profile hoàn chỉnh; Random chỉ lấy tập đủ điều kiện |
| Verify dữ liệu app | apps/app_restore | Hash + UID/GID/label + giá trị fixture + cold boot/undo |
| Clear/Uninstall | service/gui; thêm package_actions | Chọn package/user rõ ràng, app hệ thống bị chặn, backup trước nếu chọn |
| Google toggle | package_actions | Lưu trạng thái cũ, disable/enable có kiểm tra từng package |
| Auto install | apk/service; thêm install_plan | Package/version/splits đúng, kết quả từng gói, không ép downgrade |
| Location/View | gui/mirror; thêm dialogs | Tọa độ preview khớp, reset rõ, cấu hình view theo serial |
| Release/docs | build_release/docs | Manifest nguồn/version, test GUI đủ, không kèm dữ liệu máy người dùng |

### Ma trận nghiệm thu tối thiểu

1. **Change**: model hỗ trợ → model khác → giữ nguyên → reset → restore snapshot; hai mẫu trước/sau, reboot lại và thu phép đo mới.
2. **Capability**: từng nhóm Build/GPU/RAM/display/CPU/kernel/date/step/GPS/operator; giá trị thiếu/sai ngoài phạm vi, các trường chưa đo được phải ra partial hoặc bị chặn.
3. **SIM**: không SIM, có SIM hoạt động, chưa sẵn sàng; kết quả phải đúng chính sách hook và giải thích được.
4. **App restore**: base và splits; app giữ UID và app đổi UID; APK mismatch; Data chưa giải mã; sai source; UID/GID/MCS/path và dữ liệu biết trước; Undo Restore.
5. **Partitions**: từng phương pháp hỗ trợ và nhóm phân vùng; xác minh serial/bố cục/hash/boot; thử gián đoạn chỉ trên máy thử có phương án phục hồi đã xác nhận.
6. **Pipeline**: Backup → Clear/Uninstall nếu chọn → Change → Home → Install → Verify; lỗi từng bước phải dừng đúng phạm vi và cho biết bước cuối đã thực hiện.
7. **Nhiều máy**: 2 S9 thật, profile riêng, một máy lỗi, nhiều process cùng serial, cắm/rút; không lẫn log/backup/target.
8. **Desktop/release**: chạy đủ 125 test hiện có với PySide6, bổ sung regression cho các phát hiện, smoke portable ở môi trường sạch, ổ đầy và đường dẫn Unicode/OneDrive.

### Điều kiện công bố “hoàn thiện”

- Không đánh dấu thành công cho trường không được đo hoặc không khớp; không gắn kiểm thử cũ cho code/ROM mới mà chưa tái kiểm.
- Mọi lần thay dữ liệu có snapshot/checkpoint thích hợp và chỉ dẫn phục hồi theo trạng thái thực tế.
- Model catalog thể hiện đúng số profile áp dụng được, nguồn và phạm vi đã kiểm chứng.
- Restore UID mới, SIM có mặt, hệ thống và hai S9 phải có kết quả thực tế nếu các phạm vi này được công bố hỗ trợ.
- Những chức năng desktop Pchanger chưa có controller để đối chiếu được ghi rõ là theo tài nguyên UI, không ghi “đã tương đương hoàn toàn”.

Với một lập trình viên và thiết bị sẵn sàng, có thể lập lịch sơ bộ: M0–M1 khoảng 3–5 ngày làm việc; M2 khoảng 3–6 ngày; M3 khoảng 2–4 ngày; M4 khoảng 5–8 ngày; M5 khoảng 3–5 ngày. Đây là ước lượng lập kế hoạch, tổng khoảng 16–28 ngày, chưa gồm thời gian chờ thiết bị, thiếu dữ liệu Build hoặc sửa hook ROM. Nếu cần mở rộng engine ROM thay vì chỉ hoàn thiện desktop, phải tách thành dự án riêng sau khảo sát.

## Phần cần bổ sung để đối chiếu Pchanger desktop đầy đủ

Cần đúng JAR Pchanger 4.4 Extended được dùng với ROM hiện tại, các tài nguyên/config đi kèm và backup mẫu không chứa dữ liệu riêng tư. Khi có chúng, khảo sát tiếp: map controller của từng nút, toàn bộ khóa identity, nhánh Option Clear/Backup, thứ tự composite transaction, định dạng backup và API/update thực sự. Không cần thay đổi các ưu tiên sửa HChanger đã xác định từ source để bắt đầu M1.

Báo cáo này đã cung cấp kế hoạch triển khai từ bằng chứng hiện có; chưa sửa mã chức năng HChanger và chưa chạy thao tác trên điện thoại.
