"""Matiere vocale (foules, grognements) tiree des voix Piper MLS (CC-BY 4.0) -> scratch/walla/*.wav"""
import sys
from voices import *
W=os.environ.get('WALLA','/tmp/claude-0/s/695267905587/scratchpad/audio/walla');os.makedirs(W,exist_ok=True)
SP=[6,27,84,105,108,116,123,40,87,64,93,71,90,97,104]
TX=["Alors moi je lui ai dit que ça ne se passerait pas comme ça, tu comprends, et il est parti sans répondre.","On mange quoi ce midi, encore la même soupe que mardi, avec les mêmes patates et le même pain dur.","Il paraît que le nouveau du bloc C a perdu toutes ses cigarettes aux cartes, en une seule soirée.","Moi je te dis que dans deux ans je suis dehors, et là tu me verras plus jamais traîner par ici.","Passe-moi le sel, non, pas celui-là, l'autre, voilà, merci, et arrête de regarder dans mon assiette."]
SH=["Ouais ! Allez !","Debout ! Debout !","Vas-y ! Cogne !","Ouvrez les portes !","Allez ! Allez !","Hé ! Par ici !","Oh ! Non !","Dehors ! Dehors !"]
GR=dict(han=["Han !","Hein !"],ah=["Ah !","Aah !"],ouh=["Ouh !","Ough !"],aie=["Aïe !","Argh !"])
if __name__=='__main__':
    k=0
    for i,s in enumerate(SP):
        for j in(0,1,2):
            t=TX[(i+j*2)%len(TX)];x=tts(t+' '+TX[(i+j*2+1)%len(TX)],('mls',s,1.,.5,.45),k);sf.write(f'{W}/m{k}.wav',x/np.abs(x).max()*.8,VS);k+=1
    k=0
    for i,s in enumerate(SP):
        for j in(0,1,2):
            x=tts(SH[(i*3+j)%len(SH)],('mls',s,.95,.6,.45),k);x=shift(x,3.5,.8);sf.write(f'{W}/s{k}.wav',x/np.abs(x).max()*.8,VS);k+=1
    for g,l in GR.items():
        for i,s in enumerate((84,108,27,6,93)):
            for j,t in enumerate(l):x=tts(t,('mls',s,1.,.5,.4),i+2*j);sf.write(f'{W}/{g}_{s}_{j}.wav',x/np.abs(x).max()*.8,VS)
