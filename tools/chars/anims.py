"""anims.py : builds game/assets/chars/anims.glb + anims.json from the CC0 libraries and hand-made (IK) clips"""
import sys,os,json,numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
import skel,glb
from skel import NAMES,PAR,RQ,RT,IX,Glb
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../game/assets/chars/')
NJ=len(NAMES);FPS=30
U1={'root':'root','DEF-hips':'pelvis','DEF-spine.001':'spine_01','DEF-spine.002':'spine_02','DEF-spine.003':'spine_03','DEF-neck':'neck_01','DEF-head':'Head'}
for a,b in(('L','l'),('R','r')):
    U1.update({f'DEF-shoulder.{a}':f'clavicle_{b}',f'DEF-upper_arm.{a}':f'upperarm_{b}',f'DEF-forearm.{a}':f'lowerarm_{b}',f'DEF-hand.{a}':f'hand_{b}',f'DEF-thigh.{a}':f'thigh_{b}',f'DEF-shin.{a}':f'calf_{b}',f'DEF-foot.{a}':f'foot_{b}',f'DEF-toe.{a}':f'ball_{b}'})
    for f in('index','middle','ring','pinky','thumb'):
        for i in(1,2,3):U1[f'DEF-{"" if f=="thumb" else "f_"}{f}.0{i}.{a}']=f'{f}_0{i}_{b}'
class Lib:
    def __init__(s,p,mp=None):
        s.g=Glb(p);s.mp=mp or {n:n for n in NAMES};s.A={a['name']:a for a in s.g.j['animations']}
        g=s.g;s.order=[];
        def walk(i,):
            s.order.append(i)
            for c in g.N[i].get('children',[]):walk(c)
        for i in range(len(g.N)):
            if i not in g.par:walk(i)
    def clip(s,name):
        """-> world rotations (T,NJ,3,3) and world positions of pelvis and root (T,3)"""
        g=s.g;a=s.A[name];dur=max(g.j['accessors'][q['input']]['max'][0] for q in a['samplers']);T=int(round(dur*FPS))+1;t=np.linspace(0,dur,T)
        n=len(g.N);Q=np.array([x.get('rotation',[0,0,0,1]) for x in g.N],float)[None].repeat(T,0);P=np.array([x.get('translation',[0,0,0]) for x in g.N],float)[None].repeat(T,0)
        for c in a['channels']:
            sm=a['samplers'][c['sampler']];ti=g.acc(sm['input'])[:,0].astype(float);v=g.acc(sm['output']).astype(float);i=c['target']['node'];p=c['target']['path']
            if p=='scale':continue
            if sm.get('interpolation')=='CUBICSPLINE':v=v.reshape(len(ti),3,-1)[:,1]
            if p=='rotation':
                for k in range(1,len(v)):
                    if v[k]@v[k-1]<0:v[k]*=-1
                q=np.stack([np.interp(t,ti,v[:,k]) for k in range(4)],1)
                Q[:,i]=q/np.linalg.norm(q,axis=1)[:,None]
            else: P[:,i]=np.stack([np.interp(t,ti,v[:,k]) for k in range(3)],1)
        M=R.from_quat(Q.reshape(-1,4)).as_matrix().reshape(T,n,3,3);W=np.zeros_like(M);X=np.zeros((T,n,3))
        for i in s.order:
            if i in g.par:
                p=g.par[i];W[:,i]=W[:,p]@M[:,i];X[:,i]=X[:,p]+np.einsum('tij,tj->ti',W[:,p],P[:,i])
            else:W[:,i]=M[:,i];X[:,i]=P[:,i]
        inv={v:k for k,v in s.mp.items()};ids=[g.name[inv[x]] for x in NAMES]
        return W[:,ids],X[:,ids],dur
class Clip:
    """W world rotations (T,NJ,3,3); pel pelvis world position (T,3) ; root stays at the origin"""
    def __init__(s,W,pel,loop=False,**meta):s.W=W;s.pel=pel;s.loop=loop;s.meta=meta
    @property
    def dur(s):return (len(s.W)-1)/getattr(s,'fps',FPS)
    def local(s):
        L=np.empty_like(s.W)
        for i,p in enumerate(PAR):L[:,i]=s.W[:,i] if p<0 else np.swapaxes(s.W[:,p],1,2)@s.W[:,i]
        return L
