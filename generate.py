from math import sin,cos,tau
from pathlib import Path
import struct
# Four structural layers. D = deck, P = high landing, r/s/t = ramp,
# L = lift, G = shutter, H = overhead portal, W = window.
maze = """
1111111111111111
1000033333000001
1000030PPPtsr001
1020030PPPtsr001
1020033DD3220001
1000001DD1000001
1111210DD0022001
1000H00DD00G0001
1000H00DD00G0001
1102210DD002WW21
1000001DD1000001
M000001DD1003001
M000000LL0003001
M000000LL0000001
1000000110000001
1111111111111111
""".split()
assert len(maze)==16 and all(len(r)==16 for r in maze)
Path('map.bin').write_bytes(bytes('0123DPrstLGHWM'.index(v) for v in ''.join(maze)))
# Compact the first-crossing products into one 1 KiB page per coordinate.
from math import log
steps=[round(409*160**(i/159)) for i in range(160)]
def slot(v):
    return min(159,max(0,round(159*log(v/409,160))))
with open("start.bin","wb") as f:
    for n in range(256):
        for t in (n,256-n):
            f.write(struct.pack(">160H",*(min(30000,(t*d)>>8) for d in steps)))
# DDA distances in 1/512 cells. Each ray has signed map strides,
# unsigned crossing intervals and signed direction in 1/2048 cells.
with open('dda.bin','wb') as f:
    for i in range(128):
        a=i*tau/128
        f.write(struct.pack('bb',round(10*cos(a)),round(10*sin(a))))
        for x in range(320):
            k=(x-159.5)/208
            dx,dy=cos(a)-k*sin(a),sin(a)+k*cos(a)
            def interval(d): return min(65535,round(512/max(abs(d),.0001)))
            f.write(struct.pack('>hhHHHHhh',1 if dx>=0 else -1,16 if dy>=0 else -16,
                min(30000,interval(dx)),min(30000,interval(dy)),2*slot(interval(dx))+320*(dx>=0),2*slot(interval(dy))+320*(dy>=0),round(dx*2048),round(dy*2048)))

with open("floor.bin","wb") as f:
    for i in range(128):
        a=i*tau/128
        for x in range(80):
            dx=cos(a)-(x-39.5)/52*sin(a)
            f.write(bytes([round(128*104*dx/76)&255]))
# Signed word index into a checker table. One byte per axis, 128 units/cell.
Path('checker.bin').write_bytes(bytes(32*((((i>>8)^i)>>7)&1) for i in range(-32768,32768)))
with open('phase.bin','wb') as f:
    for i in range(128):
        a=i*tau/128
        for x in range(40):
            k=(2*x-39)/52
            dx,dy=cos(a)-k*sin(a),sin(a)+k*cos(a)
            f.write(bytes(round(v*128*104/z)&255 for z in (49,72,98) for v in (dx,dy)))
# Each strip contains up to two wall faces with a pixel-accurate split.
def material(code):
    if code>=12:return [0x0123,0x0246,0x047a,0x08be,0x04ff,0x0cff]
    wall,phase=divmod(code,4)
    light=[0x03ff,0x0f93,0x0f5b][wall]
    # Recessed seam, armor, lamp housing and narrow end rail.
    return [
        [0x0012,0x0123,0x0234,0x0467,0x09bc,light],
        [0x0112,0x0234,0x0346,0x0579,0x0acd,light],
        [0x0112,0x0123,0x0357,0x0679,light,0x0fff],
        [0x0012,0x0123,0x0245,0x0467,0x0789,light]
    ][phase]
# Each pair of digits is the color index in two adjacent texture slices.
# Beveled rail, inset light, bolts, ribbed vents, access hatch and sill.
panels = """
00 33 12 22 22 31 00 45 45 11 00 23 12 23 00 33
12 22 33 00 12 23 00 12 23 00 12 23 00 12 33 11
00 33 21 21 24 24 21 21 21 21 21 21 21 21 33 00
11 32 12 00 14 15 14 00 33 12 22 23 12 11 00 00
""".split()
# Alternate between matching atlas pages without changing either ray depth.
attrs=bytearray(5*256)
for mat in range(1,5):
    for u in range(0,256,8):
        phase=u>>6
        left=12 if mat==4 else 4*(mat-1)+phase
        attrs[mat*256+u]=4*(mat-1)+(u>>7)*2+((u>>5)&1)
        attrs[mat*256+u+1]=(u&64)>>2
