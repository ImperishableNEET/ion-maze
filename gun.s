| Reserve 14 groups of six strips, but enable only the current pose.
.equ gunaddr,z+168
.equ gunfirst,177
initgun:
move.w #0x8200+gunfirst,gunaddr
move.w #0x8000+gunfirst,(%a6)
moveq #83,%d0
gunzoom:
move.w #0x0fff,2(%a6)
dbra %d0,gunzoom
move.w #0x8400+gunfirst,(%a6)
moveq #13,%d0
gunpos:
move.w #112*128,%d1
.rept 6
move.w %d1,2(%a6)
add.w #2048,%d1
.endr
dbra %d0,gunpos
move.w #gunfirst*64,%d0
move.w #GUN,%d1
moveq #83,%d2
guntiles:
move.w %d0,(%a6)
add.w #64,%d0
.rept 5
move.w %d1,2(%a6)
move.w #0xf800,2(%a6)
addq.w #1,%d1
.endr
dbra %d2,guntiles
rts

showgun:
move.w stridephase,%d0
lsr.w #2,%d0
and.w #7,%d0
moveq #8,%d1
sub.w cool,%d1
cmp.w #6,%d1
bhs.s gunpose
move.w %d1,%d0
addq.w #8,%d0
gunpose:
mulu #6,%d0
add.w #0x8200+gunfirst,%d0
move.w gunaddr,(%a6)
moveq #0,%d1
.rept 6
move.w %d1,(%a5)
.endr
move.w %d0,gunaddr
move.w %d0,(%a6)
move.w #(496-150)*128+5,%d1
.rept 6
move.w %d1,(%a5)
.endr
rts
