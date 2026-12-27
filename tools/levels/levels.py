from lib import *
def pol(r,a,cx=0,cy=0): return cx+r*math.cos(math.radians(a)),cy+r*math.sin(math.radians(a))
CELL=dict(low='#2f5c5b',high='#8fa79b',line='#c8672e',fc='#62787a')
L={}
def lev(f): L[f.__name__]=f; return f

@lev
def hub():
    s=Level('hub','La rotonde',amb=(.34,.4,.42),music='m_day',amb_s='a_rotunda',day=1)
    s.room(circ(0,0,13),CHECK,'#a3aa98','#c8672e','#d9d3bd','#2f5c5b',PEEL,'La rotonde')
    s.solid(circ(0,0,2.1))
    # cellules au nord
    for i,a in enumerate((128,109,71,52)):
        s.room(arc(0,0,13.6,17.6,a-8,a+8),CONC,'#6d7f7a','#2f5c5b','#a9b8a8','#c8672e',PEEL,'Cellule '+str(414+i))
        x,y=pol(13.3,a); s.door('c%d'%i,x,y,a-90,2.2,'open' if i==1 else 'shut','grille',t=1.0)
        bx,by=pol(16.6,a+3.2); s.put('lit',bx,by,a-90); x2,y2=pol(16.7,a-5.4); s.put('wc',x2,y2,a-90); x3,y3=pol(15.2,a-6); s.put('lavabo',x3,y3,a-180) if i!=1 else s.put('bureau',x3,y3,a-180)
        x,y=pol(15.2,a); s.light(x,y,2.4,45,'#ffdcae',.3)
    x,y=pol(15.5,109+1.5); s.E('bed',*pol(15.4,111),r=1.1)
    s.room(arc(0,0,13.6,18.4,81,99),CONC,'#5d706c','#1d3b3d','#7f9a92','#e0a93a',PEEL,'Poste de garde'); s.door('poste',0,13.3,0,2.0,'shut'); s.put('console',0,16.9,0); s.put('casier',-1.9,17,0); s.light(0,15.6,2.4,60,'#d8fff0',.3)
    # cour a l'est
    s.room(rr(14.4,-9.5,31,9.5,2.5),CONC,'#b6a98a','#7f908a','#b9b7a2','#c8672e',BRICK,'La cour'); s.gap(13.7,0,90,3.2,1.6)
    s.decal(circ(22.6,0,3.2).difference(circ(22.6,0,3.05)),'#f4e8d0');s.decal(rr(16,-6.6,29.4,6.6,.1).difference(rr(16.12,-6.48,29.28,6.48,.1)),'#f4e8d0');s.decal(box(22.55,-6.5,22.65,6.5),'#f4e8d0')
    s.put('arbre',18.2,6.6); s.put('barre_traction',24.6,7.6,0); s.E('pullup',24.6,7.2,r=1.5); s.put('barres_dips',28.4,6.4,90); s.put('banc_muscu',28.2,2.4,20); s.put('panier',30.1,-1.2,-90); s.put('gradin',21.5,8.3,0) ; s.put('banc',18.4,-7.9,180); s.put('banc',24.6,-8.2,180); s.put('poubelle',21.5,-8.4)
    # cantine ouest
    for x,y,k in((-8.6,3.6,'table_plateaux'),(-9.6,-.6,'table_ronde'),(-6.4,-3.8,'table_plateaux'),(-5.4,.3+6.2,'table_ronde')): s.put(k,x,y,20)
    s.put('plan_prep',-11.3,6.2,58) ; s.put('distributeur',-12.1,1.6,86); s.put('poubelle',-11.9,-2.6)
    s.put('table_ronde',-4.6,-8.2,45); s.E('armwrestle',-5.7,-9.2,r=1.6)
    # bibliothèque nord-est
    s.put('rayon',10.4,6.2,-60); s.put('rayon',8.6,8.4,-44); s.put('fauteuil',7.4,5.4,-40,foot=False); s.put('pile_dossiers',9.2,4.9,20)
    s.decal(circ(7.6,5.8,2.1),'#8a4a2c',CLOTH); s.decal(circ(7.6,5.8,1.95).difference(circ(7.6,5.8,1.7)),'#e8dcc0',CLOTH)
    # atelier sud-est
    s.put('bureau',8.7,-7.4,-130); s.put('etagere',10.9,-4.2,-112); s.put('generateur',5.6,-10.2,-152); s.put('caisse',10.2,-6.3,30); s.E('atelier',7.4,-7.0,r=1.6)
    s.decal(ring(0,0,2.9,3.3),'#c8672e');s.decal(ring(0,0,11.2,11.34),'#2f5c5b')
    for a in range(0,360,45): s.decal(affinity.rotate(box(3.6,-.05,10.8,.05),a+22.5,origin=(0,0)),'#2f5c5b')
    s.onwall('horloge',*pol(12.9,90+27.5)); s.onwall('fusibles',10.8,-7.2);s.onwall('extincteur',-12.4,-4);s.onwall('extincteur',*pol(12.9,63))
    s.light(0,0,7.5,1500,'#ffe9c4',6,'AREA'); s.light(0,0,30,4.2,'#ffdca6',.02,'SUN',rx=32,ry=-26)
    for a in(20,160,200,340,250,290): x,y=pol(9.5,a); s.hang(x,y,70,'#ffc98a')
    s.E('spawn',*pol(11.6,109),a=-90)
    N=lambda k,x,y,a,an,**kw: s.E('npc',x,y,char=k,a=a,anim=an,**kw)
    N('basile',7.4,5.1,-130,'sit_idle',id='basile',seat=.5,pr=2.2); N('nour',7.7,-6.2,140,'idle',id='nour'); N('milo',17.2,5.2,-80,'idle',id='milo'); N('louis',-4.6+.75,-8.2+.72,-135,'sit_idle',id='louis',seat=.45,pr=2.6)
    N('detenu_a',-8.6+.72,3.6-.74,150,'sit_talk',seat=.45);N('detenu_b',-8.6-.74,3.6+.7,-30,'sit_idle',seat=.45);N('detenu_c',26.4,-4.6,170,'idle_talk');N('detenu_a',25.2,-4.9,10,'idle_fold');N('detenu_b',19,-7.55,90,'sit_idle',seat=.45);N('detenu_c',-6.4+.98,-3.8+.3,190,'eat',seat=.45)
    s.guard([pol(5.2,a) for a in range(0,360,30)],wait=.2,loop=1,day=1); s.guard([(16.4,-5),(29,-5.4)],day=1); s.guard([(3.2,12.2)],day=1,look=-100); s.guard([(29.4,5)],day=1,look=-160)
    return s