def from_local(L):
    W=np.empty_like(L)
    for i,p in enumerate(PAR):W[:,i]=L[:,i] if p<0 else W[:,p]@L[:,i]
    return W
def fk(W,pel,T=RT):
    """joint world positions"""
    LT=skel.local_translations(T);X=np.zeros(W.shape[:2]+(3,))
    for i,p in enumerate(PAR):
        if p<0:continue
        X[:,i]=X[:,p]+W[:,p]@LT[i] if NAMES[i]!='pelvis' else pel
    return X
l1=Lib(skel.UAL1,U1);l2=Lib(skel.UAL2)
def lib(l,name,loop=False,a=0,b=None,**meta):
    W,X,d=l.clip(name);root=X[:,0];Wr=W[:,0]
    # remove root motion (translation + yaw of the root bone)
    D=Wr[0:1]*0+RQ[0]@np.swapaxes(Wr,1,2);pel=np.einsum('tij,tj->ti',D,X[:,IX['pelvis']]-root);W=D[:,None]@W
    rm=(root[-1]-root[0]);meta=dict(meta)
    if np.linalg.norm(rm)>.02:meta['root_motion']=[round(float(x),3) for x in rm]
    if b is not None or a:
        i=int(a*FPS);j=None if b is None else int(b*FPS)+1;W=W[i:j];pel=pel[i:j]
    c=Clip(W,pel,loop,**meta)
    if loop:c=close(c)
    return c
