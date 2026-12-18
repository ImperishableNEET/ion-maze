from tour import route
# Walk the complete circuit, pausing to engage both sentries and inspect the west mirror.
demo=route[:7]+['56,16','12,0','26,1','31,16']+route[8:23]+[
    '110,16','18,130','32,16','20,0','12,64','20,0','24,128','20,0','12,64',
    '34,1','32,32','17,528','12,0','18,66','29,32','24,0','26,16','32,128',
    '32,16','16,0','25,1','121,16','32,128','20,0']
if __name__=='__main__':
    from record import record
    record('IonMaze-Hoist',demo)