@lev
def n1():
    s=Level('n1','Extinction des feux',music='night',amb_s='a_cells')
    s.room(arc(0,0,14,17.6,8,172),CONC,'#5a7072',CELL['low'],CELL['high'],name='Aile des cellules')
    cells=[163,150,137.5,126,113.5,101,88,76,34,21]
    for i,a in enumerate(cells):
        s.room(arc(0,0,18.1,22,a-5.3,a+5.3),CONC,'#546864','#2f5c5b','#9aa99a','#c8672e',PEEL)
        x,y=pol(17.85,a)
        if i in(3,): s.door('u',x,y,a-90,1.5)          # réserve
        elif i==4: s.door('v',x,y,a-90,1.5)
        else: s.door('c%d'%i,x,y,a-90,2.0,'bend' if i==1 else ('open' if i in(6,9) else 'shut'),'grille')
        if i not in(3,4):
            s.put('lit',*pol(20.9,a+2.2),a-90); s.put('wc',*pol(21.2,a-3.8),a-90)
            if i%2: s.put('lavabo',*pol(19.4,a-4.6),a-180)
            if i in(0,2,5,7): s.E('npc',*pol(19.4,a+1),char='detenu_'+'abc'[i%3],a=a+180,anim='idle_fold' if i%2 else 'idle')
    # réserve et passage fissuré
    s.put('etagere',*pol(21.2,126),126-90); s.put('baril',*pol(19,122.5)); s.put('etagere',*pol(21.2,113),113-90); s.put('caisse',*pol(19.2,109.8),20)
    x,y=pol(20,119.75); s.door('fissure',x,y,119.75,2.0,'weak','mur',t=.9)
    s.door('g1',*pol(15.8,119.5),119.5,3.4,'shut','grille',t=.5)
    s.door('g2',*pol(15.8,44),44,3.4,'badge','grille',t=.5)
    # poste de contrôle
    cx,cy=pol(22.4,59); s.room(circ(cx,cy,4.1),TILE,'#6d837c','#1d3b3d','#7f9a92','#e0a93a',PEEL,'Poste de contrôle'); s.door('pc',*pol(18.0,59),-31,1.6,t=1.1)
    s.put('console',*pol(25.2,59),-31); s.put('casier',*pol(24.6,66.5),-10);s.put('classeur',*pol(24.4,51),-60); s.put('bureau',*pol(21.6,66),50)
    s.E('switch',*pol(24.2,59),id='reg',kind='zone',r=1.4,label='Lire le registre',scene='n1_end',goal=1); s.E('item',*pol(22.6,52.5),id='badge',kind='badge')
    for a,k in((168,'casier'),(143.6,'casier'),(107,'casier'),(82,'casier'),(50,'casier')): s.E('hide',*pol(17.15,a),a=a-90,kind=k)
    for a in(160,131.5,95,70,38,16): s.lamp(*pol(17.6,a),62)
    for a in(145,107): s.lamp(*pol(17.6,a),24,'#58f5c6')
    s.light(*pol(20,150),2.3,22,'#8fd8c8',.3); s.light(*pol(20,126),2.3,34);s.light(*pol(20,113.5),2.3,26,'#8fd8c8'); s.hang(cx,cy,110)
    s.light(*pol(20,88),2.3,16,'#8fd8c8');s.light(*pol(20,21),2.3,16,'#8fd8c8')
    for a in(154,111,57): s.onwall('hublot',*pol(14.1,a))
    s.onwall('extincteur',*pol(17.6,132.5));s.onwall('alarme',*pol(17.6,92))
    for a in(130,60): s.decal(arc(0,0,14.6,14.75,a-30,a+34),'#c8672e')
    s.E('spawn',*pol(19.6,151),a=-60); s.E('shard',*pol(19,130.0)); s.E('shard',*pol(20.6,86)); s.E('shard',*pol(19.2,18.5))
    s.guard([pol(15.9,a) for a in(166,155,144,133,124.5)],wait=2.5); s.guard([pol(15.7,a) for a in(114,104,94,84,72)],wait=2.5,id='temoin'); s.guard([(cx-1.2,cy-.4),(cx+1.4,cy-1.4)],wait=4); s.guard([pol(15.8,a) for a in(38,28,18)],wait=3)
    s.E('camera',*pol(17.5,79),a=79-90-150,sweep=50)
    s.E('trig',*pol(20,126),r=1.8,scene='n1_mur'); s.E('check',*pol(15.8,110),r=2); s.E('check',cx,cy,r=3); s.E('exit',*pol(15.8,11),kind='trappe',need='reg')
    s.E('obj',*pol(15.0,100),kind='caisse_dyn');s.E('obj',*pol(14.9,30),kind='baril_dyn')
    s.E('trig',*pol(20,113.5),r=2.2,tuto='temoin')
    return s

