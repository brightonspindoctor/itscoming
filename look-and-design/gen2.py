import re
exec(open('gen.py').read().split('# ---------- A travel poster')[0])
src=open('gen.py').read()
exec(src[src.index('hearts=lambda'):src.index('hunter=box(300,440')])
def strip(cols,extra,lab,up=0,w=155):
    out=''
    for i,b in enumerate(cols): out+=f'<div style="position: relative; width: {w}px; height: 240px; overflow: hidden">{svg(155,240,b,f"position: absolute; left: 0; top: {-up}px")}{t("p",SE[i],lab[i] if isinstance(lab,list) else lab)}</div>'
    return f'<div style="display: flex; width: 620px; height: 240px; overflow: hidden; box-sizing: border-box; {extra}">{out}</div>'
OUT=[]
# ================= 5 crayon
FL='<defs><filter id="cr" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="2" seed="4" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="7" result="d"/><feTurbulence type="fractalNoise" baseFrequency=".55" numOctaves="2" seed="9"/><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -7 4.6" result="g"/><feComposite in="d" in2="g" operator="in"/></filter></defs>'
nid=[0]
def hatch(d,col,x0,y0,x1,y1,step=9,w=9,sl=.5):
    nid[0]+=1; k=f'h{nid[0]}'; p='';y=y0-(x1-x0)*sl; u=0
    while y<y1:
        a=(x0+R.uniform(-3,3),y+(x1-x0)*sl); b=(x1+R.uniform(-3,3),y)
        if u%2: a,b=b,a
        p+=f'{"L" if p else "M"}{a[0]:.0f} {a[1]:.0f}L{b[0]:.0f} {b[1]:.0f}'; y+=step*R.uniform(.7,1.15); u+=1
    return f'<clipPath id="{k}"><path d="{d}"/></clipPath><g clip-path="url(#{k})"><path d="{p}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linejoin="round"/></g>'
def ln(d,col,w=6): return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def scrib(cx,cy,rx,ry,n,col,w=6):
    p='';a=0
    for i in range(n):
        a+=R.uniform(1.6,2.9); q=R.uniform(.55,1.06)
        x,y=cx+rx*q*math.cos(a),cy+ry*q*math.sin(a)
        p+=f'M{x:.0f} {y:.0f}' if not p else f'Q{cx+rx*1.0*math.cos(a-.8):.0f} {cy+ry*1.0*math.sin(a-.8):.0f} {x:.0f} {y:.0f}'
    return ln(p,col,w)
def kid(x,y,s,shirt,hair,smile=1):
    m='M-9 -104Q0 -94 9 -104' if smile else 'M-9 -97Q0 -106 9 -97'
    return f'<g transform="translate({x} {y}) scale({s})">'+ln('M-8 -40L-14 0L-24 0M8 -40L14 0L24 0','#2b3a8c',7)+hatch('M-16 -84L16 -84L24 -36L-24 -36Z',shirt,-26,-88,26,-34,8,8)+ln('M-16 -84L16 -84L24 -36L-24 -36Z',shirt,5)+ln('M-15 -76L-40 -56M15 -76L40 -56',shirt,6)+'<circle cx="0" cy="-108" r="23" fill="#ffffff"/>'+ln('M-22 -108C-22 -138 22 -138 22 -108C22 -80 -22 -80 -22 -108Z','#c9764a',5)+f'<circle cx="-8" cy="-112" r="3" fill="#222"/><circle cx="8" cy="-112" r="3" fill="#222"/>'+ln(m,'#d6322b',4)+hair+'</g>'
