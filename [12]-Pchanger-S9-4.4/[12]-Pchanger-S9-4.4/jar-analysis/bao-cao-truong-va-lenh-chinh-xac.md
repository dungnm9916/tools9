# Báo cáo chính xác các trường và lệnh — Pchanger-4.4.jar

Phạm vi: đường gọi **Change Info → y.D(Map) → X.run()**, cùng cấu hình hiện có trong thư mục. Đây là phân tích tĩnh, không thực thi ứng dụng hoặc lệnh Android. SHA-256 JAR: `44aaf6b3ec44b624482268ac3dca45437132d120c9b906dca5104aa76b2b769f`.

“Được thay đổi” trong báo cáo có nghĩa mã **gửi lệnh ghi/xóa**. Không có bản build.prop trước/sau hoặc thiết bị để xác nhận từng lệnh thực sự thành công. Tên thuộc tính đầy đủ phụ thuộc file trên điện thoại; bảng dưới ghi **chuỗi khớp chính xác trong mã**, không đoán tên khóa. Giá trị ngẫu nhiên cụ thể phụ thuộc lần Random Info.

## 1. Thuộc tính trong build.prop

Hàm chung có **38 điều kiện thay giá trị**, áp dụng lần lượt cho bốn file sau:

```text
/system_root/system/build.prop
/vendor/odm/etc/build.prop
/system_root/system/system_ext/etc/build.prop
/vendor/vendor_dlkm/etc/build.prop
```
Mã đọc `cat <FILE>`, tách từng dòng, dùng `line.contains(<chuỗi khớp>)`; giữ phần trước dấu `=` và ghi giá trị mới. Khi nhiều điều kiện có thể khớp, điều kiện đầu tiên thắng. Các dòng chứa chuỗi chữ thường `error` bị bỏ. Dòng không khớp được giữ. Ghi lại bằng `echo "<nội dung mới>" > <FILE>`.