@lev
def n2():
    s=Level('n2','Linge sale',music='night',amb_s='a_laundry')
    W=dict(floor=TILE,fc='#7d948c',low='#4d8480',high='#c9cfbd',line='#c8672e',wl=WTILE)
    s.room(rr(-4,0,7,7,1.2),name='Réserve',**W); s.room(rr(-12.5,8,12.5,21,2.4),name='Lavage',**W); s.door('d1',2,7.5,0,1.8)
    s.room(rr(-18,11.5,-13.3,17.5,1.2),CONC,'#5d706c','#1d3b3d','#7f9a92','#e0a93a',PEEL); s.door('cage',-12.9,14.5,90,3.2,'shut','grille',t=1.2)
    s.room(rr(1,22,16.5,34,2.4),name='Séchage',**{**W,'low':'#c8672e','line':'#2f5c5b'}); s.door('d2',8,21.5,0,1.8,'lever')
    s.room(circ(-5,28,4.4),CONC,'#6d6a58','#1d3b3d','#a9a88a','#e0a93a',PEEL,'Bureau'); s.door('d3',.2,28,90,1.6,t=2.6)
    s.room(circ(9,38.2,3.2),PLATE,'#5d706c','#1d3b3d','#7f9a92','#58f5c6',PEEL); s.door('d4',9,34.6,0,1.8,'badge',t=1.8)
    s.row('lave_linge',-10,20.4,4,20.4,12); s.row('lave_linge',-8.6,14.9,-3.8,14.9,5); s.row('lave_linge',-8.6,13.9,-3.8,13.9,5,180); s.row('lave_linge',2.8,14.9,7.6,14.9,5); s.row('lave_linge',2.8,13.9,7.6,13.9,5,180)
    s.put('table_pliage',-.4,10.2);s.put('chariot',10.8,18.8,30); s.put('etagere',-3.2,5.9,0) if 0 else s.put('etagere',-2.4,6.2,0); s.put('etagere',5.4,6.2,0);s.put('baril_bleu',6.2,1.1);s.put('baril_bleu',5.5,.9);s.put('sac',-3.1,1.1)
    s.row('sechoir',4.2,33.1,7.0,33.1,2,0);s.row('sechoir',12.4,33.1,15.0,33.1,2,0);s.put('table_pliage',14.9,27.5,90);s.put('table_pliage',3.4,24.4,90); s.put('caisse',15.6,23.2,10)
    s.put('bureau',-6.6,30.2,30); s.put('casier',-4.6,31.8,0); s.put('classeur',-8.3,28.2,85); s.put('caisse',-16.8,16.3);s.put('etagere',-15.6,17.0,0)
    for x0,x1,y,k in((-11,-1,17.6,4),(1.5,11,17.6,4),(4.5,14,30.4,4),(3.5,13,26.2,4)): s.E('sheets',(x0+x1)/2,y,x0=x0,x1=x1,n=k)
    for x in(-9,-3,3,9): s.tube(x,11.4,0,58);
    for x in(-6,5): s.tube(x,18.6,0,46)
    for x,y in((5,25),(12,25),(9,30.5)): s.tube(x,y,0,60,'#ffd6a0')
    s.hang(-5,28,100); s.hang(1.5,3.4,90); s.light(-15.6,14.5,2.4,36,'#ffb066'); s.light(9,38,2.4,60,'#8fffe0',.3)
    s.onwall('fusibles',11,20.9);s.onwall('horloge',-6.5,20.9);s.onwall('extincteur',2.6,33.9)
    s.E('spawn',1.5,2.2,a=90); s.E('hide',-6.2,20.3,a=0,kind='chariot_dyn') if 0 else None
    for x,y,a in((-11.4,9.4,100),(11.5,9.6,-100),(-2.4,30.4,-40),(2.2,31.2,80)): s.E('hide',x,y,a=a,kind='casier')
    s.E('switch',-16.2,14.5,id='lev1',kind='levier',a=90,opens=['d2'],remote=1); s.E('item',-7.6,26.0,id='badge',kind='badge'); s.E('item',-11.6,19.0,id='photos',kind='photos')
    s.E('shard',-15.4,12.6);s.E('shard',15.4,31.4);s.E('shard',-6.4,4+13.0-1.2)
    s.guard([(-11,12.2),(-1,12.2),(-1,16.4),(-11,16.4)],loop=1,wait=1.2);s.guard([(10,16.6),(10,12.2),(1.2,12.2),(1.2,16.6)],loop=1,wait=1.2);s.guard([(3,28.4),(13.4,28.4),(13.4,24),(5.4,24)],loop=1,wait=1.5);s.guard([(-4.2,26.4)],look=160,anim='idle_phone'); s.guard([(9,24)],look=-90,type='garde',wait=9)
    s.E('camera',15.9,22.9,a=130,sweep=55)
    for x,y,k in((-1,1.6,'caisse_dyn'),(.4,17.4-1,'chariot_dyn'),(10.8,11,'chariot_dyn'),(2.4,27.4,'chariot_dyn'),(11.4,31.4,'caisse_dyn'),(-9.6,18.9,'chariot_dyn')): s.E('obj',x,y,kind=k)
    s.E('trig',-10.8,14.5,r=1.9,scene='n2_main',tuto='main');s.E('check',8,23,r=1.8);s.E('check',2,9,r=1.5);s.E('exit',9,38.2,kind='ascenseur',need='badge')
    return s

