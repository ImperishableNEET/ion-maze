"""Ion suit. Coordinates in the 64 x 128 unshrunk cartridge sprite."""
from PIL import Image, ImageDraw
from bot import planar

def suit(yaw, phase):
    im=Image.new("P",(64,128))
    draw=ImageDraw.Draw(im)
    step=(0,1,-1,0)[phase]
    u=32+yaw
    def poly(c,*points):
        draw.polygon(points,c)
    def panel(x,y,w,h,c,r=2):
        draw.rounded_rectangle((x,y,x+w-1,y+h-1),r,c,1)
    # Hardsuit backpack, flexible waist and leg armor
    panel(11-yaw,25,42,40,3,6)
    panel(16,51,32,29,2,7)
    for side in (-1,1):
        x=32+side*(9-abs(yaw)//2)
        lift=max(0,step*side*10)
        k=91-lift
        foot=x+side*3-step*side*yaw
        panel(x-8,69,16,k-61,3,5)
        panel(x-6,73,12,k-68,5,3)
        panel(x-5,74,4,k-73,7,1)
        panel(foot-7,k,15,33,2,4)
        panel(foot-6,k+7,12,19,5,3)
        panel(foot-4,k+8,5,16,7,1)
        panel(foot-8,k+26,18,11,3,3)
        panel(foot-6,k+28,14,6,6,2)
        panel(foot-8,k-5,16,14,11,4)
        panel(foot-6,k-3,12,8,13,2)
        poly(14,foot-4,k-2,foot+4,k-2,foot-4,k+1)
    panel(15,60,34,10,3)
    for x in (16,24,32,40):panel(x,61,8,8,6)
    panel(u-5,61,10,7,12)
    panel(14,26,36,31,5,7)
    poly(1,14,36,u,44,50,36,46,52,u,59,18,52)
    poly(12,14,32,u,40,50,32,48,40,u,48,15,40)
    poly(14,15,33,u,39,49,33,u,42)
    panel(u-5,39,11,10,9,3)
    panel(u-2,41,5,6,15,1)
    for side in (-1,1):
        x=32+side*(21-abs(yaw))
        panel(x-7,33,15,32,3,6)
        panel(x-9,26,19,19,12,6)
        panel(x-6,28,13,8,13,3)
        poly(14,x-5,30,x+4,30,x-6,33)
        panel(x-6,39,13,4,8,1)
        panel(x-7,47,15,18,6,4)
        panel(x-5,49,8,10,7)
    # Ceramic helmet, reflective blue face shield, respirator
    panel(16,3,32,29,6,10)
    panel(20,2,24,23,7,8)
    panel(u-4,3,9,10,13)
    for x in (16,43):panel(x,12,6,13,11)
    v=32+yaw*2
    panel(v-13,10,27,15,2,5)
    panel(v-11,12,23,9,8,3)
    poly(10,v-9,13,v+9,13,v+5,16,v-10,17)
    poly(15,v-6,13,v-2,13,v-6,17,v-9,17)
    panel(v-7,21,15,9,4,3)
    for i in (-3,0,3):panel(v+i-1,23,3,5,2,1)
    # Gauntlets and foreshortened pulse rifle
    panel(12,50,31,12,4,4)
    x=27+3*yaw
    panel(min(x,40),47,abs(x-40)+10,14,2,4)
    panel(x-10,41,21,18,5,4)
    panel(x-6,37,13,7,9)
    panel(x-8,44,17,14,2,4)
    panel(x-5,46,11,10,8,3)
    panel(x-3,48,7,6,10,2)
    if phase==3:
        for c,r in [(12,15),(14,11),(15,8)]:
            poly(c,x-r,50,x-4,47,x-6,43,x-2,46,x,50-r,x+3,47,x+r,50,x+4,53,x+6,58,x+2,54,x,50+r,x-3,54)
    return im

def add_suit(patterns):
    with open('sizes.inc','a') as f:f.write(f'.equ SUIT,{len(patterns)}\n')
    for yaw in range(-4,5):
        for phase in range(4):
            im=suit(yaw,phase)
            for scale in (2,3,4,5,6,7,8,9,10,12,14,16):
                img=Image.new('P',(64,128))
                img.paste(im.resize((64,8*scale),Image.Resampling.NEAREST))
                px=img.load()
                for i in range(4):
                    for j in range(8):
                        patterns.append(planar(lambda x,y:px[16*i+x,16*j+y]))
