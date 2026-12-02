# Đối chiếu từng matcher Build của Pchanger 4.4

Sinh từ contract trích bytecode và mã writer HChanger hiện tại. Không phải kết quả chạy điện thoại.

| Matcher Pchanger | Giá trị/nguồn Pchanger | HChanger hiện tại |
|---|---|---|
| `.date=` | Ngày build từ `j.l()`; định dạng `EEE MMM dd HH:mm:ss z yyyy` | Chưa có writer tương đương |
| `.utc=` | Epoch giây do `j.h()` tạo từ thời gian hiện tại trừ số ngày ngẫu nhiên | Chưa có writer tương đương |
| `.fingerprint=` | Fingerprint ghép từ brand, product, Android release, build ID và incremental | Có ro.build.fingerprint; không sửa mọi partition fingerprint |
| `.id=` | Build ID sinh bởi `j.anyValidIdentifierName()` | Chưa có writer tương đương |
| `.tags=` | Cố định `release-keys` | Chưa có writer tương đương |
| `.type=` | Cố định `user` | Chưa có writer tương đương |
| `.incremental=` | Chuỗi incremental sinh bởi `j.a()` | Chưa có writer tương đương |
| `.release=` | Cố định `12` | Chưa có writer tương đương |
| `.brand=` | Brand từ hồ sơ model (`a.K()`) | Có ro.product.brand và system/system_ext tương ứng |
| `.device=` | Product từ hồ sơ model (`a.L()`) | Có ro.product.device và system/system_ext tương ứng |
| `.manufacturer=` | Manufacturer từ hồ sơ model (`a.C()`) | Có ro.product.manufacturer và system/system_ext tương ứng |
| `.model=` | Model từ hồ sơ model (`a.anyValidIdentifierName()`) | Có ro.product.model và system/system_ext tương ứng |
| `.name=` | Product từ hồ sơ model (`a.L()`) | Có ro.product.name; không thay mọi khóa có đuôi .name |
| `.user=` | Cố định `user` | Chưa có writer tương đương |
| `.host=` | Host sinh ngẫu nhiên bởi `j.j()` | Chưa có writer tương đương |
| `.flavor=` | `aosp_` + product (`j.v`) + `-user` | Chưa có writer tương đương |
| `.locale=` | Locale theo quốc gia (`e.I()`) | Chưa có writer tương đương |
| `.lang=` | Locale theo quốc gia (`e.I()`) | Chưa có writer tương đương |
| `pchanger.timezone=` | Timezone theo quốc gia (`e.F()`) | Chưa có writer tương đương |
| `.product=` | Product từ hồ sơ model (`a.L()`) | Chưa có writer tương đương |
| `.description=` | Description ghép product, release, build ID, incremental | Chưa có writer tương đương |
| `.baseband=` | Chuỗi baseband sinh bởi `j.f()` | Chưa có writer tương đương |
| `.bootloader=` | Bằng `j.Y` (incremental) | Chưa có writer tương đương |
| `.serialno2=` | Serial: 14 ký tự hex viết thường, sinh bởi `j.F()` | Chưa có writer tương đương |
| `.secure=` | Cố định `1` | Chưa có writer tương đương |
| `.debuggable=` | Cố định `0` | Chưa có writer tương đương |
| `.PDA=` | Chuỗi incremental sinh bởi `j.a()` | Chưa có writer tương đương |
| `ro.treble.enabled=` | Cố định `true` | Chưa có writer tương đương |
| `.did=` | DID sinh bởi `j.L()` | Chưa có writer tương đương |
| `.ap_serial=` | AP serial sinh bởi `j.K()` | Chưa có writer tương đương |
| `.hardware=` | AP serial sinh bởi `j.K()` | Build schema nhận nhưng writer từ chối; identity.platform là đường khác |
| `.wifimac=` | MAC dạng chuỗi sinh bởi `j.G()` | Chưa có writer tương đương |
| `.wifiname=` | Tên Wi-Fi: 9 ký tự trong `ABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890`, từ `j.e()` | Chưa có writer tương đương |
| `.bssid=` | BSSID dạng chuỗi sinh bởi `j.E()` | Chưa có writer tương đương |
| `pchanger.webview=` | Chuỗi WebView/User-Agent từ `H.anyValidIdentifierName(g,false)` | Chưa có writer tương đương |
| `pchanger.gps=` | Giá trị sinh bởi `p.D()`; chỉ xác nhận nguồn này, không diễn giải thành tọa độ GPS | Có extended gps.*; không cùng khóa/định dạng gốc |
| `ro.product.board=` | CPU/board từ hồ sơ model (`a.G()`) | Build schema nhận nhưng writer từ chối |
| `ro.boot.vbmeta.digest=` | 32 byte SecureRandom → 64 ký tự hex (`j.I()`) | Chưa có writer tương đương |
| `.platform=` | CPU/board từ hồ sơ model (`a.G()`) | identity.platform có trong schema; không có vendor build.prop writer |

Không dùng số matcher để tính % tương đồng: một matcher có thể khớp nhiều thuộc tính và phụ thuộc file ROM.
