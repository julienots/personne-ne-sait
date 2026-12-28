"""Voix francaises : Piper (SIWIS + MLS, CC-BY 4.0) + chaine de traitement par personnage + controle par reconnaissance vocale.
python3 voices.py [filtre]   env MODELS=dossier des modeles"""
import sys,json,re,subprocess,unicodedata,hashlib,warnings
warnings.filterwarnings('ignore')
from dsp import *
from piper import PiperVoice,SynthesisConfig
M=os.environ.get('MODELS','/tmp/claude-0/s/695267905587/scratchpad/audio/models');VS=22050
STORY=json.load(open(os.path.join(os.path.dirname(OUT),'../data/story.json')))
# modele, locuteur, lenteur, bruit, bruit_w, hauteur (demi-tons), formants (demi-tons), profil
C=dict(
 ilan  =('mls',71,1.08,0.45,0.45, -1.2,-.6,'intime'),
 carrel=('siwis',None,1.10,.45,.55,-1.2,-.7,'froid'),
 brack =('mls',84,.96,0.50,0.50, -1.5,-1.6,'brutal'),
 voss  =('mls',105,1.26,0.45,0.50,-3.0,-2.4,'masque'),
 basile=('mls',116,1.16,0.50,0.50, .6,.5,'vieux'),
 nour  =('mls',124,.93,0.50,0.50,  1.2,.6,'vif'),
 milo  =('mls',76,.90,0.50,0.50,  2.6,2.4,'vif'),
 louis =('mls',6,1.08,0.50,0.50,  -3.2,-2.8,'gros'),
 soline=('mls',109,1.02,0.50,0.50,  1.,.7,'doux'),
 emeri =('mls',90,.92,0.50,0.50,  .8,.3,'sec'),
 garde =('mls',108,1.0,0.50,0.50, -.5,0,'radio'),
 garde2=('mls',27,1.0,0.50,0.50,  0,-.5,'radio'),
 b0=('mls',108,.97,0.50,0.50,-.5,-.3,'garde'), b1=('mls',27,.97,0.50,0.50,.6,-.8,'garde'), b2=('mls',93,.95,0.50,0.50,.6,.6,'garde'),
 sci=('mls',104,.92,0.50,0.50,1.,.5,'sec'))
FIX=[('Assieds-toi','Assié toi'),('vas-y','vazi'),('roulent tout','roule tout'),('Mange plus. Dors plus.','Mange plusse. Dors plusse.'),('Dors un peu','Dor un peu'),('personnes et','personne et'),('portes au matin','porte au matin'),('tu perds exprès','tu père exprès'),('sonnes en','sonne en'),('livres ici','livre ici'),('noms et moi','nom et moi'),('Central, ici...','Central, ici.'),('de...','de.'),('Trop fort... trop de notes...','Trop fort. Trop, de notes.'),("T'as... t'as","T'as, t'as"),('Il a... ','Il a, '),('monsieur...','monsieur.'),('Euh... ','Euh, ')]
if os.path.exists(os.path.join(os.path.dirname(__file__),'fix.json')):FIX_L=json.load(open(os.path.join(os.path.dirname(__file__),'fix.json')))
else:FIX_L={}
_v={}
def voice(m):
    if m not in _v:
        import onnxruntime as ort
        so=ort.SessionOptions();so.intra_op_num_threads=int(os.environ.get('THREADS','2'));so.inter_op_num_threads=1
        _v[m]=PiperVoice.load(f'{M}/fr_FR-{m}-medium.onnx');_v[m].session=ort.InferenceSession(f'{M}/fr_FR-{m}-medium.onnx',so,providers=['CPUExecutionProvider'])
    return _v[m]
def trim(x,sr=VS,head=.03,tail=.09,th=-46):
    h=int(sr*.01);n=len(x)//h;l=np.sqrt((x[:n*h].reshape(n,h)**2).mean(1))+1e-9;r=20*np.log10(l/np.percentile(l,95));k=np.where(r>th)[0]
    a=max(0,k[0]*h-int(head*sr));b=min(len(x),(k[-1]+1)*h+int(tail*sr));y=x[a:b].copy();f=int(.012*sr);y[:f]*=np.linspace(0,1,f);y[-3*f:]*=np.linspace(1,0,3*f);return y