@lev
def n3():
    s=Level('n3','Chambre froide',music='night',amb_s='a_kitchen')
    W=dict(floor=CHECK,fc='#8f9c92',low='#e8dcc0',high='#b9c6b8',line='#c23a32',wl=WTILE)
    s.room(rr(-15,0,-3,5,1.2),name='Réserve sèche',**W); s.room(rr(-15.5,6,4.5,19,2),name='Cuisine',**W); s.door('d1',-9,5.5,0,1.8)
    C=dict(floor=TILE,fc='#8fa8ac',low='#9fc0c4',high='#c6dcdc',line='#2f5c5b',wl=METAL)
    s.room(rr(6.1,5,19,18.5,2),name='Chambre froide',**C); s.door('b1',5.3,12,90,2.0,'bars','grille',t=1.9)
    s.room(rr(9.2,19.6,15.8,27,1.2),name='Sas',**C); s.door('l1',12.5,19.05,0,2.4,'laser','laser',t=1.4)
    s.room(rr(-6,20.2,7.6,28,1.6),name='Plonge',**W); s.door('l2',8.4,24,90,2.2,'laser','laser',t=1.8,period=3.2); s.door('k2',-2,19.6,0,1.8,'badge',t=1.6)
    s.room(circ(12.5,31.4,3.4),PLATE,'#5d706c','#1d3b3d','#7f9a92','#58f5c6',PEEL,'Monte-charge'); s.door('l3',12.5,27.5,0,2.4,'laser','laser',t=1.4,period=2.6)
    s.room(circ(-10.5,24,3.6),CONC,'#6d6a58','#1d3b3d','#a9a88a','#e0a93a',PEEL,'Économat'); s.door('b2',-6.45,24,90,1.8,'bars','grille',t=1.6)
    for x in(-12,-8.5): s.put('plan_prep',x,12.2,0);s.put('plan_inox',x,11.3,180)
    for x in(-3.6,-.4): s.put('plan_prep',x,12.2,0);s.put('plan_inox',x,11.3,180)
    s.row('cuisiniere',-13.6,18.4,-7.4,18.4,5); s.row('frigo',-.1,18.4,3.4,18.4,4); s.put('etagere',-4.4,18.6,0)
    s.row('etagere',-13.6,4.5,-11.8,4.5,2);s.put('sac',-5,4);s.put('sac',-4.4,1.2);s.put('caisse',-13.9,1.2);s.put('caisse',-5.9,1.0,20);s.put('baril_bleu',-14.2,2.4)
    for y in(8.4,11.2,14.2): s.put('rail_viande',9.6,y,0);s.put('rail_viande',15.4,y+.9,0)
    s.put('etagere',17.9,16.9,-60);s.put('caisse',18,7,15);s.put('caisse',17.6,8,40)
    s.put('plan_inox',-1,27.3,0);s.put('plan_inox',3,27.3,0);s.put('chariot',6.2,27,20);s.put('table_pliage',.6,23.4,0)
    s.put('classeur',-11.4,26.9,20);s.put('bureau',-12.8,24.6,80);s.put('caisse',14.9,20.6,10);s.put('etagere',10,23.2,90)
    for x in(-12,-4,1.5): s.tube(x,9.2,0,58);s.tube(x,15.4,0,58)
    for x,y in((9.4,9.8),(15.6,12.4),(12.4,16.6)): s.tube(x,y,0,40,'#a8e4ff')
    s.hang(-9,2.6,90);s.tube(1,25.4,0,60);s.tube(12.5,23.4,90,34,'#ff8a7a');s.light(12.5,31,2.4,60,'#8fffe0',.3);s.hang(-10.5,24,80)
    s.onwall('horloge',-6,18.9);s.onwall('extincteur',-5.9,18.9);s.onwall('alarme',12.5,18.4)
    s.E('spawn',-7,2.4,a=90)
    for x,y,a in((-15,8,90),(4,7.4,-90),(6.9,16.6,60),(-5.3,21.4,90)): s.E('hide',x,y,a=a,kind='casier')
    s.guard([(-14,9.4),(3,9.4)],wait=2.2);s.guard([(3.2,16),(-14,16)],wait=2.2);s.guard([(12.4,7),(12.4,16.6)],wait=2);s.guard([(-3.4,25.4),(5.6,25.4),(5.6,21.6),(-3.4,21.6)],loop=1,wait=1.4);s.guard([(-6,14),(-6,8)],wait=3)
    s.E('camera',19-.2,5.6,a=135,sweep=45);s.E('camera',-15.2,18.6,a=-45,sweep=40);s.E('camera',7.2,27.7,a=-140,sweep=45)
    s.E('item',2.6,7.2,id='badge',kind='badge');s.E('item',-12.6,22.2,id='basket',kind='photos')
    s.E('shard',-10.4,22.2);s.E('shard',18,15);s.E('shard',10.4,26.0)
    for x,y,k in((-3.9,8,'chariot_dyn'),(3,14,'caisse_dyn'),(8,6.3,'caisse_dyn'),(-7.6,3.8,'caisse_dyn'),(3.9,21.8,'baril_dyn')): s.E('obj',x,y,kind=k)
    s.E('trig',3.4,12,r=1.8,scene='n3_ombre',tuto='ombre');s.E('check',7.6,12,r=1.6);s.E('check',12.5,21,r=1.6)
    s.E('switch',12.5,33.2,id='plateau',kind='zone',r=1.5,label='Fouiller le monte-charge',scene='n3_end',goal=1);s.E('exit',12.5,31.2,kind='ascenseur',need='plateau')
    return s

@lev
def n4():
    s=Level('n4','Sous pression',amb=(.1,.07,.05),music='night',amb_s='a_boiler')
    W=dict(floor=PLATE,fc='#6a6358',low='#5a3a2a',high='#8a7560',line='#e0a93a',wl=BRICK)
    s.room(rr(-4,-1,4,5.5,1.5),name='Accès technique',**W); s.room(circ(0,15,8),name='Chaufferie centrale',**W); s.gap(0,6.4,0,2.8,2.6)
    s.room(circ(-15.5,15,5.4),name='Vanne ouest',**W); s.room(rr(-10.5,13.6,-7,16.4,0),**W); s.gap(-9.2,15,90,2.8,4)
    s.room(circ(15.5,15,5.4),name='Vanne est',**W); s.gap(9,15,90,2.8,4.4)
    s.room(circ(0,30,5.8),name='Vanne nord',**W); s.gap(0,23.6,0,2.8,3)
    s.room(circ(11.5,26.5,3.3),PLATE,'#5d706c','#1d3b3d','#7f9a92','#58f5c6',PEEL,'Ascenseur'); s.door('asc',7.75,22.6,-45,2.0,'valves',t=7)
    s.put('cuve',-1.2,15.9);s.put('cuve',1.2,15.9);s.put('cuve',0,13.9)
    s.put('chaudiere',-16.6,18.4,18);s.put('chaudiere',17,18.2,-20);s.put('chaudiere',-1.2,34.0,6);s.put('generateur',-4.9,20.3,40);s.put('generateur',-5.5,10.2,130)
    s.put('pilier_metal',4.6,19.2);s.put('pilier_metal',5.2,11);s.put('baril',-3.3,.1);s.put('baril',-2.6,-.3);s.put('caisse',3.1,.2,10);s.put('etagere',-3.2,4.6,20)
    s.put('baril',-19.6,13.4);s.put('baril',19.4,13);s.put('caisse',13.2,19.2,30);s.put('caisse',4.4,32.6,30);s.put('baril',-4.6,28)
    for x,y,e,c in((-3,18.4,95,'#ff8a3c'),(3.6,9.6,80,'#ffb066'),(-3.8,10.2,60,'#ff8a3c'),(3.2,20.6,60,'#ffb066'),(-15.5,13.6,95,'#ff8a3c'),(15.5,13.6,95,'#ff8a3c'),(0,28.6,95,'#ff8a3c')): s.hang(x,y,e,c)
    s.hang(0,2.2,80);s.light(11.5,26.5,2.4,60,'#8fffe0',.3)
    for x,y in((-15.5,20.3),(15.5,20.3),(-3,35.6)): s.light(x,y-1.4,.6,40,'#ff5a1e',.3)
    s.onwall('fusibles',-3.9,1.6);s.onwall('alarme',6.5,19.4);s.onwall('alarme',-6.6,19.2)
    s.E('spawn',0,.8,a=90)
    s.E('switch',-18.3,15.6,id='v1',kind='vanne',a=60);s.E('switch',18.3,15.6,id='v2',kind='vanne',a=-60);s.E('switch',3.2,33.2,id='v3',kind='vanne',a=-20)
    for x,y,a,ln,on,off,ph in((-9.2,13.55,90,2.9,1.5,2.1,0),(-10.6,16.45,-90,2.9,1.5,2.1,1.8),(8,16.45,-90,2.9,1.4,2.0,.4),(9.8,13.55,90,2.9,1.4,2.0,2.1),(-1.45,22.8,0,2.9,1.4,2.0,0),(1.45,24.2,180,2.9,1.4,2.0,1.6),(-1.45,6.4,0,2.9,1.6,2.4,0)): s.E('steam',x,y,a=a,len=ln,on=on,off=off,ph=ph)
    s.E('fan',-12.0+.6,15,a=90,w=2.8);s.E('fan',11.3,15,a=90,w=2.8)
    for x,y,a in((-7.2,16.9+1.2,80),(7.3,12.6-.8,-100),(-19.9,17.2,80),(3.7,26,-150)): s.E('hide',x,y,a=a,kind='casier')
    s.guard([pol(5.6,a,0,15) for a in (-80,-40,-5,30,80,120,160,200,240)],loop=1,wait=.6);s.guard([pol(4.6,a,0,15) for a in(200,150,90,60,-20)],wait=2,type='garde_lourd');s.guard([(-14,12.2),(-17.6,13.4)],wait=3);s.guard([(14,12.4),(17.6,13.6)],wait=3);s.guard([(-2.6,27.4),(3,29.6)],wait=2.6)
    s.E('shard',-13.4,11.2);s.E('shard',19.2,17.2);s.E('shard',-4.2,31.6)
    for x,y,k in((2.4,3.8,'baril_dyn'),(-6.4,12.6,'baril_dyn'),(6.6,17,'caisse_dyn'),(-12.6,17.6,'baril_dyn'),(12.8,12,'caisse_dyn'),(2.6,26.2,'baril_dyn')): s.E('obj',x,y,kind=k)
    s.E('trig',0,4.6,r=1.8,scene='n4_souffle',tuto='souffle');s.E('check',0,8.6,r=1.6);s.E('exit',11.5,26.5,kind='ascenseur',need='valves')
    return s