| Chuỗi khớp chính xác | Giá trị ghi | Nguồn/ý nghĩa | Bằng chứng |
|---|---|---|---|
| `.date=` | `j.ja` | Ngày build từ `j.l()`; định dạng `EEE MMM dd HH:mm:ss z yyyy` | [com.package.Ha:921](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:921>) |
| `.utc=` | `j.anyValidIdentifierName` | Epoch giây do `j.h()` tạo từ thời gian hiện tại trừ số ngày ngẫu nhiên | [com.package.Ha:930](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:930>) |
| `.fingerprint=` | `j.W` | Fingerprint ghép từ brand, product, Android release, build ID và incremental | [com.package.Ha:939](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:939>) |
| `.id=` | `j.K` | Build ID sinh bởi `j.anyValidIdentifierName()` | [com.package.Ha:948](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:948>) |
| `.tags=` | `j.X` | Cố định `release-keys` | [com.package.Ha:957](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:957>) |
| `.type=` | `j.k` | Cố định `user` | [com.package.Ha:966](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:966>) |
| `.incremental=` | `j.Y` | Chuỗi incremental sinh bởi `j.a()` | [com.package.Ha:975](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:975>) |
| `.release=` | `j.o` | Cố định `12` | [com.package.Ha:984](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:984>) |
| `.brand=` | `j.p` | Brand từ hồ sơ model (`a.K()`) | [com.package.Ha:993](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:993>) |
| `.device=` | `j.v` | Product từ hồ sơ model (`a.L()`) | [com.package.Ha:1002](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:1002>) |
| `.manufacturer=` | `j.G` | Manufacturer từ hồ sơ model (`a.C()`) | [com.package.Ha:1011](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:1011>) |
| `.model=` | `j.d` | Model từ hồ sơ model (`a.anyValidIdentifierName()`) | [com.package.Ha:1020](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:1020>) |
| `.name=` | `j.v` | Product từ hồ sơ model (`a.L()`) | [com.package.Ha:1029](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:1029>) |
| `.user=` | `j.u` | Cố định `user` | [com.package.Ha:1038](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:1038>) |
| `.host=` | `j.Z` | Host sinh ngẫu nhiên bởi `j.j()` | [com.package.Ha:1047](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:1047>) |
| `.flavor=` | `"aosp_" + j.v + "-user"` | `aosp_` + product (`j.v`) + `-user` | [com.package.Ha:1056](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:1056>) |
| `.locale=` | `j.D` | Locale theo quốc gia (`e.I()`) | [com.package.Ha:1066](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:1066>) |
| `.lang=` | `j.D` | Locale theo quốc gia (`e.I()`) | [com.package.Ha:1075](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:1075>) |
| `pchanger.timezone=` | `j.y` | Timezone theo quốc gia (`e.F()`) | [com.package.Ha:1084](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:1084>) |
| `.product=` | `j.v` | Product từ hồ sơ model (`a.L()`) | [com.package.Ha:1093](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:1093>) |
| `.description=` | `j.H` | Description ghép product, release, build ID, incremental | [com.package.Ha:1102](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:1102>) |
| `.baseband=` | `j.N` | Chuỗi baseband sinh bởi `j.f()` | [com.package.Ha:1111](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:1111>) |
| `.bootloader=` | `j.f` | Bằng `j.Y` (incremental) | [com.package.Ha:1120](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:1120>) |
| `.serialno2=` | `j.P` | Serial: 14 ký tự hex viết thường, sinh bởi `j.F()` | [com.package.Ha:1129](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:1129>) |
| `.secure=` | `1` | Cố định `1` | [com.package.Ha:1138](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:1138>) |
| `.debuggable=` | `0` | Cố định `0` | [com.package.Ha:1147](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:1147>) |
| `.PDA=` | `j.Y` | Chuỗi incremental sinh bởi `j.a()` | [com.package.Ha:1156](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:1156>) |
| `ro.treble.enabled=` | `true` | Cố định `true` | [com.package.Ha:1165](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:1165>) |
| `.did=` | `j.c` | DID sinh bởi `j.L()` | [com.package.Ha:1174](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:1174>) |
| `.ap_serial=` | `j.U` | AP serial sinh bởi `j.K()` | [com.package.Ha:1183](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:1183>) |
| `.hardware=` | `j.U` | AP serial sinh bởi `j.K()` | [com.package.Ha:1192](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:1192>) |
| `.wifimac=` | `j.a` | MAC dạng chuỗi sinh bởi `j.G()` | [com.package.Ha:1201](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:1201>) |
| `.wifiname=` | `j.w` | Tên Wi-Fi: 9 ký tự trong `ABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890`, từ `j.e()` | [com.package.Ha:1210](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:1210>) |
| `.bssid=` | `j.j` | BSSID dạng chuỗi sinh bởi `j.E()` | [com.package.Ha:1219](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:1219>) |
| `pchanger.webview=` | `j.l` | Chuỗi WebView/User-Agent từ `H.anyValidIdentifierName(g,false)` | [com.package.Ha:1228](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:1228>) |
| `pchanger.gps=` | `j.C` | Giá trị sinh bởi `p.D()`; chỉ xác nhận nguồn này, không diễn giải thành tọa độ GPS | [com.package.Ha:1237](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:1237>) |
| `ro.product.board=` | `j.E` | CPU/board từ hồ sơ model (`a.G()`) | [com.package.Ha:1246](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:1246>) |
| `ro.boot.vbmeta.digest=` | `j.F` | 32 byte SecureRandom → 64 ký tự hex (`j.I()`) | [com.package.Ha:1255](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:1255>) |

**Khóa được bổ sung nếu thiếu:** chỉ ở `/system_root/system/build.prop`, nếu nội dung chưa chứa `ro.boot.serialno2`, thêm tạm `ro.boot.serialno2=bbbbb`; vòng thay giá trị sau đó đổi dòng này thành `j.P`. Nếu chưa chứa `persist.sys.disable_ipv6`, thêm `persist.sys.disable_ipv6=1`. Nếu khóa IPv6 đã tồn tại, hàm này không ép giá trị của nó về 1. Các matcher còn lại không tự thêm khóa khi thiếu.

