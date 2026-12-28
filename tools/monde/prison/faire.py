"""python3 faire.py <lot> apercu | cuire [res spp vspp]    (lot : sous_sol bloc enceinte nord sudest admin tour)"""
import sys,os,time,pickle; H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
from commun import *;import importlib,pack
AP=os.environ.get('APERCU','/tmp/claude-0/s/695267905587/scratchpad/apercu')+'/';MOD=['sous_sol','bloc','enceinte','nord','sudest','admin','tour']
def cons(n): random.seed(1);return importlib.import_module(n).construire()
def aux(n):
    """géométrie et lampes extérieures des autres lots (ombres et lumières voisines)"""
    os.makedirs(AP,exist_ok=True);f=AP+n+'.aux';m=max(os.path.getmtime(H+'/'+x+'.py') for x in(n,'forme','commun'))
    if not os.path.exists(f) or os.path.getmtime(f)<m:
        try: k=cons(n)
        except ModuleNotFoundError: return None
        P_=[np.concatenate(k.g[l].pos) for l in('ext','gros') if k.g[l].pos];pickle.dump((np.concatenate(P_).astype('f4') if P_ else None,[l for l in k.lamp if l['n']]),open(f+'~','wb'));os.replace(f+'~',f)
    return pickle.load(open(f,'rb'))
if __name__=='__main__':
    n,mode=sys.argv[1:3];t=time.time();k=cons(n);print(n,k.ntri(),{c:len(v) for c,v in k.col.items()},len(k.ents),'ent',len(k.lamp),'lampes %.1fs'%(time.time()-t))
    if mode=='apercu': os.makedirs(AP,exist_ok=True);forme=sys.modules['forme'];forme.OUT=pack.OUT=AP;brut(k);k.export()
    else:
        res,spp,v=(int(a) for a in (sys.argv[3:6] or (1024,16,24)));own=k.lamp
        if n!='sous_sol':
            for o in MOD[1:]:
                if o==n or not os.path.exists(H+'/'+o+'.py'): continue
                a=aux(o)
                if a:
                    if a[0] is not None: k.masque(a[0])
                    k.lamp=k.lamp+a[1]
        if n!='sous_sol': D=lambda r:Point(0,0).buffer(r,32);k.plaque(D(420).difference(D(111.5)),-.25);k.plaque(D(112),-8.8);k.gain=dict(tour=2.,bloc=1.5,nord=1.4,sudest=1.5,admin=1.5,enceinte=1.4)[n]
        k.cuire(res,spp,v);k.lamp=own;k.export()
    print('fini %.0fs'%(time.time()-t))
