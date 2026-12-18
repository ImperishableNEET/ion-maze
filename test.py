from unicorn import *
from unicorn.m68k_const import *
from pathlib import Path
u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
u.ctl_set_cpu_model(UC_CPU_M68K_M68000)
u.mem_map(0,0x500000)
rom=Path('raw').read_bytes()
u.mem_write(0,rom)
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
start=Path('start.bin').read_bytes()
lookup=Path('depth.bin').read_bytes()
def ray(px,py,angle,k):
    off=angle*5122+2+k*16
    sx,sy,ix,iy,ux,uy=struct.unpack_from('>hhHHHH',dda,off)
    tx=struct.unpack_from('>H',start,1024*(px&255)+ux)[0]
    ty=struct.unpack_from('>H',start,1024*(py&255)+uy)[0]
    pos=(py//256)*16+px//256
    for _ in range(64):
        if tx<=ty:
            pos+=sx
            d=tx
            tx+=ix
            if grid[pos]==16:
                sx=-sx
                pos+=sx
                continue
        else:
            pos+=sy
            d=ty
            ty+=iy
        if grid[pos]:
            return struct.unpack_from('>H',lookup,min(8188,d&~3)+2)[0]//30
    raise AssertionError('ray left grid')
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
            v=((ptr-0x200000)%56250)//30
            a,b,c,d=[ray(x,y,heading,4*j+i) for i in range(4)]
            expected=((1 if a!=b else 2 if c!=d else 0)*25+a)*25+d
            assert v==expected,(checked,j,pose(),v,expected,(a,b,c,d))
            bad+=sum(l!=r for l,r in zip((a,b,c,d), (a,)+(d,)*3 if a!=b else (a,)*3+(d,) if c!=d else (a,a,d,d)))
            checked+=4
            split+=a!=b or c!=d
print(checked,'ray results checked,',split,'strips with interior changes')


print(bad, 'approximated heights',bad/checked)
