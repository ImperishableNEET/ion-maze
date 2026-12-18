"""Native indexed sprite art for the pulse carbine and the three security drones."""
from PIL import Image, ImageDraw
from math import sin,cos,pi
from bot import planar

def drone(model,frame):
    im=Image.new('P',(96,64))
    d=ImageDraw.Draw(im)
    def box(x,y,w,h,c,r=3):
        d.rounded_rectangle((x,y,x+w-1,y+h-1),r,c,1,2)
    def disk(x,y,r,c,edge=1):
        d.ellipse((x-r,y-r,x+r,y+r),c,edge)
    def poly(c,*p):d.polygon(p,c)
    theta=pi*frame/4
    if model==3:
        # Cracked core and a growing ring of hot fragments.
        for i in range(16):
            a=i*pi/8+.2*frame
            r=(12+frame*9)+(i*11)%9
            x,y=48+round(r*cos(a)),32+round(r*sin(a)*.8)
            d.line((x,y,x+int(9*cos(a)),y+int(9*sin(a))),[14,13,10][i%3],2)
            disk(x,y,3,13 if i%2 else 15,12)
        for r,c in [(19,12),(16,13),(12,14),(8,15)]:
            disk(48,32,max(2,r-4*frame),c,c)
        return im
    for side in (-1,1):
        x=48+side*33
        def wing(c,*points):
            poly(c,*[(48+side*u,v) for u,v in points])
        if model==0: # twin-rotor escort
            box(x-9,21,19,24,4)
            box(x-6,24,13,11,7)
            box(x-4,14,9,9,6)
            for k in range(3):
                a=theta*side+k*pi*2/3
                d.line((x,14,x+round(14*cos(a)),14+round(4*sin(a))),8,3)
                d.point((x+round(14*cos(a)),14+round(4*sin(a))),14)
            disk(x,14,3,10)
        elif model==1: # heavy hexagonal gun pods with spinning drums
            wing(1,(14,18),(35,2),(43,3),(41,32),(17,40))
            wing(7,(18,20),(39,5),(38,18),(24,31))
            wing(14,(24,19),(38,8),(38,12),(25,23))
            disk(x,33,14,6)
            disk(x,33,11,2)
            for k in range(4):
                a=theta/2+k*pi/2
                disk(x+round(7*cos(a)),33+round(7*sin(a)),3,14 if k==1 else 7)
        else: # folding blades
            h=14+round(11*sin(theta))
            wing(1,(14,19),(46,28-h),(39,29),(47,34+h),(17,44))
            wing(8,(18,21),(43,31-h),(34,31),(20,34))
            wing(5,(18,34),(34,32),(43,30+h),(21,40))
            wing(14,(20,25),(39,34-h),(28,27))
            disk(x,32,6,2)
            disk(x,32,3,14)
        jet=7+(frame*3+side*2)%9
        wing(14,(27,43),(39,43),(33,44+jet))
        wing(15,(30,43),(36,43),(33,42+jet//2))
        box(x-6,39,13,7,4,1)
        d.line((x-4,41,x+4,41),10)
    box(21,15,54,32,3,10)
    box(23,14,50,25,6,9)
    box(28,11,40,10,9,4)
    for i in range(4):d.line((30+i*10,14,35+i*10,14),11)
    box(26,21,44,22,2,6)
    for x in (29,60):
        for i in range(4):d.line((x,26+i*4,x+6,26+i*4),7)
    disk(48,31,19,4)
    disk(48,31,16,8)
    disk(48,31,14,1)
    for k in range(6):
        a=theta/3+k*pi/3
        d.arc((35,18,61,44),a*180/pi,a*180/pi+36,14,2)
    x=48+round(4*sin(theta))
    disk(x,31,8,12)
    disk(x,31,6,14,14)
    disk(x-1,30,3,15,15)
    d.point((x-4,28),15)
    return im

def carbine(frame):
    im=Image.new('P',(96,80))
    d=ImageDraw.Draw(im)
    firing=frame>=8
    f=frame-8
    x=48 if firing else 48+round(4*sin(frame*pi/4))
    y=24+([2,6,8,5,3,1][f] if firing else (0,2,4,2)[frame%4])
    def poly(c,*p):d.polygon([(x+i,y+j) for i,j in p],c)
    def box(l,t,r,b,c,edge=1):
        d.rectangle((x+l,y+t,x+r,y+b),c,edge)
    if firing and f<3:
        for n,c in [(1,12),(.78,14),(.48,15)]:
            radii=[27,25,18]
            points=[]
            for i in range(24):
                a=(i+f*.7)*pi/12
                r=n*radii[f]*(.38 if i%2 else (1 if i%4==0 else .72))
                points.append((round(r*cos(a)),round(r*.9*sin(a))))
            poly(c,*points)
        for i in range(9):
            a=i*2.4+f*.6
            xx,yy=round(28*cos(a)),round(20*sin(a))
            d.line((x+xx,y+yy,x+xx*1.3,y+yy*1.3),14,2)
    # Steel barrel and raised front sight.
    box(-10,0,10,22,4)
    box(-3,-4,3,4,2)
    box(-1,-2,1,1,10,10)
    for side in (-1,1):
        def half(c,*p):poly(c,*[(side*i,j) for i,j in p])
        half(1,(9,2),(14,3),(22,16),(30,23),(38,48),(51,57),(51,80),(0,80),(0,6))
        half(5,(10,5),(13,5),(20,19),(13,21))
        half(8,(10,5),(12,5),(17,16),(14,16))
        half(3,(15,18),(24,21),(36,52),(24,55))
        half(12,(17,21),(23,23),(30,41),(23,40))
        half(13,(17,21),(22,23),(24,29),(19,28))
        half(14,(17,21),(22,23),(22,24),(18,23))
        for j in range(3):
            dx,dy=2*j,5*j
            half(1,(20+dx,28+dy),(25+dx,29+dy),(26+dx,31+dy),(21+dx,30+dy))
        half(2,(26,44),(34,47),(47,69),(29,68))
        half(5,(29,46),(33,48),(39,58),(33,55))
        half(1,(8,10),(14,11),(24,36),(23,70),(0,70),(0,12))
        half(6,(9,13),(13,14),(21,36),(15,35))
        half(8,(10,14),(11,14),(19,35),(17,35))
        half(4,(16,37),(21,38),(20,68),(14,68))
        half(10 if not firing else 14,(17,39),(19,39),(18,50),(16,50))
    for j in range(4):
        w=6+j
        box(-w,3+j*3,w,5+j*3,5)
    box(-13,16,13,29,2)
    box(-10,17,10,23,6)
    box(-6,16,6,21,1)
    for k in (-9,7):box(k,18,k+2,20,10,10)
    poly(5,(-10,25),(10,25),(14,36),(-14,36))
    box(-14,34,14,66,3)
    box(-12,36,12,52,6)
    box(-10,38,10,50,1)
    for j in range(5):
        c=10 if not firing or j<=f else 4
        box(-8+j*4,41,-6+j*4,47,c,c)
    box(-9,54,9,62,2)
    return im

def bake(patterns):
    with open('sizes.inc','a') as out:
        out.write(f'.equ BOT,{len(patterns)}\n')
        for model in range(4):
            for frame in range(8 if model<3 else 3):
                src=drone(model,frame)
                for scale in range(1,17):
                    im=Image.new('P',(96,64))
                    im.paste(src.resize((96,4*scale),Image.Resampling.NEAREST))
                    px=im.load()
                    for i in range(6):
                        for j in range(4):
                            patterns.append(planar(lambda x,y:px[16*i+x,16*j+y]))
        out.write(f'.equ GUN,{len(patterns)}\n')
        for frame in range(14):
            px=carbine(frame).load()
            for i in range(6):
                for j in range(5):
                    patterns.append(planar(lambda x,y:px[16*i+x,16*j+y]))
