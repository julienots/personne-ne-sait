#!/bin/bash
# planche.sh n1 n2 n3 n4 -> m.jpg (2 colonnes)
cd ${SORTIE:-/tmp/claude-0/s/695267905587/scratchpad/vallee}; python3 -c "
import sys
from PIL import Image
a=[Image.open(f+'.jpg') for f in sys.argv[1:]];w,h=a[0].size;o=Image.new('RGB',(2*w,((len(a)+1)//2)*h))
for i,q in enumerate(a):o.paste(q,((i%2)*w,(i//2)*h))
o.save('m.jpg',quality=88)" "$@"
