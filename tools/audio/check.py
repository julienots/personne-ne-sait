"""Controle : niveaux, silences, coutures de boucle, spectrogrammes.  python3 check.py [regex] [--png dossier]"""
import sys,glob,re
from dsp import *
LOOPS=lambda n:(n.startswith('m_') and n!='m_end') or n.startswith('a_') or n in('main_hold','souffle_loop','laser_hum','alarm','drone_hum','tracker_hum','steam_loop','fan_loop','washer_loop','heartbeat','eye_beam','charge_loop','boost_loop','glide_loop','dive_loop','wind_loop','jeep_idle','jeep_drive','helico_loop','siren_far','relay_hum','fire_loop','waterfall_loop','crowd_yard')
def seam(x,sr):
    """rapport entre le saut a la couture et les sauts usuels, en domaine HF"""
    k=int(.02*sr);j=np.concatenate([x[-k:],x[:k]]);hh=signal.butter(2,2000,'highpass',fs=sr,output='sos')
    a=np.abs(signal.sosfiltfilt(hh,j,axis=0))[k-40:k+40].max();loc=np.concatenate([x[-sr//2:],x[:sr//2]]);b=np.percentile(np.abs(signal.sosfiltfilt(hh,loc,axis=0)),99.5)+1e-5
    d1=np.abs(x[0]-x[-1]).max();dn=np.percentile(np.abs(np.diff(loc,axis=0)),99.8)+1e-5;return a/b,d1/dn
def main():
    rx=sys.argv[1] if len(sys.argv)>1 else '.';png=sys.argv[sys.argv.index('--png')+1] if '--png' in sys.argv else None
    for p in sorted(glob.glob(OUT+'/**/*.ogg',recursive=True)):
        n=os.path.relpath(p,OUT)[:-4]
        if not re.search(rx,n):continue
        x,sr=sf.read(p,always_2d=True);m=np.abs(x).max(1);pkk=20*np.log10(m.max()+1e-9);lu=lufs(signal.resample_poly(x,2,1) if sr==22050 else x)
        th=m.max()*.003;i=np.where(m>th)[0];hd,tl=i[0]/sr*1000,(len(m)-i[-1])/sr*1000;dc=np.abs(x.mean(0)).max()
        X=(np.abs(rfft(x.mean(1)))**2);f=np.fft.rfftfreq(len(x),1/sr);tot=X.sum()+1e-12;bd=[10*np.log10(X[(f>=a)&(f<b)].sum()/tot+1e-9) for a,b in((20,80),(80,250),(250,800),(800,2500),(2500,7000),(7000,16000))]
        s=''
        if LOOPS(n):a,b=seam(x,sr);s=f' couture {a:.2f}/{b:.2f}'
        w='' if x.shape[1]==1 else f' larg {np.std(x[:,0]-x[:,1])/(np.std(x[:,0]+x[:,1])+1e-9):.2f}'
        fl=''.join([' !PEAK' if pkk>-.5 else '',' !DC' if dc>.004 else '',' !HEAD' if hd>60 and not LOOPS(n) else '',' !SEAM' if s and max(a,b)>1.6 else ''])
        print(f"{n:22s} {len(x)/sr:6.2f}s pk{pkk:6.1f} LU{lu:6.1f} "+' '.join(f'{q:4.0f}' for q in bd)+f' t{hd:.0f}/{tl:.0f}{w}{s} {os.path.getsize(p)//1024}k{fl}')
        if png:
            import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
            fig,ax=plt.subplots(2,1,figsize=(15,7),height_ratios=[4,1]);y=x.mean(1);N=8192 if len(y)>sr*10 else 1024
            q,t,S=signal.spectrogram(y,sr,nperseg=N,noverlap=N//2,window='hann');ax[0].pcolormesh(t[::max(1,len(t)//1800)],q[1:],10*np.log10(S[1:,::max(1,len(t)//1800)]+1e-12),vmin=-105,vmax=-35,cmap='magma');ax[0].set_yscale('log');ax[0].set_ylim(30,16000);ax[0].set_title(n)
            h=max(1,len(y)//3000);z=y[:len(y)//h*h].reshape(-1,h);ax[1].fill_between(np.arange(len(z))*h/sr,z.min(1),z.max(1),lw=0);ax[1].set_xlim(0,len(y)/sr);ax[1].set_ylim(-1,1);plt.tight_layout();os.makedirs(png,exist_ok=True);fig.savefig(png+'/'+n.replace('/','_')+'.png',dpi=65);plt.close(fig)
if __name__=='__main__':main()
