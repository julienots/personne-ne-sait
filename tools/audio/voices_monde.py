"""Voix du monde ouvert : monde/data/dialogues.json -> v/w_* et v/wb_*. Memes reglages que voices.py.
Les repliques identiques (texte, personnage, traitement) pointent sur le fichier existant : reuse.json."""
import sys
from voices import *
import voices as VV
HERE=os.path.dirname(os.path.abspath(__file__));D=json.load(open(os.path.join(HERE,'../../monde/data/dialogues.json')))
def prof2(s,w):
    if w in('carrel','voss') and re.match(r'(m|relais|traq)_',s):return 'pa' if w=='carrel' else 'papl'
    if w=='soline' and s in('soline_loin','relais_foret','relais_tous','boite_d','fin_partir'):return 'tete'
    if w=='basile' and s.startswith('carnet_'):return 'carnet'
    if w=='garde' and s.startswith('cerf'):return 'garde'      # face a face, pas de radio
    return None
_p=VV.profile
def profile(x,p,loud,sd):
    if p=='papl':      # Voss au haut-parleur : son masque, puis la sono de la prison
        y,_=_p(x,'masque',loud,sd);return _p(y,'pa',loud,sd)
    if p=='tete':      # telepathie : voix seche floue + reverberation inversee, puis longue
        y,_=_p(x,'doux',loud,sd);y=fl(y,'highpass',220,2);t=np.arange(int(.45*VS))/VS;r=np.random.default_rng(3);pre=fl(r.standard_normal(len(t)),'bandpass',[400,4200],1)*(t/.45)**3;pre/=np.sqrt((pre**2).sum())
        a=signal.fftconvolve(y,pre);z=np.zeros(max(len(a),len(y)+len(t)));z[:len(a)]+=.32*a;z[len(t):len(t)+len(y)]+=y;return rev_(z,1.9,.34,.03,350,5200,[(.19,.22)]),-17.
    if p=='carnet':
        w=whisper(x,sd);x=cp(pk(pk(x,170,2.5,.8),2600,1.,1),-26,3.);x=x+w*.20*np.std(x)/(np.std(w)+1e-9);return rev_(sh(x,5500,1.),.18,.04,.002,250,6000),-17.
    return _p(x,p,loud,sd)
VV.profile=profile
VV.FIX+=[("Psst !","Psitt !"),("livres et","livre et"),("couches au","couche au"),("Vas-y","Vazi"),("Fais-en","Fé zan"),("417","quatre cent dix-sept")]
def jobs():
    old={}
    for s,l in STORY['scenes'].items():
        for i,(w,t) in enumerate(l):old.setdefault((w,t,'pa' if w=='carrel' and re.fullmatch(r'd\d+_start',s) else None),f'{s}_{i}')
    J=[];R={}
    for s,l in D['scenes'].items():
        for i,(w,t) in enumerate(l):
            k=f'w_{s}_{i}';p=prof2(s,w);q=(w,t,p)
            if q in old:R[k]=old[q]
            else:J.append((k,w,t,p));old[q]=k
    ob={(b,t):f'bark_{c}_{i}_{b}' for c,l in STORY['barks'].items() if c!='scientist' for i,t in enumerate(l) for b in(0,1,2)}
    for c,q in D['barks'].items():
        for v,l in q.items():
            for i,t in enumerate(l):
                k=f'wb_{c}_{v}_{i}'
                if v in 'abc':
                    b='abc'.index(v)
                    if (b,t) in ob:R[k]=ob[b,t]
                    else:J.append((k,f'b{b}',t,None));ob[b,t]=k
                elif (v,t,None) in old:R[k]=old[v,t,None]
                else:J.append((k,v,t,None));old[v,t,None]=k
    return J,R
if __name__=='__main__':
    J,R0=jobs();json.dump(R0,open(HERE+'/reuse.json','w'),indent=0);print(len(J),'a faire',len(R0),'reutilisees',flush=True)
    if '--liste' in sys.argv:sys.exit()
    rep=os.environ['REPORT'];R=json.load(open(rep)) if os.path.exists(rep) else {};fx=sys.argv[1] if len(sys.argv)>1 else '';k0=int(os.environ.get('K0','0'));tk=int(os.environ.get('TAKES','3'))
    for k,w,t,p in J:
        if fx and not re.search(fx,k):continue
        if k in R and not os.environ.get('FORCE') and os.path.exists(f'{OUT}/v/{k}.ogg'):continue
        R[k]=make(k,w,t,tk,p,k0,R.get(k) if k0 else None);json.dump(R,open(rep,'w'),ensure_ascii=False,indent=0)
        if R[k]['per']>.1:print(k,w,R[k]['per'],t,'=>',R[k]['heard'],flush=True)
    v=list(R.values());print('FIN',len(v),'PER',np.mean([x['per'] for x in v]),'WER',np.mean([x['wer'] for x in v]),sum(x['dur'] for x in v))
