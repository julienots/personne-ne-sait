import sys;from PIL import Image;S='/tmp/claude-0/s/695267905587/scratchpad/';o=sys.argv[1];n=int(sys.argv[2]);c=int(sys.argv[3]) if len(sys.argv)>3 else 2
I=[Image.open(f'{S}{o}_{i}.png').convert('RGB') for i in range(n)];w,h=I[0].size;W=Image.new('RGB',(w*c,h*((n+c-1)//c)))
for i,x in enumerate(I):W.paste(x,(i%c*w,i//c*h))
W.save(S+'m.png')
