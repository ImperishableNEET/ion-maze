| Camera and collision use the same map as the ray traversal.
collide:
bsr cell
beq pass
cmp.b #4,%d5
blo block
beq pass
cmp.b #10,%d5
beq shutter
cmp.b #11,%d5
beq pass
bhi block
move.w %d4,-(%sp)
bsr getheight
sub.w z,%d4
cmp.w #3,%d4
movem.w (%sp)+,%d4
bgt block
pass: clr.b %d5
rts
shutter:
cmp.w #7,gate
bhs pass
block: moveq #1,%d5
rts
getheight:
moveq #0,%d4
cmp.b #9,%d5
bne fixed
move.w lift,%d4
rts
fixed:
and.w #15,%d5
lea levels,%a0
move.b (%a0,%d5.w),%d4
rts
levels: .byte 0,0,0,0,0,8,2,4,6,0,0,0,3,0,0,0
altitude:
clr.l ondeck
cmp.b #4,%d5
bne regular
move.w #1,ondeck
move.w #1,level
cmp.w #6,z
blo low
move.w #8,z
rts
low: clr.w z
rts
regular:
cmp.b #6,%d5
blo ordinary
cmp.b #8,%d5
bhi ordinary
| Eight camera steps along a three-cell inclined approach.
move.w #0xd00,%d4
sub.w X,%d4
add.w #48,%d4
and.l #65535,%d4
divu #96,%d4
move.w %d4,z
rts
ordinary:
bsr getheight
move.w %d4,z
rts

| For each column paint clipped ranges back into the hidden SCB1.
layers:
move.w #64,%d7
tst.w X+6
beq first
add.w #5120,%d7
first:
lea buffer,%a3
lea 2(%a6),%a4
movea.l planeaddr,%a2
moveq #79,%d6
movea.l groundptr,%a5
movea.w z,%a1
tst.w finez
bne.s nextlayer
lea groundEdge,%a5
bra.w groundLayers
nextlayer:
move.w 12(%a3),%d4
beq overhead
move.w 18(%a3),%d5
lsr.w #4,%d5
move.w 10(%a3),%d0
lsr.w #4,%d0
cmp.w #9,%d4
beq elevtop
lea levels,%a0
move.b (%a0,%d4.w),%d4
bra floorplane
elevtop: move.w lift,%d4
floorplane:
cmp.w %a1,%d4
ble overhead
move.w %d0,%d2
lsl.w #8,%d4
add.w %d4,%d4
add.w %d4,%d0
moveq #0,%d1
move.b (%a2,%d0.w),%d1
move.b (%a2,%d2.w),%d2
and.w #255,%d2
cmp.w #9,12(%a3)
beq.w liftface
move.w #0xfa00,%d3
move.w #STEEL+32,%d4
bsr trimBand
cmp.w #5,12(%a3)
bne.s overhead
move.w 6(%a3),%d0
cmp.w 10(%a3),%d0
bhs.w advance
overhead:
move.w 16(%a3),%d4
beq bridge
move.w 24(%a3),%d5
move.w 14(%a3),%d0
lsr.w #4,%d0
move.w #0xf900,%d3
cmp.w #10,%d4
bne lintel
move.w gate,%d4
move.w #0xfb00,%d3
bra ceiling
lintel: move.w #5120,%d4
bra.s scaledheader
ceiling:
lsl.w #8,%d4
add.w %d4,%d4
scaledheader:
move.w %d0,%d1
add.w %d4,%d0
moveq #0,%d2
move.b (%a2,%d0.w),%d2
add.w #8192,%d1
move.b (%a2,%d1.w),%d1
and.w #255,%d1
move.w #STEEL+48,%d4
bsr wideBand
bridge:
tst.w finez
beq.w fastBridge
move.w 6(%a3),%d0
beq advance
lsr.w #4,%d0
move.w 8(%a3),%d4
lsr.w #4,%d4
cmpa.w #6,%a1
blo.s under
exg %d0,%d4
under:
moveq #0,%d1
moveq #0,%d2
add.w #4096,%d0
add.w #3072,%d4
move.b (%a2,%d0.w),%d1
move.b (%a2,%d4.w),%d2
cmp.w %d1,%d2
bhi visible
cmp.w #14,%d1
bhs advance
move.w %d1,%d2
addq.w #1,%d2
visible:
move.w #0xf900,%d3
move.w #STEEL+16,%d4
cmpa.w #6,%a1
blo.s below
| From the landing, sample a single projected tread per strip.
moveq #0,%d5
move.b (%a5),%d5
move.w X,%d4
lsr.w #1,%d4
add.b %d4,%d5
add.b #128,%d5
lsr.w #4,%d5
move.w #STEEL+96,%d4
bsr band
bra.s advance
below:
move.w 18(%a3),%d5
lsr.w #4,%d5
bsr bridgeTrim
advance:
move.w 22(%a3),%d0
beq nomirror
lsr.w #4,%d0
move.w %d0,%d2
add.w #5120,%d0
moveq #0,%d1
move.b (%a2,%d0.w),%d1
move.b 0(%a2,%d2.w),%d2
and.w #255,%d2
move.w #0xfa00,%d3
move.w #STEEL+80,%d4
move.w %d1,%d0
add.w %d0,%d0
add.w %d7,%d0
move.w %d0,(%a6)
move.w %d4,(%a4)
move.w %d3,(%a4)
cmp.w #14,%d2
bhs nomirror
add.w %d2,%d2
add.w %d7,%d2
move.w %d2,(%a6)
move.w %d4,(%a4)
move.w %d3,(%a4)
nomirror:
tst.w finez
beq.w groundStep
lea 1(%a5),%a5