def close(c,n=6):
    """last frame = first frame, the error is spread over the last n frames"""
    L=c.local();T=len(L);n=min(n,T//3)
    d=R.from_matrix(L[0]*1.0)*R.from_matrix(L[-1]).inv();v=d.as_rotvec();c.err=float(np.degrees(np.linalg.norm(v,axis=1)).max())
    for k in range(n+1):
        w=(k/n)**2*(3-2*k/n);i=T-1-n+k;L[i]=(R.from_rotvec(v*w)*R.from_matrix(L[i])).as_matrix();c.pel[i]=c.pel[i]+(c.pel[0]-c.pel[-1])*w if k<n else c.pel[0]
    c.W=from_local(L);return c
def center(c,ax=(0,2)):
    """remove the drift of the pelvis on x/z (keep the first frame offset)"""
    T=len(c.pel);t=np.linspace(0,1,T)
    for a in ax:c.pel[:,a]-=(c.pel[-1,a]-c.pel[0,a])*t
    return c
def footspeed(c):
    """mean backward speed of the ball of the foot while it touches the ground"""
    X=fk(c.W,c.pel)[:-1];D=0;n=0
    for s in 'lr':
        p=X[:,IX['ball_'+s]];k=(p[:,1]<p[:,1].min()+.012)&(np.roll(p[:,1],-1)<p[:,1].min()+.012);d=p[:,2]-np.roll(p[:,2],-1);k&=d>0;D+=d[k].sum();n+=k.sum()
    return float(D/n*FPS)
def contact(c):
    """phase (0..1) where the left foot lands"""
    X=fk(c.W,c.pel)[:-1];y=np.minimum(X[:,IX['ball_l'],1]-.015,X[:,IX['foot_l'],1]-.104);k=y<y.min()+.02;n=len(k);s=[i for i in range(n) if k[i] and not k[i-1]]
    return round(max(s,key=lambda i:next((j for j in range(1,n) if not k[(i+j)%n]),n))/n,3) if s else 0.
def hit(c,bones=('hand_l','hand_r')):
    """time of maximal forward extension of the hands"""
    X=fk(c.W,c.pel);z=np.max([X[:,IX[b],2]-X[:,IX['pelvis'],2]*0 for b in bones],0);return round(float(z.argmax()/FPS),3)
def collect():
    C={}
    def a(n,l,src,loop=False,**k):C[n]=lib(l,src,loop,**k)
    a('idle',l1,'Idle_Loop',1);a('idle_talk',l1,'Idle_Talking_Loop',1);a('idle_torch',l1,'Idle_Torch_Loop',1);a('idle_fold',l2,'Idle_FoldArms_Loop',1);a('idle_no',l2,'Idle_No_Loop',1);a('idle_yes',l2,'Yes',1)
    a('idle_phone',l2,'Idle_TalkingPhone_Loop',1);a('idle_rail',l2,'Idle_Rail_Loop',1);a('walk',l1,'Walk_Loop',1);a('walk_formal',l1,'Walk_Formal_Loop',1);a('jog',l1,'Jog_Fwd_Loop',1);a('sprint',l1,'Sprint_Loop',1)
    a('crouch_idle',l1,'Crouch_Idle_Loop',1);a('crouch_walk',l1,'Crouch_Fwd_Loop',1);a('push',l1,'Push_Loop',1);a('roll',l1,'Roll');a('jab',l1,'Punch_Jab');a('cross',l1,'Punch_Cross');a('hook',l2,'Melee_Hook');a('melee_hook',l2,'Melee_Hook')
    a('punch_enter',l1,'Punch_Enter');a('hit_chest',l1,'Hit_Chest');a('hit_head',l1,'Hit_Head');a('knockback',l2,'Hit_Knockback');a('death',l1,'Death01');a('get_up',l2,'LayToIdle');a('sit_idle',l1,'Sitting_Idle_Loop',1);a('sit_talk',l1,'Sitting_Talking_Loop',1)
    a('sit_enter',l1,'Sitting_Enter');a('sit_exit',l1,'Sitting_Exit');a('spell_enter',l1,'Spell_Simple_Enter');a('spell_idle',l1,'Spell_Simple_Idle_Loop',1);a('spell_shoot',l1,'Spell_Simple_Shoot',hit_time=.13);a('spell_exit',l1,'Spell_Simple_Exit')
    a('throw',l2,'OverhandThrow');a('interact',l1,'Interact');a('pickup',l1,'PickUp_Table');a('eat',l2,'Consume');a('fix_kneel',l1,'Fixing_Kneeling',1);a('jump_start',l1,'Jump_Start');a('jump_loop',l1,'Jump_Loop',1);a('jump_land',l1,'Jump_Land')
    a('slide_start',l2,'Slide_Start');a('slide_loop',l2,'Slide_Loop',1);a('slide_exit',l2,'Slide_Exit');a('shield_idle',l2,'Idle_Shield_Loop',1);a('shield_bash',l2,'Shield_OneShot',hit_time=.27);a('shield_break',l2,'Idle_Shield_Break')
    a('sword_a',l2,'Sword_Regular_A');a('sword_b',l2,'Sword_Regular_B');a('sword_c',l2,'Sword_Regular_C');a('climb',l2,'ClimbUp_1m_RM');a('zombie_idle',l2,'Zombie_Idle_Loop',1);a('dance',l1,'Dance_Loop',1);a('chest_open',l2,'Chest_Open');a('carry_walk',l2,'Walk_Carry_Loop',1);a('ninja_land',l2,'NinjaJump_Land')
    try:
        import handmade;handmade.add(C)
    except ImportError as e:print('no handmade',e)
    return C
def collect_all(only_moves=False):
    """library + first set are cached (scratch/clips.pkl, delete it after changing handmade.py) ; moves.py is always rebuilt"""
    import pickle;pk=os.path.join(skel.SCR,'chars/clips.pkl');C={}
    if os.path.exists(pk) and os.path.getmtime(pk)>os.path.getmtime(os.path.join(os.path.dirname(os.path.abspath(__file__)),'handmade.py')):
        for n,(W,p,l,m) in pickle.load(open(pk,'rb')).items():C[n]=Clip(W,p,l,**m)
    else:
        C=collect();pickle.dump({n:(c.W,c.pel,c.loop,c.meta) for n,c in C.items()},open(pk,'wb'))
    import moves;moves.add(C);return C
def export(C):
    CL=C;w=glb.W();LT=skel.local_translations(RT);LQ=skel.local_quats();b=glb.add_skeleton(w,NAMES,PAR,LT,LQ);w.j['scenes']=[dict(name='anims',nodes=[b])];w.j['animations']=[];J={}
    Rr=RQ[0]
    for n,c in C.items():
        fp=getattr(c,'fps',FPS);L=c.local();T=len(L);ch=[];sm=[]
        def track(node,path,val,typ,times):
            sm.append(dict(input=w.acc(times.astype(np.float32),'SCALAR',mm=True),output=val,interpolation='LINEAR'));ch.append(dict(sampler=len(sm)-1,target=dict(node=node,path=path)))
        def steps():
            for st in(T-1,10,6,5,4,3,2,1):
                if st<=T-1 and st>0:
                    k=np.arange(0,T,st);yield np.r_[k,T-1] if k[-1]!=T-1 else k
        for i in range(1,NJ):
            q=R.from_matrix(L[:,i]).as_quat()
            for k in range(1,T):
                if q[k]@q[k-1]<0:q[k]*=-1
            fine=.35 if i>=IX['clavicle_l'] and any(x in NAMES[i] for x in('index','middle','ring','pinky','thumb')) else .12
            fine=np.radians(fine)
            if np.abs(np.abs(q@q[0])).min()>np.cos(fine/2):k=np.array([0])
            else:
                for k in steps():
                    z=np.stack([np.interp(np.arange(T),k,q[k,a]) for a in range(4)],1);z/=np.linalg.norm(z,axis=1)[:,None]
                    if np.abs((z*q).sum(1)).min()>np.cos(fine/2):break
            track(b+i,'rotation',w.acc(np.round(q[k]*32767).astype(np.int16),'VEC4',norm=True),'VEC4',k/fp)
        p=(c.pel@Rr)      # world -> root frame
        for k in steps():
            z=np.stack([np.interp(np.arange(T),k,p[k,a]) for a in range(3)],1)
            if abs(z-p).max()<.0008:break
        track(b+IX['pelvis'],'translation',w.acc(p[k].astype(np.float32),'VEC3'),'VEC3',k/fp)
        w.j['animations'].append(dict(name=n,channels=ch,samplers=sm))
        J[n]=dict(duration=round(c.dur,3),loop=bool(c.loop),**c.meta)
        if n in('walk','walk_formal','jog','sprint','crouch_walk','push','carry_walk'):J[n]['foot_speed_mps']=round(footspeed(c),2);J[n]['contact_l']=contact(c)
        if n in('jab','cross','hook','melee_hook','shield_bash','spell_shoot','throw','interact','sword_a','sword_b','sword_c'):J[n].setdefault('hit_time',hit(c))
    pid=str(os.getpid());w.save(OUT+'anims.glb.tmp'+pid);tx=json.dumps(J,separators=(',',':')).replace('},"','},\n"');open(OUT+'anims.json.tmp'+pid,'w').write(tx)
    os.replace(OUT+'anims.glb.tmp'+pid,OUT+'anims.glb');os.replace(OUT+'anims.json.tmp'+pid,OUT+'anims.json');return J
if __name__=='__main__':
    sys.modules['anims']=sys.modules['__main__'];C=collect_all();J=export(C);print(len(J),'clips',os.path.getsize(OUT+'anims.glb')//1024,'KB')
    print({k:v.get('foot_speed_mps') for k,v in J.items() if 'foot_speed_mps' in v},{k:v['hit_time'] for k,v in J.items() if 'hit_time' in v},{k:v['root_motion'] for k,v in J.items() if 'root_motion' in v})
    print('loop errors',{k:round(c.err,1) for k,c in C.items() if c.loop and getattr(c,'err',0)>1})
    print('pelvis drift',{k:(c.pel[-1]-c.pel[0]).round(2).tolist() for k,c in C.items() if np.abs(c.pel[-1]-c.pel[0])[[0,2]].max()>.05})
