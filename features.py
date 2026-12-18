from pathlib import Path

def feature_paths():
    grid=Path('map.bin').read_bytes()
    def solid(v):return 1<=v<=3 or v==13
    def name(q,p):return f'feature_{q}_{p}'
    lines=[]
    for q in range(4):
        sx=1 if q&1 else -1
        sy=16 if q&2 else -16
        for y in range(1,15):
            stubs=[]
            for x in (range(1,15) if sx>0 else range(14,0,-1)):
                p=y*16+x
                if solid(grid[p]):continue
                here=name(q,p)
                lines.extend([here+':','cmp.w %d1,%d0',f'bhi.w up_{here}'])
                stubs.append(f'up_{here}:')
                for axis,out in enumerate([lines,stubs]):
                    step=sy if axis else sx
                    v=grid[p+step]
                    prev=grid[p]
                    skip=f'skip_{axis}_{here}'
                    depth=f'%d{axis}'
                    if prev==4 and v!=4:out.append(f'move.w {depth},8(%a3)')
                    if v==13 and not axis:
                        out.extend(['move.w %d0,22(%a3)','add.w %d4,%d0',f'bra.w {name(q^1,p)}'])
                        continue
                    if solid(v):
                        out.extend([f'moveq #{v},%d6','bra.w hity' if axis else 'bra.w hitx'])
                        continue
                    if v==4 and prev!=4:out.append(f'move.w {depth},6(%a3)')
                    if v>=10:
                        out.extend(['tst.w 16(%a3)',f'bne.s {skip}'])
                        if v==10:out.extend(['cmp.w #16,gate',f'beq.s {skip}'])
                        out.extend([f'move.w {depth},14(%a3)',f'move.w #{v},16(%a3)',f'move.w {depth},%d6','muls 2(%a4),%d6','swap %d6','add.w yphase,%d6','and.w #15,%d6','move.w %d6,24(%a3)'])
                    if v in (5,6,7,8,9,12):
                        if v in (6,7,8):out.extend(['tst.w incline',f'bne.s {skip}'])
                        out.extend(['tst.w 12(%a3)',f'bne.s {skip}',f'move.w {depth},10(%a3)',f'move.w #{v},12(%a3)'])
                        if v==9 and prev!=9:
                            out.extend([f'move.w {depth},%d6','muls (%a4),%d6' if axis else 'muls 2(%a4),%d6','lsl.l #4,%d6','swap %d6','add.w X,%d6' if axis else 'add.w Y,%d6'])
                            if (sy>0 if axis else sx<0):out.append('neg.w %d6')
                            out.append('move.w %d6,24(%a3)')
                    if v>=5:out.append(skip+':')
                    out.append(f'add.w %d{4+axis},{depth}')
                    if axis:out.append(f'bra.w {name(q,p+step)}')
            lines+=stubs
    Path('feature.inc').write_text('\n'.join(lines)+'\n')