**Nhánh riêng `/vendor/build.prop`:** có 15 điều kiện dưới đây. Điểm khác cần lưu ý: `.hardware=` nhận **CPU/board `j.E`**, còn hàm chung nhận **AP serial `j.U`**.

Hai bảng có matcher trùng nhau: tổng cộng **39 chuỗi khớp khác nhau**, không phải 53 trường độc lập. `.platform=` chỉ xuất hiện ở nhánh vendor.

| Chuỗi khớp | Giá trị ghi | Nguồn/ý nghĩa | Bằng chứng |
|---|---|---|---|
| `.date=` | `j.ja` | Ngày build từ `j.l()`; định dạng `EEE MMM dd HH:mm:ss z yyyy` | [com.package.Ha:2418](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:2418>) |
| `.utc=` | `j.anyValidIdentifierName` | Epoch giây do `j.h()` tạo từ thời gian hiện tại trừ số ngày ngẫu nhiên | [com.package.Ha:2427](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:2427>) |
| `.fingerprint=` | `j.W` | Fingerprint ghép từ brand, product, Android release, build ID và incremental | [com.package.Ha:2436](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:2436>) |
| `.id=` | `j.K` | Build ID sinh bởi `j.anyValidIdentifierName()` | [com.package.Ha:2445](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:2445>) |
| `.tags=` | `j.X` | Cố định `release-keys` | [com.package.Ha:2454](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:2454>) |
| `.type=` | `j.k` | Cố định `user` | [com.package.Ha:2463](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:2463>) |
| `.incremental=` | `j.Y` | Chuỗi incremental sinh bởi `j.a()` | [com.package.Ha:2472](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:2472>) |
| `.release=` | `j.o` | Cố định `12` | [com.package.Ha:2481](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:2481>) |
| `.brand=` | `j.p` | Brand từ hồ sơ model (`a.K()`) | [com.package.Ha:2490](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:2490>) |
| `.device=` | `j.v` | Product từ hồ sơ model (`a.L()`) | [com.package.Ha:2499](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:2499>) |
| `.manufacturer=` | `j.G` | Manufacturer từ hồ sơ model (`a.C()`) | [com.package.Ha:2508](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:2508>) |
| `.model=` | `j.d` | Model từ hồ sơ model (`a.anyValidIdentifierName()`) | [com.package.Ha:2517](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:2517>) |
| `.name=` | `j.v` | Product từ hồ sơ model (`a.L()`) | [com.package.Ha:2526](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:2526>) |
| `.hardware=` | `j.E` | CPU/board từ hồ sơ model (`a.G()`) | [com.package.Ha:2535](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:2535>) |
| `.platform=` | `j.E` | CPU/board từ hồ sơ model (`a.G()`) | [com.package.Ha:2544](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:2544>) |

Nếu `/vendor/build.prop` thiếu dòng chứa `vendor.sec.rild.libpath2=`, mã thêm `vendor.sec.rild.libpath2=/vendor/lib64/libsec-ril-dsds.so`. **Nếu đã có, giữ giá trị đang có**; không có bước ép thay bằng đường dẫn này.

## 2. Những file định danh thực sự được ghi

Trong `X.run()` có **22 đích ghi mang tên xác định** dưới `/system_root/system/Utils`. Mỗi giá trị đi qua `CryptoUtils.e(j.<field>)`, rồi gửi dạng `echo "<kết quả e()>" > <FILE>`. `e()` là native ngoài JAR; chưa xác nhận thuật toán từ JAR.