PRE=["Il regardait la fenêtre sans dire un mot, et la pluie tombait sur le jardin.","Les hommes ont marché toute la nuit vers la grande maison, au bout du chemin."]
POST="Il regardait la fenêtre sans dire un mot, et la pluie tombait doucement sur le jardin."
def squeeze(x,mx=.36,th=-40):
    h=220;n=len(x)//h;l=20*np.log10(np.sqrt((x[:n*h].reshape(n,h)**2).mean(1))+1e-9);l-=np.percentile(l,95);q=l<th;keep=np.ones(n,bool);i=0
    while i<n:
        if q[i]:
            j=i
            while j<n and q[j]:j+=1
            m=int(mx*VS/h)
            if j-i>m:keep[i+m//2:j-(m-m//2)]=False
            i=j
        else:i+=1
    return x[:n*h].reshape(n,h)[keep].ravel()
def tts(text,c,seed_):
    m,s,ls,ns,nw=c[:5]
    if m=='siwis':
        o=[];chunks=list(voice(m).synthesize(text,SynthesisConfig(speaker_id=s,length_scale=ls,noise_scale=ns,noise_w_scale=nw)))
        for i,k in enumerate(chunks):
            o.append(trim(k.audio_float_array.astype(float),VS,.03,.06))
            if i<len(chunks)-1:o.append(np.zeros(int(VS*.32)))
        return np.concatenate(o)
    # MLS deraille sur les phrases courtes : on dit la replique dans la foulee d'une phrase porteuse, puis on coupe
    # a la frontiere exacte grace aux durees de phonemes (modele passe par piper.patch_voice_with_alignment)
    v=voice(m);ph=lambda t:[k for p in v.phonemize(t) for k in p+[' '] if k not in '-ˌ']
    a=ph(text);post=seed_%4==3;b=ph(POST if post else PRE[seed_%2]);f=(a+b if post else b+a)[:-1]
    r=v.phoneme_ids_to_audio(v.phonemes_to_ids(f),SynthesisConfig(speaker_id=s,length_scale=ls,noise_scale=ns,noise_w_scale=nw),include_alignments=True)
    x=np.asarray(r[0],float);cut=np.cumsum(np.asarray(r[1]));p=int(cut[2*len(a if post else b)]);x=x[:p] if post else x[p:]
    return squeeze(trim(x,VS,.03,.06),.42 if ls>1.05 else .30 if ls>.95 else .22)
def ff(x,af,sr=VS):
    p=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(sr),'-ac','1','-i','-','-af',af,'-ar',str(sr),'-f','f32le','-'],input=x.astype('f4').tobytes(),capture_output=True,check=True)
    return np.frombuffer(p.stdout,'f4').astype(float)
def shift(x,pitch,form,tempo=1.):
    a=2**(form/12);p=2**((pitch-form)/12)
    if abs(pitch)+abs(form)<.05:return x
    af=f'asetrate={int(round(VS*a))},aresample={VS},rubberband=pitch={p:.5f}:tempo={tempo/a:.5f}:formant=preserved:pitchq=quality:window=short:transients=smooth:detector=soft'
    return ff(np.concatenate([x,np.zeros(int(.1*VS))]),af)
def F(kind,f,o=2):return signal.butter(o,np.clip(f,20,VS*.49),kind,fs=VS,output='sos')
def fl(x,kind,f,o=2):return signal.sosfilt(F(kind,f,o),x)
def pk(x,f,g,q=1.):return peak(x,f*SR/VS,g,q)      # peak() raisonne a 44100
def sh(x,f,g,h=True):return shelf(x,f*SR/VS,g,h)
def cp(x,thr=-22,ratio=3.,att=.004,rel=.09,ref=-20):
    x=x*db(ref-20*np.log10(np.sqrt((x[np.abs(x)>1e-4]**2).mean())+1e-9));l=np.sqrt(signal.lfilter([1-np.exp(-1/(.006*VS))],[1,-np.exp(-1/(.006*VS))],x**2)+1e-10)
    from dsp import _comp
    return x*10**(_comp(20*np.log10(l),thr,ratio,1-np.exp(-1/(att*VS)),1-np.exp(-1/(rel*VS)),6.)/20)
