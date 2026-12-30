from tour import *
moves=[]
for step in route:
 n,k=map(int,step.split(','))
 while n:
  d=min(25,n) if k==16 else n
  moves.append(f'{d},{k}')
  if k==16:moves.append('128,128')
  n-=d
with open('extended.log','w') as f:subprocess.run(['runtime/ioncap.exe','NUL',*moves],stderr=f,check=True)
a=np.loadtxt('extended.log',skiprows=2,dtype=int)
ix=np.flatnonzero(np.diff(a[:,12]))+1
print(len(ix),a[ix[1:][np.diff(ix)>1],:5],a[:,26].max(),np.unique(a[:,23],return_counts=True))
assert len(ix)==7870
print('misses',sum(np.diff(ix)-1))
