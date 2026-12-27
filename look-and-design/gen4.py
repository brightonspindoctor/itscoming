import re,os,json,subprocess
exec(open('gen3.py').read().split('OUT=[]; PAP')[0])
B=dict(zip(('cover','hunter','thief','s0','s1','s2','s3'),('39a9369fff1f691c10f06b8032b9d6f7','9dd4fdda13c751d784e3d2f4b75e6f73','a1231c19ba1e1fc2bd938107f5281dfc','bc4788649b448f43740143d74d18c728','061d40576a5a67b3407b889b26f5b39f','598633d0b461cecb1e2999c2e81d3afb','3648160e22ab7d884e6bfa5d5a151a77')))
img=lambda k,w,h,alt: f'<img src="/_blob/{B[k]}" alt="{alt}" style="display: block; width: {w}px; height: {h}px; object-fit: cover">'
IK='#3a2a30'; sh="border-radius: 20px; box-shadow: 0 10px 22px rgba(60, 35, 25, .28)"
cover=box(560,700,f'<h1 style="margin: 0">{img("cover",560,700,"It’s coming: a tangled black clay creature holding a tiny clay camp in its hands")}</h1>'+t('p',"A survival game for 1 to 4 players",ab(0,644,560,fE+"; text-align: center; font-size: 30px; line-height: 1; color: #10333b")),sh)
hd=lambda x,q: t("h2",x,fE+f"; font-weight: 400; font-size: 54px; line-height: 1; color: {q}")
hunter=box(300,440,img("hunter",300,270,"Clay Hunter in a red cap")+f'<div style="padding: 10px 22px; display: flex; flex-direction: column; gap: 6px"><div style="display: flex; justify-content: space-between; align-items: center">{hd("Hunter","#c0322a")}{hs("#d0342a")}</div>{t("p",HT,"font-size: 18px; line-height: 1.35; font-weight: 600")}</div>',"background: #fff4e0; "+sh)
op=lambda q,x:t("p",x,f"font-size: 18px; line-height: 1; font-weight: 700; padding: 11px 14px; border-radius: 13px; background: {q}; color: #ffffff")
event=box(300,440,img("thief",300,206,"Clay survivor caught holding a food cube")+f'<div style="padding: 8px 22px; display: flex; flex-direction: column; gap: 9px">{hd("The thief","#6d45a8")}{t("p",ET,"font-size: 18px; line-height: 1.3; font-weight: 600")}{op("#c0322a",E1)}{op("#6d45a8",E2)}</div>',"background: #fff4e0; "+sh)
st=''
for i in range(4):
    dots=''.join(f'<circle cx="{38+40*k}" cy="217" r="12" fill="#fff4e0"/>' for k in range(3))+('<circle cx="38" cy="217" r="7" fill="#d0342a"/>' if i==0 else '')
    st+=f'<div style="position: relative; width: 155px; height: 240px">{img(f"s{i}",155,240,f"Clay camp in {SE[i].lower()}")}{svg(155,240,dots)}{t("p",SE[i],ab(14,10,136,fE+"; font-size: 36px; line-height: 1; color: "+("#ffffff" if i==3 else "#3a1a14")))}</div>'
st=f'<div style="display: flex; width: 620px; height: 240px; overflow: hidden; {sh}">{st}</div>'
s=page("Clay camp","family=Gochi+Hand&family=Nunito:wght@600;700","#f3cfa6","Nunito, 'Trebuchet MS', sans-serif",IK,cover,hunter,event,st)
D='/home/user/look/project/'; open(D+'Clay.dc.html','w').write(s)
p=re.sub(r'<script.*support.js.*','',s)
for k,v in B.items(): p=p.replace('/_blob/'+v,f'/home/user/clay/f/{k}.jpg')
open('peek/Clay.html','w').write(p)
subprocess.run(f'google-chrome --headless --no-sandbox --disable-gpu --hide-scrollbars --window-size=1360,820 --virtual-time-budget=6000 --screenshot=peek/Clay.png file://{os.getcwd()}/peek/Clay.html',shell=True,capture_output=True)
d=json.load(open(D+'canvas.json'))
if d['pages'][0]['id']!='clay': d['pages'].insert(0,{"id":"clay","name":"Clay (5 and 7 combined)"})
d['boards']['Clay.dc.html']={"x":0,"y":0,"w":1360,"h":820,"title":"9. Clay camp","page":"clay"}
if 'Clay.dc.html' not in d['order']: d['order'].append('Clay.dc.html')
d['launch']['page']='clay'; json.dump(d,open(D+'canvas.json','w'),indent=1)
