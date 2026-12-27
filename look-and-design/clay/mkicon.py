s=open('clay13.py').read(); t=open('tail13.txt').read(); assert s.endswith(t)
s=s[:-len(t)].replace('((-.36,.24),(.36,.32))','EY'); assert ' EY' in s or 'inEY' in s
s=s.replace('inEY','in EY')
s=s.replace("H4=((","EY=((-.4,.33),(.4,.43))\nH4=((",1)
s+='''
if which.startswith('icon'):
    bgs={'icon_a':('#4fa3ad','#cfe8ea'),'icon_b':('#e8a02c','#ffe6b8'),'icon_c':('#d9583c','#ffd8c0')}[which]
    SZ=(512,512); C_=cam((0,-11,1.0),(0,0,1.02),119,512,512,8); world(bgs[1],.6)
    light((4,-6,6),560,2.5,(1,.93,.82),(0,0,1)); light((-5,-5,2.5),260,4,(.75,.85,1),(0,0,1)); light((-2.5,4,4.5),420,2,(1,.85,.7),(0,0,1.2))
    sweep(bgs[0],z=-4,fwd=V((0,-1,0)),back=3.2)
    cableball(0,0,.93,.95,85,look=(0,-1,-.12))
    for q in(-1,1):
        snake([(q*.42,.0,1.72),(q*.56,0,1.93),(q*.62,0,2.02)],.05,m,.003); lamp(V((q*.62,0,2.02)),(q*.3,0,1),.1,('#ff4a3a','#4dff6e')[q>0])
'''
open('clayicon.py','w').write(s+t)
