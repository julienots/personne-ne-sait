"""look.py <id> [out.png] [face|body|both]"""
import sys,os,time
from cast import *;import preview
SC='/tmp/claude-0/s/695267905587/scratchpad/chars/'
if __name__=='__main__':
    for i in sys.argv[1].split(','):
        t=time.time();c=CAST[i]();w=sys.argv[2] if len(sys.argv)>2 else 'both'
        if w in('face','both'):
            y=c.O[1]+.0;a=[preview.view(c,(0,y+.005,0),.36,.42,800,yaw=q,persp=1.3) for q in(0,35,90,180)]
            preview.save(a,SC+f'pv_{i}_face.png')
        if w in('body','both'):
            top=c.O[1]+.25;a=[preview.view(c,(0,top/2,0),.62 if q==90 else 2.0 if q in(0,) else 1.1,top+.06,270,yaw=q) for q in(0,35,180)]
            preview.save(a,SC+f'pv_{i}_body.png')
        print(i,len(c.m.ops),round(time.time()-t,1),'s')