@lev
def n5():
    s=Level('n5','La Fosse',amb=(.09,.07,.06),music='m_boss1',amb_s='a_crowd',boss='brack')
    s.room(circ(0,0,8.6),CONC,'#8a7458','#7d5533','#5a3a2a','#e0a93a',WOOD,'La Fosse')
    s.room(arc(0,0,9.2,14.5,8,172),CONC,'#4a5a58','#1d3b3d','#3a5552','#c8672e',PEEL); 
    s.decal(ring(0,0,6.2,6.35),'#f4e8d0');s.decal(circ(0,0,1.2).difference(circ(0,0,1.05)),'#f4e8d0')
    for i,a in enumerate(range(16,170,12)): s.E('npc',*pol(10.2,a),char='detenu_'+'abc'[i%3],a=a+180,anim=['idle_fold','idle_talk','idle_yes','dance'][i%4],crowd=1)
    for i,a in enumerate(range(22,164,15)): s.E('npc',*pol(12.0,a),char=['detenu_b','detenu_c','detenu_a','garde'][i%4],a=a+180,anim=['idle_talk','idle_fold','idle_yes'][i%3],crowd=1)
    s.E('npc',*pol(10.2,90),char='louis',a=-90,anim='idle_fold',crowd=1);s.E('npc',*pol(10.2,97.5),char='milo',a=-83,anim='idle_yes',crowd=1);s.E('npc',*pol(10.2,60-15.5),char='nour',a=-130,anim='idle_fold',crowd=1)
    s.light(0,0,6.5,700,'#ffd9a0',.5,'SPOT',angle=105)
    for a in(30,90,150): s.light(*pol(12.5,a),3,60,'#ff8a3c',.4)
    s.E('spawn',0,-3.6,a=90);s.E('boss',0,3.4,a=-90)
    for a in(200,250,290,340): s.E('obj',*pol(7.4,a),kind=['baril_dyn','caisse_dyn'][a%20//10 if 0 else (a//50)%2])
    return s

@lev
def n6():
    s=Level('n6','Salle blanche',amb=(.13,.18,.18),music='m_deep',amb_s='a_lab')
    W=dict(floor=TILE,fc='#b4c8c0',low='#dfe6e0',high='#c8d8d2',line='#58c5a6',wl=WTILE)
    s.room(circ(0,0,3.4),name='Sas stérile',**W); s.door('d0',0,3.8,0,1.8,t=1.6)
    s.room(rr(-14,4.3,14,8.4,1.2),name='Couloir du laboratoire',**W)
    s.room(rr(-15,9.6,-4.6,19.4,1.6),name='Labo A',**W);s.room(rr(4.6,9.6,15,19.4,1.6),name='Labo B',**W); s.door('d1',-10,9,0,1.8,t=1.4);s.door('d2',10,9,0,1.8,t=1.4)
    s.room(rr(-3.4,9.6,3.4,19.4,1),name='Scanner',**W);s.door('lz',0,9,0,2.4,'laser','laser',t=1.4,period=3)
    s.room(rr(-14,20.6,14,24.8,1.2),name='Galerie',**W);s.door('d3',-10,20,0,1.8,t=1.4);s.door('d4',10,20,0,1.8,t=1.4);s.door('lz2',0,20,0,2.4,'laser','laser',t=1.4,period=2.4)
    s.room(circ(0,31.6,6),TILE,'#7f9a96','#1d3b3d','#5d8680','#58f5c6',PEEL,'Cuve centrale');s.door('sol',0,25.2,0,2.2,'two',t=1.6)
    s.room(circ(-18.6,14.4,2.9),CONC,'#6d6a58','#1d3b3d','#7f9a92','#e0a93a',PEEL);s.door('h1',-15.4,14.4,90,1.6,'hidden','mur',t=1.3)
    s.room(circ(18.6,14.4,2.9),CONC,'#6d6a58','#1d3b3d','#7f9a92','#e0a93a',PEEL);s.door('h2',15.4,14.4,90,1.6,'hidden','mur',t=1.3)
    s.put('cuve_verre',-13,17.4);s.put('cuve_verre',-10,17.8);s.put('cuve_verre',-7,17.6);s.put('console',-7,14.6,0);s.put('lit_medical',-12.6,12.6,90);s.put('perfusion',-11.6,13.4);s.put('armoire_med',-5.4,18.8,0)
    s.put('lit_medical',7,17.6,90);s.put('lit_medical',9.6,17.6,90);s.put('perfusion',8.3,18.4);s.put('console',12.6,18.4,0);s.put('armoire_med',14.2,16.6,-90);s.put('armoire_med',5.3,12,90);s.put('bureau',12.4,12.6,0)
    s.put('ventilo_socle',0,14.6);s.put('console',-2.2,18.3,30);s.put('armoire_med',2.4,18.8,0)
    for x in(-12.6,-6,6,12.6): s.put('armoire_med',x,24.3,0)
    s.put('fauteuil',3.2,34,-40);s.put('console',-3.6,34.6,40);s.put('console',3.8,35.1,-40);s.put('perfusion',1.8,33.8);s.put('perfusion',-1.8,33.8)
    s.put('caisse',-19.6,16,10);s.put('caisse',19.8,15.8,10);s.put('armoire_med',-13.2,7.8,0);s.put('lit_medical',-4,7.7,0);s.put('lit_medical',5,7.7,0)
    for x in(-11,-4,4,11): s.tube(x,6.2,0,62);s.tube(x,22.6,0,56)
    for x,y in((-9.8,12.6),(-9.8,16),(9.8,12.6),(9.8,16)): s.tube(x,y,0,62)
    s.tube(0,15.6,90,40,'#58f5c6');s.tube(0,0,0,60);s.light(0,31.8,1.5,120,'#58f5c6',.6);s.light(0,28,2.5,40,'#d8fff0',.4)
    s.light(-18.6,14.4,2.3,30);s.light(18.6,14.4,2.3,30)
    s.E('tank',0,32.2,char='soline');s.solid(circ(0,32.2,.95))
    s.E('spawn',0,-.6,a=90)
    for x,y,a in((13.4,7.6,0),(-14.4,10.8,90),(-3,17,90),(14.4,10.6,-90)): s.E('hide',x,y,a=a,kind='casier')
    s.E('switch',-18.8,13.6,id='s1',kind='terminal',a=90);s.E('switch',18.8,13.6,id='s2',kind='terminal',a=-90)
    s.E('drone',-12,5.8,path=[(-12,5.8),(12,5.8)]);s.E('drone',12.4,22,path=[(12.4,22),(-12.4,22)]);s.E('drone',0,28.2,path=[pol(4.2,a,0,31.6) for a in(-90,-30,30,90,150,210)],loop=1)
    s.E('guard',-6,11.4,type='savant',path=[(-6,11.4),(-10,15.4)],wait=4);s.E('guard',7,13.6,type='savant',path=[(7,13.6),(11.6,15)],wait=4)
    s.guard([(-9,7),(9,7)],wait=2);s.guard([(-5.6,16),(-11.4,10.8)],wait=2.5);s.guard([(11.2,16.6),(6.4,11)],wait=2.5);s.guard([(6,23.4),(-6,23.4)],wait=2,type='garde_lourd')
    s.E('camera',3.2,10,a=130,sweep=50);s.E('camera',-13.8,24.6,a=-45,sweep=40)
    s.E('shard',-20,13.6);s.E('shard',20,13.4);s.E('shard',2.6,11)
    s.E('trig',0,6,r=2,scene='n6_echo',tuto='echo');s.E('check',-10,10.4,r=1.4);s.E('check',10,10.4,r=1.4);s.E('check',0,22.6,r=2)
    s.E('switch',0,30.7,id='soline',kind='zone',r=1.3,label='Poser la main sur la vitre',scene='n6_end',goal=1);s.E('exit',0,28,kind='zone',need='soline',auto=1)
    for x,y,k in((-1.8,5.2,'chariot_dyn'),(8.4,11,'caisse_dyn'),(-8.4,12,'caisse_dyn')): s.E('obj',x,y,kind=k)
    return s

@lev
def n7():
    s=Level('n7','Papier carbone',amb=(.05,.07,.06),music='m_deep',amb_s='a_archives')
    W=dict(floor=WOOD,fc='#8a5f3c',low='#5a3320',high='#8b8a6c',line='#e0a93a',wl=WOOD)
    s.room(rr(-3.4,-6,3.4,-1,1.2),name='Accueil',**W);s.gap(0,-.2,0,2.6,2.2)
    s.room(circ(0,14,14.6),name='Grande salle des archives',**W)
    s.room(circ(-20.4,14,4.2),name='Fonds ouest',**W);s.door('dw',-15.4,14,90,1.8,t=2.4)
    s.room(circ(20.4,14,4.2),name='Fonds est',**W);s.door('de',15.4,14,90,1.8,t=2.4)
    s.room(circ(0,33.6,4.2),name='Bureau des transferts',**W);s.door('dn',0,29.1,0,1.8,'docs',t=1.8)
    cy=14
    def shelves(r,angs,face=0):
        for a in angs:
            x,y=pol(r,a,0,cy); s.put('rayon',x,y,a-90+face)
    shelves(10.6,[a for a in range(0,360,12) if a%90 not in(0,12,78) or 0]);shelves(6.2,[a+45 for a in(-30,-10,10,30)]+[a+135 for a in(-30,-10,10,30)]+[a+225 for a in(-30,-10,10,30)]+[a+315 for a in(-30,-10,10,30)])
    s.decal(circ(0,cy,3.4),'#7a2f24',CLOTH);s.decal(ring(0,cy,2.9,3.1),'#e0a93a',CLOTH);s.decal(ring(0,cy,7.9,8.0),'#e0a93a')
    s.put('bureau_dir',0,cy+.6);s.put('fauteuil',0,cy+1.7,180);s.put('pile_dossiers',2.3,cy+1.4)
    s.put('bureau',-22.8,15.2,60);s.put('classeur',-20.8,17.6,10);s.put('pile_dossiers',-18.4,11.4);s.put('classeur',20.8,17.6,-10);s.put('bureau',22.8,15.2,-60);s.put('pile_dossiers',18.6,11.4,40)
    s.put('classeur',-1.7,37.1,15);s.put('classeur',1.7,37.1,-15);s.put('bureau',-2.8,-2.3,90);s.put('classeur',2.4,-1.7,0)
    s.hang(0,cy-.6,150,'#ffcf8a');
    for a in(45,135,225,315): s.hang(*pol(8.3,a,0,cy),62)
    for a in(0,90,180,270): s.hang(*pol(12.7,a+22,0,cy),44)
    s.hang(-20.4,14,80);s.hang(20.4,14,80);s.hang(0,33.6,90);s.hang(0,-3.6,80)
    s.onwall('horloge',5.5,27.5);s.onwall('extincteur',-6,27.3)
    s.E('spawn',0,-4.4,a=90)
    s.E('item',.3,cy-.6,id='doc1',kind='dossier',scene='n7_mid');s.E('item',-21.6,12.4,id='doc2',kind='dossier');s.E('item',21.6,12.4,id='doc3',kind='dossier')
    s.guard([pol(8.35,a,0,cy) for a in range(0,360,30)],type='traqueur',loop=1,wait=.3);s.guard([pol(12.8,a,0,cy) for a in range(180,-180,-30)],type='traqueur',loop=1,wait=.3)
    s.guard([pol(4.4,a,0,cy) for a in range(20,380,45)],type='garde',loop=1,wait=1);s.guard([(-19,15.6),(-21.4,14.6)],wait=3);s.guard([(19,15.6),(21.4,14.6)],wait=3,type='garde');s.guard([pol(12.8,a,0,cy) for a in range(0,360,30)],type='garde',loop=1,wait=.8)
    for a in(40,140,215,325): s.E('hide',*pol(13.9,a,0,cy),a=a-90,kind='casier')
    s.E('shard',*pol(12.9,-60,0,cy));s.E('shard',-17.8,16);s.E('shard',*pol(3.0,140,0,cy))
    for a,k in((60,'caisse_dyn'),(200,'caisse_dyn'),(300,'caisse_dyn')): s.E('obj',*pol(12.0+.9,a,0,cy),kind=k)
    s.E('check',0,.6,r=1.8);s.E('check',-18.6,13.4,r=2);s.E('check',18.6,13.4,r=2);s.E('trig',0,-2,r=1.6,tuto='traqueur');s.E('exit',0,33.6,kind='ascenseur',need='docs')
    return s

@lev
def n8():
    s=Level('n8','Le diapason',amb=(.05,.05,.07),music='m_boss2',amb_s='a_pa_hum',boss='voss')
    s.room(circ(0,0,10.4),WOOD,'#4a3a34','#2a2f33','#3f4a4c','#f0a83c',CLOTH,'Salle anéchoïque')
    for r in(2,4,6,8): s.decal(ring(0,0,r-.04,r+.04),'#f0a83c')
    for a in range(0,360,60): s.E('obj',*pol(8.8,a+30),kind='enceinte_dyn',a=a+30-90,fixed=1)
    for a in(0,120,240): s.put('pilier_metal',*pol(5,a+90))
    s.light(0,0,6,420,'#ffbe6a',.4,'SPOT',angle=120)
    for a in(45,135): s.light(*pol(9.4,a),2.4,70,'#f0a83c',.2)
    for a in(80,100): s.light(*pol(9.6,a),2.0,24,'#8fd8c8',.2)
    s.E('spawn',0,-7,a=90);s.E('boss',0,2.6,a=-90)
    return s

@lev
def n9():
    s=Level('n9',"L'émeute",amb=(.12,.05,.04),music='m_riot',amb_s='a_riot',free=1)
    W=dict(floor=CONC,fc='#5f6b66',low='#2f5c5b',high='#8a8a78',line='#c8672e',wl=PEEL)
    s.room(rr(-7,0,7,11,2),name='Bloc B',**W);s.gap(0,12,0,3,3);s.room(path([(0,12),(-1,14.5),(0,17)],3.2),**W)
    s.room(circ(0,25,9),CHECK,'#8a8f80','#c8672e','#b0a890','#2f5c5b',PEEL,'Pont de la rotonde');s.gap(0,16.6,0,3,2)
    s.room(path([(0,33),(1,36),(0,39)],3.2),**W);s.room(rr(-8,38.4,8,50,2.2),TILE,'#6d837c','#1d3b3d','#7f9a92','#e23d3d',PEEL,'Quartier de haute sécurité')
    s.room(circ(0,54.2,3),CONC,'#546864','#2f5c5b','#9aa99a','#c8672e',PEEL,'Isolement')
    s.door('z1',0,11.4,0,3.0,'wave','grille',t=.8);s.door('z2',0,34.1,0,3.0,'wave','grille',t=.8);s.door('milo',0,50.7,0,2.0,'smash',t=1.4)
    s.solid(circ(0,25,1.6));
    for x,y,a in((-4.6,3,20),(4.8,7.4,100)): s.put('table_retournee',x,y,a)
    s.put('gravats',5.4,2);s.put('barriere',-3,8.6,15);s.put('barriere',3.6,4.6,-30);s.put('gravats',-5.8,27,40);s.put('table_retournee',5.2,22,200);s.put('table_retournee',-4.8,21.4,150);s.put('barriere',4.6,29.2,40);s.put('barriere',-4.2,30,-30);s.put('gravats',4.6,31.2)
    s.put('pilier',-4.6,42);s.put('pilier',4.6,42);s.put('pilier',-4.6,46.6);s.put('pilier',4.6,46.6);s.put('console',-6.4,49,20);s.put('casier',6.6,49.1,-20);s.put('gravats',.4,44.4,30);s.put('lit',.4,56.1,0)
    for x,y in((-4,5),(4,2.4),(-3,20),(4.4,26.6),(-5,28.8),(-2,41),(2.4,47.6)): s.light(x,y,2.4,90,'#ff5a3a',.25)
    for x,y in((0,6),(0,31),(5.4,20.4),(0,44)): s.hang(x,y,75)
    s.light(0,54,2.3,40,'#8fd8c8',.3)
    for x,y in((-6.9,6),(6.9,6),(-7.9,45),(7.9,45)): s.onwall('alarme',x,y)
    s.E('spawn',0,1.6,a=90)
    s.E('wave',0,6,id=1,r=5,opens='z1',list=['garde','garde','garde','garde','garde_lourd'],pts=[(-5,9),(5,9.4),(0,9.6),(-6,5.4),(6,5)]);s.E('wave',0,20,id=2,r=6,opens='z2',list=['garde','garde','garde_lourd','garde','traqueur','garde','garde_lourd'],pts=[(-6,29),(6,28),(0,32),(-7,24),(7,24.4),(-2.6,31.6),(2.6,31.8)]);s.E('wave',0,41,id=3,r=4,opens=None,list=['garde_lourd','garde_lourd','traqueur','traqueur','garde','garde','garde','garde'],pts=[(-6,47.4),(6,47),(0,48.6),(-3,48),(3,48),(-6.4,43),(6.4,43),(0,46.6)])
    for i,(x,y,c) in enumerate(((-2.6,2.2,'louis'),(2.6,2.4,'detenu_a'),(-3.6,18.6,'basile'),(2.8,18.4,'detenu_b'),(-1.4,40.4,'detenu_c'))): s.E('ally',x,y,char=c)
    for x,y,k in((-2,10,'caisse_dyn'),(2.6,9.6,'baril_dyn'),(-7,22.4,'baril_dyn'),(7.2,27,'caisse_dyn'),(2.2,22.6,'caisse_dyn'),(-6.6,40.2,'baril_dyn'),(6.8,40.4,'caisse_dyn'),(0,41.4,'baril_dyn')): s.E('obj',x,y,kind=k)
    s.E('shard',-6,1.4);s.E('shard',7.6,30-6.4);s.E('shard',7,44.6);s.E('check',0,14.6,r=1.6);s.E('check',.8,36,r=1.6);s.E('trig',0,18.4,r=2,scene='n9_mid')
    s.E('npc',.2,53.4,char='milo',a=-90,anim='cower',id='milo');s.E('switch',0,52.6,id='milo',kind='zone',r=1.7,label='Rejoindre Milo',scene='n9_end',goal=1);s.E('exit',0,52.6,kind='zone',need='milo',auto=1)
    return s

@lev
def n10():
    s=Level('n10','La Pupille',amb=(.06,.09,.1),music='night',amb_s='a_tower',boss='oeil')
    W=dict(floor=PLATE,fc='#5a7072',low='#1d3b3d',high='#5d8680',line='#f08a3c',wl=METAL);cy=18
    s.room(circ(0,1,3.4),name='Ascenseur',**W);s.gap(0,4.4,0,2.6,2.2)
    s.room(ring(0,cy,10.6,13.8),name='Couronne',**W)
    s.room(circ(0,cy,9.6),CHECK,'#7f8f88','#c8672e','#8fa79b','#f4e8d0',PEEL,"L'Œil");s.door('oeil',0,cy+10.1,0,2.4,'two',t=1.6)
    for a,e in((150,'g1'),(30,'g2')): s.door(e,*pol(12.2,a,0,cy),a,3.0,'laser','laser',t=.6,period=3.0)
    s.room(circ(-17.6,cy+3,3.4),name='Relais ouest',**W);s.door('rw',*pol(14.0,168,0,cy),78,1.8,t=1.6);s.room(circ(17.6,cy+3,3.4),name='Relais est',**W);s.door('re',*pol(14.0,12,0,cy),-78,1.8,t=1.6)
    s.solid(circ(0,cy,1.9))
    s.put('generateur',-18.6,cy+5.2,20);s.put('generateur',18.6,cy+5.2,-20);s.put('casier',-15.4,cy+5,20) if 0 else None
    for a in(200,250,290,340,60,120): s.put('pilier_metal',*pol(13.2,a,0,cy)) if 0 else None
    for a in(215,250,290,325,75,105,45,135,195,345): s.lamp(*pol(13.8,a,0,cy),58,'#ff9a4c' if a%2 else '#ffb066')
    s.hang(0,1,90,'#d8fff0');s.hang(-17.6,cy+3,80);s.hang(17.6,cy+3,80);s.light(0,cy,6.5,620,'#ffd9b0',2,'AREA')
    for a in(30,90,150,210,270,330): s.light(*pol(8.6,a,0,cy),2.4,34,'#58f5c6',.3)
    s.decal(ring(0,cy,3.2,3.35),'#58f5c6');s.decal(ring(0,cy,8.2,8.3),'#58f5c6')
    s.E('spawn',0,-.4,a=90)
    s.guard([pol(12.2,a,0,cy) for a in(262,240,220,200,180,162)],wait=1.8);s.guard([pol(12.2,a,0,cy) for a in(278,300,320,340,0,20)],wait=1.8,type='garde_lourd')
    s.guard([pol(12.3,a,0,cy) for a in(140,120,100,80,60,40)],wait=1.5,type='traqueur');s.guard([(-17,cy+1.4),(-19,cy+2.8)],wait=3);s.guard([(17,cy+1.4),(19,cy+2.8)],wait=3)
    s.E('camera',*pol(13.6,232,0,cy),a=120,sweep=60);s.E('camera',*pol(13.6,308,0,cy),a=60+60,sweep=60);s.E('camera',*pol(13.6,90,0,cy),a=-90,sweep=70)
    s.E('switch',-19.8,cy+3.6,id='s1',kind='levier',a=70);s.E('switch',19.8,cy+3.6,id='s2',kind='levier',a=-70)
    for a in(228,312,184,356,112,68): s.E('hide',*pol(13.2,a,0,cy),a=a-90,kind='casier')
    s.E('shard',-16.2,cy+1);s.E('shard',18.6,cy+1);s.E('shard',*pol(11.1,125,0,cy))
    for a in(205,335,95): s.E('obj',*pol(11.4,a,0,cy),kind='caisse_dyn')
    for a in(35,145,215,325): s.E('mirror',*pol(6.5,a,0,cy),a=a-90)
    s.E('boss',0,cy,a=-90);s.E('check',0,5.4,r=1.6);s.E('check',*pol(12.2,160,0,cy),r=1.6);s.E('check',*pol(12.2,20,0,cy),r=1.6);s.E('check',0,cy+12.2,r=1.8)
    s.E('trig',0,cy+8.2,r=1.6,bossstart=1)
    return s
