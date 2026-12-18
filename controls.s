.equ started,z+96
.equ extra,z+98
.equ choice,z+100
.equ held,z+102
offsets:
.byte 127,0,64,127,96,112,80,96,32,16,48,32,127,0,64,127

pause:
clr.w choice
move.w #0xffff,held
pause_loop:
move.b %d0,0x300001
move.w #7,12(%a6)
stop #0x2000
move.w #0x2700,%sr
lea menu_data,%a0
tst.w choice
beq.s showmenu
lea 240(%a0),%a0
showmenu:
bsr paint
moveq #0,%d7
move.b 0x300000,%d7
not.b %d7
move.b 0x340000,%d6
not.b %d6
and.w #3,%d6
or.w %d6,%d7
btst #0,0x380000
bne.s checkmenu
bset #8,%d7
checkmenu:
move.w held,%d0
not.w %d0
and.w %d7,%d0
move.w %d7,held
move.w %d0,%d1
and.w #3,%d1
beq.s confirm
eori.w #1,choice
confirm:
and.w #0x110,%d0
beq pause_loop
lea menu_data+480,%a0
bsr paint
st started
tst.w choice
bne reset
move.w %d7,last
bra frame

paint:
move.w #0x718c,%d0
moveq #15,%d1
panel:
move.w %d0,(%a6)
.rept 15
moveq #0,%d2
move.b (%a0)+,%d2
move.w %d2,2(%a6)
.endr
add.w #32,%d0
dbra %d1,panel
rts
menu_data: .incbin "menu.bin"
