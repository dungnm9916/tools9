# Phân tích Pchanger-4.4.jar

Phân tích tĩnh file JAR trong thư mục này. Không chạy ứng dụng, không gửi lệnh ADB, không sửa điện thoại. Những mô tả dưới đây là thao tác mã cố thực hiện; kết quả thực tế phụ thuộc ROM, recovery, quyền ghi và các thành phần Android đã cài.

## Cấu trúc

- 91 file `.class`, giao diện JavaFX/FXML, thư viện đi kèm ở `data/lib`.
- Entry point: `com.example.fxproject.HelloApplication`.
- `com.package.Oa`: controller cửa sổ chính, lựa chọn Brand/Model/Country/Sim/Option Clear.
- `com.package.y`: controller hàng thiết bị, xử lý các nút Random Info, Change Info, Backup & Change.
- `com.package.X`: thread thực thi Change Info.
- `com.package.j`: bộ thông tin mới, các hàm sinh ngẫu nhiên.
- `com.package.Ha`: lệnh ADB, sửa build.prop, chuyển recovery, xóa dữ liệu.
- `com.package.ia`: tên file lưu thông tin giả lập.
- `com.package.oa`/`fa`: lấy và chọn hồ sơ model, quốc gia, nhà mạng. Mã có URL lấy danh sách model/nhà mạng từ server; phân tích này không gọi các URL đó.
- `CryptoUtils`: các hàm native triển khai ngoài JAR trong DLL `data/natives`. Phần JAR không đủ để xác nhận thuật toán biến đổi và mọi đường dẫn do native trả về.

Tên lớp/hàm bị làm rối và nhiều chuỗi được mã hóa theo tên lớp/hàm gọi. Đã khôi phục tĩnh 1.558 chuỗi bằng 9 hàm giải chuỗi trong bytecode. Bản bytecode kèm chú giải nằm ở `decoded`; bản gốc có tên phân biệt chữ hoa/thường nằm ở `bytecode-exact`.

## Nút Change Info thực hiện gì?

Đường gọi: `itemBtnChange` → `y.D()` → `y.D(Map)` → `X.run()`.

1. Dùng bộ thông tin đã tạo ở bước Random Info. Nếu chưa random, báo `Chưa random info.` và dừng. Bấm Change không tự sinh toàn bộ thông số lại.
2. Chạy `reboot recovery`, chờ đúng thiết bị xuất hiện ở trạng thái recovery.
3. Dùng TWRP mount/remount system, vendor và odm ở chế độ ghi.
4. Xóa rồi tạo lại thư mục `/system_root/system/Utils` và một thư mục khác do `CryptoUtils.dk()` trả về.
5. Ghi thông tin mới vào các file; sửa các file build.prop.
6. Gọi chức năng lưu cookie Shopee/TikTok, rồi chạy nhánh xóa dữ liệu theo Option Clear.
7. Reboot về system, tìm lại thiết bị theo serial mới, chờ Android khởi động xong và áp dụng thêm thiết lập hệ thống.

## Những nhóm thông tin được ghi

### Hồ sơ máy và bản dựng Android

Sửa các thuộc tính có sẵn trong:

```
/system_root/system/build.prop
/system_root/system/system_ext/etc/build.prop
/vendor/odm/etc/build.prop
/vendor/build.prop
/vendor/vendor_dlkm/etc/build.prop
```

Các đuôi thuộc tính được tìm và thay giá trị gồm:

- Hãng/model/sản phẩm: `.brand`, `.manufacturer`, `.model`, `.device`, `.name`, `.product`.
- Bản dựng: `.fingerprint`, `.id`, `.incremental`, `.release`, `.date`, `.utc`, `.description`, `.tags`, `.type`, `.user`, `.host`, `.flavor`, `.PDA`.
- Khác: `.baseband`, `.bootloader`, `.serialno2`, `.did`, `.ap_serial`, `.hardware`, `.wifimac`, `.wifiname`, `.bssid`, `.locale`, `.lang`, `ro.product.board`, `ro.boot.vbmeta.digest`.
- Thuộc tính riêng: `pchanger.timezone`, `pchanger.webview`, `pchanger.gps`.
- Giá trị cố định cho các khóa khớp: `.secure=1`, `.debuggable=0`, `ro.treble.enabled=true`.
- Nếu thiếu trong build.prop chính, mã bổ sung `ro.boot.serialno2` và `persist.sys.disable_ipv6=1`.
- Nhánh vendor còn sửa `.platform` và đảm bảo dòng `vendor.sec.rild.libpath2=/vendor/lib64/libsec-ril-dsds.so`.

