import sys; sys.path.insert(0,'.')
import bpy,numpy as np,math,bl,props
s=bl.reset(); m=bl.mat(2); W=11
A=[];N=[];C=[]
for i,n in enumerate(props.REG):
    d,_,_=props.make(n); a=math.radians(-20); R=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]])
    A.append(d[0]@R.T+[(i%W)*3.4,-(i//W)*3.6,0]);N.append(d[1]@R.T);C.append(d[2])
bl.mesh('p',np.concatenate(A),np.concatenate(N),np.concatenate(C),m=m)
bl.mesh('f',np.array([[-9,-40,0],[50,-40,0],[50,9,0],[-9,-40,0],[50,9,0],[-9,9,0]],float),np.tile([0,0,1.],(6,1)),np.tile([.12,.2,.2,0],(6,1)),m=m)
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.5,.6,1); w.node_tree.nodes['Background'].inputs[1].default_value=.5
bl.light('SUN',(0,0,9),3.2,(1,.82,.6),.1,rot=(math.radians(40),math.radians(-28),0))
bl.cam((17,-44,38),(17,-9.6,0),ortho=39); bl.render(sys.argv[1],1800,1050,20)
