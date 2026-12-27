import numpy as np
from PIL import Image,ImageDraw,ImageFilter
S='/tmp/claude-0/s/695267905587/scratchpad/pt/';R='/home/user/personne-ne-sait/'
import glob,os
for f in glob.glob(S+'*.png'):
    k=os.path.basename(f)[:-4]
    if k.startswith('icon'):continue
    Image.open(f).convert('RGB').crop((36,4,436,404)).resize((256,256),Image.LANCZOS).save(R+f'game/assets/ui/p_{k}.webp',quality=86,method=6)
B=np.asarray(Image.open(S+'iconB.png').convert('RGB')).astype(float)/255;W=np.asarray(Image.open(S+'iconW.png').convert('RGB')).astype(float)/255
a=np.clip(1-(W-B).mean(2)/max(1e-3,(W-B).max()),0,1);rgb=np.where(a[...,None]>.02,B/np.maximum(a[...,None],.02),0)
fg=Image.fromarray((np.dstack([np.clip(rgb,0,1),a])*255).astype('uint8'),'RGBA')
N=1024
def back(n):
    y,x=np.mgrid[0:n,0:n]/n; d=np.hypot(x-.5,y-.42); g=np.clip(1-d/.75,0,1)[...,None]
    c=np.array([13,35,38])*(1-g)+np.array([47,110,104])*g; im=Image.fromarray(c.astype('uint8'),'RGB').convert('RGBA')
    dr=ImageDraw.Draw(im); dr.ellipse([n*.2,n*.13,n*.8,n*.73],fill=(240,138,60,255)); return im
bg=back(N*2).resize((N,N),Image.LANCZOS)
# adaptative : 108 dp, zone sûre centrale 72 dp
f=Image.new('RGBA',(N,N)); s=int(N*.74); f.alpha_composite(fg.resize((s,s),Image.LANCZOS),((N-s)//2,N-s-int(N*.06)))
# prolonge le buste jusqu'en bas
arr=np.asarray(f).copy(); y=N-int(N*.06)-2; arr[y:]=arr[y][None]; f=Image.fromarray(arr,'RGBA')
full=bg.copy(); full.alpha_composite(f)
m=Image.new('L',(N*2,N*2),0); ImageDraw.Draw(m).ellipse([0,0,N*2-1,N*2-1],fill=255)
crop=full.crop((int(N*.16),int(N*.16),int(N*.84),int(N*.84))).resize((N,N),Image.LANCZOS); leg=crop.copy(); leg.putalpha(m.resize((N,N),Image.LANCZOS))
for d,q in(('mdpi',1),('hdpi',1.5),('xhdpi',2),('xxhdpi',3),('xxxhdpi',4)):
    o=R+f'android/res/mipmap-{d}/';os.makedirs(o,exist_ok=True); leg.resize((int(48*q),)*2,Image.LANCZOS).save(o+'ic_launcher.png'); bg.convert('RGB').resize((int(108*q),)*2,Image.LANCZOS).save(o+'ic_bg.png'); f.resize((int(108*q),)*2,Image.LANCZOS).save(o+'ic_fg.png')
os.makedirs(R+'android/res/mipmap-anydpi-v26',exist_ok=True)
open(R+'android/res/mipmap-anydpi-v26/ic_launcher.xml','w').write('<?xml version="1.0" encoding="utf-8"?>\n<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android"><background android:drawable="@mipmap/ic_bg"/><foreground android:drawable="@mipmap/ic_fg"/></adaptive-icon>\n')
crop.convert('RGB').resize((512,512),Image.LANCZOS).save(R+'android/icone-512.png')
P=['ilan','carrel','brack','voss','basile','nour','milo','louis','soline','emeri','garde'];w=Image.new('RGB',(4*256,3*256))
for i,k in enumerate(P):w.paste(Image.open(R+f'game/assets/ui/p_{k}.webp'),((i%4)*256,i//4*256))
w.paste(leg.convert('RGB').resize((256,256)),(768,512));w.save(S+'../m.png')
