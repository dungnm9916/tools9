from pathlib import Path
import re, json, hashlib

ROOT=Path(__file__).parent
def file(cls):
    return next(f for f in (ROOT/'decoded').iterdir() if f.name.split('_',1)[1]==cls+'.txt')
def method(cls,signature):
    s=file(cls).read_text(encoding='utf-8');a=s.index('  '+signature)
    b=s.find('\n  public ',a+10)
    if b<0:b=len(s)
    return s[a:b].splitlines(),s[:a].count('\n')+1
def decoded(line):
    m=re.search(r'// DECODED (".*")$',line)
    return json.loads(m[1]) if m else None
def source_link(cls,line):
    p=file(cls).resolve().as_posix()
    return f'[{cls}:{line}](<{p}:{line}>)'

descriptions={
 'ja':'Ngày build từ `j.l()`; định dạng `EEE MMM dd HH:mm:ss z yyyy`',
 'anyValidIdentifierName':'Epoch giây do `j.h()` tạo từ thời gian hiện tại trừ số ngày ngẫu nhiên',
 'W':'Fingerprint ghép từ brand, product, Android release, build ID và incremental',
 'K':'Build ID sinh bởi `j.anyValidIdentifierName()`',
 'X':'Cố định `release-keys`','k':'Cố định `user`','Y':'Chuỗi incremental sinh bởi `j.a()`',
 'o':'Cố định `12`','p':'Brand từ hồ sơ model (`a.K()`)',
 'v':'Product từ hồ sơ model (`a.L()`)',
 'G':'Manufacturer từ hồ sơ model (`a.C()`)',
 'd':'Model từ hồ sơ model (`a.anyValidIdentifierName()`)',
 'u':'Cố định `user`','Z':'Host sinh ngẫu nhiên bởi `j.j()`',
 'D':'Locale theo quốc gia (`e.I()`)', 'y':'Timezone theo quốc gia (`e.F()`)',
 'H':'Description ghép product, release, build ID, incremental',
 'N':'Chuỗi baseband sinh bởi `j.f()`',
 'f':'Bằng `j.Y` (incremental)',
 'P':'Serial: 14 ký tự hex viết thường, sinh bởi `j.F()`',
 'c':'DID sinh bởi `j.L()`','U':'AP serial sinh bởi `j.K()`',
 'a':'MAC dạng chuỗi sinh bởi `j.G()`',
 'w':'Tên Wi-Fi: 9 ký tự trong `ABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890`, từ `j.e()`',
 'j':'BSSID dạng chuỗi sinh bởi `j.E()`',
 'l':'Chuỗi WebView/User-Agent từ `H.anyValidIdentifierName(g,false)`',
 'C':'Giá trị sinh bởi `p.D()`; chỉ xác nhận nguồn này, không diễn giải thành tọa độ GPS',
 'E':'CPU/board từ hồ sơ model (`a.G()`)',
 'F':'32 byte SecureRandom → 64 ký tự hex (`j.I()`)',
 'B':'GPU vendor từ hồ sơ model (`a.c()`)',
 'z':'GPU renderer từ hồ sơ model (`a.D()`)',
 'O':'Chuỗi GLVersion từ `ha.anyValidIdentifierName()`',
 'e':'Latitude theo quốc gia/vị trí (`e.G()`)',
 'q':'Longitude theo quốc gia/vị trí (`e.L()`)',
 'R':'Chuỗi số từ `ma.C`, bộ tạo uptime `Aa`',
 'r':'20 byte SecureRandom → 40 ký tự hex (`j.H()`)',
 't':'IMEI sinh ở `fa`, có số kiểm tra, lưu trong hồ sơ model `a.d()`',
 'x':'14 ký tự đầu IMEI (`a.d().substring(0,14)`) dùng làm MEID',
 'Ea':'Phần mã carrier lấy từ lựa chọn nhà mạng',
 'A':'CountryCode theo hồ sơ nhà mạng (`z.anyValidIdentifierName()`)',
 'i':'SIM serial từ `j.anyValidIdentifierName(j.Ea)`; cùng giá trị cho SimSerial và IccSerialNumber',
 'Q':'SubscriberId từ `j.anyValidIdentifierName(j.La,j.Ea)`',
 'La':'Số điện thoại: tiền tố `0` + chuỗi sinh bởi `j.d()`',
 'S':'PhoneNumberMsisdn: `z.D()` + cùng chuỗi `j.d()` dùng tạo PhoneNumber, bỏ tiền tố `0` của PhoneNumber',
 'n':'Tên carrier lấy từ lựa chọn nhà mạng',
 'M':'`ga.L()` (thông tin kernel được tạo)',
 'g':'`ma.anyValidIdentifierName` (chuỗi uptime được tạo)',
 'I':'`ga.anyValidIdentifierName()` (thông tin kernel được tạo)',
 'ia':'`ga.c()` (chuỗi phiên bản kernel được tạo)',
}

