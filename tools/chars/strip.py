"""strip.py <clip,clip,..> [frames] [id] [views side,front,34]  : film strips (root motion applied) -> scratch/strip.png"""
import sys,json,os
import sheet
H=os.path.dirname(os.path.abspath(__file__));J=json.load(open(H+'/../../game/assets/chars/anims.json'))
def shots(c,n=8,id='ilan',views=(90,20),dist=4.4,**k):
    j=J[c];rc=j.get('root_curve');S=[]
    for y in views:
        for q in range(n):
            f=q/(n if j['loop'] else n-1);o=dict(id=id,clip=c,f=f,yaw=y,pitch=6,ty=.95,dist=dist)
            if rc:
                i=min(len(rc['x'])-1,int(round(f*(len(rc['x'])-1))));o['pos']=[rc['x'][i],rc['y'][i],rc['z'][i]];o['ry']=rc['yaw'][i];m=j['root_motion'];o['tz']=m[2]/2;o['tx']=m[0]/2;o['ty']=.95+m[1]/2
            if 'wall_z' in j:o['wall']=j['wall_z']+.01
            if 'ledge' in j:o['box']=j['ledge']
            if 'wall_x' in j:o['wallx']=j['wall_x']
            o.update(k);S.append(o)
    return S
if __name__=='__main__':
    cl=sys.argv[1].split(',');n=int(sys.argv[2]) if len(sys.argv)>2 else 8;i=sys.argv[3] if len(sys.argv)>3 else 'ilan';v=[float(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else (90,20)
    S=[];
    for c in cl:S+=shots(c,n,i,v)
    w=int(1560/n);sheet.shoot(dict(cols=n,w=w,h=int(w*1.15),grid=1,shots=S),'strip')