def deess(x,g=.5):
    s=fl(x,'highpass',4800,3);e=np.sqrt(fl(s**2,'lowpass',60,1).clip(0)+1e-10);r=np.sqrt(fl(x**2,'lowpass',8,1).clip(0)+1e-10);k=np.clip(1-g*np.clip(e/(r*.55+1e-5)-1,0,1.4)/1.4,.25,1);return x-s*(1-k)
def excite(x,g=.12):
    h=fl(x,'highpass',2600,2);h=fl(np.tanh(h*6)-h*2,'highpass',5200,3);return x+g*h
def whisper(x,seed_=1):
    """double chuchote : enveloppe LPC de la voix excitee par du bruit"""
    r=np.random.default_rng(seed_);N=512;hop=128;w=np.hanning(N);n=len(x);y=np.zeros(n+N);z=r.standard_normal(n+N);xx=np.concatenate([fl(x,'highpass',250,1),np.zeros(N)]);p=18
    from scipy.linalg import solve_toeplitz
    for i in range(0,n,hop):
        f=xx[i:i+N]*w;a=np.correlate(f,f,'full')[N-1:N+p]
        if a[0]<1e-5:continue
        a[0]*=1.0003;c=solve_toeplitz(a[:-1],a[1:]);e=np.sqrt(max(a[0]-c@a[1:],1e-9)/N*2);y[i:i+N]+=signal.lfilter([e],np.r_[1,-c],z[i:i+N]*w)*w*.7
    return y[:n]
_irc={}
def rev_(x,t60,wet,pre=.004,lo=200,hi=5000,echo=()):
    k=(t60,pre,lo,hi,tuple(echo))
    if k not in _irc:
        r=np.random.default_rng(4);n=int(VS*(t60*1.1+pre+.02));t=np.arange(n)/VS;ir=r.standard_normal(n)*np.exp(-6.91*t/t60)*(t>pre);ir=fl(fl(ir,'highpass',lo,1),'lowpass',hi,1);ir/=np.sqrt((ir**2).sum())
        for d,g in echo:
            m=np.zeros(max(n,int(d*VS)+400));m[:len(ir)]=ir;q=np.hanning(9);m[int(d*VS):int(d*VS)+9]+=g*q/np.sqrt((q**2).sum());ir=m;n=len(m)
        _irc[k]=ir
    ir=_irc[k];y=signal.fftconvolve(x,ir);o=np.zeros(len(y));o[:len(x)]=x;return o+wet*y
