from tour import *
moves=[]
for i,step in enumerate(route):
    moves.append(step)
    if i in [0,1,5,8,11,13,18,21,23]:moves.append('128,128')
with open('spins.log','w') as log:
    subprocess.run(['runtime/ioncap.exe','NUL',*moves],stderr=log,check=True)
a=np.loadtxt('spins.log',skiprows=2,dtype=int)
f=np.flatnonzero(np.diff(a[:,12]))+1
assert (a[f,18]==80).all()
print(len(a),len(f),np.unique(np.diff(f),return_counts=True),a[-1,:7])
assert len(f)==sum(int(s.split(',')[0]) for s in moves)
assert np.all(np.diff(f)==1)
assert np.all(a[f,23]<=16)
assert np.all(a[f,24]==6) and np.max(a[:,26])<=96
print('Peak sprites per scanline',max(a[:,26]))
# Fire through a full rotation with both guard slots available.
with open('crossfire.log','w') as log:
    subprocess.run(['runtime/ioncap.exe','NUL','72,256','128,129','128,65'],stderr=log,check=True)
b=np.loadtxt('crossfire.log',skiprows=2,dtype=int)
swaps=np.flatnonzero(np.diff(b[:,12]))+1
assert len(swaps)==328 and np.all(np.diff(swaps)==1)
assert np.all(b[swaps,18]==80) and np.all(b[swaps,24]==6)
assert b[:,26].max()<=96 and b[:,23].max()==12
print('Fire and turn:',len(swaps),'consecutive swaps, peak sprites per scanline',max(b[:,26]))
