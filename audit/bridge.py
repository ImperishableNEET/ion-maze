"""Run from IonMaze-Hoist using python audit/bridge.py. Requires FFmpeg and NumPy."""
from pathlib import Path
import sys,subprocess,tempfile
import numpy as np
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from tour import route
out=root/'audit'
with tempfile.TemporaryDirectory() as tmp:
 path=Path(tmp)/'turn.bgra'
 for name,moves in [('under',['15,0','100,16']),('above',route[:13]+['50,16'])]:
  with open(out/(name+'-spin.log'),'w') as f:
   subprocess.run([root/'runtime/ioncap.exe',path,*moves,'512,128'],cwd=root,stderr=f,check=True)
  a=np.loadtxt(out/(name+'-spin.log'),skiprows=2,dtype=int)
  ix=np.flatnonzero(np.diff(a[:,12]))+1
  assert len(ix)==512+sum(int(s.split(',')[0]) for s in moves)
  gap=np.diff(ix[-513:])
  print(name,'misses',sum(gap-1),'headings',a[ix[-512:][gap>1],3])
  v=np.memmap(path,'u1','r').reshape(-1,224,320,4)
  data=v[ix[-512]+1:ix[-1]+2]
  print('exact raw repeats',sum(np.array_equal(x,y) for x,y in zip(data,data[1:])))
  subprocess.run(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgra','-s','320x224','-framerate','59.599484','-i','pipe:0','-vf','scale=960:672:flags=neighbor,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','13',out/(name+'.mp4')],input=data.tobytes(),check=True)
  assert np.all(gap==1) and all(not np.array_equal(x,y) for x,y in zip(data,data[1:]))
  del data,v
