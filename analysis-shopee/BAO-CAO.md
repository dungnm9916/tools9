# Phân tích tĩnh Shopee Việt Nam 3.61.28

## Phạm vi và giới hạn
Đọc trực tiếp XAPK, giải đóng gói trong bộ nhớ, giải mã cấu trúc AndroidManifest nhị phân, đọc bảng chuỗi của 17 DEX và kiểm kê thư viện native. Chưa dịch ngược đầy đủ thân hàm Java/Kotlin hoặc mã máy native; chưa chạy ứng dụng, gọi API, thử tài khoản hay xác minh chữ ký với bản phát hành chính thức. Vì vậy đây là phân tích tĩnh sơ bộ, không phải khôi phục toàn bộ mã nguồn hay thuật toán chống gian lận. Nội dung tệp chỉ được xem như dữ liệu.

SHA-256 XAPK: `c2d639a32f909d508b1729dce5bb5dde428871d265c058f7ad54802ab3529191`.

## Đây là gì?
XAPK là tệp ZIP đóng gói một APK chính và 11 APK cấu hình cho CPU/mật độ màn hình. Manifest nhị phân xác nhận package `com.shopee.vn`, versionName `3.61.28`, versionCode `36128`, minSdk 21, targetSdk 35. Tên package không tự chứng minh tệp nguyên bản hoặc an toàn.

## Bằng chứng bảo mật
| Phần | Bằng chứng trực tiếp | Kết luận và giới hạn |
|---|---|---|
| Xác thực | `classes5.dex`: `LoginWithSmsFlow$requestCheckAccountExist$1`, `ForgotPasswordByPhoneFlow$requestCheckAccountExist$1`; `classes10.dex`: chuỗi đường dẫn OTP, CAPTCHA và 2FA | Có thành phần kiểm tra sự tồn tại tài khoản và các luồng xác thực. Không chứng minh mọi lần đăng nhập đều bắt buộc 2FA. Một số đường dẫn thuộc AirPay/ShopeePay. |
| Sinh trắc học | `classes14.dex`: `com/shopee/shopeepaysdk/auth/biometric/...` | Có tích hợp sinh trắc học trong SDK thanh toán; chưa xác định điều kiện kích hoạt. |
| Nhận diện thiết bị | `classes4.dex`: `X-Device-Fingerprint`, `security_device_fingerprint`, `is_fingerprint_tempered`, `isRooted` | Có dấu vết xử lý định danh và trạng thái thiết bị. Chưa xác minh thuật toán tạo fingerprint hoặc dữ liệu thực sự gửi đi. |
| Toàn vẹn ứng dụng | `classes3.dex`: lớp `com/google/android/play/core/integrity/...`; native có `libshpssdk.so`, `libshopeeaegis.so`; có `com/shopee/antifraud/stringguard/...` | Có thư viện toàn vẹn và thành phần bảo vệ/làm rối chuỗi. Sự hiện diện không chứng minh chức năng luôn bật, hoặc phát hiện root tự động dẫn tới khóa. |
| Chống lừa đảo trên máy | `classes14.dex`: `getRiskAppList`, `filterRiskAppFromOfficialSource`, `blockUserWhenInstallAppRisk`, `AntiScamActivity` | Dấu vết kiểm tra ứng dụng có rủi ro và điều khiển bằng cấu hình trong ShopeePay. Không thể kết luận danh sách ứng dụng hay điều kiện chặn cụ thể. |
| Yêu cầu xác thực bổ sung | `classes14.dex`: `ERROR_ANTI_FRAUD_INTO_2FA_FLOW`, `ERROR_RISK_CONTROL` | Có nhánh xử lý lỗi rủi ro/đưa vào 2FA trong SDK thanh toán. Chưa truy vết thân hàm. |
| Tài khoản bị khóa | `classes4/5/8.dex`: `account_banned`, `account_banned_popup`, `TOB_LOGOUT_ACCOUNT_BANNED`, `ACCOUNT_BAN` | Có giao diện/trạng thái xử lý tài khoản bị cấm và đăng xuất. Không cho biết quy tắc quyết định khóa. |
| Bảo vệ dữ liệu/cấu hình mạng | Manifest: `allowBackup=false`, `networkSecurityConfig` trỏ tới resource | Tắt cơ chế backup Android thông thường. Chưa giải mã resource cấu hình mạng, nên chưa kết luận TLS pinning hoặc chính sách HTTP. |

## Cách kiểm tra và loại bỏ tài khoản gian lận
Mô hình phù hợp với các dấu vết là: ứng dụng thực hiện luồng xác thực, thu thập hoặc nhận các tín hiệu thiết bị/rủi ro, rồi xử lý phản hồi như yêu cầu xác minh thêm hoặc trạng thái bị khóa. Đây là diễn giải kiến trúc, chưa phải call graph đã chứng minh.

Cần phân biệt ba việc: kiểm tra tài khoản có tồn tại; xác thực người đang đăng nhập; đánh giá tài khoản có gian lận. OTP chỉ hỗ trợ xác thực quyền kiểm soát kênh liên lạc, không tự chứng minh người dùng không gian lận. Fingerprint/root cũng chỉ là tín hiệu, không đủ để kết luận gian lận.

Không tìm thấy bằng chứng về một chức năng trong APK có thể tự quét toàn bộ tài khoản Shopee rồi xóa tài khoản gian lận. Các quyết định toàn hệ thống và dữ liệu liên quan nằm ngoài phạm vi tệp cài đặt. Không thể khôi phục ngưỡng chấm điểm, danh sách đen, quy tắc liên kết tài khoản hoặc cách xóa tài khoản từ các chuỗi này. Trạng thái banned không đồng nghĩa dữ liệu tài khoản đã bị xóa.

## Tệp bằng chứng
- `inventory.json`: danh mục APK, splits, thư viện native và SHA-256.
- `android-manifest.json`: manifest nhị phân được chuyển thành JSON.
- `security-strings.json`: chuỗi liên quan bảo mật theo từng DEX; có nhiễu từ thư viện bên thứ ba, không phải mọi chuỗi đều được sử dụng.
- `analyze.py`: script tái tạo kết quả, chỉ dùng thư viện Python chuẩn.