lea 26(%a3),%a3
add.w #64,%d7
dbra %d6,nextlayer
rts
groundLayers:
move.w 12(%a3),%d4
bne.w nextlayer
move.w 16(%a3),%d4
bne.w overhead
fastBridge:
move.w 6(%a3),%d0
beq.s groundDone
move.w 18(%a3),%d5
lsr.w #4,%d5
move.w #0xf900,%d3
move.w 8(%a3),%d2
lea groundExit,%a0
move.b (%a0,%d2.w),%d2
ext.w %d2
| Within 30 distance bins the trim is at row zero, pixel seven.
cmp.w #480,%d0
bhs.s groundFar
move.w %d7,(%a6)
move.w #TRIM+112,%d1
add.w %d5,%d1
bra.s groundWrite
groundFar:
lsr.w #2,%d0
and.w #4092,%d0
move.l (%a5,%d0.w),%d0
move.w %d0,%d1
swap %d0
add.w %d5,%d1
add.w %d0,%d2
add.w %d7,%d0
move.w %d0,(%a6)
groundWrite:
move.w %d1,(%a4)
move.w %d3,(%a4)
add.w %d2,%d2
bpl.s groundDone
add.w #STEEL+16,%d5
jmp (groundEnd,%pc,%d2.w)
.rept 6
move.w %d5,(%a4)
move.w %d3,(%a4)
.endr
groundEnd:
groundDone:
tst.w 22(%a3)
bne.w advance
groundStep:
lea 26(%a3),%a3
add.w #64,%d7
dbra %d6,groundLayers
rts