hr1=ln('M-22 -118L-16 -136L-8 -126L0 -140L8 -126L16 -138L22 -118','#5b3415',6)
hr2=ln('M-24 -86C-34 -140 -10 -140 0 -134C10 -140 34 -140 24 -86','#e8a21a',7)
hr3=ln('M-22 -120C-10 -138 10 -138 22 -120M-26 -120L30 -120','#d6322b',8)
hr4=ln('M-20 -122Q-28 -132 -18 -134Q-14 -146 -4 -136Q4 -148 12 -136Q26 -138 22 -122','#222222',6)
fE="font-family: 'Gochi Hand', 'Comic Sans MS', cursive"
c=FL+'<rect width="560" height="700" fill="#fffdf6"/><g filter="url(#cr)">'
c+=hatch('M0 120H560V210C420 190 200 220 0 196Z','#7cc1ec',0,120,560,210,13,8,.05)
c+=scrib(382,350,128,140,70,'#1d1d1f',7)+scrib(388,350,100,108,50,'#1d1d1f',8)+scrib(385,360,58,66,46,'#1d1d1f',10)
for x0,xx in((290,'M290 440C270 500 262 540 236 566'),(340,'M340 470C336 520 330 550 322 590'),(420,'M420 474C430 520 432 560 440 596'),(470,'M470 440C500 490 512 530 540 560'),(262,'M262 330C220 330 190 360 172 410'),(500,'M500 320C530 300 540 270 552 230')): c+=ln(xx,'#1d1d1f',10)
c+='</g><circle cx="342" cy="324" r="25" fill="#fffdf6"/><circle cx="426" cy="316" r="33" fill="#fffdf6"/><g filter="url(#cr)">'+'<circle cx="342" cy="326" r="8" fill="#d6322b"/><circle cx="424" cy="318" r="10" fill="#d6322b"/>'
c+=hatch('M0 570C160 552 400 580 560 560V640C400 650 160 636 0 644Z','#3fa34a',0,555,560,650,11,11,.12)
c+=hatch('M34 470H132V572H34Z','#e8842c',34,470,132,572,9,9)+ln('M34 470H132V572H34Z','#a34c12',6)+hatch('M20 472L84 408L146 472Z','#d6322b',20,408,146,472,9,9)+ln('M20 472L84 408L146 472Z','#a11d18',6)+ln('M70 572V526H98V572','#5b3415',6)
for a in((172,622,.74,'#2b6fd6',hr1),(236,626,.72,'#c33fa0',hr2),(300,622,.76,'#e8421f',hr3),(362,626,.58,'#e8a21a',hr4)): c+=kid(*a[:3],a[3],a[4],1 if a[0]!=362 else 0)
c+='</g>'
col=['#d6322b','#2b6fd6','#3fa34a','#e8842c','#c33fa0','#7a45c2','#d6322b','#2b6fd6','#3fa34a','#e8842c']
ttl=''.join(f'<span style="color: {q}">{ch}</span>' for ch,q in zip("It’s coming",['#d6322b','#d6322b','#1d1d1f','#2b6fd6','#fff','#3fa34a','#c33fa0','#d95f1f','#2b6fd6','#7a45c2','#d6322b']))
tape='<div style="position: absolute; left: {}px; top: {}px; width: 92px; height: 28px; background: rgba(250, 226, 140, .85); transform: rotate({}deg)"></div>'
cover='<div style="position: relative; flex: none; width: 560px; height: 700px; transform: rotate(-1.2deg)">'+box(560,700,svg(560,700,c)+t('h1',ttl,ab(0,14,560,fE+"; font-weight: 400; font-size: 122px; line-height: 1; text-align: center; white-space: nowrap; filter: url(#cr)"))+t('p',"A survival game for 1 to 4 players",ab(0,656,560,fE+"; text-align: center; font-size: 27px; line-height: 1; color: #1d1d1f")),"box-shadow: 0 10px 24px rgba(20, 30, 50, .3)")+tape.format(-34,-8,-32)+tape.format(500,-8,32)+'</div>'
h='<g filter="url(#cr)">'+hatch('M0 0H300V60H0Z','#7cc1ec',0,0,300,60,13,8,.08)+hatch('M0 214H300V260H0Z','#3fa34a',0,214,300,260,10,10,.2)+f'<g transform="translate(-10 14)">{kid(150,232,1.55,"#d6322b",hr3)}</g>'+ln('M206 166L246 60','#5b3415',13)+ln('M246 60L252 44','#1d1d1f',8)+ln('M34 214V160','#5b3415',10)+scrib(36,130,26,34,16,'#2f8a3c',7)+'</g>'
def sheet(inner,rot): return f'<div style="position: relative; flex: none; width: 300px; height: 440px; box-sizing: border-box; background: #fffdf6; box-shadow: 0 8px 18px rgba(20, 30, 50, .28); transform: rotate({rot}deg)">{inner}</div>'
hd=lambda x,q,s=56: t("h2",x,fE+f"; font-weight: 400; font-size: {s}px; line-height: 1; color: {q}")
pt=lambda x,s=24,q='#1d1d1f': t("p",x,f"font-size: {s}px; line-height: 1.2; color: {q}")
hunter=sheet(box(300,262,svg(300,270,h))+f'<div style="padding: 8px 22px; display: flex; flex-direction: column; gap: 8px"><div style="display: flex; justify-content: space-between; align-items: center">{hd("Hunter","#d6322b")}{hs("#d6322b")}</div>{pt(HT)}</div>'+tape.format(104,-14,-2),.8)
e='<g filter="url(#cr)">'+ln('M20 150H280','#5b3415',10)
for x,q in((40,'#3fa34a'),(88,'#e8842c')): e+=hatch(f'M{x} 96h36v50h-36z',q,x,96,x+36,146,7,7)+ln(f'M{x} 96h36v50h-36z',q,5)
e+=kid(212,196,1.12,'#7a45c2',hr4,0)+hatch('M150 100h36v50h-36z','#3fa34a',150,100,186,150,7,7)+ln('M150 100h36v50h-36z','#2c6a1e',5)+ln('M244 34C262 20 282 34 272 50C266 60 258 60 258 72M258 88v2','#d6322b',7)+'</g>'
opt=lambda x,q: t("p",x,f"font-size: 24px; line-height: 1; padding: 9px 12px; border: 4px solid {q}; border-radius: 14px 10px 16px 9px; color: #1d1d1f")
event=sheet(box(300,200,svg(300,200,e))+f'<div style="padding: 8px 22px; display: flex; flex-direction: column; gap: 10px">{hd("The thief","#7a45c2",52)}{pt(ET,23)}{opt(E1,"#d6322b")}{opt(E2,"#2b6fd6")}</div>'+tape.format(104,-14,3),-1)
cs=[]
for i in range(4):
    b='<rect width="155" height="240" fill="#fffdf6"/><g filter="url(#cr)">'+hatch('M0 178H155V240H0Z',['#6cc24a','#3fa34a','#c9764a','#a9d4ee'][i],0,178,155,240,10,10,.2)+ln('M78 190V120','#5b3415',10)
    if i<2: b+=scrib(78,104,36,34,24,['#8fd36a','#2f8a3c'][i],8)
    if i==0: b+=''.join(f'<circle cx="{x}" cy="{y}" r="6" fill="#e667a8"/>' for x,y in((58,92),(82,78),(98,104),(74,114),(20,186),(136,190)))
    if i==1: b+=ln('M128 66m-13 0a13 13 0 1 0 26 0a13 13 0 1 0 -26 0M128 44v-6M106 66h-8M150 66h5M112 50l-6 -6M112 82l-6 6','#e8a21a',6)
    if i==2: b+=ln('M78 130L50 96M78 126L104 88M64 112L66 88','#5b3415',6)+''.join(f'<circle cx="{x}" cy="{y}" r="6" fill="{q}"/>' for x,y,q in((44,92,'#d6322b'),(108,82,'#e8842c'),(66,82,'#e8a21a'),(30,140,'#d6322b'),(120,150,'#e8842c'),(104,182,'#e8a21a')))
    if i==3: b+=ln('M78 130L50 96M78 126L104 88','#5b3415',6)+''.join(ln(f'M{x-6} {y}h12M{x} {y-6}v12M{x-4} {y-4}l8 8','#5aa5d6',3) for x,y in((28,70),(66,62),(120,68),(24,120),(132,116),(96,146),(44,156)))
    b+='</g>'+''.join(f'<circle cx="{38+40*k}" cy="213" r="13" fill="#fffdf6" stroke="#1d1d1f" stroke-width="3"/>' for k in range(3))
    cs.append(b)