| File (dưới Utils) | Field nguồn | Nguồn giá trị | Điều kiện | Bằng chứng |
|---|---|---|---|---|
| `SerialNo` | `j.P` | Serial: 14 ký tự hex viết thường, sinh bởi `j.F()` | Luôn, sau khi precheck thành công | [com.package.X:100](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/078_com.package.X.txt:100>) |
| `GLVendor` | `j.B` | GPU vendor từ hồ sơ model (`a.c()`) | Luôn, sau khi precheck thành công | [com.package.X:111](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/078_com.package.X.txt:111>) |
| `GLRender` | `j.z` | GPU renderer từ hồ sơ model (`a.D()`) | Luôn, sau khi precheck thành công | [com.package.X:122](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/078_com.package.X.txt:122>) |
| `GLVersion` | `j.O` | Chuỗi GLVersion từ `ha.anyValidIdentifierName()` | Luôn, sau khi precheck thành công | [com.package.X:133](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/078_com.package.X.txt:133>) |
| `lat` | `j.e` | Latitude theo quốc gia/vị trí (`e.G()`) | Preferences mCheckBoxLocation == false | [com.package.X:151](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/078_com.package.X.txt:151>) |
| `lon` | `j.q` | Longitude theo quốc gia/vị trí (`e.L()`) | Preferences mCheckBoxLocation == false | [com.package.X:162](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/078_com.package.X.txt:162>) |
| `realtime` | `j.R` | Chuỗi số từ `ma.C`, bộ tạo uptime `Aa` | Preferences mCheckBoxLocation == false | [com.package.X:173](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/078_com.package.X.txt:173>) |
| `model` | `j.d` | Model từ hồ sơ model (`a.anyValidIdentifierName()`) | Luôn, sau khi precheck thành công | [com.package.X:189](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/078_com.package.X.txt:189>) |
| `wifiName` | `j.w` | Tên Wi-Fi: 9 ký tự trong `ABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890`, từ `j.e()` | Luôn, sau khi precheck thành công | [com.package.X:200](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/078_com.package.X.txt:200>) |
| `BSSID` | `j.j` | BSSID dạng chuỗi sinh bởi `j.E()` | Luôn, sau khi precheck thành công | [com.package.X:211](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/078_com.package.X.txt:211>) |
| `wifiMac` | `j.a` | MAC dạng chuỗi sinh bởi `j.G()` | Luôn, sau khi precheck thành công | [com.package.X:222](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/078_com.package.X.txt:222>) |
| `salt` | `j.r` | 20 byte SecureRandom → 40 ký tự hex (`j.H()`) | Luôn, sau khi precheck thành công | [com.package.X:233](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/078_com.package.X.txt:233>) |
| `IMEI` | `j.t` | IMEI sinh ở `fa`, có số kiểm tra, lưu trong hồ sơ model `a.d()` | Luôn, sau khi precheck thành công | [com.package.X:288](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/078_com.package.X.txt:288>) |
| `Meid` | `j.x` | 14 ký tự đầu IMEI (`a.d().substring(0,14)`) dùng làm MEID | Luôn, sau khi precheck thành công | [com.package.X:299](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/078_com.package.X.txt:299>) |
| `SimOperator` | `j.Ea` | Phần mã carrier lấy từ lựa chọn nhà mạng | Luôn, sau khi precheck thành công | [com.package.X:310](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/078_com.package.X.txt:310>) |
| `CountryCode` | `j.A` | CountryCode theo hồ sơ nhà mạng (`z.anyValidIdentifierName()`) | Luôn, sau khi precheck thành công | [com.package.X:321](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/078_com.package.X.txt:321>) |
| `SimSerial` | `j.i` | SIM serial từ `j.anyValidIdentifierName(j.Ea)`; cùng giá trị cho SimSerial và IccSerialNumber | Luôn, sau khi precheck thành công | [com.package.X:332](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/078_com.package.X.txt:332>) |
| `SubscriberId` | `j.Q` | SubscriberId từ `j.anyValidIdentifierName(j.La,j.Ea)` | Luôn, sau khi precheck thành công | [com.package.X:343](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/078_com.package.X.txt:343>) |
| `IccSerialNumber` | `j.i` | SIM serial từ `j.anyValidIdentifierName(j.Ea)`; cùng giá trị cho SimSerial và IccSerialNumber | Luôn, sau khi precheck thành công | [com.package.X:354](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/078_com.package.X.txt:354>) |
| `PhoneNumber` | `j.La` | Số điện thoại: tiền tố `0` + chuỗi sinh bởi `j.d()` | Luôn, sau khi precheck thành công | [com.package.X:365](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/078_com.package.X.txt:365>) |
| `PhoneNumberMsisdn` | `j.S` | PhoneNumberMsisdn: `z.D()` + cùng chuỗi `j.d()` dùng tạo PhoneNumber, bỏ tiền tố `0` của PhoneNumber | Luôn, sau khi precheck thành công | [com.package.X:376](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/078_com.package.X.txt:376>) |
| `SimOperatorName` | `j.n` | Tên carrier lấy từ lựa chọn nhà mạng | Luôn, sau khi precheck thành công | [com.package.X:387](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/078_com.package.X.txt:387>) |