Hàm sửa thuộc tính tìm chuỗi trong từng dòng, giữ tên khóa bên trái dấu `=` và thay phần giá trị. Phần lớn khóa chỉ được thay nếu đã có trong file; danh sách trên không có nghĩa mọi ROM đều có đủ mọi khóa.

Brand, model, manufacturer, product, CPU/GPU lấy theo hồ sơ được chọn. Nhiều số nhận dạng/build được sinh ngẫu nhiên. Đáng chú ý, hàm tạo phiên bản Android trong bản này trả về cố định chuỗi `12`: đổi giá trị phiên bản báo cáo không đồng nghĩa cài Android 12.

### File định danh riêng

Trong `/system_root/system/Utils`, luồng Change ghi các tên file sau:

| Nhóm | Tên file | Giá trị/cách tạo |
|---|---|---|
| Serial | `SerialNo` | 14 ký tự hex viết thường, ngẫu nhiên; dùng cả cho `.serialno2` |
| GPU/OpenGL | `GLVendor`, `GLRender`, `GLVersion` | Vendor/renderer theo hồ sơ model, chuỗi phiên bản được tạo |
| Vị trí | `lat`, `lon`, `realtime` | Tọa độ theo quốc gia/vị trí và giá trị thời gian tạo; nhánh ghi phụ thuộc tùy chọn Location |
| Model | `model` | Model đã chọn |
| Wi-Fi | `wifiName`, `BSSID`, `wifiMac` | Tên 9 ký tự ngẫu nhiên và các chuỗi dạng MAC |
| IMEI/MEID | `IMEI`, `Meid` | IMEI mới 15 chữ số có số kiểm tra; MEID lấy từ phần đầu IMEI |
| SIM/nhà mạng | `SimOperator`, `CountryCode`, `SimSerial`, `SubscriberId`, `IccSerialNumber`, `PhoneNumber`, `PhoneNumberMsisdn`, `SimOperatorName` | Hồ sơ nhà mạng được chọn và số sinh ngẫu nhiên |
| Giá trị bổ sung | `salt` | 20 byte SecureRandom biểu diễn thành 40 ký tự hex |

Giá trị được đưa qua `CryptoUtils.e()` trước khi ghi bằng dạng lệnh `echo "<giá trị đã biến đổi>" > <file>`. Không thể xác nhận thuật toán của `e()` chỉ từ JAR vì đây là hàm native.

Luồng còn ghi uptime và thông tin kernel vào các file có đường dẫn do `CryptoUtils.k_v`, `k_u`, `k_ur`, `k_uv` trả về; các giá trị được tạo trong Java. Nó cũng ghi kết quả `CryptoUtils.g(serial thiết bị)` vào `/system/etc/serial`. Chưa xác định toàn bộ tên file và logic đọc những file này ở phía Android.

### Android ID: điểm cần phân biệt

`ia` có khai báo tên `androidID`, và `j` có sinh một chuỗi nhận dạng khác. Tuy nhiên, trong `X.run()` không thấy ghi vào `ia.k` (file `androidID`) hoặc lệnh `settings put secure android_id`.

Các chế độ có Clear xóa `settings_ssaid.xml`/`settings_ssaid*`; Clear App còn xóa `settings_system*`, `/data/system_de/*`, `/data/system_ce/*`. Vì vậy dữ liệu SSAID bị reset trong các nhánh đó; việc hệ thống tạo lại ID là suy luận từ thao tác xóa, chưa được kiểm chứng trên thiết bị. Không đủ bằng chứng để nói chế độ Chỉ Info luôn đổi Android ID.

Không thấy luồng Change ghi trực tiếp Advertising ID/GAID hoặc GSF ID. Xóa dữ liệu dịch vụ Google có thể ảnh hưởng chúng, nhưng không phải thao tác đặt một ID cụ thể đã được xác nhận.

