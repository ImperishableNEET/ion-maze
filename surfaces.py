"""Pages 2-12 hold the near field, pages 13-15 the three distant bands.
Each heading record contains six tile offsets and six near-field attributes.
"""
from pathlib import Path
import math,struct
import numpy as np

def directions(count=16):
    # Fit representative ray vectors to the 32 headings in a quadrant.
    # Include the lateral stretch at the edges instead of assuming unit length.
    a=np.arange(32)[:,None]*math.tau/128
    k=(np.arange(80)-39.5)/52
    rays=np.exp(1j*a)*(1+1j*k)
    centers=1.08*np.exp(1j*np.linspace(-.61,2.13,count))
    for _ in range(24):
        labels=np.abs(rays[:,:,None]-centers).argmin(axis=2)
        centers=np.array([rays[labels==i].mean() for i in range(count)])
    return rays,labels,centers

def phase_table():
    rays,labels,_=directions()
    _,outer,_=directions(12)
    table=bytearray()
    for heading in range(32):
        for col in range(80):
            vector=int(labels[heading,col])
            near=int(outer[heading,col])
            for band in range(6):
                pos=rays[heading,col]*(104/(104-16*band))
                n=128 if band<3 else 64
                x=round(n*pos.real)
                y=round(n*pos.imag-x/n)
                slot=vector%4 if band<3 else vector
                if band==0:slot=near%4
                tile=((n*y+x)*(65536//(n*n))+slot)&65535
                table.extend(struct.pack('>H',tile))
            for band in range(3):
                page=(2+near//4) if band==0 else (1+4*band+vector//4)
                table.extend(struct.pack('>HH',0xe000+page*16,0xe102+page*16))
    assert len(table)==32*1920
    return table

def pattern(band):
    # Filter a repeating panel offline. Retain separate ink indices for
    # deck hardware and overhead vents, soften high contrast seams with depth.
    axis=abs(((np.arange(512)+.5)/512+.5)%1-.5)
    lo,hi=np.minimum.outer(axis,axis),np.maximum.outer(axis,axis)
    c=np.full(lo.shape,4,dtype=np.uint8)
    c[hi<.41]=5
    c[(hi<.36)&(hi>.33)]=3
    c[hi>.455]=2
    c[hi>.48]=1
    c[(hi>.405)&(hi<.431)]=7
    c[(lo<.16)&(hi>.39)&(hi<.445)]=10
    c[(lo<.12)&(hi>.405)&(hi<.43)]=11
    c[(lo>.35)&(lo<.4)&(hi<.4)]=8
    c[(hi<.19)&(lo<.035)]=4
    # The floor palette reveals the access plates. Overhead, the
    # same ink indices pick out a separate bank of ventilation slots.
    if band<3:
        c[(hi<.275)&(hi>.228)&(lo>.14)]=12
        c[(hi<.24)&(lo<.135)]=13
        c[(hi<.205)&(lo<.092)]=14
        c[(hi<.17)&(hi>.126)&(lo<.092)]=15
        c[(hi<.317)&(hi>.29)&(lo<.21)]=2
        c[(hi<.39)&(hi>.35)&(lo>.35)]=15
    light=np.array([0,1,2,3,4,5,6,7,8,9,10,11,5,5,5,5],float)[c]
    # Separable box filter with wrap at panel edges.
    radius=(4,5,6,8,13,22)[band]
    for axis in (0,1):
        light=sum(np.roll(light,j,axis) for j in range(-radius,radius+1))/(2*radius+1)
    return np.where(c>=12,c,light)

def atlas():
    image=bytearray()
    planes=np.array([[255 if c&(1<<b) else 0 for b in (0,2,1,3)] for c in range(16)],np.uint8)
    _,_,outer=directions(12)
    row=np.arange(16)[None,None,:]-7.5
    side=np.array([1.5,.5,-.5,-1.5])[None,:,None]
    _,_,centers=directions()
    for band in range(6):
        mid=104-16*band
        depth=104/(mid-row)
        texture=pattern(band)
        n=128 if band<3 else 64
        phase=np.arange(n*n)[:,None,None]
        vectors=outer if band==0 else centers
        page=np.empty((n*n,len(vectors),4,16),np.uint8)
        for i,ray in enumerate(vectors):
            delta=(depth-104/mid)*ray+1j*ray/abs(ray)*side*depth/208
            u=(phase%n)/n+delta.real
            v=phase/(n*n)+delta.imag
            ink=texture[np.floor(u*512).astype(int)%512,np.floor(v*512).astype(int)%512]
            # Attenuate detail continuously across the bands toward the horizon.
            z=mid-row
            strength=np.clip((z-23)/50,0,1)
            haze=np.clip((z+2)/16,2,4)
            filtered=haze+(ink-haze)*strength
            page[:,i]=np.where(ink>=12,ink,np.rint(filtered))
        # Neo Geo C tiles store the right half first. Pack four 4-pixel
        # source lanes, each reduced to a single pixel at 0x03ff shrink.
        step=4 if band<3 else 16
        for j in range(0,len(vectors),step):
            group=page[:,j:j+step]
            image.extend(((planes[group[:,:,::2]]&240)|(planes[group[:,:,1::2]]&15)).tobytes())
    assert len(image)==14*8388608
    return image

def transfers():
    # Jump to a straight-line upload for the run of ceiling, wall and floor.
    code=['transfer_index:']
    for c in range(7):
        for f in range(7):
            code.append(f'.word span_{c}_{f}-transfer_code')
    code.append('transfer_code:')
    for c in range(7):
        for f in range(7):
            code.append(f'span_{c}_{f}:')
            if c:code.append(f'lea {2*c}(%a0),%a0')
            for i in range(14):
                if c<=i<14-f:
                    code+=['move.w (%a0)+,(%a5)','move.w %d1,(%a5)']
                else:
                    band=min(i,13-i)
                    if band<3:
                        attr=f'{12+4*band+2*(i>=7)}(%a4)'
                        shift='%d2'
                    else:
                        attr=f'#0x{(0xe000 if i<7 else 0xe102)+16*(10+band):04x}'
                        shift='%d5'
                    # Keep each near ceiling tile live until its matching floor row.
                    reg='%d'+str([3,4,6][band]) if band<3 else '%d7'
                    if i<7 or band>=min(c,3):
                        code+=[f'move.w {2*band}(%a4),{reg}',f'add.w {shift},{reg}']
                    code+=[f'move.w {reg},(%a5)',f'move.w {attr},(%a5)']
            code.append('bra.w nextspan')
            if c and f:code.append(f'.space {6*min(3,c,f)-2}')
    Path('transfers.inc').write_text('\n'.join(code)+'\n')
