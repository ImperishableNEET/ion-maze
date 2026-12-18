def planar(px):
    return bytes(sum(((px(x+j,y)>>bit)&1)<<j for j in range(8))
                 for x in (8,0) for y in range(16) for bit in (0,2,1,3))
def write_aim():
    with open('aim.bin','wb') as f:
        from math import sin,cos,tau
        import struct
        for i in range(128):
            f.write(struct.pack('>hh',round(cos(i*tau/128)*256),round(sin(i*tau/128)*256)))
