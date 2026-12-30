from pathlib import Path
import numpy as np,struct
raw=Path('dda.bin').read_bytes()
grid=Path('solid.bin').read_bytes()
start=Path('start.bin').read_bytes()
a=np.loadtxt('IonMaze-Arc.log',skiprows=2,dtype=int)

ix=np.flatnonzero(np.diff(a[:,12]))+1
def record(h):
    rays=[struct.unpack_from('>hhHHHH',raw,h*5122+2+k*16) for k in range(320)]
    pairs=[]
    for k in range(1,320,4):
        b,c,d=rays[k:k+3]
        def state(r):
            sx,sy,ix,iy,ux,uy=r
            return sx>0,sy>0,iy<ix,ux,uy
        if state(b)==state(c)==state(d):pairs.extend([b,b])
        elif state(c)==state(d) and state(c)[:3]!=state(b)[:3]:pairs.append(c)
    return pairs
arrays=[record(h) for h in range(128)]
count=shared=0
for x,y,h in a[ix,1:4].tolist():
    for sx,sy,ix,iy,ux,uy in arrays[h]:
        count+=1
        tx=struct.unpack_from('>H',start,640*(x&255)+ux)[0]
        ty=struct.unpack_from('>H',start,640*(y&255)+uy)[0]
        pos=y//256*16+x//256
        shared+=0<grid[pos+(sx if tx<=ty else sy)]<16
print(count,shared)