| A nearer lift covers the back of the bridge. Retain the near underside
| when looking down the length of the bridge from beneath it.
liftface:
sub.w %d1,%d2
ble.w overhead
add.w %d1,%d1
add.w %d7,%d1
add.w %d2,%d2
lea liftbase,%a0
move.w (%a0,%d2.w),%d4
move.w 24(%a3),%d5
lsr.w #2,%d5
move.w 10(%a3),%d0
add.w #200,%d0
lsr.w #8,%d0
lsr.w #1,%d0
bne.s liftstep
moveq #1,%d0
liftstep:
move.w %d0,18(%a3)
move.w #0xe300,%d3
sub.w #28,%d2
neg.w %d2
lsl.w #2,%d2
moveq #0,%d0
movea.w %d0,%a0
liftstrip:
move.w %d1,(%a6)
add.w #64,%d1
move.w %d5,%d0
and.w #63,%d0
add.w %d4,%d0
add.w 18(%a3),%d5
jmp (liftrows,%pc,%d2.w)
liftrows:
.rept 14
move.w %d0,(%a4)
move.w %d3,(%a4)
add.w #64,%d0
.endr
move.w %a0,%d0
subq.w #1,%d0
movea.w %d0,%a0
bpl.w liftstrip
move.w 6(%a3),%d0
beq.w advance
cmp.w 10(%a3),%d0
bhs.w advance
moveq #0,%d5
bra.w overhead
liftbase:
.word 0,HOIST+0,HOIST+64,HOIST+192,HOIST+384,HOIST+640,HOIST+960,HOIST+1344,HOIST+1792,HOIST+2304,HOIST+2880,HOIST+3520,HOIST+4224,HOIST+4992,HOIST+5824

| d1 inclusive start, d2 exclusive end, d3 palette, d4 texture.
trimBand:
tst.w finez
bne.s band
cmp.w #4096,%d0
blo.s band
cmp.w #4608,%d0
bhs.s band
bridgeTrim:
tst.w finez
bne.s band
lea trim-4096,%a0
move.b (%a0,%d0.w),%d0
and.w #255,%d0
add.w #TRIM,%d0
bra.s bandReady
band:
move.w #STEEL,%d0
bandReady:
sub.w %d1,%d2
ble.s done
add.w %d1,%d1
add.w %d7,%d1
add.w %d5,%d4
add.w %d5,%d0
add.w %d2,%d2
move.w spans(%pc,%d2.w),%d2
jmp (spanbase,%pc,%d2.w)
done: rts
spans:
.word 0,run1-spanbase,run2-spanbase,run3-spanbase,run4-spanbase,run5-spanbase,run6-spanbase,run7-spanbase,run8-spanbase,run9-spanbase,run10-spanbase,run11-spanbase,run12-spanbase,run13-spanbase,run14-spanbase
spanbase:
run1:
.rept 1
move.w %d1,(%a6)
add.w #64,%d1
move.w %d0,(%a4)
move.w %d3,(%a4)
.rept 0
move.w %d4,(%a4)
move.w %d3,(%a4)
.endr
.endr
rts
run2:
.rept 1
move.w %d1,(%a6)
add.w #64,%d1
move.w %d0,(%a4)
move.w %d3,(%a4)
.rept 1
move.w %d4,(%a4)
move.w %d3,(%a4)
.endr
.endr
rts
run3:
.rept 1
move.w %d1,(%a6)
add.w #64,%d1
move.w %d0,(%a4)
move.w %d3,(%a4)
.rept 2
move.w %d4,(%a4)
move.w %d3,(%a4)
.endr
.endr
rts
run4:
.rept 1
move.w %d1,(%a6)
add.w #64,%d1
move.w %d0,(%a4)
move.w %d3,(%a4)
.rept 3
move.w %d4,(%a4)
move.w %d3,(%a4)
.endr
.endr
rts
run5:
.rept 1
move.w %d1,(%a6)
add.w #64,%d1
move.w %d0,(%a4)
move.w %d3,(%a4)
.rept 4
move.w %d4,(%a4)
move.w %d3,(%a4)
.endr
.endr
rts
run6:
.rept 1
move.w %d1,(%a6)
add.w #64,%d1
move.w %d0,(%a4)
move.w %d3,(%a4)
.rept 5
move.w %d4,(%a4)
move.w %d3,(%a4)
.endr
.endr
rts
run7:
.rept 1
move.w %d1,(%a6)
add.w #64,%d1
move.w %d0,(%a4)
move.w %d3,(%a4)
.rept 6
move.w %d4,(%a4)
move.w %d3,(%a4)
.endr
.endr
rts
run8:
.rept 1
move.w %d1,(%a6)
add.w #64,%d1
move.w %d0,(%a4)
move.w %d3,(%a4)
.rept 7
move.w %d4,(%a4)
move.w %d3,(%a4)
.endr
.endr
rts
run9:
.rept 1
move.w %d1,(%a6)
add.w #64,%d1
move.w %d0,(%a4)
move.w %d3,(%a4)
.rept 8
move.w %d4,(%a4)
move.w %d3,(%a4)
.endr
.endr
rts
run10:
.rept 1
move.w %d1,(%a6)
add.w #64,%d1
move.w %d0,(%a4)
move.w %d3,(%a4)
.rept 9
move.w %d4,(%a4)
move.w %d3,(%a4)
.endr
.endr
rts
run11:
.rept 1
move.w %d1,(%a6)
add.w #64,%d1
move.w %d0,(%a4)
move.w %d3,(%a4)
.rept 10
move.w %d4,(%a4)
move.w %d3,(%a4)
.endr
.endr
rts
run12:
.rept 1
move.w %d1,(%a6)
add.w #64,%d1
move.w %d0,(%a4)
move.w %d3,(%a4)
.rept 11
move.w %d4,(%a4)
move.w %d3,(%a4)
.endr
.endr
rts
run13:
.rept 1
move.w %d1,(%a6)
add.w #64,%d1
move.w %d0,(%a4)
move.w %d3,(%a4)
.rept 12
move.w %d4,(%a4)
move.w %d3,(%a4)
.endr
.endr
rts
run14:
.rept 1
move.w %d1,(%a6)
add.w #64,%d1
move.w %d0,(%a4)
move.w %d3,(%a4)
.rept 13
move.w %d4,(%a4)
move.w %d3,(%a4)
.endr
.endr
rts
wideBand:
sub.w %d1,%d2
ble.s wideDone
add.w %d1,%d1
add.w %d7,%d1
add.w %d5,%d4
move.w #STEEL,%d0
add.w %d5,%d0
add.w %d2,%d2
move.w wideSpans(%pc,%d2.w),%d2
jmp (wideBase,%pc,%d2.w)
wideDone: rts
wideSpans:
.word 0,wideRun1-wideBase,wideRun2-wideBase,wideRun3-wideBase,wideRun4-wideBase,wideRun5-wideBase,wideRun6-wideBase,wideRun7-wideBase,wideRun8-wideBase,wideRun9-wideBase,wideRun10-wideBase,wideRun11-wideBase,wideRun12-wideBase,wideRun13-wideBase,wideRun14-wideBase
wideBase:
wideRun1:
 .rept 4
