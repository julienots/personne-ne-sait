"""Ecrit audio.json et CREDITS.txt a partir des fichiers presents."""
import json,glob,os,re
import soundfile as sf
from dsp import OUT
from check import LOOPS
STORY=json.load(open(os.path.join(os.path.dirname(OUT),'../data/story.json')))
G=[(r'^m_',.55),(r'^s_',.8),(r'^a_',.5),(r'^step_soft',.35),(r'^step_boot',.6),(r'^step_',.5),(r'^ui_tick',.4),(r'^ui_',.55),(r'^(frappe|wall_break|eye_blast)',1.),(r'^punch_swing',.55),(r'^(punch|glass|crate|metal|body|door_metal|crowd|riot)',.85),(r'^(alarm|laser_alarm|whistle)',.5),(r'^(laser_hum|camera_servo|drone_hum|fan_loop|washer_loop|steam_loop|tracker_hum|main_hold|souffle_loop|radio_click|paper)',.45),(r'^(heartbeat|eye_beam)',.7)]
d={}
for p in sorted(glob.glob(OUT+'/*.ogg')):
    n=os.path.basename(p)[:-4];m=re.fullmatch(r'(.+)_(\d)',n);b=m[1] if m else n;i=sf.info(p);f=n+'.ogg';du=round(i.frames/i.samplerate,4)
    e=d.setdefault(b,dict(file=f,loop=LOOPS(n),gain=next((g for r,g in G if re.search(r,b)),.7),dur=du))
    if m:e.setdefault('variants',[]).append(f);e['dur']=max(e['dur'],du)
v={}
want=[f'{s}_{i}' for s,l in STORY['scenes'].items() for i in range(len(l))]+[f'bark_{c}_{i}_{b}' for c,l in STORY['barks'].items() for i in range(len(l)) for b in range(1 if c=='scientist' else 3)]
for k in want:
    p=f'{OUT}/v/{k}.ogg'
    if os.path.exists(p):i=sf.info(p);v[k]=dict(file=f'v/{k}.ogg',dur=round(i.frames/i.samplerate,3))
    else:print('MANQUE',k)
d['voices']=v;json.dump(d,open(OUT+'/audio.json','w'),ensure_ascii=False,separators=(',',':'))
open(OUT+'/CREDITS.txt','w').write('''PERSONNE NE SAIT - credits audio (Super Essence Studio)

MUSIQUES, AMBIANCES, BRUITAGES
Compositions et synthese originales, generees par calcul (tools/audio), sans echantillon externe.
Les foules et les grognements sont fabriques a partir des voix de synthese ci-dessous.

VOIX DE SYNTHESE (modeles Piper, https://huggingface.co/rhasspy/piper-voices), traitees et modifiees :
- fr_FR-siwis-medium : corpus SIWIS French Speech Synthesis Database, Universite d'Edimbourg / Idiap,
  https://datashare.is.ed.ac.uk/handle/10283/2353 - licence CC BY 4.0. Modele affine a partir du modele
  Hi-Fi TTS (lectrice 92, Cori Samuel), https://www.openslr.org/109/ - licence CC BY 4.0.
- fr_FR-mls-medium : corpus Multilingual LibriSpeech (MLS), francais,
  https://www.openslr.org/94/ - licence CC BY 4.0.
Licence : https://creativecommons.org/licenses/by/4.0/deed.fr
Modifications : hauteur, timbre, egalisation, compression, reverberation, effets radio, masque et haut-parleur.
''')
s=sum(os.path.getsize(q) for q in glob.glob(OUT+'/**/*',recursive=True) if os.path.isfile(q));print(len(d)-1,'sons',len(v),'/',len(want),'voix',round(s/1e6,2),'Mo')