def props(signature):
    lines,start=method('com.package.Ha',signature);out=[]
    for i,line in enumerate(lines):
        key=decoded(line)
        if key is None or not key.endswith('='):continue
        segment=[]
        for x in lines[i+1:i+20]:
            segment.append(x)
            if '#519 ' in x:break
            val=decoded(x)
            if val is not None and val not in ('1','0','true'):break
        if not segment or '#519 ' not in segment[-1]:continue
        f=next((re.search(r'Field com/package/j\.(\w+):',x)[1] for x in segment if 'Field com/package/j.' in x),None)
        value=('j.'+f) if f else next(decoded(x) for x in segment if decoded(x) is not None)
        desc=descriptions.get(f,'Cố định `'+value+'`')
        if key=='.flavor=':value='"aosp_" + '+value+' + "-user"';desc='`aosp_` + product (`j.v`) + `-user`'
        out.append({'match':key,'value':value,'description':desc,'line':start+i})
    return out

main=props('public static java.lang.String D(com.android.ddmlib.IDevice, com.package.j, java.lang.String);')
vendor=props('public static java.lang.String anyValidIdentifierName(com.android.ddmlib.IDevice, com.package.j, java.lang.String);')
assert len(main)==38 and len(vendor)==15,(len(main),len(vendor))

ialines=file('com.package.ia').read_text(encoding='utf-8').splitlines();names={}
for i,l in enumerate(ialines):
    val=decoded(l)
    if val is None:continue
    f=next((re.search(r'Field (\w+):',x)[1] for x in ialines[i+1:i+8] if 'putstatic' in x),None)
    if f:names[f]=val

xl=file('com.package.X').read_text(encoding='utf-8').splitlines();last=None;direct=[];native=[]
for i,l in enumerate(xl):
    m=re.search(r'Field com/package/j\.(\w+):',l)
    if m:last=m[1]
    m=re.search(r'Field com/package/ia\.(\w+):',l)
    if m and 'getstatic' in l and m[1]!='a':
        name=names[m[1]]
        direct.append({'file':'/system_root/system/Utils/'+name,'field':'j.'+last,'description':descriptions[last],
                       'condition':'Preferences mCheckBoxLocation == false' if name in ('lat','lon','realtime') else 'Luôn, sau khi precheck thành công',
                       'line':i+1})
    m=re.search(r'Method com/example/fxproject/CryptoUtils\.(k_v|k_u|k_ur|k_uv):',l)
    if m:native.append({'path_expression':'CryptoUtils.'+m[1]+'()','field':'j.'+last,'description':descriptions[last],'line':i+1})
assert len(direct)==22 and len(native)==4

