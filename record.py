"""Record the 320-column renderer from the cartridge in the Geolith AES core."""
from pathlib import Path
import os, tempfile, subprocess, sys, numpy as np
from tour import route

def record(name,steps=route):
    with tempfile.TemporaryDirectory() as tmp:
        raw=Path(tmp)/'video.bgra'
        log=Path(name+'.log')
        with log.open('w') as f:
            subprocess.run(['runtime/ioncap.exe',raw,*steps],stderr=f,check=True,env={**os.environ,"ION_CHECK_PAGES":"1"})
        lines=log.read_text().splitlines()
        fps=lines[0].split()[1]
        assert lines[1]=='320x224'
        a=np.loadtxt(log,skiprows=2,dtype=int)
        assert raw.stat().st_size==(len(a)+1)*320*224*4
        flips=np.flatnonzero(np.diff(a[:,12]))+1
        assert len(flips)==sum(int(s.split(',')[0]) for s in steps)
        assert set(a[flips,7])=={0}
        assert np.all(np.diff(flips)==1)
        assert np.all(a[flips,18]==80)
        assert set(a[flips,17])==set(range(65))
        assert a[-1,9]==0 and a[:,10].max()==16
        assert a[-1,5]==16 and a[-1,6]==0
        assert set(a[:,4])==set(range(9))
        inside=(a[:,1]//256==7)&(a[:,2]//256==7)
        assert set(a[inside,4])=={0,8}
        assert tuple(a[-1,1:4])==(520,1930,0)
        shots=[(67,'bridge'),(172,'drone'),(246,'shutter'),(722,'deck'),(1280,'mirror')]
        assert np.all(a[:,23]<=16)
        assert np.all(a[flips,24]==6)
        assert np.max(a[:,26])<=96
        assert np.all((a[flips,28]>=6)==np.isin(a[flips,25],[8,9,10]))
        for col,title in [(29,"ceiling"),(30,"floor"),(31,"bridge")]:
            assert a[flips,col].max()>80
            print(title, "visible in", np.count_nonzero(a[flips,col]), "frames")
        if steps is not route:
            bot=int(Path('sizes.inc').read_text().split('BOT,')[1].splitlines()[0])
            cycles=(a[a[:,27]>=0,27]-bot)//384
            assert set(cycles)==set(range(27)),set(cycles)
            assert set(a[flips,25])==set(range(14))
            print('All 27 drone poses and 14 weapon poses, peak strips per line',max(a[:,26]))
            assert a[-1,19]==a[-1,20]==0
            assert np.all(a[:200,23]<=6)
            suit=a[a[:,21]>0]
            base=int(Path("sizes.inc").read_text().split("SUIT,")[1].splitlines()[0])
            poses=(suit[:,22]-base)//384
            assert set(poses//4)==set(range(9))
            assert set(poses%4)==set(range(4))
            assert suit[:,21].max()==16
            assert np.any((suit[:,23]>0)&(suit[:,23]<4))
            print("All drones down, nine angles, all animation states, partial clipping and maximum scale verified")
            shots=[(37,"hoist-concourse"),(530,"hoist-panels"),(850,"hoist-catwalk"),(1434,"hoist-mirror"),(1792,"hoist-scout")]
        print(name,len(a),'frames',len(flips),'flips',(len(flips)-1)*float(fps)/(flips[-1]-flips[0]),'views/sec',np.unique(a[flips,7],return_counts=True),flush=True)
        start=flips[0]+1
        out=name+'.mp4'
        subprocess.run(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgra','-s','320x224','-framerate',fps,'-i',raw,
            '-vf',f'trim=start_frame={start},setpts=PTS-STARTPTS,scale=1280:896:flags=neighbor,format=yuv420p',
            '-r',fps,'-c:v','libx264','-crf','14','-preset','fast','-movflags','+faststart',out],check=True)
        count=subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-count_frames','-show_entries','stream=nb_read_frames','-of','csv=p=0',out])
        assert int(count)==len(a)+1-start,(count,len(a)+1-start)
        # Representative frames from the same unscaled core video buffer.
        frames=np.memmap(raw,'u1','r').reshape(-1,224,320,4)
        if len(flips):
            from PIL import Image
            for n,label in shots:
                Image.fromarray(frames[flips[n]+1,:,:,:3][:,:,::-1]).resize((960,672),Image.Resampling.NEAREST).save(label+'.png')

        del frames
if __name__=='__main__':
    record('IonMaze-Hoist-route')
