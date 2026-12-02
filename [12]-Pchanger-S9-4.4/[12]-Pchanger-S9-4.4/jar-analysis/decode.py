import re, struct, zipfile, json
from pathlib import Path

ROOT=Path(__file__).parent
def pool(data):
    p=10; result={}; i=1; count=struct.unpack_from('>H',data,8)[0]
    while i<count:
        tag=data[p]; p+=1
        if tag==1:
            n=struct.unpack_from('>H',data,p)[0]; p+=2
            result[i]=data[p:p+n].replace(b'\xc0\x80',b'\x00').decode('utf-8','surrogatepass'); p+=n
        elif tag in (3,4): p+=4
        elif tag in (5,6): p+=8; i+=1
        elif tag in (7,8,16,19,20):
            v=struct.unpack_from('>H',data,p)[0];p+=2
            if tag==8: result[i]=('str',v)
        elif tag in (9,10,11,12,17,18):p+=4
        elif tag==15:p+=3
        else: raise ValueError(tag)
        i+=1
    return {k:result[v[1]] for k,v in result.items() if isinstance(v,tuple)}

files={f.name.split('_',1)[1][:-4]:f for f in (ROOT/'bytecode-exact').glob('*.txt')}
decrypt={}
for cls,f in files.items():
    s=f.read_text(encoding='utf-8')
    marker='  public static java.lang.String anyValidIdentifierName(java.lang.Object);'
    if marker in s:
        s=s[s.index(marker)+len(marker):]; s=s[:s.find('\n  public ')]
        decrypt[cls]=[(int(m[1]),m[2],m[3] or '') for m in re.finditer(r'^\s+(\d+):\s+(\w+)(.*)$',s,re.M)]

def decode(cls,value,caller,method):
    ins=decrypt[cls]; positions={v[0]:i for i,v in enumerate(ins)}; st=[]; loc={0:value}; pc=0
    while pc<len(ins):
        addr,op,arg=ins[pc]; pc+=1; arg=arg.strip()
        if op=='new':st.append({'kind':arg.split('// class ')[-1]})
        elif op=='dup':st.append(st[-1])
        elif op=='swap':st[-1],st[-2]=st[-2],st[-1]
        elif op=='dup_x1':a=st.pop();b=st.pop();st.extend([a,b,a])
        elif op=='dup_x2':a=st.pop();b=st.pop();c=st.pop();st.extend([a,c,b,a])
        elif op=='pop':st.pop()
        elif op=='pop2':st.pop();st.pop()
        elif op.startswith(('aload','iload')):st.append(loc[int(op.split('_')[1] if '_' in op else arg)])
        elif op.startswith(('astore','istore')):loc[int(op.split('_')[1] if '_' in op else arg)]=st.pop()
        elif op.startswith('iconst_'):st.append(-1 if op=='iconst_m1' else int(op[-1]))
        elif op.startswith('fconst_'):st.append(float(op[-1]))
        elif op in ('bipush','sipush'):st.append(int(arg))
        elif op=='ineg':st.append(-st.pop())
        elif op in ('iand','ixor','ishl','ishr','isub','iadd'):
            b=st.pop();a=st.pop();st.append({'iand':lambda:a&b,'ixor':lambda:a^b,'ishl':lambda:a<<b,'ishr':lambda:a>>b,'isub':lambda:a-b,'iadd':lambda:a+b}[op]())
        elif op=='iinc':a,b=map(int,arg.replace(',','').split());loc[a]+=b
        elif op=='checkcast':pass
        elif op=='aaload':idx=st.pop();a=st.pop();st.append(a[idx])
        elif op=='newarray':st.append(['\0']*st.pop())
        elif op=='i2c':st.append(chr(st.pop()&65535))
        elif op=='castore':v=st.pop();idx=st.pop();a=st.pop();a[idx]=v
        elif op=='goto':pc=positions[int(arg)]
        elif op=='ifge':
            if st.pop()>=0:pc=positions[int(arg)]
        elif op=='areturn':
            result=st.pop()
            return result['value'] if isinstance(result,dict) else result
        elif op in ('invokespecial','invokevirtual'):
            methodref=arg.split('// Method ')[-1]
            if 'getStackTrace:' in methodref:st.pop();st.append([None,{'class':caller,'method':method}])
            elif 'getClassName:' in methodref:st.append(st.pop()['class'])
            elif 'getMethodName:' in methodref:st.append(st.pop()['method'])
            elif 'StringBuffer."<init>":(Ljava/lang/String;)' in methodref:v=st.pop();st.pop()['value']=v
            elif 'String."<init>":([C)' in methodref:v=st.pop();st.pop()['value']=''.join(v)
            elif '"<init>":()' in methodref:st.pop()
            elif '.append:' in methodref:v=st.pop();a=st.pop();a['value']+=v;st.append(a)
            elif '.insert:' in methodref:v=st.pop();idx=st.pop();a=st.pop();a['value']=a['value'][:idx]+v+a['value'][idx:];st.append(a)
            elif '.toString:' in methodref:st.append(st.pop()['value'])
            elif '.length:' in methodref:st.append(len(st.pop()))
            elif '.charAt:' in methodref:idx=st.pop();a=st.pop();st.append(ord(a[idx]))
            else:raise ValueError(methodref)
        else:raise ValueError((op,arg))
    raise ValueError('no return')

out=ROOT/'decoded';out.mkdir(exist_ok=True); entries=[]
with zipfile.ZipFile(ROOT.parent/'Pchanger-4.4.jar') as z:
    for cls,f in files.items():
        cp=pool(z.read(cls.replace('.','/')+'.class')); lines=f.read_text(encoding='utf-8').splitlines(); method=''
        for i,line in enumerate(lines):
            if re.match(r'^  (public|private|protected)',line) and line.endswith(';'):
                if 'static {}' in line:method='<clinit>'
                elif '(' in line:
                    method=line.split('(')[0].split()[-1]
                    if method==cls:method='<init>'
            m=re.search(r'\bldc(?:_w)?\s+#(\d+).*// String',line)
            if m and i+1<len(lines):
                d=re.search(r'// Method (com/package/\w+)\.anyValidIdentifierName:\(Ljava/lang/Object;\)Ljava/lang/String;',lines[i+1])
                if d and d[1].replace('/','.') in decrypt:
                    try:
                        value=decode(d[1].replace('/','.'),cp[int(m[1])],cls,method)
                        lines[i]=line.split('// String')[0]+'// DECODED '+json.dumps(value,ensure_ascii=False)
                        entries.append({'class':cls,'method':method,'line':i+1,'value':value})
                    except Exception as e:print('FAIL',cls,method,i+1,str(e))
        (out/f.name).write_text('\n'.join(lines),encoding='utf-8')
(ROOT/'strings.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2),encoding='utf-8')
print('Decoded',len(entries),'strings; decryptors:',len(decrypt))
