import sys,json;sys.path.insert(0,'.')
import bpy,numpy as np,dyn,geo
SC=2000.
names=list(dyn.DYN)
blob=bytearray();J={}
def put(a):
    while len(blob)%4: blob.append(0)
    o=len(blob);blob.extend(a.tobytes());return o
def one(n,d):
    pos,nor,col,lay=d[:4]
    P=np.stack([pos[:,0],pos[:,2],-pos[:,1]],1);N=np.stack([nor[:,0],nor[:,2],-nor[:,1]],1)
    ax=np.abs(nor).argmax(1);u=np.where(ax[:,None]==2,pos[:,:2],np.where(ax[:,None]==0,pos[:,1:],pos[:,[0,2]]))*.5
    A=np.zeros(len(pos),dtype=[('p','<i2',4),('n','i1',4),('c','u1',4),('u','<i2',2)])
    A['p'][:,:3]=np.round(P*SC);A['p'][:,3]=lay;A['n'][:,:3]=np.round(N*127);A['c'][:,:3]=np.round(np.sqrt(np.clip(col[:,:3],0,1))*255);A['c'][:,3]=np.round(np.clip(col[:,3],0,1)*255);A['u']=np.clip(np.round(u*256),-32767,32767)
    raw=A.view('u1').reshape(len(A),-1);h=np.ascontiguousarray(raw).view([('',raw.dtype)]*raw.shape[1]).ravel()
    _,f,inv=np.unique(h,return_index=True,return_inverse=True);A=A[f];t=inv.ravel().astype('<u4')
    J[n]=dict(n=len(A),v=put(A),i=put(t),ni=int(t.size),lo=P.min(0).round(3).tolist(),hi=P.max(0).round(3).tolist())
if __name__=='__main__':
    for n in names: one(n,dyn.make(n))
    out='../../game/assets/levels/';open(out+'dyn.bin','wb').write(blob);json.dump(dict(scale=SC,stride=20,items=J),open(out+'dyn.json','w'),separators=(',',':'))
    print(len(J),'props',len(blob)//1024,'Ko',{k:v['ni']//3 for k,v in J.items()})
