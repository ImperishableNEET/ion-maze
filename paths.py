"""Generate horizontal and vertical fall-through runs for the solid grid.
D0 is the signed difference between the next X and Y crossing. Stepping
X updates the condition flags directly. Equal distances go to X.
"""
from pathlib import Path
import struct

def emit():
    from features import feature_paths
    feature_paths()
    grid=Path('solid.bin').read_bytes()
    code=['solidpaths:']
    for p,v in enumerate(grid):
        code.append('.long '+','.join('fault' if v else f'cx{q}_{p}' for q in range(4)))
        code.append('.long '+','.join('fault' if v else f'feature_{q}_{p}' for q in range(4)))
    for q in range(4):
        sx=1 if q&1 else -1
        sy=1 if q&2 else -1
        for axis in ('x','y'):
            for row in range(1,15):
                direction=sx if axis=='x' else sy
                for col in (range(1,15) if direction>0 else range(14,0,-1)):
                    p=row*16+col if axis=='x' else col*16+row
                    if grid[p]:continue
                    w,h=grid[p+sx],grid[p+16*sy]
                    hitx=['add.w %d1,%d0',f'moveq #{w},%d6','rts']
                    if w==16:hitx=['add.w %d4,%d0',f'bra.w cx{q^1}_{p}']
                    if axis=='x':
                        code.extend([f'cx{q}_{p}:',f'bgt.w goy{q}_{p}',f'gox{q}_{p}:'])
                        code+=hitx if w else ['add.w %d4,%d0']
                    else:
                        code.extend([f'ble.w gox{q}_{p}',f'goy{q}_{p}:'])
                        if h:code.extend(['move.w %d1,%d0',f'moveq #{h-128},%d6','rts'])
                        else:code.extend(['add.w %d5,%d1','sub.w %d5,%d0'])
    Path('solidpaths.inc').write_text('\n'.join(code)+'\n')
    rays=Path('dda.bin').read_bytes()
    out=bytearray()
    for a in range(128):
        start=a*5122
        out+=rays[start:start+2]
        for k in range(320):
            off=start+2+16*k
            dx,dy,ix,iy,ux,uy=struct.unpack_from('>hhHHHH',rays,off)
            q=4*((dx>0)+2*(dy>0))
            if k%4:
                out+=struct.pack('>5H',ux,uy,q,ix,iy)
            else:
                dx,dy=q+(0 if k%16 else 16),0
                out+=struct.pack('>HHhhHH',ux,uy,dx,dy,ix,iy)+rays[off+12:off+16]
    Path('cast.bin').write_bytes(out)
if __name__=='__main__':emit()
