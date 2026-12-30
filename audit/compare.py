from pathlib import Path
import tempfile,subprocess,numpy as np
from tour import route
from showcase import demo
def capture(root,folder,steps):
    log=folder/(root.name+'.log')
    raw=folder/(root.name+'.bgra')
    with log.open('w') as f:subprocess.run(['runtime/ioncap.exe',raw,*steps],cwd=root,stderr=f,check=True)
    a=np.loadtxt(log,skiprows=2,dtype=int)
    ix=np.flatnonzero(np.diff(a[:,12]))+1
    return np.memmap(raw,'u1','r').reshape(-1,224,320,4),ix+1
for name,steps in [('tour',demo),('under',['15,0','100,16','128,128']),('above',route[:13]+['50,16','128,128'])]:
 with tempfile.TemporaryDirectory() as tmp:
    v,i=capture(Path('../IonMaze-Duet').resolve(),Path(tmp),steps)
    w,j=capture(Path.cwd(),Path(tmp),steps)
    delta=[np.count_nonzero(np.any(v[x,:,:,:3]!=w[y,:,:,:3],axis=2)) for x,y in zip(i,j)]
    print(name,len(delta),sum(bool(k) for k in delta),max(delta),flush=True)
    del v,w