# Fractional projection of the two ends of a deck run, in quarter tiles.
with open('edges.bin','wb') as f:
    for d in range(512):
        f.write(bytes([min(28,round(832/max(1,d)))]))
    for a in range(32):
        for b in range(32):
            if abs(a-b)>8:b=a
            f.write(struct.pack('>H',sum(min(15,((4-j)*a+j*b+4)//8)<<(4*j) for j in range(4))))
Path('walls.bin').write_bytes(attrs)
with open('pal.bin','wb') as f:
    for pair in range(256):
        pal=[0,0x0112,0x0223,0x0334]+material(pair>>4)+material(12 if pair>>4==12 else ((pair&15)-4)%16)
        if pair<128:
            pal=[0,0x0112,0x0223,0x0334]
            for lane in range(4):
                bright=(pair>>(3-lane))&1
                hue=[0x03ff,0x0fa4,0x0f5b,0x0bff][pair>>5]
                pal+=([0x0357,0x069b,hue] if bright else [0x0234,0x0456,0x08ac if pair&16 else 0x0789])
        if 249<=pair<=251:
            pal=[0,0x0101,0x0112,0x0123,0x0234,0x0345,0x0456,0x0567,0x0789,0x09ac,0x0bdd,0x0eef,0x0521,0x0a51,[0x0fc3,0x03ef,0x0f43][pair-249],0x0fff]
        if pair==227:pal=[0,0x0001,0x0112,0x0123,0x0235,0x0357,0x0579,0x08ac,0x0bde,0x0741,0x0e82,0x0fc2,0x0ffe,0x0079,0x02df,0x0aff]
        if pair==226:pal=[0,0x0112,0x0123,0x0234,0x0345,0x0456,0x0567,0x0678,0x0789,0x0987,0x0c83,0x0fc3,0x0567,0x0456,0x0456,0x0456]
        if pair==224:pal=[0,0x0112,0x0123,0x0123,0x0234,0x0234,0x0356,0x0456,0x0479,0x059a,0x07bd,0x0aef,0x0234,0x0123,0x0345,0x0567]
        if pair==225:pal=[0,0x0112,0x0123,0x0223,0x0234,0x0334,0x0345,0x0456,0x0456,0x0467,0x0368,0x058a,0x0456,0x0334,0x0334,0x0334]
        if pair==248:pal=[0,0x0001,0x0112,0x0123,0x0235,0x0357,0x0579,0x078a,0x09bc,0x008b,0x02ff,0x0741,0x0d32,0x0f72,0x0fd5,0x0fff]
        if pair==252:pal=[0,0x0012,0x0123,0x0235,0x0346,0x0468,0x079a,0x0bde,0x006a,0x00ce,0x06ff,0x0622,0x0c32,0x0f73,0x0fd6,0x0fff]
        if pair in (253,254):
            pal=[0,0x0101,0x0112,0x0123,0x0234,0x0345,0x0456,0x0567,0x0789,0x09ac,0x0bdd,0x0eef,0x0521,0x0a51,0x0fc2 if pair==253 else 0x0e5f,0x0fff]
        f.write(struct.pack('>16H',*pal))

def pixel(y,h,eye):
    top=112-round((16-eye)*h/4)
    bottom=112+round(eye*h/4)
    if y<top:return 1
    if y>=bottom:return 2+(y>=176)
    v=((y-top)*32//h)%64
    return 4+v
# Collapse identical pairs before interning, including coarse depth edges.
codes=list(dict.fromkeys(panels))
encode=bytes([0,1,2,3]+[4+codes.index(k) for k in panels]).ljust(256,bytes(1))
faces=[bytes([0,1,2,3]+[4+int(k[b]) for k in codes]).ljust(256,bytes(1)) for b in (0,1)]
qmap=bytes([0,1,2,3]+[4+codes.index(['00','00','22','22','45','45'][int(k[0])]) for k in codes]).ljust(256,bytes(1))
upper=[]
tiles={}
patterns=[]
def tile(rows):
    return bytes(b for c in rows for b in planes[c])*2
planes=[bytes(255 if c&(1<<bit) else 0 for bit in (0,2,1,3)) for c in range(16)]
def intern(key):
    if key not in tiles:
        tiles[key]=len(patterns)
        patterns.extend(key)
    return tiles[key]
import itertools
heights=[6,8,10,12,14,16,18,20,23,26,30,34,39,45,53,63,76,93,117,150,173,202,237,284,416]
keys=[]
lut=bytearray()
for a in range(25):
    choices=[(a,a,a,a)]
    for other in range(25):
        if other==a:continue
        for mask in range(1,8):
            choices.append((a,)+tuple(other if mask&(1<<i) else a for i in range(3)))
    candidates=[(a,b,c,d) for b,c,d in itertools.product(range(25),repeat=3) if len({a,b,c,d})>2]
    candidates.sort(key=lambda t:(max(t)-min(t),sum(abs(x-y) for x,y in zip(t,t[1:]))))
    # Retain rare silhouettes collected from the scalar ray test.
    import ast
    observed=ast.literal_eval(Path('corners.txt').read_text())
    keep=[k for k in observed if k[0]==a]
    choices.extend(keep)
    choices.extend([k for k in candidates if k not in keep][:256-len(choices)])
    indices={k:i for i,k in enumerate(choices)}
    keys.extend(choices)
    for b,c,d in itertools.product(range(25),repeat=3):
        t=(a,b,c,d)
        if t not in indices:
            other=max(t,key=lambda v:abs(v-a))
            t=tuple(a if abs(x-a)<=abs(x-other) else other for x in t)
        lut.append(indices[t])
    lut.extend(bytes(16384-15625))
Path("lookup.bin").write_bytes(lut)
Path("patterns.bin").write_bytes(bytes(x for key in keys for x in key))
stride=len(keys)*30
strips=bytearray()
# Word offsets to straight-line VRAM writers. GNU as elides zero displacement.
offsets=[]
pc=0
for c in range(7):
    for f in range(7):
        offsets.append(pc)
        pc+=60+4*bool(c)+8*(c+f)-2*bool(c)-2*bool(f)
with open('depth.bin','wb') as f:
    for d in range(4096):
        i=min(range(len(heights)),key=lambda i:abs(heights[i]-104*512/max(1,d*4)))
        f.write(struct.pack('>I',i*16384))
with open("codes.bin","wb") as f:
    for d in range(4096):
        i=min(range(len(heights)),key=lambda i:abs(heights[i]-104*512/max(1,d*4)))
        f.write(struct.pack(">I",i*257))
with open("pairs.bin","wb") as f:
    for d in range(4096):
        i=min(range(len(heights)),key=lambda i:abs(heights[i]-104*512/max(1,d*4)))
        f.write(struct.pack(">HHHH",i*625,i*25,i*256,i))
with open("offsets.bin","wb") as f:
    for i in range(6400):f.write(struct.pack(">I",i*30))
for n in range(20):
    if n and n%5==0:strips.extend(bytes(1048576-len(strips)%1048576))
    eye=4+8*n/19
    rows=[]
    for h in heights:
        line=bytes(pixel(y,h,eye) for y in range(224)).translate(encode)
        rows.append([line[i:i+16] for i in range(0,224,16)])
    coarse=[tuple(bytes(c for c in line[4::8] for j in range(8)).translate(qmap) for line in wall) for wall in rows]
    for key in keys:
        h=heights[max(key)]
        ceil=min(6,max(0,(112-round((16-eye)*h/4))//16))
        floor=min(6,max(0,(112-round(eye*h/4))//16))
        for row in range(14):
            source=rows if len(set(key))==1 else coarse
            lines=tuple(source[k][row] for k in key)
            if lines not in tiles:
                tiles[lines]=len(patterns)
                for atlas,lut in zip((patterns,upper),faces):
                    lanes=[]
                    for n,line in enumerate(lines):
                        shades=(1,2,4+n*3,5+n*3,6+n*3,6+n*3)
                        lanes.append([planes[t if t<4 else shades[t-4]] for t in line.translate(lut)])
                    def half(i):
                        return bytes((a&240)|(b&15) for left,right in zip(lanes[i],lanes[i+1]) for a,b in zip(left,right))
                    atlas.append(half(2)+half(0))
            strips.extend(struct.pack('>H',tiles[lines]))
        strips.extend(struct.pack('>H',offsets[ceil*7+floor]))
print("walls",len(patterns),flush=True)
import surfaces
surfaces.transfers()
from deck import write_deck
write_deck(heights,offsets)
# Put heading 31 in fixed ROM to keep each bank below one MiB.
table=surfaces.phase_table()
Path('lastphase.bin').write_bytes(table[-1920:])
table=table[:-1920]
strips=strips.ljust(4*1048576,bytes(1))
for end in range(1048576,4*1048576+1,1048576):
    assert not any(strips[end-len(table):end])
    strips[end-len(table):end]=table
Path('strip.bin').write_bytes(strips)
# Each height lookup gives screen row in 16-pixel units, including offscreen clamps.
with open('planes.bin','wb') as f:
    for delta in [8*v-k for k in range(8) for v in range(-12,13)]:
        f.write(bytes(max(0,min(14,round(7-delta*104/max(1,d*16)))) for d in range(512)))
# 16x16 atlas of beams, shutter slats, treadplate, and light bars.
def steel(style,u,y):
    if style==0:
        if y in (4,5):return 14
        if 8<=y<=11 and u%8==2:return 8 if y==8 else 2
        return [8,6,3,1,14,14,1,4,5,5,5,4,3,2,1,1][y]
    if style==1:
        if y in (0,1,14,15):return [5,4,1,2][y%14 if y<14 else y-12]
        if u%8 in (0,7):return 6 if u%8==0 else 2
        return 3 if y in (3,12) else 4
    if style==2:
        if u%8 in (0,1,7):return (6,4,1)[(u+1)%8]
        if y in (0,15):return 3
        if u%8 in (2,6) and y in (3,12):return 8
        return 2 if y in (6,9) else 4
    if style==3:return 14 if u in (0,15) else 12 if u in (1,14) else [8,6,5,5,5,4,4,3,3,3,2,2,2,1,1,1][y]
    if style==4 and u==5:return 2 if y<8 else 14 if y<10 else 4
    if style==4:return (4+((u>>(1-y//8))&1) if u<4 else 14 if u in (4,11) else 6) if y>0 else 8
    return 14 if y in (2,3,12,13) else 10 if y in (1,14) else 3
steelbase=len(patterns)
patterns.extend(tile(steel(t,u,j) for j in range(16)) for t in range(6) for u in range(16))
# Deck perimeter lights and center spine, indexed by projected world X.
patterns.extend(tile((14 if u in (0,1,14,15) else 8 if u in (7,8) else 4+(u%2)) if j not in (0,15) else 3 for j in range(16)) for u in range(16))
Path('sizes.inc').write_text(f'.equ EYE_STRIDE,{stride}\n.equ STEEL,{steelbase}\n')
# Ramp contact in pixels. For side walls use the ray slope plus 104/d.
with open('ramp.bin','wb') as f:
    for eye in range(65):
        f.write(bytes(min(224,max(0,round(112+(eye-32)*1664/max(1,d*8)))) for d in range(1024)))
    for i in range(128):
        for x in range(80):
            a=i*tau/128
            f.write(struct.pack('>h',round(208*(cos(a)-(x-39.5)/52*sin(a))/3)))
    f.write(bytes(0 if v in (6,7,8) else v for v in Path('map.bin').read_bytes()))
with open('sizes.inc','a') as f:f.write(f'.equ SLOPE,{len(patterns)}\n')
for offset in range(16):
    patterns.append(tile(3 if j<offset else 8 if j==offset else 4 for j in range(16)))
for phase in range(16):
    patterns.append(tile([2,7,6,5,5,5,5,4,4,4,4,4,4,4,3,3][(j+phase)%16] for j in range(16)))
from bot import write_aim
from arsenal import bake
write_aim()
bake(patterns)
# Full-height lift panels. Each projected height has a continuous steel frame.
with open('sizes.inc','a') as f:f.write(f'.equ HOIST,{len(patterns)}\n')
def hoist(u,y):
    x=min(u,63-u)
    if y<4:return [8,7,5,1][y]
    if y<12:return 11 if (u+y//2)%16<8 else 1
    if y<16:return [1,6,4,2][y-12]
    if y>=57:return [1,5,7,5,3,2,1][y-57]
    if x<9:
        if x in (3,4) and 21<=y<51:return 15 if y%10 else 13
        return [1,5,8,4,4,6,5,3,1][x]
    if x<14:return [2,6,5,3,2][x-9]
    if y in (17,54):return 6
    if y in (18,55):return 1
    if x<18:return 7 if y in (21,51) and x==15 else 4
    if y<23 or y>49:return 2
    if x==18 or y in (23,49):return 5
    if x>=21 and (0<=y-26-(31-x)<5 or 0<=y-36-(31-x)<5):return 14 if y-26-(31-x) in (0,10) else 11
    return 1
for height in range(1,15):
    for row in range(height):
        for u in range(64):
            patterns.append(tile(hoist(u,(16*row+j)*4//height) for j in range(16)))
from suit import add_suit
# Sub-tile positions of perimeter lights, sampled at ground eye height.
with open('sizes.inc','a') as f:f.write(f'.equ TRIM,{len(patterns)}\n')
for offset in range(16):
    for u in range(16):
        def lip(y):
            if y<offset:return 2 if y<offset-1 else 7
            if y<=offset+1:return 14
            return steel(0,u,y-offset+6) if y-offset<10 else 3
        patterns.append(tile(lip(j) for j in range(16)))
with open('trim.bin','wb') as f:
    for dist in range(512):
        y=max(0,112-3328/max(1,dist))
        f.write(bytes([16*max(0,min(15,round(y-16*round(y/16)+7)))]))
# Append the suit after the alternate wall tiles in the upper page.
page_tiles=1<<16
page_bytes=page_tiles*128
assert len(patterns)<=page_tiles
add_suit(upper)
assert len(upper)<=page_tiles
with open('sizes.inc','a') as f:
    f.write('.equ SUIT_ATTR,0xfc10\n')
used=len(patterns)+len(upper)+14*page_tiles
print(used,'tiles,',16*page_tiles-used,'free,',len(strips),'strip bytes')
c=b''.join(b''.join(page).ljust(page_bytes,b'\0') for page in (patterns,upper))
c+=surfaces.atlas()
assert len(c)==16*page_bytes
Path('ion-c1.c1').write_bytes(c[::2])
Path('ion-c2.c2').write_bytes(c[1::2])
from menu import build_menu
build_menu()
Path('ion-m1.m1').write_bytes(b'\xf3\x18\xfe'.ljust(131072,b'\0'))
Path('ion-v1.v1').write_bytes(bytes(1048576))






Path('solid.bin').write_bytes(bytes((4*v if v<4 else 16 if v==13 else 0) for v in Path('map.bin').read_bytes()))


import paths
paths.emit()



import kernels
kernels.emit()

with open("elevation.bin","wb") as f:
    for n in range(65):
        eye=(19*n+32)//64
        f.write(struct.pack(">IHH",0x200000+(eye%5)*192000,eye//5,0))

# Direct four-column bridge depth maps. The low byte of the front edge
# is the trim tile offset. The high byte is its first VRAM row.
planes=Path("planes.bin").read_bytes()
trim=Path("trim.bin").read_bytes()
Path("upper.bin").write_bytes(bytes((x+1)//2 for x in Path("edges.bin").read_bytes()[:512]))
Path("underside.bin").write_bytes(b"".join(bytes([planes[8192+d],trim[d]]) for d in range(512)))
Path("exit.bin").write_bytes(planes[7168:7680])
from deck import verify_ground
verify_ground()