cs[0]+='<circle cx="38" cy="213" r="7" fill="#d6322b"/>'; cs[1]+=cubes(46,174,11)
st=strip(cs,"box-shadow: 0 8px 18px rgba(20, 30, 50, .28); transform: rotate(.4deg)",[ab(14,10,136,fE+f"; font-size: 36px; line-height: 1; color: {q}") for q in('#2f8a3c','#d95f1f','#a34c12','#2b6fd6')])
OUT.append(("Crayon.dc.html","5. Drawn by the kids",page("Drawn by the kids","family=Gochi+Hand&family=Patrick+Hand","#5d7f9e","'Patrick Hand', 'Comic Sans MS', cursive","#1d1d1f",cover,hunter,event,st)))

# ================= 6 fog
def fogdefs(p,top,bot): return f'<linearGradient id="{p}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bot}"/></linearGradient>'
FB='<filter id="b3"><feGaussianBlur stdDeviation="3"/></filter><filter id="b1"><feGaussianBlur stdDeviation="1.2"/></filter><filter id="b20" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="22"/></filter><radialGradient id="lamp"><stop offset="0" stop-color="#ffe2a0"/><stop offset=".25" stop-color="#ffb347" stop-opacity=".75"/><stop offset="1" stop-color="#ffb347" stop-opacity="0"/></radialGradient>'
def ridge(y,amp,col,f='',w=560,h=700,seed=0):
    pts=[(x,y+amp*(math.sin(x/61+seed)+.6*math.sin(x/23+seed*2)+.25*math.sin(x/9))) for x in range(0,w+20,14)]
    return f'<path d="M0 {h}'+''.join(f'L{x} {yy:.0f}' for x,yy in pts)+f'V{h}Z" fill="{col}" {f}/>'
c=f'<defs>{FB}{fogdefs("fg","#4d5a5f","#dfe3dc")}<linearGradient id="leg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3c484d" stop-opacity="0"/><stop offset=".3" stop-color="#3c484d" stop-opacity=".55"/><stop offset="1" stop-color="#5d6a6d" stop-opacity=".85"/></linearGradient><linearGradient id="leg2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4d5a5f" stop-opacity="0"/><stop offset=".5" stop-color="#7a878a" stop-opacity=".5"/><stop offset="1" stop-color="#98a3a3" stop-opacity=".6"/></linearGradient></defs><rect width="560" height="700" fill="url(#fg)"/>'
c+='<g filter="url(#b3)"><path d="M300 0L322 0L352 250L340 480L330 480L328 250Z" fill="url(#leg2)"/><path d="M470 0L496 0L540 230L520 470L510 470L516 232Z" fill="url(#leg2)"/></g>'
c+=ridge(470,9,'#b3bcb8','filter="url(#b3)"',seed=1)
c+='<g filter="url(#b1)"><path d="M196 0L236 0C230 90 214 170 196 262L206 272L196 288C178 380 166 460 150 548L134 548C142 450 154 370 172 286L164 270L176 258C190 170 196 90 196 0Z" fill="url(#leg)"/><path d="M396 0L436 0C444 90 440 180 428 268L438 278L426 294C430 390 440 470 456 556L440 556C420 470 408 380 404 292L396 276L408 264C412 180 406 90 396 0Z" fill="url(#leg)"/></g>'
c+='<ellipse cx="280" cy="520" rx="380" ry="46" fill="#e6e9e2" opacity=".75" filter="url(#b20)"/>'
c+=f'<path d="{trees(22,-10,570,lambda x:566,lambda:R.uniform(30,74))}" fill="#66736f" filter="url(#b1)"/>'+'<ellipse cx="260" cy="572" rx="360" ry="24" fill="#dfe3dc" opacity=".8" filter="url(#b20)"/>'
c+=ridge(612,4,'#1c2424',seed=3)+f'<path d="{trees(7,-14,120,lambda x:640,lambda:R.uniform(120,230))}{trees(5,470,575,lambda x:640,lambda:R.uniform(100,200))}" fill="#1c2424"/>'
c+='<circle cx="306" cy="588" r="86" fill="url(#lamp)"/>'
for x,s,f in((262,.42,1),(284,.46,1),(326,.44,-1),(346,.32,-1)): c+=person(x,616,s,'fill="#0e1414"',f)
c+='<circle cx="306" cy="590" r="5" fill="#fff3d0"/><path d="M294 578L306 590" stroke="#0e1414" stroke-width="2.5"/>'
fF="font-family: 'Jost', 'Century Gothic', sans-serif"
cover=box(560,700,svg(560,700,c)+t('h1',"It’s coming",ab(0,312,560,fF+"; font-weight: 400; font-size: 82px; line-height: 1; text-align: center; color: #141b1b; letter-spacing: 2px"))+t('p',"A survival game for 1 to 4 players",ab(0,662,560,"text-align: center; font-size: 17px; line-height: 1; color: #e6e9e2")))
h=f'<defs>{fogdefs("fh","#5d6a6d","#dfe3dc")}<clipPath id="bc"><path d="{BUST}"/></clipPath></defs><rect width="300" height="270" fill="url(#fh)"/><path d="{trees(12,-5,305,lambda x:200,lambda:R.uniform(60,140))}" fill="#7f8b89" filter="url(#b3)"/><ellipse cx="150" cy="190" rx="200" ry="40" fill="#e6e9e2" opacity=".7" filter="url(#b20)"/>'+rifle('fill="#131a1a"','fill="#131a1a"')+f'<path d="{BUST}" fill="#1c2424"/><g clip-path="url(#bc)"><path d="{BUST}" fill="none" stroke="#ffb347" stroke-width="13" opacity=".85" transform="translate(7 3)" filter="url(#b3)"/><path d="M-20 0H190V300H-20Z" fill="#1c2424" filter="url(#b20)"/></g><path d="{FACE}" fill="#0b1010"/><path d="M164 78C176 90 178 116 164 136C170 116 170 96 164 78Z" fill="#e0954a" filter="url(#b1)"/>'
dk="background: #141b1b; color: #e6e9e2"
hd=lambda x,s=40: t("h2",x,f"font-weight: 300; font-size: {s}px; line-height: 1.1; letter-spacing: .5px; color: #ffffff")
hunter=box(300,440,box(300,270,svg(300,270,h))+f'<div style="padding: 16px 22px; display: flex; flex-direction: column; gap: 10px"><div style="display: flex; justify-content: space-between; align-items: center">{hd("Hunter")}{hs("#ffb347")}</div>{t("p",HT,"font-size: 18px; line-height: 1.4")}</div>',dk)
e='<defs><linearGradient id="dr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffcf7a"/><stop offset="1" stop-color="#e8953a"/></linearGradient></defs><rect width="300" height="210" fill="#141b1b"/><path d="M190 20L262 34V186L190 178Z" fill="url(#dr)"/><path d="M190 178L262 186L170 210H-30Z" fill="#ffb347" opacity=".34" filter="url(#b3)"/><path d="M190 20L262 34V186L190 178Z" fill="#ffb347" opacity=".5" filter="url(#b20)"/>'+f'<g transform="translate(-6 2)">{person(228,184,1.22,chr(102)+"ill=\"#0b1010\"")}<path d="M200 98h40v32h-40z" fill="#0b1010"/></g>'+''.join(f'<path d="M{x} 96h22v32h-22z" fill="#3a4646"/>' for x in(22,50,106))+'<path d="M8 128H150V134H8Z" fill="#4d5a5f"/><path d="M8 62H150V67H8Z" fill="#3a4646"/>'
o6=lambda bg,co,x:t("p",x,f"font-size: 18px; line-height: 1; padding: 12px 14px; background: {bg}; color: {co}")
event=box(300,440,box(300,200,svg(300,210,e))+f'<div style="padding: 14px 22px; display: flex; flex-direction: column; gap: 10px">{hd("The thief")}{t("p",ET,"font-size: 18px; line-height: 1.3")}{o6("#ffb347","#141b1b",E1)}{o6("#dfe3dc","#141b1b",E2)}</div>',dk)
cs=[]
for i,(a,b_,m,d) in enumerate((('#8aa39a','#e3eadf','#9db3a5','#2a3a33'),('#b59a68','#f3e6c4','#cbb283','#3a3422'),('#8a6a5c','#ecd3bd','#b18a74','#33241f'),('#6d7f8c','#f2f5f6','#aab9c2','#26313a'))):
    b=f'<defs>{fogdefs(f"s{i}",a,b_)}</defs><rect width="155" height="240" fill="url(#s{i})"/><path d="M{100-i*2} 0h12l{6} 86l-8 76h-7l2 -76Z" fill="{d}" opacity="{.1+.17*i:.2f}" filter="url(#b1)"/><path d="{trees(9,0,155,lambda x:166,lambda:R.uniform(24,54))}" fill="{m}" filter="url(#b1)"/><ellipse cx="78" cy="168" rx="120" ry="12" fill="{b_}" filter="url(#b3)"/><path d="{trees(4,0,155,lambda x:192,lambda:R.uniform(50,90))}M0 190H155V240H0Z" fill="{d}"/>'+''.join(f'<circle cx="{38+40*k}" cy="215" r="10" fill="none" stroke="#e6e9e2" stroke-width="1.8"/>' for k in range(3))
    cs.append(b)
