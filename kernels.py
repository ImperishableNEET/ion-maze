"""Generate 128 straight-line 68000 view routines in program banks 4..7.
Each 32 KiB slot ends with a 320-entry ROM return stream at +30720.
With interrupts masked, each traversal consumes one address via RTS.
A4/D7 carry fixed-point eye biases between feature samples. For each
independent hit, bit 17 of the biased product is U bit 5. LSR and ADDX
append B, C, D to A in display order. The palette generator uses that order.
"""
from pathlib import Path
import struct
def emit():
 raw=Path("dda.bin").read_bytes()
 out=[]
 for a in range(128):
    emit=out.append
    base=0x200000+32768*a
    emit(f'.org {base}')
    last=-1
    remaining=0
    c4=c5=None
    for k in range(320):
        off=a*5122+2+k*16
        sx,sy,ix,iy,ux,uy,dx,dy=struct.unpack_from('>hhHHHHhh',raw,off)
        q=4*((sx>0)+2*(sy>0))
        lane=k%4
        feature=k%4==0
        flip=iy<ix
        if feature:
            emit('moveq #0,%d6\nmove.w %d6,22(%a3)\nmove.w ondeck,6(%a3)\nmove.w %d6,12(%a3)')
            if k%16==0:emit('move.w %d6,16(%a3)')
            emit(f'move.l #{((dx&65535)<<16)|(dy&65535)},%d2')
        if flip:
            q+=8192
            ix,iy=iy,ix
            emit(f'move.w {uy}(%a5),%d0\nmove.w {ux}(%a2),%d1')
        else:emit(f'move.w {ux}(%a2),%d0\nmove.w {uy}(%a5),%d1')
        if ix!=c4:emit(f'move.w #{ix},%d4')
        if iy!=c5:emit(f'move.w #{iy},%d5')
        c4,c5=ix,iy
        if feature:q+=16 if k%16==0 else (16384-8192*flip+16*flip)
        if remaining:
            remaining-=1
        elif q!=last:
            # A shared dispatch only pays for itself when the whole
            # remaining strip can keep the selected entry point.
            same_start=lane in (1,2)
            if same_start:
                for next_lane in range(lane+1,4):
                    tx,ty,ti,tj,tu,tv=struct.unpack_from('>hhHHHH',raw,off+16*(next_lane-lane))
                    if (tu,tv,tj<ti,tx>0,ty>0)!=(ux,uy,flip,sx>0,sy>0):
                        same_start=False
                        break
            if same_start:
                emit(f'movea.l {24576+16*flip+(q%8192)}(%a6),%a0')
                remaining=3-lane
            else:
                emit(f'movea.l {q}(%a6),%a0')
        last=q
        emit('sub.w %d1,%d0')
        emit(f'jmp (%a0)\nret{a}_{k}:')

        minor,major=(dy,dx) if flip else (dx,dy)
        bmin,bmaj=('%a4','%d7') if flip else ('%d7','%a4')
        emit(f'bpl.s 1f\nmuls #{minor},%d1\nadd.l {bmin},%d1\nbra.s 2f\n1: move.w %d0,%d1\nmuls #{major},%d1\nadd.l {bmaj},%d1\n2:')
        if lane==0:
            mirror='tst.w 22(%a3)\nbeq.s 3f\nmove.w #0x400,%d2\n3:' if sx<0 else ''
            emit(f'lsl.l #4,%d1\nswap %d1\nmove.w %d0,20(%a3)\n{mirror}\nand.w #248,%d1\nor.w %d1,%d2\nlea wallattrs,%a0\nmove.w (%a0,%d2.w),4(%a3)\nand.w #16380,%d0\nlea depths,%a0\nmove.l (%a0,%d0.w),%d3\nadd.w %d0,%d0\nmove.w 4(%a1,%d0.w),%d6\nmove.b 4(%a3),%d6')
            last=-1
        else:
            emit('swap %d1\nlsr.w #2,%d1\naddx.b %d6,%d6\nand.w #16380,%d0\nadd.w %d0,%d0')
            if lane==1:emit('add.w (%a1,%d0.w),%d3')
            if lane==2:emit('add.w 2(%a1,%d0.w),%d3')
            if lane==3:
                last=-1
                emit('''move.b %d6,4(%a3)
move.w 6(%a1,%d0.w),%d1
movea.l %d3,%a0
move.b (%a0,%d1.w),%d6
add.w %d6,%d6
add.w %d6,%d6
lea wallOffsets,%a0
move.l (%a0,%d6.w),%d3
add.l eyeaddr,%d3
move.l %d3,(%a3)
lea 26(%a3),%a3''')
    emit('jmp wallcomplete')
    emit(f'.org {base+30720}')
    for k in range(320):emit(f'.long ret{a}_{k}-{(a//32)*1048576}')
 Path('kernels.inc').write_text('\n'.join(out)+'\n')
if __name__=='__main__':emit()
