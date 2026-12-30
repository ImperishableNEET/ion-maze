from pathlib import Path
def write_deck(heights,offsets):
    # At full elevation only these ceiling/floor pairs can occur.
    pairs={(min(6,max(0,(112-h)//16)),min(6,max(0,(112-3*h)//16))) for h in heights}
    entries={offsets[c*7+f]:(c,f) for c,f in pairs}
    assert len(entries)==len(pairs)
    out=['deckLookup:']
    for key in range(0,max(offsets)+2,2):
        c,f=entries.get(key,(0,0))
        out.append(f'.word cap{c}_{f}-capJump')
    out.append('capBase:')
    def row(i,kind):
        if kind=='wall':
            out.extend(['move.w (%a0)+,(%a5)','move.w %d1,(%a5)'])
            return
        if kind=='rim':
            out.extend(['move.w #STEEL+68,(%a5)','move.w #0xf900,(%a5)'])
            return
        band=min(i,13-i)
        phase=2 if band<3 else 5
        out.extend([f'move.w {2*band}(%a4),%d3',f'add.w %d{phase},%d3','move.w %d3,(%a5)'])
        if band<3:
            attr=f'{12+4*band+2*(i>=7)}(%a4)'
            if kind=='deck':
                out.extend([f'move.w {attr},%d3','add.w #256,%d3'])
                attr='%d3'
        else:
            attr=f'#0x{dict(ceiling=0xe000,floor=0xe102,deck=0xe202)[kind]+16*(10+band):04x}'
        out.append(f'move.w {attr},(%a5)')
    for c,f in sorted(pairs):
        out.append(f'cap{c}_{f}:')
        if c:out.append(f'lea {2*c}(%a0),%a0')
        for i in range(7):row(i,'ceiling' if i<c else 'wall')
        out.extend([f'moveq #{16*f},%d6','bra.w deckTail'])
    out.extend(['deckTail:','move.w %d4,%d3','and.w #14,%d3','add.w %d3,%d6','move.w tails(%pc,%d6.w),%d6','jmp (tailBase,%pc,%d6.w)','tails:'])
    for f in range(6):
        for edge in range(7,15):out.append(f'.word tail{f}_{edge}-tailBase')
    out.append('tailBase:')
    for f in range(6):
        for edge in range(7,15):
            out.append(f'tail{f}_{edge}:')
            for i in range(7,edge):row(i,'wall' if i<14-f else 'floor')
            if edge<14:
                out.extend(['btst #0,%d4',f'beq.s normal{f}_{edge}','move.w #STEEL+69,(%a5)','move.w #0xf900,(%a5)',f'bra.w deckRow{edge+1}',f'normal{f}_{edge}:'])
            out.append(f'bra.w deckRow{edge}')
    for i in range(7,14):
        out.append(f'deckRow{i}:')
        row(i,'rim' if i==7 else 'deck')
    out.extend(['deckRow14:','bra.w deckNext'])
    # Pack the ground-level bridge's VRAM row and trim tile together.
    # The exit lookup includes the always visible first row.
    # Include reflected paths out to the wall lookup limit.
    out.append('groundEdge:')
    for d in range(1024):
        start=max(0,round(7-3328/max(1,16*d)))
        y=max(0,112-3328/max(1,d))
        trim=16*max(0,min(15,round(y-16*round(y/16)+7)))
        out.append(f'.word {2*start},TRIM+{trim}')
    out.append('groundExit:')
    for d in range(1024):
        end=max(0,round(7-1664/max(1,16*d)))
        out.append('.byte '+','.join([str(2*(1-end))]*16))
    Path('deck.inc').write_text('\n'.join(out)+'\n')


def verify_ground():
    # Verify the packed path against the original ground projection data.
    edge=Path('underside.bin').read_bytes()
    exits=Path('exit.bin').read_bytes()
    for d in range(512):
        start=max(0,round(7-3328/max(1,16*d)))
        end=max(0,round(7-1664/max(1,16*d)))
        y=max(0,112-3328/max(1,d))
        trim=16*max(0,min(15,round(y-16*round(y/16)+7)))
        assert (start,trim,end)==(edge[2*d],edge[2*d+1],exits[d])
