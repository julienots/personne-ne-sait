"""chk.py : numbers for the new clips -> foot slip in contact, ground penetration, jumps between frames, loop closure"""
import sys,numpy as np
import anims
from rig import *
def soles(c,k=K):
    X=fk(c.W,c.pel*k.ls,k.T);o={}
    for s in 'lr':
        F=c.W[:,IX['foot_'+s]]@RQ[IX['foot_'+s]].T;B=c.W[:,IX['ball_'+s]]@RQ[IX['ball_'+s]].T
        o[s]=(X[:,IX['foot_'+s]]+F@HEEL,X[:,IX['ball_'+s]]-np.einsum('tij,j->ti',B,V(0,BY,0)),X[:,IX['ball_'+s]]+np.einsum('tij,j->ti',B,V(0,-BY,.075)))
    return X,o
def report(n,c,v=None,dirv=(0,1),gnd=0.):
    X,o=soles(c);fp=getattr(c,'fps',30);low=min(p[:,1].min() for s in 'lr' for p in o[s]);r=getattr(c,'root',None);out=[f'{n:14s} {c.dur:.2f}s min {low*100:5.1f}cm']
    if v is not None:
        for s in 'lr':
            b=o[s][1];d=(b[1:]-b[:-1])*fp+np.array([dirv[0]*v,0,dirv[1]*v]);k=(b[1:,1]<.02)&(b[:-1,1]<.02)
            if k.sum():out.append(f'{s}: contact {k.mean():.2f} slip mean {np.abs(np.linalg.norm(d[k][:,[0,2]],axis=1)).mean():.2f} max {np.linalg.norm(d[k][:,[0,2]],axis=1).max():.2f} m/s')
    L=c.local();q=R.from_matrix((np.swapaxes(L[:-1],2,3)@L[1:]).reshape(-1,3,3)).magnitude().reshape(len(L)-1,-1)*fp
    acc=np.abs(np.diff(q,axis=0));i=np.unravel_index(q.argmax(),q.shape);out.append(f'max {np.degrees(q.max()):.0f}deg/s {NAMES[i[1]]}@{i[0]/fp:.2f}')
    print(' | '.join(out))
if __name__=='__main__':
    import moves,time
    C={};t=time.time();moves.add(C);print(len(C),'clips',round(time.time()-t,1),'s')
    want=sys.argv[1].split(',') if len(sys.argv)>1 else list(C)
    for n in want:c=C[n];report(n,c,(c.meta.get('foot_speed_mps') or 0)*(-1 if n=='walk_back' else 1) or None if not 'wall' in n and 'climb' not in n else None,c.meta.get('dir',(0,1)))
