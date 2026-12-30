"""Generate horizontal and vertical fall-through runs for the solid grid.
D0 is the signed difference between the next X and Y crossing. Stepping
X updates the condition flags directly. Equal distances go to X.
"""
from pathlib import Path
import struct

def emit():
    Path('feature.inc').write_text('')
    grid=Path('solid.bin').read_bytes()
    geom=Path('map.bin').read_bytes()
    code=['solidpaths:']
    for p,v in enumerate(grid):
        code.append('.long '+','.join('fault' if v else f'cx{q}_{p}' for q in range(4)))
        code.append('.long '+','.join('fault' if v else f'gx{q}_{p}' for q in range(4)))
    for p,v in enumerate(grid):
        code.append('.long '+','.join('fault' if v else f'yx{q}_{p}' for q in range(4)))
        code.append('.long '+','.join('fault' if v else f'fx{q}_{p}' for q in range(4)))
    def events(p,step,flip,first):
        v=geom[p+step]
        prev=geom[p]
        if (v==prev and v not in (5,6,7,8,9,12)) or (v<4 and prev!=4) or (mode>=4 and v in (10,11) and prev!=4):return []
        axis=abs(step)==16
        out=[]
        if first:out.append('add.w %d1,%d0')
        d='%d0' if first else '%d1'
        if prev==4:out.append(f'move.w {d},8(%a3)')
        if v==4:out.append(f'move.w {d},6(%a3)')
        if v==13 and not axis:out.append(f'move.w {d},22(%a3)')
        if v>=10 and v!=13 and mode<4:
            label=f'end{mode}_{q}_{p}_{int(first)}'
            out.extend(['tst.w 16(%a3)',f'bne.s {label}'])
            if v==10:out.extend(['cmp.w #16,gate',f'beq.s {label}'])
            out.extend([f'move.w {d},14(%a3)',f'move.w #{v},16(%a3)',f'move.w {d},%d6','muls %d2,%d6','swap %d6','add.w yphase,%d6','and.w #15,%d6','move.w %d6,24(%a3)',label+':'])
        if v in (5,6,7,8,9,12):
            label=f'floor{mode}_{q}_{p}_{int(first)}'
            if v in (6,7,8):out.extend(['tst.w incline',f'bne.s {label}'])
            out.extend(['tst.w 12(%a3)',f'bne.s {label}',f'move.w {d},10(%a3)',f'move.w #{v},12(%a3)'])
            if v==9:
                out.extend([f'move.w {d},%d6','swap %d2\nmuls %d2,%d6\nswap %d2' if axis else 'muls %d2,%d6','lsl.l #4,%d6','swap %d6','add.w X,%d6' if axis else 'add.w Y,%d6'])
                if (step>0 if axis else step<0):out.append('neg.w %d6')
                out.append('move.w %d6,24(%a3)')
            out.append(label+':')
        if first:out.append('sub.w %d1,%d0')
        return out
    for p,v in enumerate(grid):
        code.append('.long '+','.join('fault' if v else f'px{q}_{p}' for q in range(4)))
        code.append('.long '+','.join('fault' if v else f'qx{q}_{p}' for q in range(4)))
    # A pair with identical first distances shares its first decision.
    # A solid neighbor cannot depend on the later step intervals.
    pairs=[]
    start=len(code)
    for flip in range(2):
        name='cy'[flip]
        for p,v in enumerate(grid):
            entries=[]
            for q in range(4):
                if v:
                    entries.append('fault')
                    continue
                sx=1 if q&1 else -1
                sy=16 if q&2 else -16
                major,minor=(sy,sx) if flip else (sx,sy)
                w,h=grid[p+major],grid[p+minor]
                if not (0<w<16 or 0<h<16):
                    entries.append(f'{name}x{q}_{p}')
                    continue
                label=f'pair{flip}_{q}_{p}'
                entries.append(label)
                code.extend([label+':',('bge' if flip else 'bgt')+f'.s {label}m'])
                if 0<w<16:
                    code.extend(['lea sharedMajor,%a0','add.w %d1,%d0','rts'])
                else:code.extend([f'lea {name}x{q}_{p},%a0',f'bra.w {name}a{q}_{p}'])
                code.append(label+'m:')
                if 0<h<16:
                    code.extend(['lea sharedMinor,%a0','move.w %d1,%d0',f'moveq #{h*4-128},%d2','rts'])
                else:code.extend([f'lea {name}x{q}_{p},%a0',f'bra.w {name}b{q}_{p}'])
            pairs.append('.long '+','.join(entries))
    code[start:start]=[entry for p in range(256) for entry in (pairs[p],pairs[p+256])]
    code.extend(['sharedMajor:','add.w %d1,%d0','rts','sharedMinor:','move.w %d1,%d0','moveq #-1,%d2','rts'])
    for mode in range(6):
        flip=mode%2
        feature=mode>=2
        name='cygfpq'[mode]
        for q in range(4):
            sx=1 if q&1 else -1
            sy=1 if q&2 else -1
            major,minor=(16*sy,sx) if flip else (sx,16*sy)
            for row in range(1,15):
                group=[]
                for col in (range(1,15) if major>0 else range(14,0,-1)):
                    p=row*16+col if abs(major)==1 else col*16+row
                    if grid[p]:continue
                    w,h=grid[p+major],grid[p+minor]
                    branch='bge' if flip else 'bgt'
                    code.extend([f'{name}x{q}_{p}:',f'{branch}.w {name}b{q}_{p}' if feature else f'{branch}.s {name}b{q}_{p}',f'{name}a{q}_{p}:'])
                    if feature:code.extend(events(p,major,flip,True))
                    if w==16:code.extend(['add.w %d4,%d0',f'bra.w {name}x{q^1}_{p}'])
                    elif w:
                        # The next BPL uses the sign of the positive wall depth.
                        # Only a feature ray also needs the material in D2.
                        code.append('add.w %d1,%d0')
                        if feature:code.append(f'move.w #{w*64},%d2')
                        code.append('rts')
                    else:code.append('add.w %d4,%d0')
                    group.append(f'{name}b{q}_{p}:')
                    if feature:group.extend(events(p,minor,flip,False))
                    if h==16:group.extend(['add.w %d5,%d1','sub.w %d5,%d0',f'bra.w {name}x{q^1}_{p}'])
                    elif h:
                        # The long sign bit selects minor UV, and the low
                        # word indexes wallattrs without a shift or mask.
                        marker=f'move.l #{0x80000000+h*64},%d2' if feature else 'moveq #-1,%d2'
                        group.extend(['move.w %d1,%d0',marker,'rts'])
                    else:group.extend(['add.w %d5,%d1','sub.w %d5,%d0',f'bra.w {name}a{q}_{p+minor}'])
                    if w:
                        code+=group
                        group=[]
                assert not group
    # Promote short branches when the target fits in the current run.
    for n,line in enumerate(code):
        if not line.startswith(('bge.w ','bgt.w ')):continue
        label=line.split()[-1]+':'
        for dist in range(1,min(28,len(code)-n)):
            if code[n+dist]==label:
                code[n]=line.replace('.w ','.s ')
                break
    Path('solidpaths.inc').write_text('\n'.join(code)+'\n')
    rays=Path('dda.bin').read_bytes()
    out=bytearray()
    for a in range(128):
        start=a*5122
        out+=rays[start:start+2]
    Path('cast.bin').write_bytes(out)
if __name__=='__main__':emit()
