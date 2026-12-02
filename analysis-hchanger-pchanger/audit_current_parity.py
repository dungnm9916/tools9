"""Reproducible offline audit. All device interfaces are mocks; no ADB is run."""
from pathlib import Path
import copy
import hashlib
import json
import sys
import tempfile
from unittest.mock import Mock, patch

BASE = Path(__file__).resolve().parents[1]
ROOT = BASE / 's9tool/s9tool'
sys.path.insert(0, str(ROOT / 'src'))
from s9tool.profile import BUILD_KEYS, IDENTITY_KEYS, BOOLS, RANGES, TEXT_KEYS, validate, randomize
from s9tool.selection import changeable
from s9tool.rom import Rom, TARGETS, HASHES, build_properties
from s9tool.storage import Store
from s9tool.service import Service
from s9tool.queue import Job


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    source = BASE / '[12]-Pchanger-S9-4.4/[12]-Pchanger-S9-4.4'
    contract = json.loads((source / 'jar-analysis/truong-va-lenh-chinh-xac.json').read_text(encoding='utf-8-sig'))
    models = [json.loads(p.read_text(encoding='utf-8-sig')) for p in sorted((ROOT / 'profiles').glob('*.json'))]
    refs = json.loads((ROOT / 'user-catalog.json').read_text(encoding='utf-8-sig'))
    profile = copy.deepcopy(next(p for p in models if changeable(p)))
    findings = []
    # The property writer can be exercised without an Android shell.
    text = 'ro.build.fingerprint=OLD\nro.system.build.fingerprint=OLD\nro.build.id=OLD\nro.product.vendor.model=OLD\nro.product.system.model=OLD\n'
    result = build_properties(text, {'model': 'NEW', 'fingerprint': 'NEW'})
    findings.append({'id': 'F01', 'title': 'Build writer has narrower coverage', 'observed': result,
                     'confirmed': all(x in result for x in ('ro.system.build.fingerprint=OLD', 'ro.build.id=OLD', 'ro.product.vendor.model=OLD'))})
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        snapshot = root / 'snapshot'; snapshot.mkdir()
        for name in ('build.prop', 'system_ext/etc/build.prop'):
            dest = snapshot / name; dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(text, encoding='utf-8')
        adb = Mock(); rom = Rom(adb, Store(root / 'backups'))
        rom.mount = Mock(); rom.backup = Mock(return_value=snapshot)
        rom.write_file = Mock(); rom.restore = Mock()
        invalid_writer = copy.deepcopy(profile); invalid_writer['build']['board'] = 'test-board'
        schema_accepts_board = validate(invalid_writer) is invalid_writer
        caught = None
        try: rom.apply('offline-fixture', invalid_writer)
        except ValueError as exc: caught = str(exc)
        findings.append({'id': 'F02', 'title': 'board rejected only after configuration writes',
                         'confirmed': schema_accepts_board and bool(caught) and rom.write_file.call_count == 3,
                         'schema_accepts': schema_accepts_board, 'error': caught,
                         'written_before_error': [c.args[1] for c in rom.write_file.call_args_list],
                         'rollback_requested': rom.restore.called})
        rom.write_file.reset_mock(); adb.reset_mock()
        rom.apply('offline-fixture', {'schema': 1, 'extended': {}})
        findings.append({'id': 'F03', 'title': 'empty identity does not clear previous identity file',
                         'confirmed': [c.args[1] for c in rom.write_file.call_args_list] == TARGETS[:2] and not adb.shell.called,
                         'writes': [c.args[1] for c in rom.write_file.call_args_list],
                         'meaning': 'Old Identity file remains if it existed; runtime effect depends on ROM precedence.'})
        # Gate policy: measure both samples but allow unverified fields and do not gate component hashes.
        service = Service(root/'adb.exe', root/'store', root/'probe.apk', lambda *_: None)
        service.adb = Mock(); service.rom = Mock(); service.rom.apply.return_value = snapshot
        before = root/'before'; after = root/'after'; before.mkdir(); after.mkdir()
        (before/'report.json').write_text(json.dumps({'status':'complete'}), encoding='utf-8')
        (after/'report.json').write_text(json.dumps({'status':'complete', 'checks':[{'status':'unverified','key':'test'}],
                                                 'components':{'framework':{'status':'different'}}}), encoding='utf-8')
        with patch('s9tool.service.verify', side_effect=[before, after]), patch('s9tool.reports.comparison'):
            accepted = service.execute(Job('offline-fixture', 'change', {'profile':{'schema':1,'extended':{}},'packages':[]}))
        findings.append({'id':'F04', 'title':'Service accepts unverified checks and does not gate probe component differences',
                         'confirmed': bool(accepted), 'scope':'Mock report isolates gate logic. Rom.mount independently checks seven hashes before writing.'})
    p1 = randomize(profile, 123); p2 = randomize(profile, 123)
    findings.append({'id':'F05', 'title':'seed does not reproduce UUID revision',
                     'confirmed': p1['extended']['revision'] != p2['extended']['revision'],
                     'scope':'Random seed controls RNG choices; revision UUID and createdMillis/time are independent.'})
    files = sorted((ROOT/'src/s9tool').glob('*.py'))
    out = {'date':'2026-10-15', 'offline_only':True, 'device_commands_executed':False,
           'pchanger_jar_sha256':sha(source/'Pchanger-4.4.jar'),
           'contract_hash_matches_jar':contract['jar_sha256']==sha(source/'Pchanger-4.4.jar'),
           'pchanger_contract_keys':list(contract),
           'main_matchers':len(contract['build_prop_main_matchers']),
           'hchanger_build_schema':sorted(BUILD_KEYS), 'hchanger_identity_schema':sorted(IDENTITY_KEYS),
           'hchanger_extended_schema':sorted(BOOLS | set(RANGES) | TEXT_KEYS),
           'hchanger_targets':TARGETS,'rom_component_hashes':HASHES,
           'catalog':{'bundled':len(models),'bundled_changeable':sum(map(changeable,models)),
                      'imported':len(refs),'imported_changeable':sum(map(changeable,refs))},
           'source_sha256':{str(p.relative_to(BASE)):sha(p) for p in files},
           'reproductions':findings}
    destination = Path(__file__).with_name('AUDIT-CURRENT-20261015.json')
    destination.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')
    related = {'.fingerprint=':'Có ro.build.fingerprint; không sửa mọi partition fingerprint',
               '.brand=':'Có ro.product.brand và system/system_ext tương ứng',
               '.device=':'Có ro.product.device và system/system_ext tương ứng',
               '.manufacturer=':'Có ro.product.manufacturer và system/system_ext tương ứng',
               '.model=':'Có ro.product.model và system/system_ext tương ứng',
               '.name=':'Có ro.product.name; không thay mọi khóa có đuôi .name',
               '.hardware=':'Build schema nhận nhưng writer từ chối; identity.platform là đường khác',
               'ro.product.board=':'Build schema nhận nhưng writer từ chối',
               '.platform=':'identity.platform có trong schema; không có vendor build.prop writer',
               'pchanger.gps=':'Có extended gps.*; không cùng khóa/định dạng gốc'}
    lines = ['# Đối chiếu từng matcher Build của Pchanger 4.4', '',
             'Sinh từ contract trích bytecode và mã writer HChanger hiện tại. Không phải kết quả chạy điện thoại.', '',
             '| Matcher Pchanger | Giá trị/nguồn Pchanger | HChanger hiện tại |', '|---|---|---|']
    seen = set()
    for key in ('build_prop_main_matchers', 'build_prop_vendor_matchers'):
        for item in contract.get(key, []):
            matcher = item['match']
            if matcher in seen: continue
            seen.add(matcher)
            lines.append('| `'+matcher+'` | '+item['description'].replace('|','/')+' | '+related.get(matcher, 'Chưa có writer tương đương')+' |')
    lines.extend(['', 'Không dùng số matcher để tính % tương đồng: một matcher có thể khớp nhiều thuộc tính và phụ thuộc file ROM.'])
    destination.with_name('FIELD-MATRIX-20261015.md').write_text('\n'.join(lines)+'\n', encoding='utf-8')
    print(json.dumps({'catalog':out['catalog'], 'reproductions':[{'id':f['id'],'confirmed':f['confirmed']} for f in findings],
                      'contract_hash_matches_jar':out['contract_hash_matches_jar'], 'output':str(destination)}, ensure_ascii=False, indent=2))
    if not all(f['confirmed'] for f in findings): raise SystemExit('Unexpected audit result')


if __name__ == '__main__': main()