entries=json.loads((ROOT/'strings.json').read_text(encoding='utf-8'))
allha=[e for e in entries if e['class']=='com.package.Ha']
common=next(e for e in allha if e['value'].startswith('rm -rf /data/system/graphicsstats/'))
reset=next(e for e in allha if e['value'].startswith('rm -rf /data/system/users/0/settings_ssaid*'))
accounts=next(e for e in allha if e['value'].startswith('rm -rf /data/system_ce/0/accounts*'))
gapps=[e['value'] for e in allha if e['method']=='<clinit>' and e['value'].startswith('com.')]
assert len(gapps)==18
wipe=(ROOT.parent/'data/info/packageWipe').read_text(encoding='utf-8').splitlines()
uninstall=(ROOT.parent/'data/info/packageUninstall').read_text(encoding='utf-8').splitlines()
app_paths=['/sdcard/Android/data/{P}','/data/data/{P}','/data/user_de/0/{P}','/data/user/0/{P}',
 '/sdcard/Android/data/{P}','/data/misc/profiles/ref/{P}','/data/misc/profiles/cur/0/{P}',
 '/data_mirror/ref_profiles/{P}','/data_mirror/data_de/null/0/{P}','/data_mirror/data_ce/null/0/{P}',
 '/data_mirror/cur_profiles/0/{P}']
full_paths=['/data/data/{P}/*','/data/user_de/0/{P}/*','/data/user/0/{P}/*','/sdcard/Android/data/{P}/*',
 '/data/misc/profiles/ref/{P}/*','/data/misc/profiles/cur/0/{P}/*','/data_mirror/ref_profiles/{P}/*',
 '/data_mirror/data_de/null/0/{P}/*','/data_mirror/data_ce/null/0/{P}/*','/data_mirror/cur_profiles/0/{P}/*']
def chain(paths,p):return ' && '.join('rm -rf '+x.replace('{P}',p) for x in paths)

commands={
 'all_modes_reset_utils':'rm -rf /system_root/system/Utils && mkdir -p /system_root/system/Utils',
 'all_modes_reset_native_directory':'rm -rf <CryptoUtils.dk()> && mkdir -p <CryptoUtils.dk()>',
 'clear_app_package_template':chain(app_paths,'<P>'),
 'clear_app_current_packages':{p:chain(app_paths,p) for p in wipe},
 'clear_app_reset_system':reset['value'],
 'clear_gmail_package_template':chain(full_paths,'<P>'),
 'clear_gmail_packages_first_call':gapps+wipe,
 'clear_gmail_accounts':accounts['value'],
 'common_list_sdcard':'ls -1 /sdcard/',
 'common_remove_sdcard_template':'rm -rf /sdcard/<ENTRY>',
 'common_sdcard_keep_test':'"RomInstall,timezone,Backup".contains(ENTRY)',
 'common_cleanup':common['value'],
 'format_data':'twrp format data',
 'uninstall_template':'pm uninstall <P>',
 'uninstall_current_packages':uninstall,
 'relocate_google_apps_search':'find /data/app -name *<GOOGLE_PACKAGE>*',
 'relocate_google_apps_make':'mkdir -p <NEW_PATH>',
 'relocate_google_apps_copy':'cp -r <OLD_PATH>/* <NEW_PATH>/',
 'relocate_google_apps_remove_old':'rm -rf <OLD_PATH>',
}
sha=hashlib.sha256((ROOT.parent/'Pchanger-4.4.jar').read_bytes()).hexdigest()
data={'jar_sha256':sha,'build_prop_main_matchers':main,'build_prop_vendor_matchers':vendor,
 'direct_files':direct,'native_path_writes':native,'commands':commands,
 'config_packageWipe':wipe,'config_packageUninstall':uninstall}
