"""Record observed USB blocker without changing the phone or replaying QA."""
import json
from pathlib import Path
root=Path(__file__).resolve().parent.parent/'s9tool/s9tool/Acceptance/random-change-20261015-090248'
path=root/'SUMMARY.json'
data=json.loads(path.read_text(encoding='utf-8'))
assert not data['cases'],'Do not overwrite an active/completed run'
if data.get('error'):
    data.setdefault('preparation_errors',[]).append(data.pop('error'))
data.update(status='waiting-for-usb-authorization',usb_authorization='unauthorized',
    profile_mutations_executed=0,format_data_executed=False,rom_flash_executed=False,
    harness_utf8_logging_fixed=True,original_profile_restoration='not needed yet: no profile changes executed',
    rom_hash_preflight='7/7 source-pinned hashes match; verified in TWRP read-only mount')
path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
(root/'LIVE-STATUS.md').write_text('''# Trạng thái test trên S9 ngày 15/10/2026

**Đang chờ người dùng cấp quyền gỡ lỗi USB trên Android.**

- Đã nhận đúng S9 Exynos starlte và TWRP 3.7.0.
- Đã mount SYSTEM chỉ đọc để đối chiếu 7/7 hash ROM; tất cả khớp.
- Đã lưu snapshot nguyên gốc 5 target cấu hình, kèm hash/quyền/SELinux label.
- Đã reboot Android một lần; ADB báo unauthorized.
- Chưa chạy phép đo baseline app, chưa Random/Change profile nào trên Android.
- Không Format Data, không flash ROM, không xóa dữ liệu app.
- Pchanger gốc chưa chạy được/chưa rõ kích hoạt theo thông tin người dùng;
  chưa thể xác nhận A/B hoặc tương đương 100%.

Script QA đã được sửa log UTF-8 sau lỗi in tiếng Việt trong lần chuẩn bị.
Snapshot vẫn hoàn tất và hợp lệ. Cho phép USB trên điện thoại là bước cần thiết
để tiếp tục; tool không thay adb_keys để bỏ qua xác nhận đó.

Tiếp tục **giai đoạn chuẩn bị**, không phát lại lệnh ghi profile:

```powershell
python scripts/qa_random_change_live.py prepare --serial 1cc846eb12037ece --session Acceptance/random-change-20261015-090248 --count 12
```

Sau baseline đạt, chạy stage test của cùng session; stage test từ chối replay
nếu đã có case, đo sau từng lượt và khôi phục snapshot gốc ở cuối.
''',encoding='utf-8')
print(root/'LIVE-STATUS.md')
