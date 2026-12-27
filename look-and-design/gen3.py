import re,os,subprocess
G2=open('gen2.py').read(); exec(G2[:G2.index('import os,subprocess')])
a=G2.index("c+=land(S,6.4"); z=G2.index("\n",G2.index("c+=''.join(b for a,b in sorted",a)); ISL=G2[a:z]
wc=('#c98a5e','#a86a48','#8a5238')
def island(ox,oy,u):
    ns=dict(globals()); ns['S']=I(ox,oy,u); ns['c']=''; exec(ISL,ns); return ns['c'],ns['S']
OUT=[]; PAP='#fffdf6'; IK='#1d1d1f'
def crg(x): return f'<g filter="url(#cr)">{x}</g>'
def eyes(x1,y1,r1,x2,y2,r2): return f'<circle cx="{x1}" cy="{y1}" r="{r1}" fill="{PAP}"/><circle cx="{x2}" cy="{y2}" r="{r2}" fill="{PAP}"/>'+crg(f'<circle cx="{x1+2}" cy="{y1+6}" r="{r1*.36:.0f}" fill="#d6322b"/><circle cx="{x2-2}" cy="{y2+7}" r="{r2*.36:.0f}" fill="#d6322b"/>')
def title(top,size=122): return t('h1',ttl,ab(0,top,560,fE+f"; font-weight: 400; font-size: {size}px; line-height: 1; text-align: center; white-space: nowrap; filter: url(#cr)"))
tag=t('p',"A survival game for 1 to 4 players",ab(0,660,560,fE+f"; text-align: center; font-size: 27px; line-height: 1; color: {IK}"))
def mon(cx,cy,rx,ry): return scrib(cx,cy,rx,ry,90,IK,8)+scrib(cx,cy,rx*.78,ry*.78,80,IK,9)+scrib(cx,cy,rx*.42,ry*.42,60,IK,11)
def weather(i):
    if i==0: return ''.join(ln(f'M{x} {y}l-5 14','#5aa5d6',4) for x,y in((22,58),(50,70),(84,56),(112,72),(138,54),(134,96),(20,96)))
    if i==1: return ln('M124 70m-13 0a13 13 0 1 0 26 0a13 13 0 1 0 -26 0M124 48v-6M102 70h-7M108 54l-6 -6M108 86l-6 6M124 92v6M140 86l5 5','#e8a21a',6)
    if i==2: return ''.join(f'<path d="M{x} {y}q9 -10 18 0q-9 10 -18 0Z" fill="{q}"/>' for x,y,q in((16,66,'#d6322b'),(62,60,'#e8842c'),(116,70,'#e8a21a'),(132,108,'#d6322b'),(10,112,'#e8842c')))
    return ''.join(ln(f'M{x-6} {y}h12M{x} {y-6}v12M{x-4} {y-4}l8 8','#5aa5d6',3) for x,y in((24,64),(62,58),(100,68),(136,58),(16,108),(138,104)))
SC=['#2f8a3c','#d95f1f','#a34c12','#2b6fd6']
def tile(i,oy=106):
    g,tc=(('#a5e07f',('#ff9ec4','#e87aa8')),('#7fcf62',('#3f9d6a','#2f7d58')),('#d9b35c',('#f0803c','#cf5c2a')),('#f3f7ff',('#dbe7fb','#a9bfe8')))[i]
    T=I(78,oy,24); return T.bx(0,0,-.6,2.7,2.7,.6,(g,'#b8745a','#96584a'))+T.tr(.6,.6,1.35,tc)+T.hut(1.1,.8,1.1,.9,.6,WL,RF if i<3 else ('#ffffff','#c5d3ef'))+T.tr(.6,2.1,1.1,tc)