(ROOT/'truong-va-lenh-chinh-xac.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
raw=[]
for label,cmd in commands.items():
    raw.append('['+label+']')
    raw.append(json.dumps(cmd,ensure_ascii=False) if not isinstance(cmd,str) else cmd)
    raw.append('')
raw.append('[clear_gmail_expanded_first_call]')
raw.extend(chain(full_paths,p) for p in gapps+wipe)
(ROOT/'lenh-xoa-data-nguyen-van.txt').write_text('\n'.join(raw),encoding='utf-8')

out=[]
def add(s=''):out.append(s)
def code(s):add('```text\n'+s+'\n```')
add('# Báo cáo chính xác các trường và lệnh — Pchanger-4.4.jar\n')
add('Phạm vi: đường gọi **Change Info → y.D(Map) → X.run()**, cùng cấu hình hiện có trong thư mục. Đây là phân tích tĩnh, không thực thi ứng dụng hoặc lệnh Android. SHA-256 JAR: `'+sha+'`.\n')
add('“Được thay đổi” trong báo cáo có nghĩa mã **gửi lệnh ghi/xóa**. Không có bản build.prop trước/sau hoặc thiết bị để xác nhận từng lệnh thực sự thành công. Tên thuộc tính đầy đủ phụ thuộc file trên điện thoại; bảng dưới ghi **chuỗi khớp chính xác trong mã**, không đoán tên khóa. Giá trị ngẫu nhiên cụ thể phụ thuộc lần Random Info.\n')
add('## 1. Thuộc tính trong build.prop\n')
add('Hàm chung có **38 điều kiện thay giá trị**, áp dụng lần lượt cho bốn file sau:\n')
code('/system_root/system/build.prop\n/vendor/odm/etc/build.prop\n/system_root/system/system_ext/etc/build.prop\n/vendor/vendor_dlkm/etc/build.prop')
add('Mã đọc `cat <FILE>`, tách từng dòng, dùng `line.contains(<chuỗi khớp>)`; giữ phần trước dấu `=` và ghi giá trị mới. Khi nhiều điều kiện có thể khớp, điều kiện đầu tiên thắng. Các dòng chứa chuỗi chữ thường `error` bị bỏ. Dòng không khớp được giữ. Ghi lại bằng `echo "<nội dung mới>" > <FILE>`.\n')
add('| Chuỗi khớp chính xác | Giá trị ghi | Nguồn/ý nghĩa | Bằng chứng |\n|---|---|---|---|')
for r in main:add(f'| `{r["match"]}` | `{r["value"]}` | {r["description"]} | {source_link("com.package.Ha",r["line"])} |')
add('\n**Khóa được bổ sung nếu thiếu:** chỉ ở `/system_root/system/build.prop`, nếu nội dung chưa chứa `ro.boot.serialno2`, thêm tạm `ro.boot.serialno2=bbbbb`; vòng thay giá trị sau đó đổi dòng này thành `j.P`. Nếu chưa chứa `persist.sys.disable_ipv6`, thêm `persist.sys.disable_ipv6=1`. Nếu khóa IPv6 đã tồn tại, hàm này không ép giá trị của nó về 1. Các matcher còn lại không tự thêm khóa khi thiếu.\n')
add('**Nhánh riêng `/vendor/build.prop`:** có 15 điều kiện dưới đây. Điểm khác cần lưu ý: `.hardware=` nhận **CPU/board `j.E`**, còn hàm chung nhận **AP serial `j.U`**.\n')
add('Hai bảng có matcher trùng nhau: tổng cộng **39 chuỗi khớp khác nhau**, không phải 53 trường độc lập. `.platform=` chỉ xuất hiện ở nhánh vendor.\n')
add('| Chuỗi khớp | Giá trị ghi | Nguồn/ý nghĩa | Bằng chứng |\n|---|---|---|---|')
for r in vendor:add(f'| `{r["match"]}` | `{r["value"]}` | {r["description"]} | {source_link("com.package.Ha",r["line"])} |')
add('\nNếu `/vendor/build.prop` thiếu dòng chứa `vendor.sec.rild.libpath2=`, mã thêm `vendor.sec.rild.libpath2=/vendor/lib64/libsec-ril-dsds.so`. **Nếu đã có, giữ giá trị đang có**; không có bước ép thay bằng đường dẫn này.\n')
add('## 2. Những file định danh thực sự được ghi\n')
add('Trong `X.run()` có **22 đích ghi mang tên xác định** dưới `/system_root/system/Utils`. Mỗi giá trị đi qua `CryptoUtils.e(j.<field>)`, rồi gửi dạng `echo "<kết quả e()>" > <FILE>`. `e()` là native ngoài JAR; chưa xác nhận thuật toán từ JAR.\n')
add('| File (dưới Utils) | Field nguồn | Nguồn giá trị | Điều kiện | Bằng chứng |\n|---|---|---|---|---|')
for r in direct:add(f'| `{r["file"].split("/")[-1]}` | `{r["field"]}` | {r["description"]} | {r["condition"]} | {source_link("com.package.X",r["line"])} |')
add('\nBa file `lat`, `lon`, `realtime` chỉ ghi tại đây khi `Preferences.getBoolean("mCheckBoxLocation",false)` trả **false**; khi true, luồng bỏ qua ba bước ghi này. Điều kiện được ghi nguyên nghĩa trong bảng, không suy diễn từ nhãn checkbox.\n')
add('Ngoài ra có **4 đích ghi do native trả về**, theo bảng sau. Lệnh xây dựng chính xác:\n')
code('mkdir -p <CryptoUtils.dk()> && echo \'<j.FIELD>\' > /sdcard/value && mv /sdcard/value <PATH_FROM_NATIVE>')
add('| Biểu thức trả đường dẫn | Field nguồn | Nguồn giá trị | Bằng chứng |\n|---|---|---|---|')
for r in native:add(f'| `{r["path_expression"]}` | `{r["field"]}` | {r["description"]} | {source_link("com.package.X",r["line"])} |')
add('\nĐích thứ năm ngoài Utils: `/system/etc/serial`, ghi `CryptoUtils.g(device.D())` bằng `echo "<giá trị>" > /system/etc/serial`. Đường dẫn cụ thể của 4 hàm native và thư mục `dk()` không được suy đoán; mã Java không chứa phần thân những hàm này.\n')
add('**Các trường không thấy ghi trực tiếp trong Change:** `androidID` có hằng tên file `ia.k` nhưng `X.run()` không dùng đích đó; cũng không thấy `settings put secure android_id`, ghi GAID/Advertising ID hoặc GSF ID. Các nhánh Clear có xóa SSAID và dữ liệu dịch vụ Google; đó là thao tác reset, không phải đặt một giá trị ID cụ thể.\n')
add('## 3. Nhánh nào chạy lệnh xóa nào?\n')
add('| Chế độ | Thứ tự xóa trong X.run() |\n|---|---|\n| `Chỉ Info` | Reset thư mục Utils và thư mục `dk()`; bỏ qua Clear App/Gmail/Format và dọn chung |\n| `Clear App` | Reset thư mục → xóa theo packageWipe → xóa SSAID/system settings/system_de/system_ce → dọn chung |\n| `Clear Gmail & Apps & Uninstall` | Reset thư mục → xử lý đường dẫn APK Google → pm uninstall theo packageUninstall → xóa nội dung data Google + packageWipe → xóa accounts/recent → dọn chung |\n| `Format Data` | Reset thư mục → `twrp format data` → dọn chung → tạo `/data/misc/adb`, đẩy adb_keys |\n')
add('Các lệnh được truyền trực tiếp vào `IDevice.executeShellCommand(...)` qua ddmlib; JAR không ghép thêm `su -c`. Phần sửa/xóa này diễn ra sau khi reboot recovery và mount/remount TWRP.\n')
add('## 4. Lệnh reset thư mục — mọi chế độ\n')
code(commands['all_modes_reset_utils'])
code(commands['all_modes_reset_native_directory'])
add('`<...>` là phần thay thế biểu thức, không phải ký tự literal gửi tới Android. Hai lệnh xóa/thành lập lại thư mục này vẫn chạy với Chỉ Info.\n')
add('## 5. Clear App — cấu hình hiện tại\n')
add('`data/info/packageWipe` hiện có đúng một dòng: `com.shopee.vn`. Lệnh dưới đây được ghép thành **một chuỗi**, giữ nguyên thứ tự và lần xuất hiện lặp của `/sdcard/Android/data/com.shopee.vn`:\n')
for p in wipe:code(chain(app_paths,p))
add('Ngay sau vòng xóa package, mã gửi một lệnh riêng:\n')
code(reset['value'])
add('Các lệnh nối `&&` chỉ tiếp tục khi lệnh trước thành công; lệnh reset hệ thống là một lần gửi riêng. Clear App xóa cả thư mục app, không chỉ nội dung `/*`.\n')
add('## 6. Clear Gmail & Apps & Uninstall\n')
add('### 6.1. Xử lý đường dẫn APK Google\n')
add('Khi `X.run()` gọi helper với tham số boolean **false**, helper xử lý ba package: `com.google.android.gms`, `com.android.vending`, `com.android.webview`. Mẫu lệnh:\n')
code('find /data/app -name *<PACKAGE>*\nmkdir -p <NEW_PATH>\ncp -r <OLD_PATH>/* <NEW_PATH>/\nfind /data/app -name *<PACKAGE>*\nrm -rf <OLD_PATH>')
add('`rm -rf <OLD_PATH>` chỉ được gửi nếu kết quả tìm lại chứa `<NEW_PATH>`. Với nhánh một kết quả, mẫu find kiểm tra là `find /data/app -name  *<PACKAGE>*` (hai dấu cách sau `-name`). Đường dẫn mới có dạng `/data/app/~~<random22>==/<PACKAGE>-<random22>==`. Đây là xóa đường dẫn APK cũ sau bước copy, khác với xóa data app.\n')
add('### 6.2. Gỡ app theo danh sách\n')
code('pm uninstall <PACKAGE>')
add('`data/info/packageUninstall` hiện **0 byte**, nên vòng này không gửi lệnh gỡ package nào với cấu hình hiện tại.\n')
add('### 6.3. Xóa data Google và app\n')
add('Với mỗi `<P>`, mã ghép đúng chuỗi sau; khác Clear App ở chỗ có hậu tố `/*`:\n')
code(commands['clear_gmail_package_template'])
add('Danh sách ở lần gọi đầu gồm 18 package cố định, rồi thêm `packageWipe` hiện tại:\n')
code('\n'.join(gapps+wipe))
add('Mã gọi `Ha.O.addAll(packageWipe)` trên danh sách static, nên các lần gọi tiếp theo trong cùng phiên có thể lặp thêm mục packageWipe. File TXT kèm báo cáo chứa lệnh đã mở rộng cho từng package của lần gọi đầu.\n')
add('### 6.4. Xóa tài khoản và tác vụ gần đây\n')
code(accounts['value'])
add('## 7. Dọn chung — chạy trong ba chế độ có Clear/Format\n')
add('### 7.1. Xóa các mục bộ nhớ dùng chung\n')
code('ls -1 /sdcard/')
add('Java tách kết quả theo newline. Với mỗi `<ENTRY>`, nếu **`"RomInstall,timezone,Backup".contains(ENTRY)` là false**, mã gửi:\n')
code('rm -rf /sdcard/<ENTRY>')
add('Phép giữ lại là **kiểm tra substring**, không phải so tên chính xác trong một tập ba mục. Ví dụ `DCIM`, `Download`, `Pictures` không khớp chuỗi giữ lại thì bị đưa vào lệnh xóa nếu chúng xuất hiện trong kết quả liệt kê. Đây không phải lệnh `rm -rf /sdcard/*`; tool gửi từng mục một.\n')
add('### 7.2. Lệnh xóa dữ liệu hệ thống nguyên văn\n')
code(common['value'])
add('Các đích trong chuỗi trên theo đúng thứ tự:\n')
add('| STT | Đích rm -rf |\n|---|---|')
paths=re.findall(r'rm -rf ([^&]+?)(?= && |$)',common['value'])
for i,p in enumerate(paths,1):add(f'| {i} | `{p.strip()}` |')
add('\n## 8. Format Data\n')
code('twrp format data')
add('Sau đó mã vẫn chạy mục 7, rồi `mkdir -p /data/misc/adb` và đẩy file `adb_keys`. JAR chỉ gửi lệnh TWRP, không chứa phần triển khai format của recovery.\n')
add('## 9. Các trường cài đặt sau reboot cũng bị ghi\n')
add('Sau `sys.boot_completed=1`, các lệnh sau được gửi ở mọi chế độ Change đi đến bước khởi động thành công:\n')
code('svc wifi disable\nsettings put system screen_brightness 0 && settings put system accelerometer_rotation 0\nsvc data enable\ncmd overlay enable --user 0 com.android.internal.systemui.navbar.threebutton && cmd overlay disable  --user 0 com.android.internal.systemui.navbar.gestural && cmd notification set_dnd on && cmd netpolicy set restrict-background true')
add('| Trường/trạng thái | Giá trị/trạng thái yêu cầu |\n|---|---|\n| Wi-Fi | Tắt |\n| Data di động | Bật |\n| `system.screen_brightness` | `0` |\n| `system.accelerometer_rotation` | `0` |\n| Overlay điều hướng threebutton | Bật cho user 0 |\n| Overlay điều hướng gestural | Tắt cho user 0 |\n| DND | `on` |\n| Restrict background | `true` |\n')
add('Theo checkbox Tắt Google, mã gửi một trong hai chuỗi sau:\n')
code('pm uninstall -k --user 0 com.android.vending && pm uninstall -k --user 0 com.google.android.gms && pm uninstall -k --user 0 com.google.android.googlequicksearchbox')
code('pm install-existing com.android.vending && pm install-existing com.google.android.gms && pm install-existing com.google.android.googlequicksearchbox')
add('`-k` yêu cầu giữ data/cache; không gộp lệnh này với lệnh xóa data của các nhánh Clear.\n')
add('## 10. Bằng chứng và giới hạn\n')
add('- Trình tự/nhánh Clear: '+source_link('com.package.X',430)+'.\n- Xóa package/Gmail: '+source_link('com.package.Ha',1513)+'.\n- Clear App: '+source_link('com.package.Ha',2158)+'.\n- Dọn chung: '+source_link('com.package.Ha',2786)+'.\n- Lệnh sau reboot: '+source_link('com.package.y',1152)+'.\n')
add('Không có bằng chứng trong đường gọi JAR này rằng IMEI modem, EFS/NVRAM hay MAC chip phần cứng bị sửa. Việc app nhìn thấy bộ thông tin đã ghi còn phụ thuộc ROM/module Android. Không có phần thân native trong JAR để xác định mọi đường dẫn/thuật toán. Không thể liệt kê giá trị ngẫu nhiên cụ thể hay tên khóa đầy đủ trên một điện thoại khi chưa có file/trạng thái của điện thoại đó.\n')
add('Đính kèm: `truong-va-lenh-chinh-xac.json` chứa bảng dữ liệu; `lenh-xoa-data-nguyen-van.txt` chứa chuỗi lệnh, gồm toàn bộ 19 lệnh data Google/app đã mở rộng ở lần gọi đầu. Các file chỉ dùng để đọc/đối chiếu.\n')
(ROOT/'bao-cao-truong-va-lenh-chinh-xac.md').write_text('\n'.join(out),encoding='utf-8')
print(json.dumps({'main_matchers':len(main),'vendor_matchers':len(vendor),'named_utils_files':len(direct),
 'native_path_writes':len(native),'common_cleanup_targets':len(paths),'gmail_first_packages':len(gapps+wipe),
 'report':str(ROOT/'bao-cao-truong-va-lenh-chinh-xac.md')},ensure_ascii=False))
