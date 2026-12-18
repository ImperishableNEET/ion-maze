# Refuse a cartridge if assembler addressing changed the straight-line writers.
from pathlib import Path
import struct
sizes=[]
offset=0
for c in range(7):
    for f in range(7):
        sizes.append(offset)
        offset+=60+4*bool(c)+8*(c+f)-2*bool(c)-2*bool(f)
assert struct.pack('>49H',*sizes) in Path('raw').read_bytes()
from pathlib import Path
import zipfile,struct
parts=[Path('ion-'+s).read_bytes() for s in ['p1.p1','s1.s1','m1.m1','v1.v1','c1.c1','c2.c2']]
parts[0]+=Path("ion-p2.p2").read_bytes()
c=bytearray(2*len(parts[4]))
c[::2],c[1::2]=parts[4:]
hdr=struct.pack('<4s10I33s17s',b'NEO\1',*map(len,parts[:4]),0,len(c),2026,0,0,0x7777,b'Ion Maze',b'Player Two Start')
Path('IonMaze.neo').write_bytes(hdr.ljust(4096,b'\0')+b''.join(parts[:4])+c)
# Private AES boot shim. Set game request and enter cartridge USER jump.
boot=bytearray.fromhex('0010f300 00c00008 13fc 0002 0010fdae 4ef9 00000122')
boot[::2],boot[1::2]=boot[1::2],boot[::2]
Path('test-system').mkdir(exist_ok=True)
with zipfile.ZipFile('test-system/aes.zip','w',8) as z:
    z.writestr('neo-epo.bin',boot.ljust(131072,b'\0'))
    z.writestr('000-lo.lo',bytes(range(256))*512) # full-size Y only
