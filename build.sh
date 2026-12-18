set -eu
python3 generate.py
m68k-linux-gnu-as -m68000 main.s -o main.o
m68k-linux-gnu-ld -Ttext=0 -e user --oformat=binary main.o -o raw
m68k-linux-gnu-objcopy -I binary -O binary --reverse-bytes=2 --pad-to=0x100000 raw ion-p1.p1
m68k-linux-gnu-objcopy -I binary -O binary --reverse-bytes=2 strip.bin ion-p2.p2
zip -q ion.zip ion-*
python3 pack.py
