from pathlib import Path
def build_menu():
    letters=dict(zip('PAUSEDMRT>',[
        '1e11111e101010','0e11111f111111','1111111111110e','0f10100e01011e',
        '1f10101e10101f','1e11111111111e','111b1515111111','1e11111e141211',
        '1f040404040404','00100804081000']))
    tiles=[bytes(32)]
    buf=bytearray()
    for selected in range(2):
        rows=[' '*16 for _ in range(15)]
        rows[3]='     PAUSED     '
        for i,title in enumerate(['RESUME','RESTART']):
            rows[7+3*i]=('  '+('>' if selected==i else ' ')+'  '+title).ljust(16)
        for x in range(16):
            for y,line in enumerate(rows):
                glyph=bytes.fromhex(letters.get(line[x],'00'*7))+b'\0'
                def color(u,v):
                    if y in (0,14):return 9 if v in (3,4) else 1
                    if glyph[v] & (32>>u):return 9 if y in (3,7+3*selected) else 7
                    return 1
                tile=bytes(color(u,v)+16*color(u+1,v) for u in (4,6,0,2) for v in range(8))
                if tile not in tiles:tiles.append(tile)
                buf.append(tiles.index(tile))
    Path('menu.bin').write_bytes(buf+bytes(240))
    Path('ion-s1.s1').write_bytes(b''.join(tiles).ljust(131072,b'\0'))
if __name__=='__main__':build_menu()