move.w %d1,(%a6)
add.w #64,%d1
move.w %d0,(%a4)
move.w %d3,(%a4)
.rept 0
move.w %d4,(%a4)
move.w %d3,(%a4)
.endr
.endr
rts
wideRun2:
 .rept 4
move.w %d1,(%a6)
add.w #64,%d1
move.w %d0,(%a4)
move.w %d3,(%a4)
.rept 1
move.w %d4,(%a4)
move.w %d3,(%a4)
.endr
.endr
rts
wideRun3:
 .rept 4
move.w %d1,(%a6)
add.w #64,%d1
move.w %d0,(%a4)
move.w %d3,(%a4)
.rept 2
move.w %d4,(%a4)
move.w %d3,(%a4)
.endr
.endr
rts
wideRun4:
 .rept 4
move.w %d1,(%a6)
add.w #64,%d1
move.w %d0,(%a4)
move.w %d3,(%a4)
.rept 3
move.w %d4,(%a4)
move.w %d3,(%a4)
.endr
.endr
rts
wideRun5:
 .rept 4
move.w %d1,(%a6)
add.w #64,%d1
move.w %d0,(%a4)
move.w %d3,(%a4)
.rept 4
move.w %d4,(%a4)
move.w %d3,(%a4)
.endr
.endr
rts
wideRun6:
 .rept 4