def soft(x,d):return np.tanh(x*d)/d
def profile(x,p,loud,seed_):
    x=fl(x,'highpass',70,2)
    if p=='intime':
        w=whisper(x,seed_);x=cp(pk(pk(x,190,2,.8),3000,1.5,1),-24,2.6);x=x+w*.16*np.std(x)/(np.std(w)+1e-9);x=deess(sh(excite(x,.10),6500,1.5),.5);return rev_(x,.16,.05,.002,250,6000),-17.
    if p=='froid':
        x=cp(pk(pk(x,3400,2.,1.2),420,-1.5,1),-24,3.2);return rev_(deess(x,.5),.35,.07,.008,300,6000),-16.
    if p=='pa':
        x=cp(x,-26,4.5);x=fl(fl(x,'highpass',330,2),'lowpass',4600,3);x=pk(pk(x,1500,4.,1.1),2900,3,1.4);x=soft(x*4,1.2)/3;return rev_(x,1.5,.20,.05,350,3000,[(.115,.30),(.27,.16)]),-16.
    if p=='brutal':
        x=cp(pk(pk(x,150,2.5,.8),2600,3,1),-26,4.);x=soft(x*(3.2 if loud else 2.2),1.6)/2;x=excite(x,.10);return rev_(x,.4,.08,.006),-15.5 if loud else -16.
    if p=='masque':
        x=cp(x,-25,3.5);b=whisper(x,seed_);d=int(.0011*VS);c=x.copy();c[d:]+=.55*x[:-d];c[3*d:]+=.25*x[:-3*d]
        c=pk(pk(pk(c,520,4.5,2.),1250,3.5,2.5),2400,2.,1.5);c=fl(c,'lowpass',4600,2);c=soft(c*2.4,1.1)/2+b*.10*np.std(c)/(np.std(b)+1e-9)
        t=np.arange(len(c))/VS;c*=1+.05*np.sin(TAU*46.25*t);return rev_(c,.7,.12,.01,200,3500),-16.
    if p=='vieux':
        t=np.arange(len(x))/VS;x=x*(1+.10*np.sin(TAU*5.3*t+1.3*np.sin(TAU*.7*t)));w=whisper(x,seed_);x=cp(pk(pk(x,240,1.5,.9),1900,2,1.),-24,2.8);x=x+w*.10*np.std(x)/(np.std(w)+1e-9);return rev_(excite(x,.08),.3,.06),-16.
    if p=='vif':
        x=cp(pk(pk(x,300,-1.5,.8),3300,2.,1.),-24,3.);return rev_(deess(excite(x,.10),.45),.28,.06),-16.
    if p=='gros':
        x=cp(pk(pk(x,120,3.5,.8),2300,3.5,1.),-25,3.4);x=soft(x*2.2,1.3)/2;return rev_(excite(x,.12),.35,.06),-16.
    if p=='doux':
        w=whisper(x,seed_);x=cp(pk(x,2800,1.5,1),-24,2.6);x=x+w*.09*np.std(x)/(np.std(w)+1e-9);return rev_(deess(excite(x,.10),.5),.45,.09,.008),-16.5
    if p=='sec':
        x=cp(pk(pk(x,250,-2,.8),2800,3.,1.),-25,3.6);return rev_(excite(x,.10),.22,.09,.003,400,7000),-16.
    if p=='garde':
        x=cp(pk(pk(x,170,1.5,.8),2700,3.,1.),-25,3.8);x=soft(x*2.,1.2)/2;return rev_(excite(x,.10),.6,.11,.01,250,5000),-16.
    if p=='radio':
        x=cp(x,-28,5.);x=fl(fl(x,'highpass',380,3),'lowpass',3600,4);x=pk(x,1700,4,1.2);x=soft(x*5,1.4)/3;r=np.random.default_rng(seed_)
        h=fl(fl(r.standard_normal(len(x)+int(.16*VS)),'highpass',700),'lowpass',3200);y=np.zeros(len(h));a=int(.06*VS);y[a:a+len(x)]=x;e=np.ones(len(h));e[:int(.008*VS)]=6;e[-int(.05*VS):]=4;e[-int(.012*VS):]=0
        return y+h*e*.0035,-16.
def finish(x,target):
    x=trim(x,VS,.012,.05,-50);x-=x.mean();w=lambda y:lufs(signal.resample_poly(np.concatenate([y,np.zeros(max(0,int(.42*VS)-len(y)))]),2,1))+(0)
    for _ in range(3):
        x=x*db(np.clip(target-w(x),-30,30));m=np.abs(x);c=db(-1.2)
        if m.max()>c:
            from scipy.ndimage import minimum_filter1d,uniform_filter1d
            g=np.minimum(1,c/np.maximum(m,1e-9));g=uniform_filter1d(minimum_filter1d(g,133),67);x=np.clip(x*g,-c,c)
    return x
def norm(s):
    s=s.lower().replace('œ','oe').replace('417','quatre cent dix-sept');s=unicodedata.normalize('NFD',s).encode('ascii','ignore').decode()
    for a,b in(("312","trois cent douze"),("311","trois cent onze"),("248","deux cent quarante huit"),("161","cent soixante et un"),("140","cent quarante"),("300","trois cents"),("100","cent"),("60","soixante"),("52","cinquante deux"),("40","quarante"),("30","trente"),("28","vingt huit"),("20","vingt"),("19","dix neuf"),("17","dix sept"),("12","douze"),("11","onze"),("vosse","voss"),("vos s","voss s"),("cm","centimetres"),("m.","monsieur"),("clef","cle"),("karel","carrel"),("carel","carrel"),("nourre","nour"),("brac ","brack "),("ylan","ilan"),("elan","ilan"),("milot","milo"),("ouai ","ouais "),("eh ","he "),("hey ","he "),("mathieu","matthieu"),(" mou"," mou")):s=s.replace(a,b)
    s=re.sub(r'\b([0-9])\b',lambda m:['zero','un','deux','trois','quatre','cinq','six','sept','huit','neuf'][int(m[1])],s);return re.sub(r'[^a-z0-9]+',' ',s).split()
