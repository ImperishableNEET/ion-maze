import numpy as np,subprocess,sys
from showcase import demo
from pathlib import Path
moves=demo if len(sys.argv)==1 else sys.argv[1:]
with open('profile.log','w') as f:subprocess.run(['runtime/ioncap.exe','NUL',*moves],stderr=f,check=True)
a=np.loadtxt('profile.log',skiprows=2,dtype=int)
ix=np.flatnonzero(np.diff(a[:,12]))+1
d=np.diff(ix)
print(len(ix),sum(d-1),'missed',len(d)*59.599484/d.sum())
print(np.percentile((a[ix,14]-a[ix,13])%264,[50,90,100]))
print(a[ix[1:][d>1][:5],:5])