Ba file `lat`, `lon`, `realtime` chỉ ghi tại đây khi `Preferences.getBoolean("mCheckBoxLocation",false)` trả **false**; khi true, luồng bỏ qua ba bước ghi này. Điều kiện được ghi nguyên nghĩa trong bảng, không suy diễn từ nhãn checkbox.

Ngoài ra có **4 đích ghi do native trả về**, theo bảng sau. Lệnh xây dựng chính xác:

```text
mkdir -p <CryptoUtils.dk()> && echo '<j.FIELD>' > /sdcard/value && mv /sdcard/value <PATH_FROM_NATIVE>
```
| Biểu thức trả đường dẫn | Field nguồn | Nguồn giá trị | Bằng chứng |
|---|---|---|---|
| `CryptoUtils.k_v()` | `j.M` | `ga.L()` (thông tin kernel được tạo) | [com.package.X:244](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/078_com.package.X.txt:244>) |
| `CryptoUtils.k_u()` | `j.g` | `ma.anyValidIdentifierName` (chuỗi uptime được tạo) | [com.package.X:255](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/078_com.package.X.txt:255>) |
| `CryptoUtils.k_ur()` | `j.I` | `ga.anyValidIdentifierName()` (thông tin kernel được tạo) | [com.package.X:266](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/078_com.package.X.txt:266>) |
| `CryptoUtils.k_uv()` | `j.ia` | `ga.c()` (chuỗi phiên bản kernel được tạo) | [com.package.X:277](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/078_com.package.X.txt:277>) |

Đích thứ năm ngoài Utils: `/system/etc/serial`, ghi `CryptoUtils.g(device.D())` bằng `echo "<giá trị>" > /system/etc/serial`. Đường dẫn cụ thể của 4 hàm native và thư mục `dk()` không được suy đoán; mã Java không chứa phần thân những hàm này.

**Các trường không thấy ghi trực tiếp trong Change:** `androidID` có hằng tên file `ia.k` nhưng `X.run()` không dùng đích đó; cũng không thấy `settings put secure android_id`, ghi GAID/Advertising ID hoặc GSF ID. Các nhánh Clear có xóa SSAID và dữ liệu dịch vụ Google; đó là thao tác reset, không phải đặt một giá trị ID cụ thể.

## 3. Nhánh nào chạy lệnh xóa nào?

| Chế độ | Thứ tự xóa trong X.run() |
|---|---|
| `Chỉ Info` | Reset thư mục Utils và thư mục `dk()`; bỏ qua Clear App/Gmail/Format và dọn chung |
| `Clear App` | Reset thư mục → xóa theo packageWipe → xóa SSAID/system settings/system_de/system_ce → dọn chung |
| `Clear Gmail & Apps & Uninstall` | Reset thư mục → xử lý đường dẫn APK Google → pm uninstall theo packageUninstall → xóa nội dung data Google + packageWipe → xóa accounts/recent → dọn chung |
| `Format Data` | Reset thư mục → `twrp format data` → dọn chung → tạo `/data/misc/adb`, đẩy adb_keys |

Các lệnh được truyền trực tiếp vào `IDevice.executeShellCommand(...)` qua ddmlib; JAR không ghép thêm `su -c`. Phần sửa/xóa này diễn ra sau khi reboot recovery và mount/remount TWRP.

## 4. Lệnh reset thư mục — mọi chế độ

```text
rm -rf /system_root/system/Utils && mkdir -p /system_root/system/Utils
```
```text
rm -rf <CryptoUtils.dk()> && mkdir -p <CryptoUtils.dk()>
```
`<...>` là phần thay thế biểu thức, không phải ký tự literal gửi tới Android. Hai lệnh xóa/thành lập lại thư mục này vẫn chạy với Chỉ Info.