HUNT=lambda bg:(f'<rect width="300" height="270" fill="{bg}"/>'+land(H,3.4,'#8fd673',h=.5)+H.tr(.6,.7,1.5)+H.tr(2.8,.5,1.2)+H.tr(.5,2.6,1.15)+'<g transform="translate(188 140) rotate(28)"><path d="M-5 -96h8v70h-8zM-8 -30h14l4 48h-16z" fill="#6b3a2c"/><path d="M-7 -60h12v6h-12z" fill="#2a2350"/></g>'+peg(150,226,2.1,RD)+'<path d="M118 100C118 62 182 62 182 100Z" fill="#c93a3a"/><path d="M112 96H190C198 96 198 106 190 106H112C104 106 104 96 112 96Z" fill="#8f2830"/><circle cx="143" cy="114" r="3.6" fill="#2a2350"/><circle cx="160" cy="114" r="3.6" fill="#2a2350"/>')
hd5=lambda x,q,s=56: t("h2",x,fE+f"; font-weight: 400; font-size: {s}px; line-height: 1; color: {q}")
# ---- 9 toy camp, crayon IT
isl,S=island(280,356,37)
L=S.p(0,6.4).split(); Rr_=S.p(6.4,0).split(); lx,ly=map(float,L); rx,ry=map(float,Rr_)
c=FL+f'<rect width="560" height="700" fill="{PAP}"/>'+crg(hatch('M0 138H560V240C420 214 200 252 0 226Z','#7cc1ec',0,138,560,240,13,8,.05)+mon(280,330,186,166)+ln('M112 300C60 310 14 370 18 456','#1d1d1f',17)+ln('M448 300C500 310 548 370 542 456','#1d1d1f',17)+ln('M196 186L170 150M364 186L394 148M280 170V140','#1d1d1f',10))+eyes(232,264,30,330,258,38)
c+='<ellipse cx="280" cy="606" rx="200" ry="34" fill="#1d1d1f" opacity=".16"/>'+isl
c+=crg(''.join(ln(d,IK,13) for d in(f'M18 440C20 470 30 486 {lx+34} {ly-2}',f'M18 446C20 490 34 506 {lx+40} {ly+24}',f'M18 450C16 510 30 524 {lx+30} {ly+48}',f'M542 440C540 470 530 486 {rx-34} {ry-2}',f'M542 446C540 490 526 506 {rx-40} {ry+24}',f'M542 450C544 510 530 524 {rx-30} {ry+48}')))
cover=box(560,700,svg(560,700,c)+title(10)+tag,"border-radius: 18px; box-shadow: 0 10px 24px rgba(20, 30, 50, .25)")
hunter=box(300,440,box(300,270,svg(300,270,HUNT('#ffd45e')))+f'<div style="padding: 10px 22px; display: flex; flex-direction: column; gap: 8px"><div style="display: flex; justify-content: space-between; align-items: center">{hd5("Hunter","#c93a3a")}{hs("#f2594b")}</div>{t("p",HT,"font-size: 18px; line-height: 1.35; font-weight: 600")}</div>',"background: #ffffff; border-radius: 18px; box-shadow: 0 8px 18px rgba(20, 30, 50, .2)")
th=ln('M20 150H280','#5b3415',10)
for x,q in((40,'#3fa34a'),(88,'#e8842c')): th+=hatch(f'M{x} 96h36v50h-36z',q,x,96,x+36,146,7,7)+ln(f'M{x} 96h36v50h-36z',q,5)
th+=kid(212,196,1.12,'#7a45c2',hr4,0)+hatch('M150 100h36v50h-36z','#3fa34a',150,100,186,150,7,7)+ln('M150 100h36v50h-36z','#2c6a1e',5)+ln('M244 34C262 20 282 34 272 50C266 60 258 60 258 72M258 88v2','#d6322b',7)
event=sheet(box(300,200,svg(300,200,crg(th)))+f'<div style="padding: 8px 22px; display: flex; flex-direction: column; gap: 10px">{hd5("The thief","#7a45c2",52)}{t("p",ET,fE+"; font-size: 24px; line-height: 1.2")}{t("p",E1,fE+"; font-size: 25px; line-height: 1; padding: 9px 12px; border: 4px solid #d6322b; border-radius: 14px 10px 16px 9px")}{t("p",E2,fE+"; font-size: 25px; line-height: 1; padding: 9px 12px; border: 4px solid #2b6fd6; border-radius: 10px 15px 9px 14px")}</div>'+tape.format(104,-14,3),1.2)
def strip3(draw,extra):
    cs=[]
    for i in range(4):
        b=f'<rect width="155" height="240" fill="{PAP}"/>'+draw(i)+''.join(f'<circle cx="{38+40*k}" cy="215" r="12" fill="{PAP}" stroke="{IK}" stroke-width="3"/>' for k in range(3))
        if i==0: b+='<circle cx="38" cy="215" r="7" fill="#d6322b"/>'
        if i==1: b+=cubes(46,190,10)
        cs.append(b)
    return strip(cs,extra,[ab(14,10,136,fE+f"; font-size: 36px; line-height: 1; color: {q}") for q in SC])
