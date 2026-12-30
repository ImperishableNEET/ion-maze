.equ stridephase,z+152
.equ suittile,z+154
.equ suitwidth,z+156
.equ suitx,z+158
.equ suity,z+160
| Reflect the eye across x=256. Its virtual copy lies due west,
| with camera depth 2*(X-256)*cos(yaw relative to west).
reflection:
clr.w suitwidth
tst.w z
bne absent
cmp.w #2752,Y
blo absent
cmp.w #3648,Y
bhs absent
move.w angle,%d0
sub.w #50,%d0
cmp.w #28,%d0
bhi absent
move.w angle,%d0
lsl.w #2,%d0
lea aim,%a0
adda.w %d0,%a0
move.w (%a0),%d1
neg.w %d1
move.w 2(%a0),%d2
muls #208,%d2
divs %d1,%d2
add.w #160,%d2
move.w X,%d3
sub.w #256,%d3
muls %d1,%d3
asr.l #7,%d3
cmp.w #416,%d3
bge.s depthok
move.w #416,%d3
depthok:
move.l #6656,%d4
move.w %d3,%d5
lsr.w #1,%d5
add.w %d5,%d4
divu %d3,%d4
cmp.w #2,%d4
bhs.s minok
moveq #2,%d4
minok:
cmp.w #10,%d4
bls.s small
addq.w #1,%d4
and.w #-2,%d4
move.w %d4,%d5
lsr.w #1,%d5
addq.w #3,%d5
bra.s scaledeye
small:
move.w %d4,%d5
subq.w #2,%d5
scaledeye:
| DIVU consumes all 32 bits. Discard the prior upload's high word.
moveq #0,%d0
move.w angle,%d0
sub.w #51,%d0
bpl.s facing
moveq #0,%d0
facing:
divu #3,%d0
cmp.w #8,%d0
bls.s pose
moveq #8,%d0
pose:
lsl.w #2,%d0
cmp.w #6,cool
blo.s gait
addq.w #3,%d0
bra.s dressed
gait:
move.w last,%d1
and.w #3,%d1
bne.s moving
move.w extra,%d1
and.w #12,%d1
bne.s moving
btst #6,last+1
beq.s dressed
moving:
move.w stridephase,%d1
lsr.w #2,%d1
and.w #3,%d1
lea stepsuit,%a0
add.b (%a0,%d1.w),%d0
dressed:
mulu #12,%d0
add.w %d5,%d0
lsl.w #5,%d0
add.w #SUIT,%d0
move.w %d0,suittile
move.w %d4,suitwidth
sub.w %d4,%d2
sub.w %d4,%d2
move.w %d2,suitx
move.w %d4,%d1
lsl.w #2,%d1
add.w #384,%d1
lsl.w #7,%d1
or.w #8,%d1
lea suity,%a1
move.w %d4,%d0
lsr.w #1,%d0
add.w %d0,%d2
moveq #3,%d6
moveq #0,%d5
| Test each hardware strip against the same 16px mirror samples as the frame.
clipstrip:
move.w %d2,%d0
cmp.w #320,%d0
bhs.s clipped
lsr.w #2,%d0
mulu #26,%d0
lea buffer,%a0
tst.w 22(%a0,%d0.w)
beq.s clipped
move.w %d1,(%a1)+
moveq #1,%d5
bra.s nextstrip
clipped: clr.w (%a1)+
nextstrip: add.w %d4,%d2
dbra %d6,clipstrip
tst.w %d5
bne.s absent
clr.w suitwidth
absent: rts
stepsuit: .byte 0,1,0,2
showsuit:
move.w #0x82ad,(%a6)
move.w suitwidth,%d0
bne.s suitvisible
.rept 4
move.w %d0,2(%a6)
.endr
rts
suitvisible:
lea suity,%a0
.rept 4
move.w (%a0)+,2(%a6)
.endr
move.w #0x84ad,(%a6)
move.w suitx,%d1
lsl.w #7,%d1
move.w %d0,%d2
lsl.w #7,%d2
.rept 4
move.w %d1,2(%a6)
add.w %d2,%d1
.endr
move.w #0x80ad,(%a6)
subq.w #1,%d0
lsl.w #8,%d0
or.w #255,%d0
.rept 4
move.w %d0,2(%a6)
.endr
move.w #11072,%d1
move.w suittile,%d0
moveq #3,%d2
suitstrip:
move.w %d1,(%a6)
add.w #64,%d1
.rept 8
move.w %d0,2(%a6)
move.w #SUIT_ATTR,2(%a6)
addq.w #1,%d0
.endr
dbra %d2,suitstrip
rts
