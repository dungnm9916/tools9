"""Inspect helper method refs and nearby DEX code units without executing ROM code."""
import io,json,struct,zipfile
from pathlib import Path
root=Path(__file__).resolve().parent.parent
rom=next(root.glob('[[]12]-BoCai*/*/BoCai/RomInstall/Pchanger.zip'))
with zipfile.ZipFile(rom) as z:framework=z.read('pchanger-port/payload/system/framework/framework.jar')
results=[]
with zipfile.ZipFile(io.BytesIO(framework)) as jar:
 for name in jar.namelist():
  if not name.endswith('.dex'):continue
  data=jar.read(name)
  def u32(p):return struct.unpack_from('<I',data,p)[0]
  def leb(p):
   value=shift=0
   while True:
    b=data[p];p+=1;value|=(b&127)<<shift
    if not b&128:return value,p
    shift+=7
  strings=[]
  for i in range(u32(56)):
   p=u32(u32(60)+i*4);_,p=leb(p);strings.append(data[p:data.index(b'\0',p)].decode('utf-8','replace'))
  types=[strings[u32(u32(68)+i*4)] for i in range(u32(64))]
  protos=[]
  for i in range(u32(72)):
   p=u32(76)+i*12;argoff=u32(p+8)
   params=[] if not argoff else [types[struct.unpack_from('<H',data,argoff+4+j*2)[0]] for j in range(u32(argoff))]
   protos.append('('+','.join(params)+')->'+types[u32(p+4)])
  methods=[]
  for i in range(u32(88)):
   cls,proto,s=struct.unpack_from('<HHI',data,u32(92)+i*8)
   methods.append(types[cls]+'::'+strings[s]+protos[proto])
  for i in range(u32(96)):
   off=u32(100)+i*32
   if types[u32(off)]!='Landroid/util/PchangerCpu;':continue
   p=u32(off+24);sizes=[]
   for _ in range(4):value,p=leb(p);sizes.append(value)
   for _ in range(sizes[0]+sizes[1]):_,p=leb(p);_,p=leb(p)
   for count in sizes[2:]:
    idx=0
    for _ in range(count):
     delta,p=leb(p);idx+=delta;access,p=leb(p);code,p=leb(p)
     if not code:continue
     words=struct.unpack_from('<'+'H'*u32(code+12),data,code+16)
     record={'dex':name,'method':methods[idx],'strings':[],'static_invocations':[]}
     # These are code-unit candidate annotations, not a whole DEX disassembler.
     for j,word in enumerate(words):
      if word&255==0x1a and j+1<len(words) and words[j+1]<len(strings):
       record['strings'].append({'unit':j,'value':strings[words[j+1]]})
      if word&255 in (0x71,0x77) and j+2<len(words) and words[j+1]<len(methods):
       target=methods[words[j+1]]
       record['static_invocations'].append({'unit':j,'target':target,
          'nearby_units':[hex(v) for v in words[max(0,j-10):j+3]]})
     results.append(record)
(root/'analysis-hchanger-pchanger/CPU-RADIX-DEX.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
for row in results:
 print(row['method'])
 for call in row['static_invocations']:
  if any(s in call['target'] for s in ('parseInt','parseLong','number')):print(json.dumps(call))
