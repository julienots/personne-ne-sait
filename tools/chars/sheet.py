"""sheet.py turn <id,..>  |  face <id,..>  | clip <id> <clip,..> [n] | top <id,..>   -> png in the scratch folder"""
import sys,json,subprocess,os
SC=os.environ.get('CHARS_SCRATCH','/tmp/claude-0/s/695267905587/scratchpad')+'/chars/';H=os.path.dirname(os.path.abspath(__file__))
def shoot(spec,name):
    json.dump(spec,open(SC+name+'.json','w'));r=subprocess.run(['node',H+'/shoot.js',SC+name+'.json',SC+name+'.png'],capture_output=True,text=True);print((r.stdout+r.stderr)[-600:].strip() or 'ok',SC+name+'.png')
if __name__=='__main__':
    k,ids=sys.argv[1],sys.argv[2].split(',')
    J=json.load(open(H+'/../../game/assets/chars/chars.json'))
    if k=='turn':shoot(dict(cols=4,w=380,h=480,shots=[dict(id=i,yaw=y,ty=J[i]['height']*.5,dist=J[i]['height']*2.15,**({'clip':sys.argv[3],'t':float(sys.argv[4]) if len(sys.argv)>4 else 0} if len(sys.argv)>3 else {})) for i in ids for y in(0,40,90,180)]),'turn_'+ids[0])
    if k=='face':shoot(dict(cols=4,w=400,h=440,shots=[dict(id=i,yaw=y,ty=J[i]['eyeHeight']-.01,dist=1.15,fov=22,**({'clip':sys.argv[3]} if len(sys.argv)>3 else {})) for i in ids for y in((0,35,90,180) if len(ids)<3 else (0,38))]),'face_'+ids[0])
    if k=='top':shoot(dict(cols=len(ids),w=240,h=280,shots=[dict(id=i,yaw=25,pitch=42,ty=.9,dist=7.5,fov=20,clip=sys.argv[3] if len(sys.argv)>3 else None) for i in ids]),'top')
    if k=='clip':
        cl=sys.argv[3].split(',');n=int(sys.argv[4]) if len(sys.argv)>4 else 6;yaw=float(sys.argv[5]) if len(sys.argv)>5 else 40
        ex=lambda c:dict(bar=2.45,ty=1.75,dist=5.2) if c in('pullup','pullup_hang','muscleup') else dict(table=[0,.745,.68],extra=[dict(id=ids[-1],clip={'arm_win':'arm_lose','arm_lose':'arm_win'}.get(c,c)+('_louis' if ids[-1]=='louis' else ''),f=.5,pos=[0,0,1.36],ry=180)],tz=.68,ty=1.0,dist=3.4) if c.startswith('arm_') else dict(extra=[dict(id=ids[-1],clip='choke_victim',pos=[0,0,.55])]) if c=='choke_attacker' else {}
        def sh(c,q):
            o=dict(id=ids[0],clip=c,f=q/(n-1),yaw=yaw,pitch=12,ty=.95,dist=4.7);e=ex(c);o.update(e)
            if c=='choke_attacker':o['extra'][0]['f']=q/(n-1)
            return o
        shoot(dict(cols=n,w=int(1500/n),h=int(1500/n*1.1),grid=1,shots=[sh(c,q) for c in cl for q in range(n)]),'clip')
