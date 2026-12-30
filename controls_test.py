import numpy as np, subprocess, tempfile
from pathlib import Path
def probe(*buttons):
    timed=8 in buttons
    with tempfile.TemporaryDirectory() as tmp:
        log=Path(tmp)/'probe.log'
        with log.open('w') as f:
            subprocess.run(['runtime/ioncap.exe','NUL','8,0',*[f'{-10 if timed else 10},{v}' for v in buttons],'6,0'],stderr=f,check=True)
        return np.loadtxt(log,skiprows=2,dtype=int)
for key,axis,expected in [(16,1,740),(32,1,540),(16<<16,1,740),(32<<16,1,540),(64<<16,2,1820),(128<<16,2,2020),(64|2,2,1820),(128|2,2,2020),(512|16,1,840)]:
    a=probe(key)
    assert a[-1,axis]==expected and a[-1,3]==0,(key,a[-1])
assert probe(256)[-1,5]>0 and probe(256<<16)[-1,5]>0
assert probe(1)[-1,9]<3
assert probe(16,8,0,8)[-1,1]==740
assert probe(16,8,0,32,0,8)[-1,1]==640
print('Both ports, run, strafe, fire, use, pause, resume and restart passed')
# A closed gate hides the second sentry even behind the earlier portal.
pair=probe(256,0,0,0)
assert np.all(pair[(pair[:,5]<7)&(pair[:,18]==80),23]==6)
assert pair[-1,23]==12 and np.count_nonzero(np.diff(pair[:,12]))==len(pair)-1
assert probe(256,0,0,0,1)[-1,19]==3
print('Shutter occlusion, two simultaneous drones and nearest-target priority passed')
q,r=2<<16,512<<16
for mask,angle in [(q,118),(r,10),(q|64,118),(r|128,10),(r|q,0),(q|128,0)]:
    assert probe(mask)[-1,3]==angle,mask
assert probe(q|(64<<16))[-1,2]<1920
assert probe(r|(128<<16))[-1,2]>1920
print('Q/R port bindings, arrow overlap, cancellation and simultaneous strafing passed')