st=strip3(lambda i:crg(weather(i))+tile(i),"border-radius: 18px; box-shadow: 0 8px 18px rgba(20, 30, 50, .2)")
OUT.append(("ToyAndCrayon.dc.html","9. Toy camp, crayon IT",page("Toy camp, crayon IT","family=Gochi+Hand&family=Nunito:wght@600;700","#8fc7b5","Nunito, 'Trebuchet MS', sans-serif","#2a2350",cover,hunter,event,st)))
# ---- 10 tiny camp all in crayon
pen=lambda x,w=2.6: f'<g filter="url(#cr)" stroke="#3a2c4a" stroke-width="{w}" stroke-linejoin="round">{x}</g>'
isl,S=island(280,196,38)
c=FL+f'<rect width="560" height="700" fill="{PAP}"/>'+crg(hatch('M0 520C120 470 440 470 560 520V646H0Z',IK,0,430,560,646,9,10,.1)+scrib(280,548,250,66,120,IK,9)+ln('M60 520C20 470 10 400 34 340L22 316M34 340L48 314M500 520C540 470 550 400 526 340L538 316M526 340L512 314',IK,15))+eyes(206,566,28,348,562,36)+pen(isl)
cover='<div style="position: relative; flex: none; width: 560px; height: 700px; transform: rotate(-1.2deg)">'+box(560,700,svg(560,700,c)+title(10)+tag,"box-shadow: 0 10px 24px rgba(20, 30, 50, .3)")+tape.format(-34,-8,-32)+tape.format(500,-8,32)+'</div>'
hunter=sheet(box(300,270,svg(300,270,crg(hatch('M0 0H300V110H0Z','#ffd45e',0,0,300,150,11,10,.3))+pen(HUNT('none'))))+f'<div style="padding: 6px 22px; display: flex; flex-direction: column; gap: 6px"><div style="display: flex; justify-content: space-between; align-items: center">{hd5("Hunter","#d6322b")}{hs("#d6322b")}</div>{t("p",HT,"font-size: 23px; line-height: 1.2")}</div>'+tape.format(104,-14,-2),.8)
E_=I(150,66,40)
e=land(E_,3,'#8fd673',h=.4)+E_.hut(.3,.4,1.7,1.5,1,WL,RF2)+''.join(E_.bx(x,y,z,.42,.42,.42,('#8fe07a','#5cb850','#3f9440')) for x,y,z in((.4,2.3,0),(.95,2.3,0),(.68,2.3,.42)))+E_.bx(2.35,1.2,0,.42,.42,.42,('#8fe07a','#5cb850','#3f9440'))+E_.peg(2.75,2.1,VI,1.25)
event=sheet(box(300,206,svg(300,210,crg(hatch('M0 0H300V90H0Z','#c9b4f2',0,0,300,130,11,10,.3))+pen(e)))+f'<div style="padding: 6px 22px; display: flex; flex-direction: column; gap: 9px">{hd5("The thief","#7a45c2",52)}{t("p",ET,"font-size: 23px; line-height: 1.2")}{opt(E1,"#d6322b")}{opt(E2,"#2b6fd6")}</div>'+tape.format(104,-14,3),-1)
st=strip3(lambda i:crg(weather(i))+pen(tile(i),2),"box-shadow: 0 8px 18px rgba(20, 30, 50, .28); transform: rotate(.4deg)")
OUT.append(("AllCrayon.dc.html","10. Tiny camp, all in crayon",page("Tiny camp, all in crayon","family=Gochi+Hand&family=Patrick+Hand","#e58f5e","'Patrick Hand', 'Comic Sans MS', cursive",IK,cover,hunter,event,st)))
from PIL import Image
im=Image.new('RGB',(1360,1640))
for i,(f,n,s) in enumerate(OUT):
    open('/home/user/look/project/'+f,'w').write(s); k=f[:-8]
    open(f'peek/{k}.html','w').write(re.sub(r'<script.*support.js.*','',s))
    subprocess.run(f'google-chrome --headless --no-sandbox --disable-gpu --hide-scrollbars --window-size=1360,820 --virtual-time-budget=6000 --screenshot=peek/{k}.png file://{os.getcwd()}/peek/{k}.html',shell=True,capture_output=True)
    im.paste(Image.open(f'peek/{k}.png'),(0,i*820))
im.save('peek/r3.png')
