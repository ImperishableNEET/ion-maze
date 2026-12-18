from tour import *
with open('bench.log','w') as f:subprocess.run(['runtime/ioncap.exe','NUL',*route],stderr=f,check=True)
a=np.loadtxt('bench.log',skiprows=2,dtype=int)
v=a[np.flatnonzero(np.diff(a[:,12]))+1]
t=np.diff(v[:,13:17],axis=1)%264
print(len(a),len(v),np.unique(v[:,8],return_counts=True))
for i in range(0,len(v),100):
 x=t[i:i+100]
 print(i,x.mean(0).astype(int),x.sum(1).max(),v[i:i+100,8].sum())
print(v[t.sum(1).argmax()])