## 5. Clear App — cấu hình hiện tại

`data/info/packageWipe` hiện có đúng một dòng: `com.shopee.vn`. Lệnh dưới đây được ghép thành **một chuỗi**, giữ nguyên thứ tự và lần xuất hiện lặp của `/sdcard/Android/data/com.shopee.vn`:

```text
rm -rf /sdcard/Android/data/com.shopee.vn && rm -rf /data/data/com.shopee.vn && rm -rf /data/user_de/0/com.shopee.vn && rm -rf /data/user/0/com.shopee.vn && rm -rf /sdcard/Android/data/com.shopee.vn && rm -rf /data/misc/profiles/ref/com.shopee.vn && rm -rf /data/misc/profiles/cur/0/com.shopee.vn && rm -rf /data_mirror/ref_profiles/com.shopee.vn && rm -rf /data_mirror/data_de/null/0/com.shopee.vn && rm -rf /data_mirror/data_ce/null/0/com.shopee.vn && rm -rf /data_mirror/cur_profiles/0/com.shopee.vn
```
Ngay sau vòng xóa package, mã gửi một lệnh riêng:

```text
rm -rf /data/system/users/0/settings_ssaid* && rm -rf /data/system/users/0/settings_system* && rm -rf /data/system_de/* && rm -rf /data/system_ce/*
```
Các lệnh nối `&&` chỉ tiếp tục khi lệnh trước thành công; lệnh reset hệ thống là một lần gửi riêng. Clear App xóa cả thư mục app, không chỉ nội dung `/*`.

## 6. Clear Gmail & Apps & Uninstall

### 6.1. Xử lý đường dẫn APK Google

Khi `X.run()` gọi helper với tham số boolean **false**, helper xử lý ba package: `com.google.android.gms`, `com.android.vending`, `com.android.webview`. Mẫu lệnh:

```text
find /data/app -name *<PACKAGE>*
mkdir -p <NEW_PATH>
cp -r <OLD_PATH>/* <NEW_PATH>/
find /data/app -name *<PACKAGE>*
rm -rf <OLD_PATH>
```
`rm -rf <OLD_PATH>` chỉ được gửi nếu kết quả tìm lại chứa `<NEW_PATH>`. Với nhánh một kết quả, mẫu find kiểm tra là `find /data/app -name  *<PACKAGE>*` (hai dấu cách sau `-name`). Đường dẫn mới có dạng `/data/app/~~<random22>==/<PACKAGE>-<random22>==`. Đây là xóa đường dẫn APK cũ sau bước copy, khác với xóa data app.

### 6.2. Gỡ app theo danh sách

```text
pm uninstall <PACKAGE>
```
`data/info/packageUninstall` hiện **0 byte**, nên vòng này không gửi lệnh gỡ package nào với cấu hình hiện tại.

### 6.3. Xóa data Google và app

Với mỗi `<P>`, mã ghép đúng chuỗi sau; khác Clear App ở chỗ có hậu tố `/*`:

```text
rm -rf /data/data/<P>/* && rm -rf /data/user_de/0/<P>/* && rm -rf /data/user/0/<P>/* && rm -rf /sdcard/Android/data/<P>/* && rm -rf /data/misc/profiles/ref/<P>/* && rm -rf /data/misc/profiles/cur/0/<P>/* && rm -rf /data_mirror/ref_profiles/<P>/* && rm -rf /data_mirror/data_de/null/0/<P>/* && rm -rf /data_mirror/data_ce/null/0/<P>/* && rm -rf /data_mirror/cur_profiles/0/<P>/*
```
Danh sách ở lần gọi đầu gồm 18 package cố định, rồi thêm `packageWipe` hiện tại:

```text
com.android.vending
com.google.android.gms
com.android.chrome
com.google.android.gm
com.google.android.youtube
com.google.android.apps.books
com.google.android.gsf
com.google.android.gsf.login
com.google.android.ext.services
com.google.android.googlequicksearchbox
com.google.android.onetimeinitializer
com.google.android.ext.shared
com.google.android.webview
com.android.webview
com.google.android.gms.location.history
com.google.android.syncadapters.contacts
com.google.android.ims
com.google.android.calendar
com.shopee.vn
```
Mã gọi `Ha.O.addAll(packageWipe)` trên danh sách static, nên các lần gọi tiếp theo trong cùng phiên có thể lặp thêm mục packageWipe. File TXT kèm báo cáo chứa lệnh đã mở rộng cho từng package của lần gọi đầu.

### 6.4. Xóa tài khoản và tác vụ gần đây

```text
rm -rf /data/system_ce/0/accounts* && rm -rf /data/system_ce/0/recent* && rm -rf /data/system_ce/0/launch_params && rm -rf /data/system_de/0/accounts* && rm -rf /data/system_de/0/persisted_taskIds.txt
```
## 7. Dọn chung — chạy trong ba chế độ có Clear/Format

### 7.1. Xóa các mục bộ nhớ dùng chung

```text
ls -1 /sdcard/
```
Java tách kết quả theo newline. Với mỗi `<ENTRY>`, nếu **`"RomInstall,timezone,Backup".contains(ENTRY)` là false**, mã gửi:

```text
rm -rf /sdcard/<ENTRY>
```
Phép giữ lại là **kiểm tra substring**, không phải so tên chính xác trong một tập ba mục. Ví dụ `DCIM`, `Download`, `Pictures` không khớp chuỗi giữ lại thì bị đưa vào lệnh xóa nếu chúng xuất hiện trong kết quả liệt kê. Đây không phải lệnh `rm -rf /sdcard/*`; tool gửi từng mục một.

### 7.2. Lệnh xóa dữ liệu hệ thống nguyên văn

```text
rm -rf /data/system/graphicsstats/* && rm -rf /data/system/dropbox/* && rm -rf /data/system/netstats/* && rm -rf /data/system/procstats/* && rm -rf /data/system/usagestats/* && rm -rf /data/system/syncmanager-log/* && rm -rf /data/system/log-files.xml && rm -rf /data/system/last-header.txt && rm -rf /data/system/last-fstrim && rm -rf /data/system/entropy.dat && rm -rf /data/system/appops.xml && rm -rf /data/system/cachequota.xml && rm -rf /data/system/device_policies.xml && rm -rf /data/system/diskstats_cache.json && rm -rf /data/system/job && rm -rf /data/system/notification_log* && rm -rf /data/system/profiles.xml && rm -rf /data/system/recoverablekeystore* && rm -rf /data/system/slice && rm -rf /data/system/sync && rm -rf /data/system/watchlist* && rm -rf /data/system/uiderrors.txt && rm -rf /data/system/netpolicy.xml && rm -rf /data/system/users/0/settings_ssaid.xml && rm -rf /data/system/users/0/registered_services && rm -rf /data/system/users/0/runtime-permissions.xml && rm -rf /data/system/package_cache/* && rm -rf /data/local/tmp/* && rm -rf /data/drm && rm -rf /data/anr && rm -rf /data/cache && rm -rf /data/backup && rm -rf /data/tombstones 
```
Các đích trong chuỗi trên theo đúng thứ tự:

| STT | Đích rm -rf |
|---|---|
| 1 | `/data/system/graphicsstats/*` |
| 2 | `/data/system/dropbox/*` |
| 3 | `/data/system/netstats/*` |
| 4 | `/data/system/procstats/*` |
| 5 | `/data/system/usagestats/*` |
| 6 | `/data/system/syncmanager-log/*` |
| 7 | `/data/system/log-files.xml` |
| 8 | `/data/system/last-header.txt` |
| 9 | `/data/system/last-fstrim` |
| 10 | `/data/system/entropy.dat` |
| 11 | `/data/system/appops.xml` |
| 12 | `/data/system/cachequota.xml` |
| 13 | `/data/system/device_policies.xml` |
| 14 | `/data/system/diskstats_cache.json` |
| 15 | `/data/system/job` |
| 16 | `/data/system/notification_log*` |
| 17 | `/data/system/profiles.xml` |
| 18 | `/data/system/recoverablekeystore*` |
| 19 | `/data/system/slice` |
| 20 | `/data/system/sync` |
| 21 | `/data/system/watchlist*` |
| 22 | `/data/system/uiderrors.txt` |
| 23 | `/data/system/netpolicy.xml` |
| 24 | `/data/system/users/0/settings_ssaid.xml` |
| 25 | `/data/system/users/0/registered_services` |
| 26 | `/data/system/users/0/runtime-permissions.xml` |
| 27 | `/data/system/package_cache/*` |
| 28 | `/data/local/tmp/*` |
| 29 | `/data/drm` |
| 30 | `/data/anr` |
| 31 | `/data/cache` |
| 32 | `/data/backup` |
| 33 | `/data/tombstones` |

## 8. Format Data

```text
twrp format data
```
Sau đó mã vẫn chạy mục 7, rồi `mkdir -p /data/misc/adb` và đẩy file `adb_keys`. JAR chỉ gửi lệnh TWRP, không chứa phần triển khai format của recovery.

## 9. Các trường cài đặt sau reboot cũng bị ghi

Sau `sys.boot_completed=1`, các lệnh sau được gửi ở mọi chế độ Change đi đến bước khởi động thành công:

```text
svc wifi disable
settings put system screen_brightness 0 && settings put system accelerometer_rotation 0
svc data enable
cmd overlay enable --user 0 com.android.internal.systemui.navbar.threebutton && cmd overlay disable  --user 0 com.android.internal.systemui.navbar.gestural && cmd notification set_dnd on && cmd netpolicy set restrict-background true
```
| Trường/trạng thái | Giá trị/trạng thái yêu cầu |
|---|---|
| Wi-Fi | Tắt |
| Data di động | Bật |
| `system.screen_brightness` | `0` |
| `system.accelerometer_rotation` | `0` |
| Overlay điều hướng threebutton | Bật cho user 0 |
| Overlay điều hướng gestural | Tắt cho user 0 |
| DND | `on` |
| Restrict background | `true` |

Theo checkbox Tắt Google, mã gửi một trong hai chuỗi sau:

```text
pm uninstall -k --user 0 com.android.vending && pm uninstall -k --user 0 com.google.android.gms && pm uninstall -k --user 0 com.google.android.googlequicksearchbox
```
```text
pm install-existing com.android.vending && pm install-existing com.google.android.gms && pm install-existing com.google.android.googlequicksearchbox
```
`-k` yêu cầu giữ data/cache; không gộp lệnh này với lệnh xóa data của các nhánh Clear.

## 10. Bằng chứng và giới hạn

- Trình tự/nhánh Clear: [com.package.X:430](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/078_com.package.X.txt:430>).
- Xóa package/Gmail: [com.package.Ha:1513](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:1513>).
- Clear App: [com.package.Ha:2158](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:2158>).
- Dọn chung: [com.package.Ha:2786](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/021_com.package.Ha.txt:2786>).
- Lệnh sau reboot: [com.package.y:1152](<D:/[12]-Pchanger-S9-4.4/jar-analysis/decoded/073_com.package.y.txt:1152>).

Không có bằng chứng trong đường gọi JAR này rằng IMEI modem, EFS/NVRAM hay MAC chip phần cứng bị sửa. Việc app nhìn thấy bộ thông tin đã ghi còn phụ thuộc ROM/module Android. Không có phần thân native trong JAR để xác định mọi đường dẫn/thuật toán. Không thể liệt kê giá trị ngẫu nhiên cụ thể hay tên khóa đầy đủ trên một điện thoại khi chưa có file/trạng thái của điện thoại đó.

Đính kèm: `truong-va-lenh-chinh-xac.json` chứa bảng dữ liệu; `lenh-xoa-data-nguyen-van.txt` chứa chuỗi lệnh, gồm toàn bộ 19 lệnh data Google/app đã mở rộng ở lần gọi đầu. Các file chỉ dùng để đọc/đối chiếu.
