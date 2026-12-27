import sys
from PIL import Image
S='/tmp/claude-0/s/695267905587/scratchpad/';n=sys.argv[1].split(',');c=int(sys.argv[2]) if len(sys.argv)>2 else 2
I=[Image.open(S+x+'.png').convert('RGB') for x in n];w,h=I[0].size;r=-(-len(I)//c);W=Image.new('RGB',(w*c,h*r))
for i,x in enumerate(I): W.paste(x.resize((w,h)),((i%c)*w,(i//c)*h))
W.save(S+'m.png')