def phon(s):
    v=voice('siwis');return re.sub(r'[ˈˌː\-\s.,!?:;]','',''.join(''.join(p) for p in v.phonemize(' '.join(norm(s)))))
def dist(a,b):
    D=np.arange(len(b)+1)
    for i,x in enumerate(a,1):
        p=D.copy();D[0]=i
        for j,y in enumerate(b,1):D[j]=min(p[j]+1,D[j-1]+1,p[j-1]+(x!=y))
    return D[-1]/max(1,len(a))
_w=None
def hear(x):
    global _w
    if _w is None:
        from faster_whisper import WhisperModel;_w=WhisperModel(f'{M}/fw-small',device='cpu',compute_type='int8',cpu_threads=int(os.environ.get('THREADS','2')))
    y=signal.resample_poly(np.concatenate([np.zeros(4000),x,np.zeros(6000)]),320,441).astype('f4');s=list(_w.transcribe(y,language='fr',beam_size=3,condition_on_previous_text=False,without_timestamps=True)[0])
    return ' '.join(q.text.strip() for q in s),float(np.mean([q.avg_logprob for q in s])) if s else -9.
def make(key,who,text,takes=3,prof=None,k0=0,old=None):
    t=FIX_L.get(key,text)
    if key not in FIX_L:
        for a,b in FIX:t=t.replace(a,b)
    c=C[who];best=None;loud=text.count('!')>0;h0=int(hashlib.md5(key.encode()).hexdigest()[:6],16)
    if loud:c=(c[0],c[1],c[2]*.95,min(.75,c[3]+.08),c[4],c[5]+.9,c[6],c[7])
    for k in range(k0,k0+takes):
        x=tts(t,c,h0+k);x=shift(x,c[5],c[6]);y,tg=profile(x,prof or c[7],loud,h0+k);y=finish(y,tg);txt,lpb=hear(y)
        w=dist(norm(text),norm(txt));p=dist(phon(text),phon(txt));r=len(text)/(len(y)/VS);sc=p*1.0+w*.25-lpb*.08+.04*max(0,8-r)+.02*max(0,r-23)
        if best is None or sc<best[0]:best=(sc,y,txt,w,p,k)
        if p==0 and lpb>-.35 and r>6:break
    if old and best[4]>=old['per'] and not(best[4]==old['per'] and len(best[1])/VS<old['dur']*.85):return old
    write('v/'+key,best[1],.3,VS);return dict(key=key,who=who,text=text,heard=best[2],wer=round(float(best[3]),3),per=round(float(best[4]),3),dur=round(len(best[1])/VS,3))
if __name__=='__main__':
    flt=sys.argv[1] if len(sys.argv)>1 else '';rep=os.environ.get('REPORT','/tmp/claude-0/s/695267905587/scratchpad/audio/voices.json');R=json.load(open(rep)) if os.path.exists(rep) else {};tk=int(os.environ.get('TAKES','3'))
    jobs=[]
    for s,ls in STORY['scenes'].items():
        for i,(w,t) in enumerate(ls):
            pf='pa' if w=='carrel' and re.fullmatch(r'd\d+_start',s) else None
            if s=='n2_end' and i==1:w='garde2'
            jobs.append((f'{s}_{i}',w,t,pf))
    for c,ls in STORY['barks'].items():
        for i,t in enumerate(ls):
            for b in([0] if c=='scientist' else [0,1,2]):jobs.append((f'bark_{c}_{i}_{b}','sci' if c=='scientist' else f'b{b}',t,None))
    for k,w,t,pf in jobs:
        if flt and not re.search(flt,k) and flt!=w:continue
        if not os.environ.get('FORCE') and k in R and os.path.exists(f'{OUT}/v/{k}.ogg'):continue
        R[k]=make(k,w,t,tk,pf,int(os.environ.get('K0','0')),R.get(k) if os.environ.get('K0') else None);json.dump(R,open(rep,'w'),ensure_ascii=False,indent=0)
        if R[k]['per']>.12:print(k,w,R[k]['per'],t,'=>',R[k]['heard'],flush=True)
    v=list(R.values());print(len(v),'WER',np.mean([x['wer'] for x in v]),'PER',np.mean([x['per'] for x in v]),'total s',sum(x['dur'] for x in v))
