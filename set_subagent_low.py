import pathlib, tomllib, datetime, hashlib, json
p=pathlib.Path('C:/Users/dungl/.codex/config.toml')
raw=p.read_bytes(); text=raw.decode('utf-8-sig'); before=tomllib.loads(text)
assert 'agents' not in before, 'Existing agents table requires merge review'
updated=text.rstrip()+'\n\n[agents]\ndefault_subagent_reasoning_effort = "low"\nmax_concurrent_threads_per_session = 2\n'
after=tomllib.loads(updated)
assert {k:v for k,v in after.items() if k!='agents'}==before
backup=p.with_name('config.toml.before-subagent-low-'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'.bak')
with backup.open('xb') as f: f.write(raw)
assert p.read_bytes()==raw, 'Configuration changed concurrently'
p.write_text(updated,encoding='utf-8')
assert tomllib.loads(p.read_text(encoding='utf-8'))['agents']==after['agents']
print(json.dumps({'status':'SAVED_AND_TOML_VERIFIED','agents':after['agents'],'backup':str(backup),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'existing_sessions_reconfigured':False}))
