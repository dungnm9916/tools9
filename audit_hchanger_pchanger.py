from pathlib import Path
import contextlib, hashlib, importlib, io, json, re, struct, sys, unittest, zipfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT / 's9tool/s9tool'
OUT = ROOT / 'analysis-hchanger-pchanger'
OUT.mkdir(exist_ok=True)
sys.path[:0] = [str(PROJECT/'src'), str(PROJECT/'tests')]
from s9tool.rom import HASHES
from s9tool.profile import validate
from s9tool.selection import changeable

evidence = {'scope': 'Static local audit; no device actions, no Pchanger desktop JAR available.'}
catalog = json.loads((PROJECT/'user-catalog.json').read_text(encoding='utf-8-sig'))
profiles = [json.loads(p.read_text(encoding='utf-8-sig')) for p in (PROJECT/'profiles').glob('*.json')]
evidence['catalog'] = {'user_total':len(catalog), 'user_changeable':sum(changeable(p) for p in catalog),
                       'bundled_total':len(profiles), 'bundled_changeable':sum(changeable(p) for p in profiles),
                       'user_with_build':sum(bool(p.get('build')) for p in catalog)}
evidence['fxml'] = {}
for path in (PROJECT/'build/pchanger-ui-reference').glob('*.fxml'):
    tree = ET.parse(path)
    evidence['fxml'][path.name] = [
        {'tag':n.tag.split('}')[-1], **{k.split('}')[-1]:v for k,v in n.attrib.items()
          if k.split('}')[-1] in ('id','text','headerText','promptText','controller')}}
        for n in tree.iter() if any(k.split('}')[-1] in ('id','text','controller') for k in n.attrib)]

def dex_metadata(data):
    u32=lambda p:struct.unpack_from('<I',data,p)[0]
    def uleb(p):
        val=shift=0
        while True:
            b=data[p];p+=1;val|=(b&127)<<shift
            if not b&128:return val,p
            shift+=7
    strings=[]
    for i in range(u32(56)):
        p=u32(u32(60)+4*i);_,p=uleb(p)
        strings.append(data[p:data.index(b'\0',p)].decode('utf-8','replace'))
    types=[strings[u32(u32(68)+4*i)] for i in range(u32(64))]
    helper_types=[t for t in types if re.search('pchanger|extended|identity',t,re.I)]
    methods=[]
    for i in range(u32(88)):
        cls,proto,name=struct.unpack_from('<HHI',data,u32(92)+8*i)
        if re.search('pchanger',types[cls],re.I):methods.append(types[cls]+'::'+strings[name])
    keys=sorted({s for s in strings if len(s)<200 and re.search(
        r'Pchanger|pchanger|^(install|step|gps|kernel|display|cpu|memory|identity|operator|sensor)\.|android_id|imei|imsi|iccid',s,re.I)})
    return {'helper_types':helper_types,'helper_method_refs':methods,'related_strings':keys}

rom_path=next(ROOT.glob('[[]12]*/*/BoCai/RomInstall/Pchanger.zip'))
evidence['rom_hashes']={}
evidence['rom_dex']={}
with zipfile.ZipFile(rom_path) as rom:
    prefix='pchanger-port/payload/system/'
    for relative,expected in HASHES.items():
        raw=rom.read(prefix+relative)
        actual=hashlib.sha256(raw).hexdigest()
        evidence['rom_hashes'][relative]={'expected':expected,'actual':actual,'match':expected==actual}
        if relative.endswith('.jar'):
            dexes={}
            with zipfile.ZipFile(io.BytesIO(raw)) as jar:
                for n in jar.namelist():
                    if n.endswith('.dex'):dexes[n]=dex_metadata(jar.read(n))
            evidence['rom_dex'][relative]=dexes
    evidence['default_properties']=rom.read(prefix+'etc/PchangerExtra.properties').decode()
    evidence['rom_port_guide']=rom.read('pchanger-port/HUONG-DAN-EXP1.md').decode('utf-8','replace')

suite=unittest.TestSuite();omitted=[]
for path in sorted((PROJECT/'tests').glob('test_*.py')):
    try:module=importlib.import_module(path.stem)
    except ModuleNotFoundError as exc:
        if exc.name and exc.name.startswith('PySide6'):
            omitted.append({'module':path.name,'reason':str(exc)});continue
        raise
    suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(module))
stream=io.StringIO()
with contextlib.redirect_stdout(stream),contextlib.redirect_stderr(stream):
    result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
(OUT/'offline-tests.txt').write_text(stream.getvalue(),encoding='utf-8')
evidence['fresh_tests']={'run':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),
                         'skipped':len(result.skipped),'omitted_modules':omitted}
(OUT/'evidence.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in evidence.items() if k in ('catalog','fresh_tests','rom_hashes')},ensure_ascii=False,indent=2))
