from pathlib import Path
import subprocess,sys,zipfile
tools=Path(sys.argv[1])
def run(name,*args):subprocess.run([tools/(name+'.exe'),*args],check=True)
subprocess.run([sys.executable,'generate.py'],check=True)
run('as','-m68000','main.s','-o','main.o')
run('ld','-Ttext=0','-e','user','--oformat=binary','main.o','-o','raw')
rom=Path("raw").read_bytes()
assert len(rom)<=0x600000 and not any(rom[1048576:0x200000])
import struct
data=bytearray(rom)
lookup_addr=rom.index(Path("lookup.bin").read_bytes())
depth=Path("depth.bin").read_bytes()
start=rom.index(depth)
for n,(v,) in enumerate(struct.iter_unpack(">I",depth)):
    struct.pack_into(">I",data,start+4*n,lookup_addr+v)
rom=bytes(data)
Path("raw").write_bytes(rom)
Path("fixed").write_bytes(rom[:1048576])
run('objcopy' ,'-I','binary','-O','binary','--reverse-bytes=2','--pad-to=0x100000','fixed','ion-p1.p1')
data=Path('strip.bin').read_bytes()+rom[0x200000:].ljust(4194304,bytes(1))
out=bytearray(len(data))
out[::2],out[1::2]=data[1::2],data[::2]
Path('ion-p2.p2').write_bytes(out)

with zipfile.ZipFile('ion.zip','w',8) as z:
    for file in Path('.').glob('ion-*.*'):z.write(file)
subprocess.run([sys.executable,'pack.py'],check=True)
