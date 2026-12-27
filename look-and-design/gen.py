import random,json,math,datetime
R=random.Random(7)
def page(title,fonts,bg,font,ink,cover,hunter,event,strip):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{fonts}&display=swap">
<style>
body{{margin:0}}
a{{color:#444}}a:hover{{color:#111}}
</style>
</helmet>
<div style="width: 1360px; height: 820px; box-sizing: border-box; padding: 60px; display: flex; gap: 60px; background: {bg}; font-family: {font}; color: {ink}">
{cover}
<div style="display: flex; flex-direction: column; gap: 20px; width: 620px">
<div style="display: flex; gap: 20px">
{hunter}
{event}
</div>
{strip}
</div>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1360,"height":820}}}}'>
class Component extends DCLogic {{
renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>
'''
def svg(w,h,b,style="position: absolute; inset: 0"): return f'<svg aria-hidden="true" width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="{style}; display: block">{b}</svg>'
def box(w,h,inner,extra=""): return f'<div style="position: relative; flex: none; width: {w}px; height: {h}px; overflow: hidden; box-sizing: border-box; {extra}">{inner}</div>'
def t(tag,txt,style): return f'<{tag} style="margin: 0; {style}">{txt}</{tag}>'
def ab(x,y,w,rest): return f'position: absolute; left: {x}px; top: {y}px; width: {w}px; {rest}'
# standing person, feet at 0,0, ~100 tall
P='M-9 -100C-9 -110 9 -110 9 -100C10 -92 7 -88 5 -86L6 -82C16 -80 19 -74 20 -64L23 -42L16 -40L12 -58L13 -34L12 0L3 0L0 -32L-3 0L-12 0L-13 -34L-12 -58L-16 -40L-23 -42L-20 -64C-19 -74 -16 -80 -6 -82L-5 -86C-7 -88 -10 -92 -9 -100Z'
def person(x,y,s,a,flip=1): return f'<path d="{P}" transform="translate({x} {y}) scale({s*flip} {s})" {a}/>'
# hunter bust, 300x260 area: hood, shoulders ; rifle over shoulder
BUST='M150 40C115 40 98 70 100 105C101 125 92 140 78 152C48 162 34 190 28 270L272 270C266 190 252 162 222 152C208 140 199 125 200 105C202 70 185 40 150 40Z'
FACE='M150 68C128 68 120 86 121 106C122 130 136 146 150 146C164 146 178 130 179 106C180 86 172 68 150 68Z'
def rifle(a,b): return f'<g transform="translate(222 150) rotate(-62)"><path d="M-70 -7L20 -7L30 -5L128 -4L128 3L30 5L4 9L-8 22L-18 20L-12 9L-40 12L-78 22L-82 -2Z" {a}/><path d="M10 -14L50 -14L50 -8L10 -8Z" {b}/></g>'
def tree(x,y,h,fill,w=.36):
    p=f'M{x} {y-h:.0f}'
    n=4;L=[];Rr=[]
    for i in range(1,n+1):
        yy=y-h+h*i/n; hw=h*w*(.35+.65*i/n)/1.5
        L.append((x-hw,yy));L.append((x-hw*.5,yy-h*.03))
        Rr.append((x+hw,yy));Rr.append((x+hw*.5,yy-h*.03))
    pts=Rr[:-1]+[(x+2,y),(x-2,y)]+L[:-1][::-1]
    return p+''.join(f'L{a:.0f} {b:.0f}' for a,b in pts)+'Z'
def trees(n,x0,x1,yf,hf): 
    return ''.join(tree(x,yf(x),hf(),0) for x in sorted(R.uniform(x0,x1) for _ in range(n)))
def cube(x,y,s,a,b,c): return f'<path d="M{x} {y}l{s} {s*.5}v{s}l{-s} {-s*.5}Z" fill="{b}"/><path d="M{x+2*s} {y}l{-s} {s*.5}v{s}l{s} {-s*.5}Z" fill="{c}"/><path d="M{x} {y}l{s} {-s*.5}l{s} {s*.5}l{-s} {s*.5}Z" fill="{a}"/>'
def cubes(x,y,s=15): return cube(x,y,s,'#6fbf4b','#3f8a2b','#2c6a1e')+cube(x+s*2.6,y,s,'#a8703f','#7a4a22','#5b3415')+cube(x+s*5.2,y,s,'#ef5350','#b82a2a','#8d1b1f')
SE=['Spring','Summer','Fall','Winter']

# ---------- A travel poster
fA="font-family: 'League Gothic', 'Arial Narrow', sans-serif"
def poster(w,h,sky,sun,far,mid,near,front,k=1):
    return
defs='<defs><linearGradient id="sA" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1f5b6b"/><stop offset=".45" stop-color="#e58a5b"/><stop offset=".7" stop-color="#ffd08a"/></linearGradient></defs>'
c=defs+'<rect width="560" height="700" fill="url(#sA)"/><circle cx="398" cy="318" r="104" fill="#fff0c4"/>'
c+='<g transform="translate(80 74) scale(.8)"><path d="M250 400C262 330 286 300 322 286C330 262 322 236 330 206C338 172 366 156 398 156C430 156 458 172 466 206C474 236 466 262 474 286C512 300 538 332 548 400Z" fill="#b5604f"/><path d="M398 156C430 156 458 172 466 206C474 236 466 262 474 286C512 300 538 332 548 400H470C470 300 440 180 398 156Z" fill="#a35149"/><circle cx="376" cy="226" r="7" fill="#fff0c4"/><circle cx="420" cy="226" r="7" fill="#fff0c4"/></g>'
c+='<path d="M0 380L70 320L130 352L215 262L262 310L330 356L420 300L500 352L560 322V700H0Z" fill="#c9735a"/><path d="M215 262L262 310L240 318L226 300L206 330L190 288Z" fill="#f3b089"/>'
c+='<path d="M0 440C80 392 150 420 230 396S420 402 560 380V700H0Z" fill="#8c4a50"/><path d="'+trees(60,-5,565,lambda x:436-20*math.sin(x/90),lambda:R.uniform(22,42))+'" fill="#7a3d49"/>'
c+='<path d="M0 470C140 430 330 478 560 432V700H0Z" fill="#2f5d5b"/>'
# lake & giant shadow falling over valley toward camp
c+='<path d="M150 560C230 500 420 492 520 520C500 562 330 590 150 560Z" fill="#f2a86f"/><path d="M170 556C240 524 340 512 430 510C380 540 290 562 170 556Z" fill="#ffd08a"/>'
c+='<path d="'+trees(26,-10,190,lambda x:600+x*.12,lambda:R.uniform(70,130))+trees(14,420,570,lambda x:640,lambda:R.uniform(80,150))+'" fill="#173f45"/>'
c+='<path d="M0 596C120 575 250 618 360 612S500 596 560 606V700H0Z" fill="#0d2a31"/>'
c+='<path d="M238 612L276 562L314 618Z" fill="#f4e3c0"/><path d="M276 562L314 618L282 616Z" fill="#c98d62"/><path d="M270 614L276 578L284 615Z" fill="#0d2a31"/>'
c+='<path d="M346 618c-10 -12 2 -18 2 -32c10 8 16 20 8 32Z" fill="#ffb13d"/>'
for x,s in((332,.42),(372,.44),(390,.36),(222,.42)): c+=person(x,622,s,'fill="#071a1f"')
cover=box(560,700,svg(560,700,c)+t('h1',"It’s coming",ab(0,42,560,fA+"; font-weight: 400; font-size: 148px; line-height: 1; text-align: center; color: #fff0c4; text-transform: uppercase"))+t('p',"A survival game for 1 to 4 players",ab(0,664,560,"text-align: center; font-size: 19px; line-height: 1; font-weight: 600; color: #ffd9a0")),"border: 14px solid #fff6e0; outline: 1px solid #c9b98f")
cover=cover.replace('left: 0px; top: 42px; width: 560px','left: 0px; top: 26px; width: 532px').replace('left: 0px; top: 664px; width: 560px','left: 0px; top: 642px; width: 532px')
h='<rect width="300" height="270" fill="#f0a566"/><circle cx="78" cy="92" r="42" fill="#fff0c4"/><path d="M0 190L60 140L120 176L200 110L300 180V270H0Z" fill="#c9735a"/><path d="M0 220C90 190 200 226 300 196V270H0Z" fill="#8c4a50"/>'+rifle('fill="#0d2a31"','fill="#0d2a31"')+f'<path d="{BUST}" fill="#2f5d5b"/><path d="M150 40C185 40 202 70 200 105C199 125 208 140 222 152C252 162 266 190 272 270L165 270C190 200 190 90 150 40Z" fill="#173f45"/><path d="{FACE}" fill="#0d2a31"/><path d="M124 100C125 130 138 146 150 146C164 146 176 130 178 100C160 112 140 112 124 100Z" fill="#c4502f"/><path d="M126 94h48v10h-48z" fill="#f1c08d"/><path d="M133 98h8v3h-8zM159 98h8v3h-8z" fill="#0d2a31"/>'
hearts=lambda f:''.join(f'<path d="M{10+i*30} 8c-5 -8 -15 -1 -8 7l8 8l8 -8c7 -8 -3 -15 -8 -7Z" fill="{f}" transform="translate(2 1)"/>' for i in range(3))
def hs(f): return f'<svg role="img" aria-label="3 health" width="86" height="30" viewBox="0 0 86 30" style="display: block; flex: none">{hearts(f)}</svg>'
HT="Only the Hunter can use the most powerful weapons."
ET="Someone has been taking food."
E1="Punish them: 1 damage"; E2="Let it go: lose 3 food"
hunter=box(300,440,box(272,236,svg(300,270,h,"position: absolute; left: -14px; top: -16px"))+f'<div style="padding: 14px 16px; display: flex; flex-direction: column; gap: 8px"><div style="display: flex; justify-content: space-between; align-items: center">{t("h2","Hunter",fA+"; font-weight: 400; font-size: 50px; line-height: 1; text-transform: uppercase; color: #c4502f")}{hs("#c4502f")}</div>{t("p",HT,"font-size: 19px; line-height: 1.35; font-weight: 500")}</div>',"background: #fff6e0; border: 14px solid #fff6e0")
e='<rect width="300" height="270" fill="#173f45"/><path d="M0 0H300V60C200 90 100 40 0 80Z" fill="#1f5b6b"/><path d="M40 230V110L150 60L260 110V230Z" fill="#8c4a50"/><path d="M150 60L260 110V230H170Z" fill="#6b3640"/><path d="M105 230V130H195V230Z" fill="#ffd08a"/><path d="M105 230L60 270H240L195 230Z" fill="#e58a5b"/>'+person(150,238,1.02,'fill="#0d2a31"')+'<path d="M128 168h44v32h-44z" fill="#c4502f"/><path d="M128 178h44v11h-44z" fill="#fff6e0"/>'
event=box(300,440,box(272,190,svg(300,270,e,"position: absolute; left: -14px; top: -40px"))+f'<div style="padding: 14px 16px; display: flex; flex-direction: column; gap: 8px">{t("h2","The thief",fA+"; font-weight: 400; font-size: 46px; line-height: 1; text-transform: uppercase; color: #1f5b6b")}{t("p",ET,"font-size: 18px; line-height: 1.3; font-weight: 500")}{t("p",E1,"font-size: 18px; line-height: 1; font-weight: 700; padding: 11px 12px; background: #c4502f; color: #fff6e0")}{t("p",E2,"font-size: 18px; line-height: 1; font-weight: 700; padding: 11px 12px; background: #1f5b6b; color: #fff6e0")}</div>',"background: #fff6e0; border: 14px solid #fff6e0")
def strip(cols,extra,lab,up=0): # cols: (svg body)
    out=''
    for i,b in enumerate(cols):
        out+=f'<div style="position: relative; width: 155px; height: 240px; overflow: hidden">{svg(155,240,b,f"position: absolute; left: 0; top: {-up}px")}{t("p",SE[i],lab)}</div>'
    return f'<div style="display: flex; width: 620px; height: 240px; overflow: hidden; box-sizing: border-box; {extra}">{out}</div>'
cs=[]
for sky,hill,hl2,tr,snow in(('#a9d3c4','#6fa06a','#3f7a58','#26594a',0),('#ffd08a','#d99a4a','#5f8a4b','#2f5d3b',0),('#e58a5b','#b2513a','#7d3a35','#4b2630',0),('#3c6a7c','#9fc0c8','#e9f1ee','#173f45',1)):
    b=f'<rect width="155" height="240" fill="{sky}"/><circle cx="105" cy="84" r="22" fill="#fff0c4"/><path d="M0 130L50 88L90 122L155 96V240H0Z" fill="{hill}"/><path d="M0 165C50 145 100 170 155 150V240H0Z" fill="{hl2}"/><path d="{trees(6,5,150,lambda x:196,lambda:R.uniform(36,66))}" fill="{tr}"/><path d="M0 192H155V240H0Z" fill="{tr}"/>'
    b+=''.join(f'<circle cx="{38+40*k}" cy="216" r="12" fill="none" stroke="#fff0c4" stroke-width="2.5"/>' for k in range(3))
    cs.append(b)
cs[0]+='<circle cx="38" cy="216" r="7" fill="#ffb13d"/>'; 
cs[1]+=cubes(40,176,11)
st=strip(cs,"border: 10px solid #fff6e0",ab(12,10,130,fA+"; font-size: 32px; line-height: 1; text-transform: uppercase; color: #12343b"),18)
st=st.replace('color: #12343b">Winter','color: #fff0c4">Winter')
A=page("Last postcards","family=Barlow+Semi+Condensed:wght@500;600;700&family=League+Gothic","#d9c9a0","'Barlow Semi Condensed', 'Arial Narrow', sans-serif","#12343b",cover,hunter,event,st)

# ---------- B linocut
K,W,Rd='#141414','#f4f4f1','#d8261c'
fB="font-family: 'Grenze Gotisch', Georgia, serif"
def cuts(n,x0,x1,y0,y1,l,col=W,ang=0,w=2.2):
    return f'<path fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" d="'+''.join((lambda x,y,q:f'M{x:.0f} {y:.0f}l{q*math.cos(ang):.0f} {q*math.sin(ang):.0f}')(R.uniform(x0,x1),R.uniform(y0,y1),R.uniform(l*.4,l)) for _ in range(n))+'"/>'
def rays(cx,cy,r0,r1,n,col,w0=2,w1=7):
    d=''
    for i in range(n):
        a=2*math.pi*i/n+R.uniform(-.02,.02); q=r0+R.uniform(0,14); e=r1*R.uniform(.72,1); da=w1/e/2
        d+=f'M{cx+q*math.cos(a):.0f} {cy+q*math.sin(a):.0f}L{cx+e*math.cos(a-da):.0f} {cy+e*math.sin(a-da):.0f}L{cx+e*math.cos(a+da):.0f} {cy+e*math.sin(a+da):.0f}Z'
    return f'<path d="{d}" fill="{col}"/>'
def bare(x,y,h,s=1):
    d=f'M{x-6*s} {y}L{x-2*s} {y-h}L{x+2*s} {y-h}L{x+7*s} {y}Z'
    for i in range(7):
        yy=y-h*R.uniform(.35,.95); q=R.choice([-1,1])*R.uniform(16,46)*s; up=R.uniform(20,50)*s
        d+=f'M{x} {yy+4:.0f}L{x+q:.0f} {yy-up:.0f}L{x} {yy-5:.0f}ZM{x+q*.55:.0f} {yy-up*.5:.0f}L{x+q*.5:.0f} {yy-up*1.2:.0f}L{x+q*.7:.0f} {yy-up*.66:.0f}Z'
    return d
c=f'<rect width="560" height="700" fill="{K}"/>'+rays(280,345,118,520,84,W,2,11)
c+='<path d="'+''.join(bare(x,560,hh,1.25) for x,hh in((30,330),(84,250),(130,170),(432,180),(482,260),(535,340)))+f'" fill="{K}"/>'
c+=f'<path d="M60 345C140 215 420 215 500 345C420 465 140 465 60 345Z" fill="{K}"/><path d="M84 345C160 238 400 238 476 345C400 442 160 442 84 345Z" fill="{W}"/><circle cx="280" cy="342" r="88" fill="{K}"/>'+rays(280,342,44,84,40,W,1,5)+f'<circle cx="280" cy="342" r="42" fill="{Rd}"/><circle cx="280" cy="342" r="17" fill="{K}"/>'
c+=f'<path d="M0 520C120 480 200 505 280 500S440 480 560 520V700H0Z" fill="{K}"/>'
c+=cuts(120,0,200,545,640,42)+cuts(120,360,560,545,640,42)
c+=f'<path d="M280 545m-72 0a72 40 0 1 0 144 0a72 40 0 1 0 -144 0" fill="{W}"/>'+rays(280,545,60,96,34,W,1,5)
for x,s,f in((238,.72,1),(263,.8,1),(296,.78,-1),(322,.66,-1)): c+=person(x,572,s,f'fill="{K}"',f)
c+=f'<path d="M274 572c-8 -12 4 -16 6 -34c10 12 14 22 8 34Z" fill="{Rd}"/>'
cover=box(560,700,svg(560,700,c)+t('h1',"It’s coming",ab(0,24,560,fB+f"; font-weight: 800; font-size: 122px; line-height: 1; text-align: center; color: {K}; background: {W}; padding: 0 0 14px"))+t('p',"A survival game for 1 to 4 players",ab(0,652,560,f"text-align: center; font-size: 23px; line-height: 1; font-weight: 600; color: {W}")),f"border: 5px solid {K}")
cover=cover.replace('top: 24px; width: 560px','top: 0px; width: 550px').replace('top: 652px; width: 560px','top: 648px; width: 550px')
h=f'<rect width="300" height="270" fill="{W}"/>'+rays(150,105,80,260,56,K,2,9)+rifle(f'fill="{K}" stroke="{W}" stroke-width="4"',f'fill="{K}"')+f'<path d="{BUST}" fill="{K}" stroke="{W}" stroke-width="5"/><path d="{FACE}" fill="{W}"/><path d="M124 92C130 84 140 86 146 92M154 92C160 86 170 84 176 92" fill="none" stroke="{K}" stroke-width="5" stroke-linecap="round"/><circle cx="136" cy="102" r="4.5" fill="{K}"/><circle cx="164" cy="102" r="4.5" fill="{K}"/><path d="M121 108C132 118 140 120 150 114C160 120 168 118 179 108C178 132 166 148 150 148C134 148 122 132 121 108Z" fill="{K}"/><path d="M142 128h16" stroke="{W}" stroke-width="3" stroke-linecap="round"/>'
for i in range(9): h+=f'<path d="M{60+i*3} {262-i*1}C{66+i*10} {230-i*4} {74+i*8} {200} {92+i*6} {176+i*3}" fill="none" stroke="{W}" stroke-width="2.4" stroke-linecap="round" opacity="{1 if i%2==0 else 0}"/><path d="M{240-i*3} {262}C{234-i*10} {230-i*4} {226-i*8} {200} {208-i*6} {176+i*3}" fill="none" stroke="{W}" stroke-width="2.4" stroke-linecap="round" opacity="{1 if i%2==0 else 0}"/>'
h+=f'<path d="M108 76C116 56 130 48 146 46M106 96C108 86 110 80 112 76M192 76C184 56 170 48 154 46" fill="none" stroke="{W}" stroke-width="3" stroke-linecap="round"/><path d="M104 158l46 34l46 -34l6 12l-52 44l-52 -44Z" fill="{Rd}"/>'
hunter=box(300,440,box(290,262,svg(300,270,h,"position: absolute; left: -5px; top: -4px"))+f'<div style="padding: 10px 18px; display: flex; flex-direction: column; gap: 6px; border-top: 5px solid {K}"><div style="display: flex; justify-content: space-between; align-items: center">{t("h2","Hunter",fB+"; font-weight: 800; font-size: 54px; line-height: 1")}{hs(Rd)}</div>{t("p",HT,"font-size: 21px; line-height: 1.25; font-weight: 500")}</div>',f"background: {W}; border: 5px solid {K}")
e=f'<rect width="300" height="220" fill="{K}"/>'+cuts(70,0,300,8,205,34,W,-.5,2)+f'<path d="M96 20C60 20 52 60 70 90L40 220H190L176 120C200 90 180 20 96 20Z" fill="{K}"/>'
e=f'<rect width="300" height="220" fill="{K}"/>'+rays(196,118,58,250,50,W,2,8)+f'<ellipse cx="196" cy="118" rx="52" ry="56" fill="{K}"/><path d="M168 86h56v66h-56z" fill="{W}"/><path d="M168 98h56v40h-56z" fill="{Rd}"/><ellipse cx="196" cy="86" rx="28" ry="8" fill="{W}" stroke="{K}" stroke-width="3"/><path d="M-10 60C50 66 90 60 128 74C150 82 172 84 184 92C194 100 186 108 174 104C186 112 188 120 176 120C184 128 180 136 168 132C172 142 164 146 154 142C130 140 60 150 -10 190Z" fill="{W}" stroke="{K}" stroke-width="5"/><path d="M174 104C164 102 152 100 146 98M176 120C164 118 152 116 146 116M168 132C160 132 152 130 146 130" stroke="{K}" stroke-width="4" fill="none"/>'
e+=''.join(f'<path d="M{-5+i*12} {80+i}L{4+i*12} {160-i*3}" stroke="{K}" stroke-width="4"/>' for i in range(7))
ev=lambda bg,co,x:t("p",x,f"font-size: 21px; line-height: 1; font-weight: 700; padding: 8px 12px 10px; background: {bg}; color: {co}")
event=box(300,440,box(290,206,svg(300,220,e,"position: absolute; left: -5px; top: -4px"))+f'<div style="padding: 10px 18px; display: flex; flex-direction: column; gap: 7px; border-top: 5px solid {K}">{t("h2","The thief",fB+"; font-weight: 800; font-size: 50px; line-height: 1")}{t("p",ET,"font-size: 21px; line-height: 1.2; font-weight: 500")}{ev(Rd,"#ffffff",E1)}{ev(K,W,E2)}</div>',f"background: {W}; border: 5px solid {K}")
cs=[]
for i in range(4):
    inv=i==3; a,b_=(K,W) if not inv else (W,K)
    b=f'<rect width="155" height="240" fill="{b_}"/>'
    b+=rays(100,100,24,[40,58,34,30][i],16,Rd if i<3 else W,2,6)+f'<circle cx="100" cy="100" r="19" fill="{Rd if i<3 else W}"/>'
    if i==3: b+=''.join(f'<circle cx="{R.uniform(4,150):.0f}" cy="{R.uniform(50,180):.0f}" r="{R.uniform(1.5,3.5):.1f}" fill="{W}"/>' for _ in range(34))
    if i in(0,1): b+=f'<path d="{trees(7 if i else 4,5,150,lambda x:192,lambda:R.uniform(50,100) if i else R.uniform(25,60))}" fill="{K}"/>'
    else: b+=f'<path d="{bare(42,192,110,.8)}{bare(128,192,80,.6)}" fill="{a}"/>'
    if i==2: b+=cuts(18,10,140,110,182,10,Rd,.8,4)
    b+=f'<path d="M0 188C50 178 100 194 155 184V240H0Z" fill="{a}"/>'+''.join(f'<circle cx="{38+40*k}" cy="215" r="12" fill="none" stroke="{b_}" stroke-width="3"/>' for k in range(3))
    if i: b+=f'<path d="M0 0V240" stroke="{K}" stroke-width="5"/>'
    cs.append(b)
cs[0]+=f'<circle cx="38" cy="215" r="7" fill="{Rd}"/>'; cs[1]+=cubes(46,176,11)
st=strip(cs,f"border: 5px solid {K}",ab(14,6,130,fB+f"; font-weight: 800; font-size: 36px; line-height: 1; color: {K}"))
st=st.replace(f'color: {K}">Winter',f'color: {W}">Winter')
B=page("Fireside woodcut","family=Grenze:wght@500;600;700&family=Grenze+Gotisch:wght@800","#ffffff","Grenze, Georgia, serif",K,cover,hunter,event,st)

# ---------- C thermal
fC="font-family: 'Martian Mono', Menlo, monospace"
G=[('#5a2a8f',44),('#a8327d',30),('#ec5a4a',18),('#ffa63d',8)]
def heat(shape,k=1):
    o=''.join(shape(f'fill="{q}" stroke="{q}" stroke-width="{w*k:.1f}" stroke-linejoin="round"') for q,w in G)
    return o+shape('fill="#fff1a8"')
def brack(x,y,w,h,q=16,c_='#ffffff'): return f'<path fill="none" stroke="{c_}" stroke-width="2.5" d="M{x} {y+q}V{y}H{x+q}M{x+w-q} {y}H{x+w}V{y+q}M{x+w} {y+h-q}V{y+h}H{x+w-q}M{x+q} {y+h}H{x}V{y+h-q}"/>'
c='<rect width="560" height="700" fill="#141c52"/><path d="M0 250L90 190L170 236L270 150L360 226L450 176L560 240V700H0Z" fill="#1b2a72"/><path d="M0 330C130 290 260 330 360 300S500 300 560 290V700H0Z" fill="#213a8a"/><path d="'+trees(34,-5,565,lambda x:420,lambda:R.uniform(70,150))+'" fill="#182663"/><path d="M0 410C160 395 380 420 560 402V700H0Z" fill="#2a4a9c"/><path d="M0 560C160 530 380 570 560 540V700H0Z" fill="#213a8a"/>'
def grp(a):
    return ''.join(person(x,y,s,a.replace('stroke-width="','data-w="',0)) for x,y,s in((120,560,1.35),(420,570,1.45),(500,540,1.15)))
for x,y,s in((84,580,1.4),(196,556,1.2),(486,586,1.45),(368,562,1.25)): c+=heat(lambda a,x=x,y=y,s=s:person(x,y,s,a),.55)
c+=heat(lambda a:f'<path d="M276 606c-10 -16 6 -26 8 -48c16 16 22 34 12 48Z" {a}/>',.8)
for x,y,s in((84,580,1.4),(196,556,1.2),(486,586,1.45),(368,562,1.25)): c+=brack(x-37*s,y-118*s,74*s,127*s)
cover=box(560,700,svg(560,700,c)+t('h1',"It’s<br>coming",ab(32,34,500,fC+"; font-weight: 800; font-size: 96px; line-height: .98; letter-spacing: -6px; color: #ffffff"))+t('p',"4 humans found",ab(32,626,496,"font-size: 26px; line-height: 1; font-weight: 700; color: #fff1a8"))+t('p',"A survival game for 1 to 4 players",ab(32,662,496,"font-size: 15px; line-height: 1; font-weight: 500; color: #ffffff")),"border-radius: 6px")
h='<rect width="300" height="270" fill="#182663"/><path d="M0 90L80 50L160 84L300 40V270H0Z" fill="#213a8a"/>'+rifle('fill="#0c1238"','fill="#0c1238"')
h+=f'<path d="{BUST}" fill="#5a2a8f" stroke="#3a2a86" stroke-width="16"/><path d="{BUST}" fill="#a8327d" transform="translate(150 190) scale(.86) translate(-150 -166)"/><path d="{BUST}" fill="#ec5a4a" transform="translate(150 212) scale(.72) translate(-150 -158)"/>'+f'<path d="{FACE}" fill="#ffa63d" stroke="#ffa63d" stroke-width="10"/><path d="{FACE}" fill="#fff1a8"/><path d="M129 98h15v8h-15zM156 98h15v8h-15z" fill="#ffa63d"/><path d="M143 126h14v5h-14z" fill="#ec5a4a"/>'+brack(96,34,108,126,18)
hunter=box(300,440,box(300,262,svg(300,270,h))+f'<div style="padding: 18px; display: flex; flex-direction: column; gap: 12px"><div style="display: flex; justify-content: space-between; align-items: center">{t("h2","Hunter","font-weight: 800; font-size: 30px; line-height: 1; letter-spacing: -1px; color: #ffffff")}{hs("#ffa63d")}</div>{t("p",HT,"font-size: 15px; line-height: 1.5; font-weight: 500; color: #dfe6ff")}</div>',"background: #141c52; border-radius: 14px")
e='<rect width="300" height="200" fill="#182663"/><path d="M0 0H300V150H0Z" fill="#213a8a"/><path d="M20 30H110V140H20Z M190 30H280V140H190Z" fill="#2a4a9c"/><path d="M20 80H110M190 80H280" stroke="#182663" stroke-width="5"/>'
for x in(30,54,78): e+=f'<path d="M{x} 54h18v24h-18zM{x} 112h18v26h-18z" fill="#141c52"/>'
e+=heat(lambda a:person(150,194,1.4,a),.55)+'<path d="M132 118h36v28h-36z" fill="#3a2a86"/>'+brack(122,108,56,48,12)
ev=lambda bg,co,x:t("p",x,f"font-size: 14.5px; line-height: 1; font-weight: 700; padding: 13px 12px; border-radius: 6px; background: {bg}; color: {co}; white-space: nowrap; letter-spacing: -.4px")
event=box(300,440,box(300,200,svg(300,200,e))+f'<div style="padding: 18px; display: flex; flex-direction: column; gap: 11px">{t("h2","The thief","font-weight: 800; font-size: 30px; line-height: 1; letter-spacing: -1px; color: #ffffff")}{t("p",ET,"font-size: 15px; line-height: 1.5; font-weight: 500; color: #dfe6ff")}{ev("#ec5a4a","#14092e",E1)}{ev("#fff1a8","#14092e",E2)}</div>',"background: #141c52; border-radius: 14px")
cs=[]
for i,(a,b1,d) in enumerate((('#a8327d','#7a2f86','#5a2a8f'),('#ffa63d','#ec5a4a','#a8327d'),('#7a2f86','#5a2a8f','#3a2a86'),('#2a4a9c','#213a8a','#141c52'))):
    b=f'<rect width="155" height="240" fill="{a}"/><path d="M0 120L50 82L95 116L155 90V240H0Z" fill="{b1}"/><path d="{trees(6,5,150,lambda x:194,lambda:R.uniform(36,70))}M0 190H155V240H0Z" fill="{d}"/>'+''.join(f'<circle cx="{38+40*k}" cy="215" r="11" fill="none" stroke="#ffffff" stroke-width="2.5"/>' for k in range(3))
    cs.append(b)
cs[0]+='<circle cx="38" cy="215" r="6" fill="#fff1a8"/>'; cs[1]+=cubes(46,176,11)
st=strip(cs,"border-radius: 14px",ab(14,16,136,"font-weight: 800; font-size: 20px; line-height: 1; letter-spacing: -.5px; color: #ffffff")).replace('color: #ffffff">Summer','color: #14092e">Summer')
C=page("What the machine sees","family=Martian+Mono:wght@500;700;800","#0a0f33",fC.split(': ')[1],"#ffffff",cover,hunter,event,st)

# ---------- D tins
Y,Bl,Cr,Re,Dk='#ffc629','#1d4fa3','#fff3d6','#d93a2b','#1b1b2b'
fD="font-family: 'Passion One', Impact, sans-serif"; fS="font-family: 'Oleo Script', cursive"; fM="font-family: 'Rock Salt', cursive"
c=f'<defs><linearGradient id="tm" x1="0" x2="1"><stop offset="0" stop-color="#7f8a94"/><stop offset=".2" stop-color="#eef2f4"/><stop offset=".55" stop-color="#b9c2c9"/><stop offset="1" stop-color="#6b757f"/></linearGradient><linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="#1b1b2b" stop-opacity=".38"/><stop offset=".2" stop-color="#ffffff" stop-opacity=".12"/><stop offset=".65" stop-color="#1b1b2b" stop-opacity="0"/><stop offset="1" stop-color="#1b1b2b" stop-opacity=".45"/></linearGradient><clipPath id="lb"><path d="M70 150C70 184 490 184 490 150V560C490 598 70 598 70 560Z"/></clipPath></defs>'
c+=f'<rect width="560" height="700" fill="#2f8f8a"/>'+rays(280,360,60,620,28,'#38a39c',4,60)+'<path d="M40 600C200 560 420 570 560 610V700H0V640Z" fill="#1f6d6a"/><ellipse cx="320" cy="622" rx="236" ry="34" fill="#154f4e"/>'
c+='<path d="M66 110C66 76 494 76 494 110V590C494 634 66 634 66 590Z" fill="url(#tm)"/><ellipse cx="280" cy="110" rx="214" ry="33" fill="#dfe5e8"/><ellipse cx="280" cy="112" rx="196" ry="25" fill="#8d98a1"/><ellipse cx="280" cy="115" rx="184" ry="20" fill="#c5cdd3"/><path d="M66 132C66 166 494 166 494 132" fill="none" stroke="#5f6973" stroke-width="3"/><path d="M66 580C66 620 494 620 494 580" fill="none" stroke="#5f6973" stroke-width="3"/>'
c+=f'<g clip-path="url(#lb)"><rect x="60" y="140" width="440" height="470" fill="{Y}"/><path d="M60 390C160 430 400 430 500 390V610H60Z" fill="{Re}"/><path d="M60 382C160 422 400 422 500 382V396C400 436 160 436 60 396Z" fill="{Cr}"/>'
# bowl of beans
c+=f'<ellipse cx="280" cy="432" rx="136" ry="34" fill="#8e2a12"/>'
for i in range(30):
    x=R.uniform(170,390); y=R.uniform(408,440); c+=f'<g transform="translate({x:.0f} {y:.0f}) rotate({R.uniform(-60,60):.0f})"><path d="M-14 0C-14 -11 14 -12 14 0C14 9 5 9 0 4C-5 9 -14 9 -14 0Z" fill="{R.choice(["#e8742c","#d95f1f","#f08a3c"])}"/><path d="M-9 -4C-4 -8 3 -8 7 -5" stroke="#ffc58a" stroke-width="2" fill="none"/></g>'
c+=f'<path d="M136 434C146 450 414 450 424 434C424 506 356 536 280 536S136 506 136 434Z" fill="{Bl}"/><path d="M380 446C396 445 420 440 424 434C424 506 356 536 280 536C350 520 380 490 380 446Z" fill="#143a7c"/><path d="M142 462C200 480 360 480 418 462" stroke="{Cr}" stroke-width="7" fill="none"/></g>'
c+='<path d="M70 150C70 184 490 184 490 150V560C490 598 70 598 70 560Z" fill="url(#sh)"/>'
# torn dent + scrawl
c+=f'<path d="M470 470l-46 34l22 12l-34 26l78 10Z" fill="#c5cdd3"/><path d="M470 470l-46 34l22 12l-34 26" fill="none" stroke="{Cr}" stroke-width="6" stroke-linejoin="round"/>'
c+=f'<g fill="none" stroke="{Dk}" stroke-width="17" stroke-linecap="round" stroke-linejoin="round"></g>'
cover=box(560,700,svg(560,700,c)+t('p',"Best",ab(80,176,400,fS+f"; font-weight: 700; font-size: 44px; line-height: 1; text-align: center; color: {Bl}"))+t('p',"BEANS",ab(80,214,400,fD+f"; font-weight: 900; font-size: 122px; line-height: 1; text-align: center; color: {Re}"))+t('h1',"It’s coming",ab(20,302,520,fM+f"; font-weight: 400; font-size: 62px; line-height: 1.5; text-align: center; color: {Dk}; transform: rotate(-7deg); white-space: nowrap"))+t('p',"A survival game for 1 to 4 players",ab(0,654,560,f"text-align: center; font-size: 19px; line-height: 1; font-weight: 600; color: {Cr}")))
h=f'<rect width="300" height="270" fill="{Bl}"/>'+rays(150,130,30,260,22,'#2a63c4',3,34)+f'<circle cx="150" cy="132" r="104" fill="{Y}"/><circle cx="150" cy="132" r="92" fill="none" stroke="{Cr}" stroke-width="5"/>'
# hunter with fur-flap cap
h+=rifle(f'fill="#6b3a1c"',f'fill="{Dk}"')+f'<path d="M30 270C36 206 74 184 118 178L182 178C226 184 264 206 270 270Z" fill="{Re}"/><path d="M30 270C32 246 40 228 52 214H248C260 228 268 246 270 270ZM100 180h18v90h-18zM182 180h18v90h-18z" fill="{Dk}" opacity=".35"/><path d="M128 150h44v34c-10 14 -34 14 -44 0Z" fill="#c98a5e"/><path d="M112 96C112 80 188 80 188 96V126C188 154 170 168 150 168S112 154 112 126Z" fill="#eab283"/><path d="M162 88C180 88 188 90 188 96V126C188 154 170 168 154 168C172 150 172 110 162 88Z" fill="#c98a5e"/><path d="M112 124C116 140 130 134 150 134S184 140 188 124V134C188 160 168 174 150 174S112 160 112 134Z" fill="#5a2f18"/><path d="M138 144C144 150 156 150 162 144" stroke="{Cr}" stroke-width="4" fill="none" stroke-linecap="round"/><circle cx="134" cy="114" r="4.5" fill="{Dk}"/><circle cx="166" cy="114" r="4.5" fill="{Dk}"/><path d="M125 104l16 -2M159 102l16 2" stroke="#5a2f18" stroke-width="5" stroke-linecap="round"/><path d="M106 84C104 40 196 40 194 84Z" fill="{Re}"/><path d="M98 78C110 68 190 68 202 78C206 88 204 98 198 100C186 92 114 92 102 100C96 98 94 88 98 78Z" fill="#8a5a34"/><path d="M98 90C90 110 92 136 102 146C114 142 116 118 114 96ZM202 90C210 110 208 136 198 146C186 142 184 118 186 96Z" fill="#8a5a34"/>'
hunter=box(300,440,box(300,258,svg(300,270,h,"position: absolute; left: 0; top: 0"))+f'<div style="height: 182px; box-sizing: border-box; padding: 12px 20px; display: flex; flex-direction: column; gap: 8px; border-top: 8px solid {Cr}; background: {Y}"><div style="display: flex; justify-content: space-between; align-items: center">{t("h2","Hunter",fD+f"; font-weight: 900; font-size: 48px; line-height: 1; color: {Re}")}{hs(Re)}</div>{t("p",HT,"font-size: 19px; line-height: 1.3; font-weight: 500")}</div>',"border-radius: 16px")
e=f'<rect width="300" height="210" fill="{Re}"/>'+rays(150,120,30,260,22,'#e65342',3,34)+f'<path d="M0 176H300V210H0Z" fill="#7a4a22"/><path d="M0 176H300V184H0Z" fill="#a8703f"/>'
def tin(x,l): return f'<path d="M{x} 88v88h54v-88Z" fill="#c5cdd3"/><path d="M{x} 100h54v62h-54Z" fill="{l}"/><path d="M{x} 122h54v18h-54Z" fill="{Cr}"/><path d="M{x+40} 88h14v88h-14Z" fill="{Dk}" opacity=".22"/><ellipse cx="{x+27}" cy="88" rx="27" ry="7" fill="#eef2f4"/>'
e+=tin(22,Y)+tin(84,Bl)+tin(224,Y)+f'<ellipse cx="180" cy="178" rx="27" ry="6" fill="{Dk}" opacity=".55"/>'
ev=lambda bg,co,x:t("p",x,f"font-size: 18px; line-height: 1; font-weight: 600; padding: 11px 12px; border-radius: 8px; background: {bg}; color: {co}")
event=box(300,440,box(300,194,svg(300,210,e))+f'<div style="height: 246px; box-sizing: border-box; padding: 12px 20px; display: flex; flex-direction: column; gap: 9px; border-top: 8px solid {Y}; background: {Cr}">{t("h2","The thief",fD+f"; font-weight: 900; font-size: 54px; line-height: 1; color: {Bl}")}{t("p",ET,"font-size: 18px; line-height: 1.3; font-weight: 500")}{ev("#c42f21","#ffffff",E1)}{ev(Bl,"#ffffff",E2)}</div>',"border-radius: 16px")
cs=[]
for i,(bg,ry,la) in enumerate((('#8ccf6a','#a2dc84','#2c6a1e'),(Y,'#ffd65c',Re),('#e8742c','#f08a3c',Cr),(Bl,'#2a63c4',Cr))):
    b=f'<rect width="155" height="240" fill="{bg}"/>'+rays(78,116,20,190,16,ry,3,34)
    b+=[f'<path d="M78 160V104" stroke="{la}" stroke-width="9" stroke-linecap="round"/><path d="M78 126C46 126 38 104 38 90C66 88 78 104 78 126ZM78 112C80 84 98 74 118 74C120 96 106 112 78 112Z" fill="{la}"/>',
        f'<circle cx="78" cy="116" r="28" fill="{la}"/>'+''.join(f'<path d="M78 72v-16" stroke="{la}" stroke-width="9" stroke-linecap="round" transform="rotate({45*k} 78 116)"/>' for k in range(8)),
        f'<path d="M78 164C78 150 78 140 78 134C44 146 34 122 42 100C50 104 56 106 60 108C58 90 66 76 78 64C90 76 98 90 96 108C100 106 106 104 114 100C122 122 112 146 78 134" fill="{la}" stroke="{la}" stroke-width="5"/>',
        ''.join(f'<path d="M78 116v-46M78 88l-12 -12M78 88l12 -12" stroke="{la}" stroke-width="7" stroke-linecap="round" transform="rotate({60*k} 78 116)"/>' for k in range(6))][i]
    b+=f'<path d="M0 184H155V240H0Z" fill="{Dk}"/>'+''.join(f'<circle cx="{38+40*k}" cy="213" r="12" fill="{Cr}"/>' for k in range(3))
    cs.append(b)
cs[0]+=f'<circle cx="38" cy="213" r="7" fill="{Re}"/>'; cs[1]+=cubes(46,176,11)
st=strip(cs,"border-radius: 16px",ab(14,10,136,fD+f"; font-weight: 700; font-size: 36px; line-height: 1; color: {Dk}")).replace(f'color: {Dk}">Winter',f'color: {Cr}">Winter')
D=page("Last tin on the shelf","family=Oleo+Script:wght@700&family=Outfit:wght@500;600&family=Passion+One:wght@700;900&family=Rock+Salt","#f2dfb0","Outfit, 'Trebuchet MS', sans-serif",Dk,cover,hunter,event,st)

F=[("Main.dc.html","1. Last postcards",A),("Woodcut.dc.html","2. Fireside woodcut",B),("Machine.dc.html","3. What the machine sees",C),("Tins.dc.html","4. Last tin on the shelf",D)]
for f,_,s in F: open('project/'+f,'w').write(s)
ix={"v":3,"createdOnFiles":{"v":1,"at":datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')},"title":"It's coming: four looks","launch":{"view":"canvas"},"pages":[],"boards":{f:{"x":(i%2)*1440,"y":(i//2)*940,"w":1360,"h":820,"title":n} for i,(f,n,_) in enumerate(F)},"order":[f for f,_,_ in F],"notes":{},"designSystems":[]}
json.dump(ix,open('project/canvas.json','w'),indent=1)
