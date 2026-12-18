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
steps=[round(409*160**(i/255)) for i in range(256)]
def slot(v):
    return min(255,max(0,round(255*log(v/409,160))))
with open("start.bin","wb") as f:
    for n in range(256):
        for t in (n,256-n):
            f.write(struct.pack(">256H",*(min(30000,(t*d)>>8) for d in steps)))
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
                min(30000,interval(dx)),min(30000,interval(dy)),2*slot(interval(dx))+512*(dx>=0),2*slot(interval(dy))+512*(dy>=0),round(dx*2048),round(dy*2048)))

with open("floor.bin","wb") as f:
    for i in range(128):
        a=i*tau/128
        for x in range(0,80,2):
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
    light=[0x02ef,0x0f62,0x0b5f][wall]
    # Recessed seam, armor, lamp housing and narrow end rail.
    return [
        [0x0012,0x0123,0x0234,0x0467,0x09bc,light],
        [0x0112,0x0234,0x0357,0x068a,0x09ab,light],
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
        attrs[mat*256+u]=left*16+phase
        attrs[mat*256+u+1]=(u&32)>>1
Path('walls.bin').write_bytes(attrs)
with open('pal.bin','wb') as f:
    for pair in range(256):
        pal=[0,0x0112,0x0223,0x0334]+material(pair>>4)+material(12 if pair>>4==12 else ((pair&15)-4)%16)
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
heights=[6,8,10,12,14,16,18,20,23,26,30,34,39,45,53,63,76,93,117,150,173,202,237,284,416]
stride=3*len(heights)**2*30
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
        f.write(struct.pack('>HH',i*len(heights)*30,i*30))
for n in range(65):
    if n and n%17==0:strips.extend(bytes(1048576-len(strips)%1048576))
    eye=4+n/8
    rows=[]
    for h in heights:
        line=bytes(pixel(y,h,eye) for y in range(224)).translate(encode)
        rows.append([line[i:i+16] for i in range(0,224,16)])
    for split in (2,1,3):
        for li,left in enumerate(rows):
            for ri,right in enumerate(rows):
                h=heights[max(li,ri)]
                ceil=min(6,max(0,(112-round((16-eye)*h/4))//16))
                floor=min(6,max(0,(112-round(eye*h/4))//16))
                for l,r in zip(left,right):
                    if li!=ri:
                        q=2 if abs(li-ri)==1 and split==2 else 4
                        l,r=(bytes(c for c in line[q//2::q] for j in range(q)) for line in (l,r))
                        if q==4:l,r=l.translate(qmap),r.translate(qmap)
                    k=(split if li!=ri else 2,l,r)
                    if k not in tiles:
                        tiles[k]=len(patterns)
                        for atlas,lut in zip((patterns,upper),faces):
                            a=b''.join(planes[c] for c in l.translate(lut))
                            b=b''.join(planes[c+6 if c>=4 else c] for c in r.translate(lut))
                            if k[0]==1:a=bytes((x&15)|(y&240) for x,y in zip(a,b))
                            if k[0]==3:b=bytes((x&15)|(y&240) for x,y in zip(a,b))
                            # Highlight one-pixel bevels and darken panel seams inside a strip.
                            if li==ri:
                                # Only cut fastener notches on rail and vent rows.
                                # Leave broad armor faces quiet as they move.
                                def bevel(src,base,mask):
                                    result=bytearray()
                                    for sample in src:
                                        if sample<4:
                                            result.extend(planes[sample])
                                            continue
                                        key=codes[sample-4]
                                        ink=int(key[atlas is upper])+base
                                        edge=ink
                                        if key in ('33','32'):edge=base+2
                                        if key in ('45','15'):edge=base+4
                                        if key=='23' and atlas is upper:edge=base+1
                                        result.extend((x & (255-mask))|(y & mask) for x,y in zip(planes[ink],planes[edge]))
                                    return result
                                a=bevel(l,4,240)
                                b=bevel(r,10,15)
                            atlas.append(b+a)
                    strips.extend(struct.pack('>H',tiles[k]))
                strips.extend(struct.pack('>H',offsets[ceil*7+floor]))
print("walls",len(patterns),flush=True)
import surfaces
surfaces.transfers()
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
    for delta in [8*v-k for k in range(8) for v in range(-16,17)]:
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
