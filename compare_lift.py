from pathlib import Path
from tour import *
import tempfile
routes=[(['15,0','32,128','153,16','32,64','42,16','30,0','40,16','25,0','6,64','12,128','6,64','26,16','23,0','67,32','20,0'],220),(['15,0','130,16','32,128','70,16','20,0','50,32','32,64','52,16','20,0'],5),(route[:21]+['25,0','40,256','20,0','40,256','20,0'],sum(int(s.split(',')[0]) for s in route[:13])-10)]
with tempfile.TemporaryDirectory() as tmp:
 enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s','640x224','-framerate','59.599484','-i','pipe:0','-vf',"scale=1920:672:flags=neighbor,pad=1920:736:0:64:0x0b1120,drawtext=fontfile='C\\:/Windows/Fonts/consolab.ttf':text='01   PRISM   /   BEFORE':x=30:y=18:fontsize=28:fontcolor=0xb5c8df,drawtext=fontfile='C\\:/Windows/Fonts/consolab.ttf':text='02   HOIST   /   AFTER':x=990:y=18:fontsize=28:fontcolor=0x46eaff,format=yuv420p",'-c:v','libx264','-preset','veryfast','-crf','14','-movflags','+faststart','Lift-Comparison.mp4'],stdin=subprocess.PIPE)
 for j,(moves,start) in enumerate(routes):
  clips=[]
  for i,root in enumerate(['../IonMaze-Prism','.']):
   path=Path(tmp)/str(i)
   log=f'scene{j}-{i}.log'
   with open(log,'w') as f:subprocess.run(['runtime/ioncap.exe',path,*moves],cwd=root,stderr=f,check=True)
   a=np.loadtxt(log,skiprows=2,dtype=int)
   ix=np.flatnonzero(np.diff(a[:,12]))+1
   print(j,root,len(ix),sum(np.diff(ix)-1),a[-1,:7],flush=True)
   if i:assert np.all(np.diff(ix)==1)
   clips.append(np.memmap(path,'u1','r').reshape(-1,224,320,4)[ix[start:]+1])
  for pair in zip(*clips):enc.stdin.write(np.hstack(pair).tobytes())
  del clips
 enc.stdin.close()
 assert enc.wait()==0
