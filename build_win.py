from pathlib import Path
import subprocess,sys,zipfile
tools=Path(sys.argv[1])
def run(name,*args):subprocess.run([tools/(name+'.exe'),*args],check=True)
subprocess.run([sys.executable,'generate.py'],check=True)
run('as','-m68000','main.s','-o','main.o')
run('ld','-Ttext=0','-e','user','--oformat=binary','main.o','-o','raw')
run('objcopy','-I','binary','-O','binary','--reverse-bytes=2','--pad-to=0x100000','raw','ion-p1.p1')
data=Path('strip.bin').read_bytes()
out=bytearray(len(data))
out[::2],out[1::2]=data[1::2],data[::2]
Path('ion-p2.p2').write_bytes(out)
assert Path('raw').stat().st_size<=1048576
with zipfile.ZipFile('ion.zip','w',8) as z:
    for file in Path('.').glob('ion-*.*'):z.write(file)
subprocess.run([sys.executable,'pack.py'],check=True)