cs[0]+='<circle cx="38" cy="215" r="26" fill="url(#lamp)"/><circle cx="38" cy="215" r="5" fill="#fff3d0"/>'; cs[1]+=cubes(46,178,11)
st=strip(cs,"",ab(14,14,136,"font-size: 26px; font-weight: 400; line-height: 1; color: #141b1b"))
OUT.append(("Fog.dc.html","6. Shapes in the fog",page("Shapes in the fog","family=Jost:wght@300;400;500","#c3cac5","Jost, 'Century Gothic', sans-serif","#141b1b",cover,hunter,event,st)))

# ================= 7 isometric
class I:
    def __init__(s,ox,oy,u): s.ox,s.oy,s.u=ox,oy,u
    def p(s,x,y,z=0): return f'{s.ox+(x-y)*s.u:.1f} {s.oy+(x+y)*s.u*.5-z*s.u*1.1:.1f}'
    def poly(s,pts,f,ex=''): return f'<path d="M'+'L'.join(s.p(*q) for q in pts)+f'Z" fill="{f}" {ex}/>'
    def bx(s,x,y,z,w,d,h,c): # c=(top,left,right)
        return s.poly([(x,y+d,z),(x+w,y+d,z),(x+w,y+d,z+h),(x,y+d,z+h)],c[1])+s.poly([(x+w,y,z),(x+w,y+d,z),(x+w,y+d,z+h),(x+w,y,z+h)],c[2])+s.poly([(x,y,z+h),(x+w,y,z+h),(x+w,y+d,z+h),(x,y+d,z+h)],c[0])
    def hut(s,x,y,w,d,h,wall,roof,z=0,door=1):
        o=s.poly([(x,y+d,z),(x+w,y+d,z),(x+w,y+d,z+h),(x,y+d,z+h)],wall[0])
        my=y+d/2; rh=h+.8*d*.75
        o+=s.poly([(x+w,y,z),(x+w,y+d,z),(x+w,y+d,z+h),(x+w,my,z+rh),(x+w,y,z+h)],wall[1])
        e=.14
        o+=s.poly([(x-e,y+d+e,z+h-.12),(x+w+e,y+d+e,z+h-.12),(x+w+e,my,z+rh+.05),(x-e,my,z+rh+.05)],roof[0])+s.poly([(x+w+e,y-e,z+h-.12),(x+w+e,my,z+rh+.05),(x+w+e,my,z+rh-.1),(x+w+e,y-e,z+h-.3)],roof[1])+s.poly([(x+w+e,y+d+e,z+h-.12),(x+w+e,my,z+rh+.05),(x+w+e,my,z+rh-.1),(x+w+e,y+d+e,z+h-.3)],roof[1])
        if door: o+=s.poly([(x+w,my-.2,z),(x+w,my+.2,z),(x+w,my+.2,z+.62*h),(x+w,my-.2,z+.62*h)],'#4a2b4f')
        for k in range(int(w/.55)):
            a=x+.22+k*.55; o+=s.poly([(a,y+d,z+.3*h),(a+.26,y+d,z+.3*h),(a+.26,y+d,z+.68*h),(a,y+d,z+.68*h)],'#ffe38a')
        return o
    def tr(s,x,y,h=1,c=('#3f9d6a','#2f7d58')):
        px,py=map(float,s.p(x,y).split()); k=s.u*h; o=f'<ellipse cx="{px+k*.12:.1f}" cy="{py:.1f}" rx="{k*.42:.1f}" ry="{k*.2:.1f}" fill="#2a2350" opacity=".22"/><path d="M{px-k*.07:.1f} {py:.1f}v{-k*.3:.1f}h{k*.14:.1f}v{k*.3:.1f}Z" fill="#7a4a3a"/>'
        for q,yy in((.42,.22),(.34,.55),(.24,.88)):
            o+=f'<path d="M{px-k*q:.1f} {py-k*yy:.1f}Q{px:.1f} {py-k*yy+k*.2:.1f} {px+k*q:.1f} {py-k*yy:.1f}L{px:.1f} {py-k*(yy+.62):.1f}Z" fill="{c[0]}"/><path d="M{px+k*.06:.1f} {py-k*yy+k*.09:.1f}Q{px+k*.25:.1f} {py-k*yy+k*.07:.1f} {px+k*q:.1f} {py-k*yy:.1f}L{px:.1f} {py-k*(yy+.62):.1f}Z" fill="{c[1]}"/>'
        return o
    def peg(s,x,y,c,h=1):
        px,py=map(float,s.p(x,y).split()); return peg(px,py,s.u*h/60,c)
