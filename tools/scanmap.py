import re,struct,collections,sys,pickle
buf=open(sys.argv[1],'rb').read()
def unesc(p,n):
    out=bytearray()
    while len(out)<n:
        b=buf[p]
        if b==0xFD: out.append(buf[p+1]); p+=2
        else: out.append(b); p+=1
    return bytes(out),p
d,_=unesc(6,16); ver,w,h,maj,mnr=struct.unpack('<IHHII',d); print('root ver',ver,'size',w,h,'items',maj,mnr)
areas=collections.Counter()
for m in re.finditer(rb'\xfe\x04',buf):
    k=m.start()-1; esc=0
    while k>=0 and buf[k]==0xFD: esc+=1; k-=1
    if esc%2: continue
    d,_=unesc(m.end(),5); x,y,z=struct.unpack('<HHB',d); areas[(x,y,z)]+=1
print('areas',len(areas))
xs=[a[0] for a in areas]; ys=[a[1] for a in areas]; print('x',min(xs),max(xs),'y',min(ys),max(ys))
print(sorted(collections.Counter(a[2] for a in areas).items()))
pickle.dump(dict(areas),open(sys.argv[2],'wb'))
i=buf.rfind(b'\xfe\x0c'); print('towns at',i,len(buf))
p=i+2; towns=[]
while buf[p]==0xFE and buf[p+1]==0x0D:
    d,p2=unesc(p+2,6); tid=struct.unpack_from('<I',d)[0]; ln=struct.unpack_from('<H',d,4)[0]
    nm,p3=unesc(p2,ln); pos,p4=unesc(p3,5); towns.append((tid,nm.decode('latin1'),struct.unpack('<HHB',pos))); p=p4
    while buf[p]!=0xFF: p+=1
    p+=1
print(towns)