move.w %d1,(%a6)
add.w #64,%d1
move.w %d0,(%a4)
move.w %d3,(%a4)
.rept 5
move.w %d4,(%a4)
move.w %d3,(%a4)
.endr
.endr
rts
wideRun7:
 .rept 4
move.w %d1,(%a6)
add.w #64,%d1
move.w %d0,(%a4)
move.w %d3,(%a4)
.rept 6
move.w %d4,(%a4)
move.w %d3,(%a4)
.endr
.endr
rts
wideRun8:
 .rept 4
move.w %d1,(%a6)
add.w #64,%d1
move.w %d0,(%a4)
move.w %d3,(%a4)
.rept 7
move.w %d4,(%a4)
move.w %d3,(%a4)
.endr
.endr
rts
wideRun9:
 .rept 4
move.w %d1,(%a6)
add.w #64,%d1
move.w %d0,(%a4)
move.w %d3,(%a4)
.rept 8
move.w %d4,(%a4)
move.w %d3,(%a4)
.endr
.endr
rts
wideRun10:
 .rept 4
move.w %d1,(%a6)
add.w #64,%d1
move.w %d0,(%a4)
move.w %d3,(%a4)
.rept 9
move.w %d4,(%a4)
move.w %d3,(%a4)
.endr
.endr
rts
wideRun11:
 .rept 4
move.w %d1,(%a6)
add.w #64,%d1
move.w %d0,(%a4)
move.w %d3,(%a4)
.rept 10
move.w %d4,(%a4)
move.w %d3,(%a4)
.endr
.endr
rts
wideRun12:
 .rept 4
move.w %d1,(%a6)
add.w #64,%d1
move.w %d0,(%a4)
move.w %d3,(%a4)
.rept 11
move.w %d4,(%a4)
move.w %d3,(%a4)
.endr
.endr
rts
wideRun13:
 .rept 4
move.w %d1,(%a6)
add.w #64,%d1
move.w %d0,(%a4)
move.w %d3,(%a4)
.rept 12
move.w %d4,(%a4)
move.w %d3,(%a4)
.endr
.endr
rts
wideRun14:
 .rept 4
move.w %d1,(%a6)
add.w #64,%d1
move.w %d0,(%a4)
move.w %d3,(%a4)
.rept 13
move.w %d4,(%a4)
move.w %d3,(%a4)
.endr
.endr
rts




| Continuous ramp and eased camera. Keep the coarse collision state separate.
smooth:
move.w z,%d0
lsl.w #3,%d0
cmp.b #6,(%a1)
blo approach
cmp.b #8,(%a1)
bhi checklift
move.w #0xd00,%d0
sub.w X,%d0
and.l #65535,%d0
divu #12,%d0
bra approach
checklift:
cmp.b #9,(%a1)
bne approach
move.w #64,%d0
tst.w target
beq approach
moveq #0,%d0
approach:
sub.w finez,%d0
cmp.w #2,%d0
ble lower
moveq #2,%d0
lower:
cmp.w #-2,%d0
bge follow
moveq #-2,%d0
follow: add.w %d0,finez
rts