def peg(px,py,k,c,face=0):
    a,b=c
    return f'<g transform="translate({px:.1f} {py:.1f}) scale({k:.3f})"><ellipse cx="5" cy="0" rx="21" ry="9" fill="#2a2350" opacity=".28"/><path d="M-17 -3C-17 8 17 8 17 -3L10 -42C8 -50 -8 -50 -10 -42Z" fill="{a}"/><path d="M4 5C12 4 17 1 17 -3L10 -42C9 -46 6 -48 3 -48C8 -30 8 -10 4 5Z" fill="{b}"/><circle cx="0" cy="-57" r="15" fill="#f6cfa8"/><path d="M4 -71.500A15 15 0 0 1 4 -42.500C12 -50 12 -64 4 -71.500Z" fill="#dba37c"/></g>'
RD,BL,YE,VI=('#f2594b','#c93a3a'),('#3f7de0','#2b5cb5'),('#ffc531','#e09a1a'),('#9a5bd6','#7440ad')
WL=('#ffe9c9','#e6bf97');RF=('#f2594b','#b8343a');RF2=('#3f7de0','#2b5cb5');RF3=('#ffb52e','#d98618')
def land(I_,n,g,dirt=('#b8745a','#96584a'),h=.7): return I_.bx(0,0,-h,n,n,h,(g,dirt[0],dirt[1]))+I_.poly([(0,n,0),(n,n,0),(n,n,-.14),(0,n,-.14)],'#5fae5f')+I_.poly([(n,0,0),(n,n,0),(n,n,-.14),(n,0,-.14)],'#4a9553')
S=I(280,226,40)
c='<defs><linearGradient id="ib" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5a4fb0"/><stop offset="1" stop-color="#b59cf0"/></linearGradient><clipPath id="top"><path d="M'+'L'.join(S.p(*q) for q in((0,0),(6.4,0),(6.4,6.4),(0,6.4)))+'Z"/></clipPath></defs><rect width="560" height="700" fill="url(#ib)"/><path d="M0 700V610C60 560 110 520 280 520S500 560 560 610V700Z" fill="#2a2350"/><path d="M196 596C214 578 244 584 254 604C236 616 208 614 196 596ZM364 596C346 578 316 584 306 604C324 616 352 614 364 596Z" fill="#ffd45e"/><circle cx="231" cy="597" r="6" fill="#2a2350"/><circle cx="329" cy="597" r="6" fill="#2a2350"/>'
c+=land(S,6.4,'#8fd673')
c+=S.poly([(2.7,0,0),(3.3,0,0),(3.3,6.4,0),(2.7,6.4,0)],'#e9cf9a')+S.poly([(0,3.2,0),(6.4,3.2,0),(6.4,3.7,0),(0,3.7,0)],'#e9cf9a')
# farm
for k in range(4): c+=S.poly([(4,4.2+k*.45,0),(6,4.2+k*.45,0),(6,4.45+k*.45,0),(4,4.45+k*.45,0)],'#a8654a')
wc=('#c98a5e','#a86a48','#8a5238')
for k in range(11):
    c+=S.bx(.02+k*.58,0,0,.5,.16,.62,wc)
for k in range(1,11): c+=S.bx(0,.02+k*.58,0,.16,.5,.62,wc)
items=[(1+1,S.hut(.7,.7,1.6,1.3,.8,WL,RF)),(5.6,S.hut(4,1,1.5,1.2,.8,WL,RF2)),(5.4,S.hut(.7,4.2,1.5,1.3,.8,WL,RF3))]
for x,y,hh in((3.7,.6,1),(5.9,.6,1.15),(.5,2.8,1),(6,2.7,.95),(2.7,5.9,1),(.6,6,.9)): items.append((x+y,S.tr(x,y,hh)))
for x,y,q in((3.4,2.7,RD),(2.5,3.6,BL),(3.7,3.95,YE),(4.5,3.2,VI)): items.append((x+y,S.peg(x,y,q,.8)))
fx,fy=map(float,S.p(3.35,3.4).split())
items.append((6.7,f'<circle cx="{fx}" cy="{fy-8}" r="46" fill="#ffd45e" opacity=".32"/><path d="M{fx-12} {fy+4}l24 -8M{fx-12} {fy-4}l24 8" stroke="#6b3a2c" stroke-width="6" stroke-linecap="round"/><path d="M{fx} {fy}c-16 -4 -10 -20 0 -34c10 14 16 30 0 34Z" fill="#ff8a1f"/><path d="M{fx} {fy}c-8 -2 -5 -10 0 -18c5 8 8 16 0 18Z" fill="#ffe38a"/>'))
for k in range(4):
    for j in range(5): items.append((8.5+k*.45+j*.4,'<circle cx="%s" cy="%s" r="5" fill="#4fb84f"/>'%tuple(S.p(4.2+j*.4,4.32+k*.45,.08).split())))
