import sys; sys.path.insert(0,'.')
import levels,time
from PIL import Image
S='/tmp/claude-0/s/695267905587/scratchpad/plans/'
import os; os.makedirs(S,exist_ok=True)
for n in (sys.argv[1:] or levels.L):
    t=time.time(); s=levels.L[n]().compile(); s.plan(S+n+'.png'); p=s.props_arrays()
    print(n,'struct',len(s.struct[0])//3,'props',len(p[0])//3,'lm',round(s.lmsize,1),'t',round(time.time()-t,1))
