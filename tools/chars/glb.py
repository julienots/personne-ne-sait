"""minimal GLB writer (skinned mesh or skeleton + clips)"""
import json,struct,numpy as np
CT={np.dtype(np.float32):5126,np.dtype(np.uint16):5123,np.dtype(np.uint8):5121,np.dtype(np.int16):5122,np.dtype(np.uint32):5125,np.dtype(np.int8):5120}
class W:
    def __init__(s,gen='Super Essence Studio chars'):
        s.j=dict(asset=dict(version='2.0',generator=gen),scene=0,scenes=[{}],nodes=[],accessors=[],bufferViews=[]);s.b=bytearray();s.cache={}
    def view(s,data,target=None,stride=None):
        while len(s.b)%4:s.b+=b'\0'
        v=dict(buffer=0,byteOffset=len(s.b),byteLength=len(data))
        if target:v['target']=target
        if stride:v['byteStride']=stride
        s.b+=data;s.j['bufferViews'].append(v);return len(s.j['bufferViews'])-1
    def acc(s,a,typ,target=None,norm=False,mm=False):
        a=np.ascontiguousarray(a);key=(a.tobytes(),str(a.dtype),typ,target)
        if key in s.cache:return s.cache[key]
        d=a;stride=None
        sz=a.dtype.itemsize*(a.shape[1] if a.ndim>1 else 1)
        if target==34962 and sz%4:
            pad=4-sz%4;raw=a.view(np.uint8).reshape(len(a),-1);d=np.pad(raw,((0,0),(0,pad)));stride=sz+pad
        o=dict(bufferView=s.view(d.tobytes(),target,stride),componentType=CT[a.dtype],count=len(a),type=typ)
        if norm:o['normalized']=True
        if mm:
            o['min']=np.atleast_1d(a.min(0)).tolist();o['max']=np.atleast_1d(a.max(0)).tolist()
        s.j['accessors'].append(o);s.cache[key]=len(s.j['accessors'])-1;return s.cache[key]
    def save(s,p):
        while len(s.b)%4:s.b+=b'\0'
        s.j['buffers']=[dict(byteLength=len(s.b))];J=json.dumps(s.j,separators=(',',':')).encode();J+=b' '*(-len(J)%4)
        open(p,'wb').write(struct.pack('<III',0x46546C67,2,28+len(J)+len(s.b))+struct.pack('<II',len(J),0x4E4F534A)+J+struct.pack('<II',len(s.b),0x004E4942)+bytes(s.b))
def add_skeleton(w,names,par,LT,LQ):
    b=len(w.j['nodes'])
    for i,n in enumerate(names):
        w.j['nodes'].append(dict(name=n,translation=[round(float(x),6) for x in LT[i]],rotation=[round(float(x),7) for x in LQ[i]]))
    for i,p in enumerate(par):
        if p>=0:w.j['nodes'][b+p].setdefault('children',[]).append(b+i)
    return b