c+=''.join(b for a,b in sorted(items,key=lambda q:q[0]))
fG="font-family: 'Lilita One', 'Arial Rounded MT Bold', sans-serif"
cover=box(560,700,svg(560,700,c)+t('h1',"It’s coming",ab(0,44,560,fG+"; font-weight: 400; font-size: 100px; line-height: 1; text-align: center; color: #ffffff"))+t('p',"A survival game for 1 to 4 players",ab(0,650,560,"text-align: center; font-size: 20px; line-height: 1; font-weight: 700; color: #ffffff")),"border-radius: 18px")
H=I(150,150,38)
h='<rect width="300" height="270" fill="#ffd45e"/>'+land(H,3.4,'#8fd673',h=.5)+H.tr(.6,.7,1.5)+H.tr(2.8,.5,1.2)+H.tr(.5,2.6,1.15)+'<g transform="translate(188 140) rotate(28)"><path d="M-5 -96h8v70h-8zM-8 -30h14l4 48h-16z" fill="#6b3a2c"/><path d="M-7 -60h12v6h-12z" fill="#2a2350"/></g>'+peg(150,226,2.1,RD)+'<path d="M118 100C118 62 182 62 182 100Z" fill="#c93a3a"/><path d="M112 96H190C198 96 198 106 190 106H112C104 106 104 96 112 96Z" fill="#8f2830"/><circle cx="143" cy="114" r="3.6" fill="#2a2350"/><circle cx="160" cy="114" r="3.6" fill="#2a2350"/>'
wh="background: #ffffff; border-radius: 18px"
hunter=box(300,440,box(300,270,svg(300,270,h))+f'<div style="padding: 14px 20px; display: flex; flex-direction: column; gap: 8px"><div style="display: flex; justify-content: space-between; align-items: center">{t("h2","Hunter",fG+"; font-weight: 400; font-size: 42px; line-height: 1; color: #c93a3a")}{hs("#f2594b")}</div>{t("p",HT,"font-size: 18px; line-height: 1.35; font-weight: 600")}</div>',wh)
E_=I(150,66,40)
e='<rect width="300" height="210" fill="#b59cf0"/>'+land(E_,3,'#8fd673',h=.4)+E_.hut(.3,.4,1.7,1.5,1,WL,RF2)+''.join(E_.bx(x,y,z,.42,.42,.42,('#8fe07a','#5cb850','#3f9440')) for x,y,z in((.4,2.3,0),(.95,2.3,0),(.68,2.3,.42)))+E_.bx(2.35,1.2,0,.42,.42,.42,('#8fe07a','#5cb850','#3f9440'))+E_.peg(2.75,2.1,VI,1.25)
o7=lambda bg,x:t("p",x,f"font-size: 18px; line-height: 1; font-weight: 700; padding: 12px 14px; border-radius: 12px; background: {bg}; color: #ffffff")
event=box(300,440,box(300,206,svg(300,210,e))+f'<div style="padding: 14px 20px; display: flex; flex-direction: column; gap: 9px">{t("h2","The thief",fG+"; font-weight: 400; font-size: 42px; line-height: 1; color: #5a4fb0")}{t("p",ET,"font-size: 18px; line-height: 1.3; font-weight: 600")}{o7("#c93a3a",E1)}{o7("#5a4fb0",E2)}</div>',wh)
cs=[]
for i,(bg,g,tc) in enumerate((('#bfeadf','#a5e07f',('#ff9ec4','#e87aa8')),('#ffe08a','#7fcf62',('#3f9d6a','#2f7d58')),('#ffb98a','#d9b35c',('#f0803c','#cf5c2a')),('#7f8fe0','#f3f7ff',('#dbe7fb','#a9bfe8')))):
    T=I(78,96,24); b=f'<rect width="155" height="240" fill="{bg}"/>'+T.bx(0,0,-.6,2.7,2.7,.6,(g,'#b8745a','#96584a'))+T.tr(.6,.6,1.35,tc)+T.hut(1.1,.8,1.1,.9,.6,WL,RF if i<3 else ('#ffffff','#c5d3ef'))+T.tr(.6,2.1,1.1,tc)
    b+=T.bx(1.75,2.05,0,.45,.45,.4,('#a8654a','#8a4c38','#6b3a2c')) if i!=1 else ''
    b+=''.join(f'<circle cx="{38+40*k}" cy="215" r="13" fill="#ffffff" opacity=".9"/>' for k in range(3)); cs.append(b)
cs[0]+='<circle cx="38" cy="215" r="8" fill="#f2594b"/>'; cs[1]+=cubes(46,186,11)
st=strip(cs,"border-radius: 18px",ab(14,14,136,fG+"; font-size: 28px; line-height: 1; color: #2a2350"))
OUT.append(("Toybox.dc.html","7. Tiny camp",page("Tiny camp","family=Lilita+One&family=Nunito:wght@600;700","#ebe4ff","Nunito, 'Trebuchet MS', sans-serif","#2a2350",cover,hunter,event,st)))