.equ yphase,z+80
.equ deckmode,z+78
| The overhead grid stays visible on the bridge. Replace only the deck
| below its far edge, using warm service lights on the upper surface.
platform:
lea buffer,%a3
lea -1920(%a4),%a4
sub.w #5120,%d0
movea.l planeaddr,%a2
lea 4096(%a2),%a2
moveq #19,%d7
platform_column:
move.w 8(%a3),%d1
lsr.w #4,%d1
moveq #0,%d6
move.b (%a2,%d1.w),%d6
cmp.w #14,%d6
bhs.w platform_next
add.w %d6,%d6
move.w %d0,%d1
add.w %d6,%d1
cmp.w #16,%d6
bhs.s deckinside
moveq #14,%d6
deckinside:
move.w deckoffsets(%pc,%d6.w),%d6
jmp (deckpieces,%pc,%d6.w)
deckoffsets:
.word 0,0,0,0,0,0,0
.word deckband6-deckpieces,deckband5-deckpieces,deckband4-deckpieces,deckband3-deckpieces,deckband2-deckpieces,deckband1-deckpieces,deckband0-deckpieces
deckpieces:
deckband6:
move.w %d1,(%a6)
move.w #STEEL+68,(%a5)
move.w #0xf900,(%a5)
move.w 10(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2f2,(%a5)
move.w 8(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2e2,(%a5)
move.w 6(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2d2,(%a5)
move.w 4(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 22(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 2(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 18(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 0(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 14(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
add.w #64,%d1
move.w %d1,(%a6)
move.w #STEEL+68,(%a5)
move.w #0xf900,(%a5)
move.w 34(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2f2,(%a5)
move.w 32(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2e2,(%a5)
move.w 30(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2d2,(%a5)
move.w 28(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 46(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 26(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 42(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 24(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 38(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
add.w #64,%d1
move.w %d1,(%a6)
move.w #STEEL+68,(%a5)
move.w #0xf900,(%a5)
move.w 58(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2f2,(%a5)
move.w 56(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2e2,(%a5)
move.w 54(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2d2,(%a5)
move.w 52(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 70(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 50(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 66(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 48(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 62(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
add.w #64,%d1
move.w %d1,(%a6)
move.w #STEEL+68,(%a5)
move.w #0xf900,(%a5)
move.w 82(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2f2,(%a5)
move.w 80(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2e2,(%a5)
move.w 78(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2d2,(%a5)
move.w 76(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 94(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 74(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 90(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 72(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 86(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
bra.w platform_next
deckband5:
move.w %d1,(%a6)
move.w 10(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2f2,(%a5)
move.w 8(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2e2,(%a5)
move.w 6(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2d2,(%a5)
move.w 4(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 22(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 2(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 18(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 0(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 14(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
add.w #64,%d1
move.w %d1,(%a6)
move.w 34(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2f2,(%a5)
move.w 32(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2e2,(%a5)
move.w 30(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2d2,(%a5)
move.w 28(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 46(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 26(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 42(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 24(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 38(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
add.w #64,%d1
move.w %d1,(%a6)
move.w 58(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2f2,(%a5)
move.w 56(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2e2,(%a5)
move.w 54(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2d2,(%a5)
move.w 52(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 70(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 50(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 66(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 48(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 62(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
add.w #64,%d1
move.w %d1,(%a6)
move.w 82(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2f2,(%a5)
move.w 80(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2e2,(%a5)
move.w 78(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2d2,(%a5)
move.w 76(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 94(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 74(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 90(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 72(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 86(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
bra.w platform_next
deckband4:
move.w %d1,(%a6)
move.w 8(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2e2,(%a5)
move.w 6(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2d2,(%a5)
move.w 4(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 22(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 2(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 18(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 0(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 14(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
add.w #64,%d1
move.w %d1,(%a6)
move.w 32(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2e2,(%a5)
move.w 30(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2d2,(%a5)
move.w 28(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 46(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 26(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 42(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 24(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 38(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
add.w #64,%d1
move.w %d1,(%a6)
move.w 56(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2e2,(%a5)
move.w 54(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2d2,(%a5)
move.w 52(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 70(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 50(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 66(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 48(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 62(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
add.w #64,%d1
move.w %d1,(%a6)
move.w 80(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2e2,(%a5)
move.w 78(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2d2,(%a5)
move.w 76(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 94(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 74(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 90(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 72(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 86(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
bra.w platform_next
deckband3:
move.w %d1,(%a6)
move.w 6(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2d2,(%a5)
move.w 4(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 22(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 2(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 18(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 0(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 14(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
add.w #64,%d1
move.w %d1,(%a6)
move.w 30(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2d2,(%a5)
move.w 28(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 46(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 26(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 42(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 24(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 38(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
add.w #64,%d1
move.w %d1,(%a6)
move.w 54(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2d2,(%a5)
move.w 52(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 70(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 50(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 66(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 48(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 62(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
add.w #64,%d1
move.w %d1,(%a6)
move.w 78(%a4),%d3
add.w %d5,%d3
move.w %d3,(%a5)
move.w #0xe2d2,(%a5)
move.w 76(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 94(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 74(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 90(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 72(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 86(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
bra.w platform_next
deckband2:
move.w %d1,(%a6)
move.w 4(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 22(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 2(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 18(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 0(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 14(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
add.w #64,%d1
move.w %d1,(%a6)
move.w 28(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 46(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 26(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 42(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 24(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 38(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
add.w #64,%d1
move.w %d1,(%a6)
move.w 52(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 70(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 50(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 66(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 48(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 62(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
add.w #64,%d1
move.w %d1,(%a6)
move.w 76(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 94(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 74(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 90(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 72(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 86(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
bra.w platform_next
deckband1:
move.w %d1,(%a6)
move.w 2(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 18(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 0(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 14(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
add.w #64,%d1
move.w %d1,(%a6)
move.w 26(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 42(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 24(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 38(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
add.w #64,%d1
move.w %d1,(%a6)
move.w 50(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 66(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 48(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 62(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
add.w #64,%d1
move.w %d1,(%a6)
move.w 74(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 90(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
move.w 72(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 86(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
bra.w platform_next
deckband0:
move.w %d1,(%a6)
move.w 0(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 14(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
add.w #64,%d1
move.w %d1,(%a6)
move.w 24(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 38(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
add.w #64,%d1
move.w %d1,(%a6)
move.w 48(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 62(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
add.w #64,%d1
move.w %d1,(%a6)
move.w 72(%a4),%d3
add.w %d2,%d3
move.w %d3,(%a5)
move.w 86(%a4),%d4
add.w #256,%d4
move.w %d4,(%a5)
bra.w platform_next
platform_next:
lea 96(%a4),%a4
lea 26(%a3),%a3
add.w #256,%d0
dbra %d7,platform_column
rts

.equ incline,z+82
| West-facing cross-section of the three-cell ascent, clipped at the landing.
climb:
move.w #64,%d7
tst.w X+6
beq.s bankready
add.w #5120,%d7
bankready:
lea buffer,%a3
lea ramp,%a2
move.w finez,%d0
mulu #1024,%d0
adda.l %d0,%a2
lea ramp+65536,%a1
lea ramp+66560,%a4
move.w angle,%d0
mulu #160,%d0
adda.l %d0,%a4
move.w X,%d5
lsr.w #2,%d5
and.w #15,%d5
add.w #SLOPE+16,%d5
move.w #0xfa00,%d3
moveq #79,%d6
movea.l %a3,%a0
rampcol:
moveq #0,%d2
move.w (%a4)+,%d4
rampone:
cmp.w #5,12(%a0)
bne.s sidewall
move.w 10(%a0),%d0
lsr.w #3,%d0
move.b (%a2,%d0.w),%d2
bra.s tread
sidewall:
move.w 20(%a3),%d0
lsr.w #3,%d0
move.b (%a1,%d0.w),%d2
| Near side walls can hide the entire slope.
cmp.w #224,%d2
bhs.s nexttread
add.w %d4,%d2
tread:
cmp.w #224,%d2
bhs.s nexttread
move.w %d2,%d1
lsr.w #4,%d1
and.w #15,%d2
add.w #SLOPE,%d2
move.w %d1,%d0
add.w %d0,%d0
add.w %d7,%d0
move.w %d0,(%a6)
move.w %d2,(%a5)
move.w %d3,(%a5)
lsl.w #2,%d1
jmp (runout,%pc,%d1.w)
runout:
.rept 13
move.w %d5,(%a5)
move.w %d3,(%a5)
.endr
nexttread:
lea 26(%a3),%a3
add.w #64,%d7
move.w %d6,%d1
and.w #3,%d1
bne.s holdramp
movea.l %a3,%a0
holdramp: dbra %d6,rampcol
rts