## Option Clear ảnh hưởng dữ liệu thế nào?

| Tùy chọn | Hành vi trong luồng Change |
|---|---|
| `Chỉ Info` | Ghi thông tin và reboot; bỏ qua các nhánh Clear/Format |
| `Clear App` | Xóa thư mục dữ liệu và profile của ứng dụng nằm trong file `data/info/packageWipe`; xóa thêm SSAID, system settings, system_de/system_ce; chạy dọn bộ nhớ dùng chung/log |
| `Clear Gmail & Apps & Uninstall` | Xóa dữ liệu nhóm ứng dụng Google cùng các ứng dụng theo danh sách; có nhánh xử lý/gỡ app theo `packageUninstall`; xóa database tài khoản và recent tasks; chạy dọn bộ nhớ dùng chung/log |
| `Format Data` | Gửi `twrp format data`, chạy dọn dữ liệu, tạo lại `/data/misc/adb` và đẩy `adb_keys` |

Hàm dọn dùng chung ở ba nhánh có Clear/Format liệt kê thư mục gốc `/sdcard`, rồi xóa các mục không nằm trong chuỗi giữ lại `RomInstall,timezone,Backup`. Nó cũng xóa nhiều dữ liệu thống kê/log/cache, SSAID, quyền runtime, keystore và thư mục khác. Vì vậy Clear App trong mã này có phạm vi rộng hơn chỉ reset ứng dụng được chọn, và có thể xóa ảnh/tệp trên bộ nhớ dùng chung.

Danh sách ứng dụng thực tế phụ thuộc các file cấu hình đi kèm. Phân tích này không chạy hoặc thử các lệnh xóa.

## Các thay đổi sau khi Android khởi động

Luồng chờ máy khởi động xong rồi gửi các lệnh:

- Tắt Wi-Fi (`svc wifi disable`) và bật dữ liệu di động (`svc data enable`).
- Đặt độ sáng về `0`, tắt tự xoay màn hình.
- Bật thanh điều hướng ba nút, tắt điều hướng cử chỉ.
- Bật Không làm phiền, hạn chế dữ liệu nền.
- Nếu chọn Tắt Google: `pm uninstall -k --user 0` với Play Store, Google Play services và Google Search. Nếu không chọn: thử `pm install-existing` lại ba gói đó.
- Always View mở cửa sổ điều khiển máy; Auto Install Apk có nhánh cài app, phụ thuộc lựa chọn và chế độ Clear.

## Giới hạn của kết luận

Có bằng chứng rõ rằng tool sửa file hệ thống và ghi bộ thông tin giả lập. Không thấy trong luồng JAR thao tác flash modem, sửa EFS/NVRAM, thay chip Wi-Fi hay thực sự nâng/hạ phiên bản Android. Không thể từ việc ghi file IMEI/MAC kết luận rằng IMEI modem hoặc MAC phần cứng đã đổi.

ROM/module phía Android phải đọc hoặc áp dụng các file riêng thì ứng dụng mới có thể thấy các thông tin đó. JAR có mã kiểm tra module `pcoder`, nhưng mã module Android không nằm trong JAR được phân tích; mức hiệu lực với từng app chưa xác nhận.

## Bằng chứng để đối chiếu

- Nút/giao diện: `resources/com/example/fxproject/fxml/itemDeviceExist.fxml`, `hello-view.fxml`.
- Nút Change và điều kiện dữ liệu: `decoded/073_com.package.y.txt`, khoảng dòng 657–739, 1200–1209.
- Trình tự ghi, chọn Clear và reboot: `decoded/078_com.package.X.txt`.
- Tên file định danh: `decoded/007_com.package.ia.txt`.
- Tạo số nhận dạng: `decoded/048_com.package.j.txt` (tên file chính xác có thể đối chiếu trong thư mục); tạo IMEI ở `fa`, `Ea`, `Ca`.
- Sửa build.prop và xóa dữ liệu: `decoded/021_com.package.Ha.txt`.
- Các chế độ: `decoded/005_com.package.Ja.txt`.
- Các hàm native: `decoded/069_com.example.fxproject.CryptoUtils.txt`.
- Công thức nối chuỗi lệnh/lambda: các file `*.verbose.txt` trong thư mục `jar-analysis`.