# ================= 8 safety card
N,O,SK='#12295c','#ff6a13','#cfe6f7'
fH="font-family: Overpass, 'Trebuchet MS', sans-serif"
def fig(x,y,s,arm='',fill='#ffffff',shirt='#8fb8dc',flip=1,face=''):
    a=arm or 'M-15 -74L-24 -44M15 -74L24 -44'
    return f'<g transform="translate({x} {y}) scale({s*flip} {s})" stroke="{N}" stroke-width="3.500" stroke-linejoin="round" stroke-linecap="round"><path d="M-13 -40L-14 0H-3L0 -30L3 0H14L13 -40Z" fill="{N}"/><path d="M-13 -80C-17 -80 -19 -76 -18 -70L-15 -36H15L18 -70C19 -76 17 -80 13 -80Z" fill="{shirt}"/><path d="{a}" fill="none" stroke-width="13"/><path d="{a}" fill="none" stroke="{fill}" stroke-width="7"/><circle cx="0" cy="-98" r="14" fill="{fill}"/>{face}</g>'
def arrow(d,hx,hy,r,c=O): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="9"/><path d="M-4 -14L18 0L-4 14Z" fill="{c}" transform="translate({hx} {hy}) rotate({r})"/>'
def no(x,y,r): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ffffff" stroke="{O}" stroke-width="6"/><path d="M{x-r*.42} {y-r*.42}L{x+r*.42} {y+r*.42}M{x+r*.42} {y-r*.42}L{x-r*.42} {y+r*.42}" stroke="{O}" stroke-width="6" stroke-linecap="round"/>'
def yes(x,y,r): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{N}"/><path d="M{x-r*.45} {y}L{x-r*.1} {y+r*.4}L{x+r*.5} {y-r*.4}" stroke="#ffffff" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
def panel(x,y,w,hh,inner,num,bg=SK): 
    nid[0]+=1;k=f'p{nid[0]}'
    return f'<clipPath id="{k}"><rect x="{x}" y="{y}" width="{w}" height="{hh}" rx="14"/></clipPath><g clip-path="url(#{k})"><rect x="{x}" y="{y}" width="{w}" height="{hh}" fill="{bg}"/>{inner}</g><rect x="{x}" y="{y}" width="{w}" height="{hh}" rx="14" fill="none" stroke="{N}" stroke-width="3.500"/><circle cx="{x+26}" cy="{y+26}" r="15" fill="{N}"/>'
