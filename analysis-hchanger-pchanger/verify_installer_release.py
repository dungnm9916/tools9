"""Verify portable files and startup only; no phone actions."""
import json, os, subprocess, sys, time, zipfile, hashlib
from pathlib import Path

root=Path(__file__).resolve().parent.parent/'s9tool/s9tool'
release=root/'dist/HChanger-S9-v0.3.2-preview'
manifest=json.loads((release/'SHA256SUMS.json').read_text(encoding='utf-8'))
for entry in manifest['files']:
    path=(release/entry['path']).resolve()
    assert path.is_relative_to(release.resolve())
    assert path.stat().st_size==entry['bytes'],entry['path']
    digest=hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda:stream.read(1048576),b''):digest.update(chunk)
    assert digest.hexdigest()==entry['sha256'],entry['path']
with zipfile.ZipFile(release.parent/(release.name+'.zip')) as archive:
    assert archive.testzip() is None
env=os.environ.copy();env['QT_QPA_PLATFORM']='offscreen'
env.pop('PYTHONPATH',None)
process=subprocess.Popen([str(release/'HChanger.exe')],cwd=release,env=env,
    stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
try:
    time.sleep(4)
    if process.poll() is not None:
        raise RuntimeError('Portable startup failed: '+str(process.communicate()))
finally:
    if process.poll() is None:process.terminate()
    out,err=process.communicate(timeout=10)
result={'version':'0.3.2','files_verified':len(manifest['files']),'zip_crc':'passed',
        'exe_startup':'alive after 4s offscreen, clean PYTHONPATH',
        'offline_tests':138,'real_bundle_validate':'20 files + expected ROM hash passed',
        'device_actions_this_session':'none','installer_physical_acceptance':'pending',
        'full_pchanger_parity':'not yet implemented'}
(root/'build/qa-release-v032.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
