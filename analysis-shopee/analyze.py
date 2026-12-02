from pathlib import Path
import zipfile,io,json,hashlib,struct,re
p=next(Path('.').glob('Shopee*.xapk')); out=Path('analysis-shopee')
z=zipfile.ZipFile(p); manifest=json.loads(z.read('manifest.json')); (out/'xapk-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
a=zipfile.ZipFile(io.BytesIO(z.read('com.shopee.vn.apk')))
inv={'sha256':hashlib.file_digest(p.open('rb'),'sha256').hexdigest(),'manifest':manifest,'apk_files':a.namelist(),'splits':{n:zipfile.ZipFile(io.BytesIO(z.read(n))).namelist() for n in z.namelist() if n.endswith('.apk') and n!='com.shopee.vn.apk'}}
(out/'inventory.json').write_text(json.dumps(inv,ensure_ascii=False,indent=2),encoding='utf-8')
pattern=re.compile(r'fraud|risk|captcha|attest|integrity|rootdetect|rooted|jailbreak|device.?finger|fingerprint|otp|two.?factor|login|/verify|account.?ban|account.?check|suspend|ssl.?pin|certificate.?pin|trustmanager',re.I)
results=[]
for n in a.namelist():
 if re.fullmatch(r'classes\d*\.dex',n):
  d=a.read(n); u=lambda o:struct.unpack_from('<I',d,o)[0]; ss=[]
  for i in range(u(56)):
   pos=u(u(60)+4*i)
   while d[pos]&128:pos+=1
   pos+=1; end=d.index(b'\0',pos); ss.append(d[pos:end].decode('utf-8','replace'))
  hits=[s for s in ss if pattern.search(s) and len(s)<700]
  results.append({'dex':n,'strings':len(ss),'hits':hits})
(out/'security-strings.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
# Decode binary Android XML string pool and start-element attributes.
d=a.read('AndroidManifest.xml'); strings=[]; pos=8; nodes=[]
while pos<len(d):
 typ,hs,size=struct.unpack_from('<HHI',d,pos)
 if not size:break
 if typ==1:
  count,styles,flags,start,sty=struct.unpack_from('<IIIII',d,pos+8)
  def length(q,utf8):
   if utf8:
    x=d[q];return (((x&127)<<8)|d[q+1],q+2) if x&128 else (x,q+1)
   x=struct.unpack_from('<H',d,q)[0];return (((x&32767)<<16)|struct.unpack_from('<H',d,q+2)[0],q+4) if x&32768 else (x,q+2)
  for i in range(count):
   q=pos+start+struct.unpack_from('<I',d,pos+hs+4*i)[0]
   if flags&256:
    _,q=length(q,True); ln,q=length(q,True); s=d[q:q+ln].decode('utf-8','replace')
   else:
    ln,q=length(q,False); s=d[q:q+ln*2].decode('utf-16le','replace')
   strings.append(s)
 elif typ==0x102:
  ns,name,ast,asz,ac=struct.unpack_from('<IIHHH',d,pos+16); attrs={}
  for i in range(ac):
   q=pos+16+ast+i*asz; an,ai,raw=struct.unpack_from('<III',d,q); vt=d[q+15]; val=struct.unpack_from('<I',d,q+16)[0]
   attrs[strings[ai]]=strings[raw] if raw!=0xffffffff else (strings[val] if vt==3 else (bool(val) if vt==18 else val))
  nodes.append({'tag':strings[name],'attrs':attrs})
 pos+=size
(out/'android-manifest.json').write_text(json.dumps(nodes,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'sha256':inv['sha256'],'xapk':manifest,'dex':[(r['dex'],r['strings'],len(r['hits'])) for r in results],'manifest_security':[n for n in nodes if n['tag'] in ['manifest','uses-sdk','uses-permission','application']]},ensure_ascii=True,indent=2))
