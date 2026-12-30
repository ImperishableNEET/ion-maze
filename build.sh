set -eu
python3 generate.py
m68k-linux-gnu-as -m68000 main.s -o main.o
m68k-linux-gnu-ld -Ttext=0 -e user --oformat=binary main.o -o raw
python3 - <<'PY'
from pathlib import Path
import struct
data=bytearray(Path('raw').read_bytes())
lookup=data.index(Path('lookup.bin').read_bytes())
depth=Path('depth.bin').read_bytes()
start=data.index(depth)
for n,(v,) in enumerate(struct.iter_unpack('>I',depth)):
    struct.pack_into('>I',data,start+4*n,lookup+v)
Path('raw').write_bytes(data)

assert len(data)<=0x600000 and not any(data[0x100000:0x200000])
Path('fixed').write_bytes(data[:0x100000])
Path('banks').write_bytes(Path('strip.bin').read_bytes()+data[0x200000:].ljust(4194304,bytes(1)))
PY
m68k-linux-gnu-objcopy -I binary -O binary --reverse-bytes=2 fixed ion-p1.p1
m68k-linux-gnu-objcopy -I binary -O binary --reverse-bytes=2 banks ion-p2.p2
zip -q ion.zip ion-*
python3 pack.py
