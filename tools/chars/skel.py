"""canonical skeleton (UAL2 names without *_leaf) extracted from the CC0 library + proportion changes"""
import json,struct,os,sys,numpy as np
from scipy.spatial.transform import Rotation as R
SCR=os.environ.get('CHARS_SCRATCH','/tmp/claude-0/s/695267905587/scratchpad')
UAL1=SCR+'/dl/ual1/Animation Library[Standard]/Godot/AnimationLibrary_Godot_Standard.glb'
UAL2=SCR+'/dl/ual2/Universal Animation Library 2 [Standard]/Unreal-Godot/UAL2_Standard.glb'
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}
NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
class Glb:
    def __init__(s,p):
        b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];s.j=json.loads(b[20:20+n]);s.b=b[20+n+8:]
        s.N=s.j['nodes'];s.par={c:i for i,n in enumerate(s.N) for c in n.get('children',[])}
        s.name={n['name']:i for i,n in enumerate(s.N)}
    def acc(s,i):
        a=s.j['accessors'][i];v=s.j['bufferViews'][a['bufferView']];t=CT[a['componentType']];c=NC[a['type']]
        o=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride',0);z=np.dtype(t).itemsize*c
        if st and st!=z: x=np.lib.stride_tricks.as_strided(np.frombuffer(s.b,np.uint8,offset=o),(a['count'],z),(st,1)).copy().view(t).reshape(-1,c)
        else: x=np.frombuffer(s.b,t,a['count']*c,o).reshape(-1,c).copy()
        if a.get('normalized'): x=x/np.iinfo(t).max
        return x
def load():
    g=Glb(UAL2);js=[i for i in g.j['skins'][0]['joints'] if 'leaf' not in g.N[i]['name']]
    names=[g.N[i]['name'] for i in js];W={}
    def w(i):
        if i in W:return W[i]
        n=g.N[i];q=R.from_quat(n.get('rotation',[0,0,0,1])).as_matrix();t=np.array(n.get('translation',[0,0,0]),float)
        if i in g.par and g.par[i] in g.name.values() and g.N[g.par[i]]['name']!='Armature': Q,T=w(g.par[i]);W[i]=(Q@q,T+Q@t)
        else: W[i]=(q,t)
        return W[i]
    Q=np.array([w(i)[0] for i in js]);T=np.array([w(i)[1] for i in js])
    par=[names.index(g.N[g.par[i]]['name']) if g.N[g.par[i]]['name'] in names else -1 for i in js]
    return names,par,Q,T
NAMES,PAR,RQ,RT=load();IX={n:i for i,n in enumerate(NAMES)}
def skeleton(leg=1,torso=1,arm=1,shoulder=1,hip=1,neck=1,hand=1.14,foot=1.08,chestz=0):
    T=RT.copy();I=IX;o={n:RT[i] for n,i in I.items()}
    for s in 'lr':
        x=o['thigh_'+s][0]*hip;fh=.104*foot
        T[I['ball_'+s]]=[x,.015*foot,-.036+(.149)*foot]
        T[I['foot_'+s]]=[x,fh,-.036];ky=fh+.428*leg;T[I['calf_'+s]]=[x,ky,-.001];T[I['thigh_'+s]]=[x,ky+.4*leg,.001]
    ty=T[I['thigh_l']][1];base=o['thigh_l'][1]
    def up(n): p=o[n].copy();p[1]=ty+(p[1]-base)*torso;return p
    for n in('pelvis','spine_01','spine_02','spine_03','neck_01'):T[I[n]]=up(n)
    T[I['Head']]=T[I['neck_01']]+(o['Head']-o['neck_01'])*np.array([1,neck,1])
    for s in 'lr':
        T[I['clavicle_'+s]]=up('clavicle_'+s)
        ua=up('upperarm_'+s);ua[0]*=shoulder;T[I['upperarm_'+s]]=ua
        la=ua+(o['lowerarm_'+s]-o['upperarm_'+s])*arm;ha=la+(o['hand_'+s]-o['lowerarm_'+s])*arm
        T[I['lowerarm_'+s]]=la;T[I['hand_'+s]]=ha
        for n in NAMES:
            if n.endswith('_'+s) and n.split('_')[0] in('index','middle','ring','pinky','thumb'):
                T[I[n]]=ha+(o[n]-o['hand_'+s])*hand
    return T
def local_translations(T):
    L=np.zeros_like(T)
    for i,p in enumerate(PAR): L[i]=T[i] if p<0 else RQ[p].T@(T[i]-T[p])
    return L
def local_quats():
    return np.array([R.from_matrix(RQ[i] if PAR[i]<0 else RQ[PAR[i]].T@RQ[i]).as_quat() for i in range(len(NAMES))])
def mannequin():
    g=Glb(UAL2);V=[];Js=[];Ws=[];mp=[g.N[i]['name'] for i in g.j['skins'][0]['joints']]
    F=[];of=0
    for q in g.j['meshes'][0]['primitives']:
        a=q['attributes'];v=g.acc(a['POSITION']);V.append(v);j=g.acc(a['JOINTS_0']);w=g.acc(a['WEIGHTS_0']).astype(float)
        M=np.zeros((len(v),len(NAMES)))
        for c in range(4):
            for jj in np.unique(j[:,c]):
                n=mp[jj]
                if 'leaf' in n:n=n.replace('04_leaf','03').replace('ball_leaf','ball')
                k=j[:,c]==jj;M[k,IX[n]]+=w[k,c]
        Ws.append(M);F.append(g.acc(q['indices']).reshape(-1,3)+of);of+=len(v)
    return np.concatenate(V).astype(float),np.concatenate(Ws),np.concatenate(F)
if __name__=='__main__':
    V,W,F=mannequin();print(V.min(0),V.max(0),len(NAMES),abs(W.sum(1)-1).max())
    for y in(.93,1.0,1.1,1.2,1.3,1.38,1.45):
        k=(abs(V[:,1]-y)<.02)&(abs(V[:,0])<.25);print(y,'x',V[k,0].max().round(3),'z',V[k,2].min().round(3),V[k,2].max().round(3))
    for y in(.8,.6,.5,.35,.2,.05):
        k=(abs(V[:,1]-y)<.02)&(V[:,0]>0)&(V[:,0]<.25);print(y,'x',V[k,0].min().round(3),V[k,0].max().round(3),'z',V[k,2].min().round(3),V[k,2].max().round(3))
    for x in(.25,.35,.5,.6,.72,.8,.9):
        k=(abs(V[:,0]-x)<.02)&(V[:,1]>1.2);print('arm',x,'y',V[k,1].min().round(3),V[k,1].max().round(3),'z',V[k,2].min().round(3),V[k,2].max().round(3))