big=f'<path d="M0 430H560V480H0Z" fill="#9cc7e8"/><path d="M560 160C470 150 392 190 372 262C352 334 372 400 400 432H560Z" fill="{N}"/><path d="M446 432C410 380 402 290 440 220C460 186 500 168 560 168V432Z" fill="#1d3c7d"/><circle cx="452" cy="262" r="26" fill="#ffffff"/><circle cx="446" cy="264" r="10" fill="{O}"/>'
surp='<path d="M-6 -99h.1M5 -99h.1" stroke-width="4"/><circle cx="0" cy="-91" r="2" fill="#12295c" stroke-width="2"/>'
calm='<path d="M-6 -100h.1M5 -100h.1" stroke-width="4"/><path d="M-5 -93Q0 -89 5 -93" fill="none" stroke-width="2.500"/>'
big+=''.join(fig(x,452,1.08,'',q,sh,1,calm) for x,q,sh in((100,'#f3c9a5','#ffffff'),(158,'#8a5a3c',O),(216,'#e0a878','#ffffff'),(274,'#fbe0c8',O)))+arrow('M250 292H112',104,292,180)
c='<rect width="560" height="700" fill="#ffffff"/>'+panel(30,192,500,280,big,1)
a1=f'<path d="M30 596H190V660H30Z" fill="#9cc7e8"/>'+fig(134,640,.96,'M-15 -74L-34 -60L-20 -88M15 -74L24 -44','#8a5a3c',O,1,calm)+f'<path d="M66 562h28v34h-28z" fill="#ffffff" stroke="{N}" stroke-width="3.500"/><path d="M66 572h28v14h-28z" fill="{O}"/>'
a2=f'<circle cx="250" cy="560" r="25" fill="#ffffff" stroke="{N}" stroke-width="4"/><circle cx="310" cy="560" r="25" fill="#ffffff" stroke="{N}" stroke-width="4"/><circle cx="250" cy="560" r="15" fill="{O}"/><circle cx="310" cy="560" r="15" fill="{O}"/>'+yes(280,614,18)
a3=f'<path d="M370 596H530V660H370Z" fill="#9cc7e8"/><path d="M530 500C480 510 470 580 490 640H530Z" fill="{N}"/>'+fig(424,640,.96,'M-15 -74L-24 -44M15 -74L32 -92L26 -120','#e0a878','#ffffff',1,calm)+no(500,522,18)
c+=panel(30,492,155,150,a1,2)+panel(202,492,156,150,a2,3)+panel(375,492,155,150,a3,4)
nums=''.join(t('span',str(k+1),ab(x,y,30,"font-size: 18px; line-height: 30px; font-weight: 800; text-align: center; color: #ffffff")) for k,(x,y) in enumerate(((41,204),(41,504),(213,504),(386,504))))
cover=box(560,700,svg(560,700,c)+f'<div style="position: absolute; left: 0; top: 0; width: 560px; height: 26px; background: {O}"></div>'+t('h1',"It’s coming",ab(30,50,500,f"font-weight: 900; font-size: 88px; line-height: 1; letter-spacing: -2.5px; color: {N}"))+t('p',"Please remain calm",ab(32,142,500,f"font-size: 27px; line-height: 1; font-weight: 600; color: {N}"))+nums+t('p',"A survival game for 1 to 4 players",ab(30,662,500,f"font-size: 18px; line-height: 1; font-weight: 700; color: {N}")),"border-radius: 18px")
h=f'<rect width="300" height="270" fill="{SK}"/><path d="M0 216H300V270H0Z" fill="#9cc7e8"/><g transform="translate(-14 0)">'+f'<g transform="translate(196 118) rotate(-72) scale(.95)"><path d="M-70 -7L20 -7L128 -4L128 4L30 5L4 9L-8 22L-18 20L-12 9L-40 12L-78 22L-82 -2Z" fill="#ffffff" stroke="{N}" stroke-width="5" stroke-linejoin="round"/></g>'+fig(140,250,1.9,'M-15 -74L-28 -44M15 -74L36 -66L34 -88','#e0a878',O,1,calm+f'<path d="M-15 -102C-15 -118 15 -118 15 -102L24 -102Z" fill="{O}"/>')+'</g>'
wh="background: #ffffff; border-radius: 18px"
hunter=box(300,440,box(300,262,svg(300,270,h))+f'<div style="padding: 16px 22px; display: flex; flex-direction: column; gap: 10px"><div style="display: flex; justify-content: space-between; align-items: center">{t("h2","Hunter",f"font-weight: 900; font-size: 38px; line-height: 1; letter-spacing: -1px; color: {N}")}{hs(O)}</div>{t("p",HT,"font-size: 18px; line-height: 1.4; font-weight: 600")}</div>',wh)
shelf=lambda x,y:f'<path d="M{x} {y}h24v32h-24z" fill="#ffffff" stroke="{N}" stroke-width="3.500"/><path d="M{x} {y+9}h24v14h-24z" fill="{O}"/>'
e=f'<rect width="300" height="200" fill="{SK}"/><path d="M0 164H300V200H0Z" fill="#9cc7e8"/><path d="M18 112H146" stroke="{N}" stroke-width="6" stroke-linecap="round"/>'+shelf(28,77)+shelf(60,77)+f'<path d="M100 77h24v32h-24z" fill="none" stroke="{N}" stroke-width="3" stroke-dasharray="5 5"/>'+fig(214,184,1.18,'M-15 -74L-26 -56L-4 -54M15 -74L26 -56L6 -52','#fbe0c8','#ffffff',1,surp)+f'<g transform="translate(202 104)">{shelf(0,0)}</g>'+arrow('M116 52C136 22 160 24 172 44',173,50,62)
o8=lambda bg,co,x:t("p",x,f"font-size: 18px; line-height: 1; font-weight: 700; padding: 13px 14px 10px; border-radius: 10px; border: 3px solid {N}; background: {bg}; color: {co}")
event=box(300,440,box(300,200,svg(300,200,e))+f'<div style="padding: 16px 22px; display: flex; flex-direction: column; gap: 10px">{t("h2","The thief",f"font-weight: 900; font-size: 38px; line-height: 1; letter-spacing: -1px; color: {N}")}{t("p",ET,"font-size: 18px; line-height: 1.3; font-weight: 600")}{o8(O,N,E1)}{o8("#ffffff",N,E2)}</div>',wh)
cs=[]
g=f'stroke="{N}" stroke-width="3.500" stroke-linejoin="round" stroke-linecap="round"'
for i,bg in enumerate(('#d3efc9','#fff0b8','#ffd9bd','#cfe6f7')):
    b=f'<rect width="155" height="240" fill="{bg}"/><path d="M0 180H155V240H0Z" fill="{["#9fd58c","#ffd75e","#ffab73","#ffffff"][i]}"/>'
    b+=[fig(78,182,.98,'M-15 -74L-30 -56M15 -74L30 -56','#e0a878','#8fd07a',1,calm)+f'<path d="M20 180v-20M20 166c-10 0 -10 -10 -10 -12c8 0 10 6 10 12c0 -6 4 -12 12 -12c0 6 -4 12 -12 12M134 180v-16M134 170c-8 0 -8 -8 -8 -10c6 0 8 4 8 10c0 -6 4 -10 10 -10c0 6 -4 10 -10 10" fill="#8fd07a" {g}/>',
        f'<circle cx="128" cy="72" r="15" fill="{O}" {g}/>'+fig(70,182,.98,'M-15 -74L-26 -56L-14 -92M15 -74L24 -44','#8a5a3c','#ffffff',1,calm),
        fig(70,182,.98,'','#fbe0c8',O,1,surp)+''.join(f'<path d="M{x} {y}q10 -10 18 0q-8 10 -18 0Z" fill="{O}" {g}/>' for x,y in((16,80),(112,70),(120,120),(12,136),(104,164))),
        fig(78,182,.98,'M-15 -74L-10 -54L6 -62M15 -74L10 -58L-6 -56','#e0a878','#6f9fd0',1,surp+f'<path d="M-15 -103C-15 -120 15 -120 15 -103Z" fill="{O}"/>')+''.join(f'<path d="M{x-6} {y}h12M{x} {y-6}v12" {g} fill="none"/>' for x,y in((24,72),(130,66),(18,126),(138,118)))][i]
    b+=''.join(f'<circle cx="{38+40*k}" cy="214" r="12" fill="#ffffff" stroke="{N}" stroke-width="3.500"/>' for k in range(3))
    if i: b+=f'<path d="M0 0V240" stroke="{N}" stroke-width="3.500"/>'
    cs.append(b)
cs[0]+=f'<circle cx="38" cy="214" r="6.500" fill="{O}"/>'; cs[1]+=cubes(46,184,11)
st=strip(cs,"border-radius: 18px",ab(16,18,130,f"font-weight: 900; font-size: 25px; line-height: 1; letter-spacing: -.5px; color: {N}"))
OUT.append(("Safety.dc.html","8. In the event of IT",page("In the event of IT","family=Overpass:wght@600;700;800;900","#a9cdea",fH.split(': ')[1],N,cover,hunter,event,st)))
import os,subprocess
from PIL import Image
im=Image.new('RGB',(2720,1640))
for i,(f,n,s) in enumerate(OUT):
    open('/home/user/look/project/'+f,'w').write(s); k=f[:-8]
    open(f'peek/{k}.html','w').write(re.sub(r'<script.*support.js.*','',s))
    subprocess.run(f'google-chrome --headless --no-sandbox --disable-gpu --hide-scrollbars --window-size=1360,820 --virtual-time-budget=6000 --screenshot=peek/{k}.png file://{os.getcwd()}/peek/{k}.html',shell=True,capture_output=True)
    im.paste(Image.open(f'peek/{k}.png'),((i%2)*1360,i//2*820))
im.resize((2000,1206)).save('peek/r2.png')
