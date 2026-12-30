from unicorn import *
from unicorn.m68k_const import *
from pathlib import Path
u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
u.ctl_set_cpu_model(UC_CPU_M68K_M68000)
# Map each bank at a distinct address in the CPU test. Unicorn caches
# translated blocks when ROM pages are replaced while running.
import struct
u.mem_map(0,0xa00000)
rom=Path('raw').read_bytes()
fixed=bytearray(rom[:1048576])
signature=bytes.fromhex('02800000001f4840e28841f900200000')
assert fixed.count(signature)==1
fixed=fixed.replace(signature,bytes.fromhex('02800000007f4840e28841f900500000'))
u.mem_write(0,bytes(fixed))
for heading in range(128):
    base=0x200000+heading*32768
    page=bytearray(rom[base:base+32000])
    for i in range(320):
        j=30720+i*4
        ptr=struct.unpack_from('>I',page,j)[0]
        struct.pack_into('>I',page,j,ptr+0x300000+(heading//32)*1048576)
    u.mem_write(base+0x300000,bytes(page))
u.mem_write(0x200000,Path("strip.bin").read_bytes()[:1048576])
u.mem_write(0x10fdae,b'\2')
u.reg_write(UC_M68K_REG_SR,0x2700)
u.reg_write(UC_M68K_REG_A7,0x10f300)
u.mem_write(0x340000,b"\xff")
u.mem_write(0x380000,b"\xff")
pc=int.from_bytes(rom[0x124:0x128],'big')
stop=rom.index(b'\x4e\x72\x20\x00')
def frame(keys):
    global pc
    u.mem_write(0x300000,bytes([255-keys]))
    try: u.emu_start(pc,stop,count=500000)
    except Exception:
        print(pose(),[hex(u.reg_read(k)) for k in [UC_M68K_REG_PC,*range(UC_M68K_REG_A0,UC_M68K_REG_A7+1),*range(UC_M68K_REG_D0,UC_M68K_REG_D7+1)]])
        raise
    finally: pc=u.reg_read(UC_M68K_REG_PC)
    assert pc==stop,(pose(),hex(pc),[hex(u.reg_read(k)) for k in [*range(UC_M68K_REG_A0,UC_M68K_REG_A7+1),*range(UC_M68K_REG_D0,UC_M68K_REG_D7+1)]])
    pc+=4
    return bytes(u.mem_read(0x100008,80*26))
import struct
def word(addr):return int.from_bytes(u.mem_read(addr,2),'big')
def run(n,k):
    for _ in range(n):frame(k)
def pose():return word(0x100000),word(0x100002),word(0x100004)
a=frame(0)
assert pose()==(640,1920,0)
for i in range(128):
    buf=frame(8)
    for col in struct.iter_unpack('>I11H',buf):
        assert 0x200000<=col[0]<=0x300000-59520-30 and col[1]<0xf000 and col[1]&255 in (0,16)
assert pose()==(640,1920,0)
run(235,1)
assert 0xafa<=pose()[0]<0xb00,pose()
run(65,32)
assert word(0x100c02)==16
run(5,1)
assert pose()[0]>0xb00
pc=int.from_bytes(rom[0x124:0x128],'big')
frame(0)
assert pose()==(640,1920,0)
assert word(0x100c02)==0 and word(0x100c26)==3
print('128 headings, shutter collision, open passage and reset passed')

# Independently verify every packed pair against scalar traversal of the solid map.
from tour import route
dda=Path('dda.bin').read_bytes()
grid=Path('solid.bin').read_bytes()
terrain=Path("map.bin").read_bytes()
start=Path('start.bin').read_bytes()
lookup=Path('depth.bin').read_bytes()
uv_checked=0
def ray(px,py,angle,k):
    off=angle*5122+2+k*16
    sx,sy,ix,iy,ux,uy=struct.unpack_from('>hhHHHH',dda,off)
    tx=struct.unpack_from('>H',start,640*(px&255)+ux)[0]
    ty=struct.unpack_from('>H',start,640*(py&255)+uy)[0]
    pos=(py//256)*16+px//256
    reflected=False
    entry=1 if terrain[pos]==4 else 0
    exit=0
    landing=0
    floor=0
    for _ in range(64):
        if tx<=ty:
            horizontal=False
            pos+=sx
            d=tx
            tx+=ix
            if grid[pos]==16:
                reflected=True
                sx=-sx
                pos+=sx
                continue
        else:
            horizontal=True
            pos+=sy
            d=ty
            ty+=iy
        if terrain[pos]==4 and not entry:entry=d
        if entry and terrain[pos]!=4 and not exit:exit=d
        if terrain[pos] in (5,6,7,8,9,12) and not landing:
            if terrain[pos] not in (6,7,8) or not word(0x100c52):
                landing=terrain[pos]
                floor=d
        if grid[pos]:
            dx,dy=struct.unpack_from('>hh',dda,off+12)
            u=px+d*dx//4096 if horizontal else py+d*dy//4096
            if k%4==0:features.append((entry,exit,landing,floor))
            samples.append(None if reflected else (u>>5)&1)
            return struct.unpack_from('>I',lookup,min(16380,d&~3))[0]//16384
    raise AssertionError('ray left grid')
import itertools
lut=Path("lookup.bin").read_bytes()
keys_by_index=list(struct.iter_unpack('>4B',Path("patterns.bin").read_bytes()))
stride=len(keys_by_index)*30
from collections import Counter
missing=Counter()
checked=split=bad=0
from showcase import demo
for step in [*route,None,*demo]:
    if step is None:
        pc=int.from_bytes(rom[0x124:0x128],'big')
        frame(0)
        continue
    n,m=map(int,step.split(','))
    keys={0:0,1:16,256:32,16:1,64:4,128:8,32:2,130:72,66:68,528:129}[m]
    for _ in range(n):
        buf=frame(keys)
        x,y,heading=pose()
        for j in range(80):
            ptr=struct.unpack_from('>I',buf,26*j)[0]
            v=(ptr-0x200000)%stride
            samples=[]
            features=[]
            a,b,c,d=[ray(x,y,heading,4*j+i) for i in range(4)]
            for lane,bit in enumerate(samples):
                if bit is not None:
                    assert bit==((buf[26*j+4]>>(3-lane))&1),(pose(),j,lane,bit,buf[26*j+4])
                    uv_checked+=1
            entry,exit,landing,floor=features[0]
            actual=struct.unpack_from('>4H',buf,26*j+6)
            if entry>1:assert entry==actual[0],(pose(),j,entry,actual)
            if exit:assert exit==actual[1],(pose(),j,exit,actual)
            if landing:assert landing==actual[3] and floor==actual[2],(pose(),j,landing,floor,actual)
            expected=30*(256*a+lut[a*16384+(b*25+c)*25+d])
            assert v==expected,(checked,j,pose(),v,expected,(a,b,c,d))
            bad+=sum(l!=r for l,r in zip((a,b,c,d),keys_by_index[v//30]))
            if keys_by_index[v//30]!=(a,b,c,d):missing[a,b,c,d]+=1
            checked+=4
            split+=a!=b or c!=d
print(checked,'ray results checked,',split,'strips with interior changes')


print(bad, 'approximated heights',bad/checked)

print(uv_checked,"non-reflected U bits verified")

Path("remaining.txt").write_text(repr([k for k,v in missing.most_common(194)]))
print(len(missing))
print(checked//4,"direct platform samples checked")
