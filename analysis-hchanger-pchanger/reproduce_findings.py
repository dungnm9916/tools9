"""Reproduce audit findings with mocks only; never calls ADB or opens a device."""
from pathlib import Path
import json, subprocess, sys, tempfile
from unittest.mock import Mock, patch

OUT=Path(__file__).resolve().parent
PROJECT=OUT.parent/'s9tool/s9tool'
sys.path.insert(0,str(PROJECT/'src'))
from s9tool.rom import Rom
from s9tool.storage import Store
from s9tool.service import Service
from s9tool.queue import Job,JobQueue
from s9tool.profile import validate

observed={}
with tempfile.TemporaryDirectory(dir=OUT) as td:
    root=Path(td)
    service=Service(root/'nonexistent-adb.exe',root/'Backups',root/'nonexistent-probe.apk',lambda *_:None)
    service.adb=Mock();service.rom=Mock();service.rom.apply.return_value=root/'snapshot'
    before=root/'before';after=root/'after'
    before.mkdir();after.mkdir()
    (before/'report.json').write_text(json.dumps({'status':'complete','samples':[{},{}]}))
    (after/'report.json').write_text(json.dumps({'status':'complete','samples':[{},{}],
        'checks':[{'key':'memory.totalBytes','status':'unverified'}],
        'components':{'framework/framework.jar':{'status':'different'}}}))
    with patch('s9tool.service.verify',side_effect=[before,after]),patch('s9tool.reports.comparison'):
        result=service.execute(Job('audit-mock','change',{'profile':{'schema':1,'extended':{}}}))
    observed['unverified_and_component_mismatch_accepted']=bool(result.get('report'))

    rom=Rom(Mock(),Store(root/'Snapshots'));rom.mount=Mock()
    rom.backup=Mock(return_value=root/'snapshot');rom.write_file=Mock()
    rom.apply('audit-mock',{'schema':1,'extended':{},'identity':{},'build':{}})
    targets=[call.args[1] for call in rom.write_file.call_args_list]
    observed['empty_identity_writes']=targets
    observed['empty_identity_clears_previous_file']=('etc/PchangerIdentity.properties' in targets or rom.adb.shell.called)

    queue=JobQueue(root/'queue.json');queue.add(Job('a','apps-backup',{}));queue.add(Job('b','change',{}))
    seen=[]
    def fake_execute(job):
        seen.append(job.serial)
        if job.serial=='a':raise subprocess.TimeoutExpired('mock-exec-out',3600)
        return 'executed'
    queue.run(fake_execute,lambda *_:None)
    observed['stream_timeout_queue_executed_serials']=seen
    observed['stream_timeout_queue_results']=[r['status'] for r in queue.results]

    profile={'schema':1,'build':{'brand':'b','manufacturer':'m','model':'x','product':'p','device':'d','board':'unsupported'}}
    observed['unsupported_board_passes_profile_validation']=validate(profile)==profile

(OUT/'reproductions.json').write_text(json.dumps(observed,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(observed,ensure_ascii=False,indent=2))
