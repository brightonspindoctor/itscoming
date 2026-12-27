import json
exec(open('gen4.py').read().split("cover=box(560,700,f'<h1")[0].replace("subprocess.run","None and subprocess.run"))
C=[('hunter','Hunter',3,'#b52d25','b8f049765c15d932eceeaa262e20931a','Only the Hunter can use the most powerful weapons.','in a red cap, holding a rifle'),
('teacher','Teacher',3,'#2a5fa8','2b7be904663486c841066b45a1c0dcbd','Trains someone without using a turn.','with white hair and red glasses at a blackboard'),
('joker','Joker',2,'#b8306c','f5639e504c0ea29152876a0300839777','Cheers someone up without using a turn. Never in a low mood.','in a jester hat, juggling'),
('healer','Healer',2,'#17745a','4abea81bc69b2b8304ed2c681fd5a343','Heals someone without using a turn. Costs 1 red cube.','in a white coat with a heart badge and a medical bag'),
('farmer','Farmer',3,'#20699a','35dcc8b4a8a0e2e4df9334fb0d7ac0e3','Brings in 2 food cubes each turn.','in a straw hat with a pitchfork and vegetables'),
('builder','Builder',3,'#b04a1e','d7a12c65ded5650c1d929438f8e177b9','Builds without using a turn. Costs 1 brick.','in a hard hat with a hammer and a brick wall')]
def hh(n,f): return f'<svg role="img" aria-label="{n} health" width="{n*30-4}" height="30" viewBox="0 0 {n*30-4} 30" style="display: block; flex: none">'+''.join(f'<path d="M{10+i*30} 8c-5 -8 -15 -1 -8 7l8 8l8 -8c7 -8 -3 -15 -8 -7Z" fill="{f}" transform="translate(2 1)"/>' for i in range(n))+'</svg>'
cards=''.join(box(300,440,f'<img src="/_blob/{b}" alt="Clay {n} {a}" style="display: block; width: 300px; height: 270px; object-fit: cover">'+f'<div style="padding: 10px 22px; display: flex; flex-direction: column; gap: 6px"><div style="display: flex; justify-content: space-between; align-items: center">{t("h2",n,fE+f"; font-weight: 400; font-size: 45px; line-height: 1; color: {q}")}{hh(p,"#d0342a")}</div>{t("p",x,"font-size: 18px; line-height: 1.35; font-weight: 600")}</div>',"background: #fff4e0; "+sh) for k,n,p,q,b,x,a in C)
s=page("The six characters","family=Gochi+Hand&family=Nunito:wght@600;700","#f3cfa6","Nunito, 'Trebuchet MS', sans-serif",IK,'','','','')
i=s.index('<div style="width: 1360px'); j=s.index('</x-dc>')
s=s[:i]+f'<div style="width: 1060px; height: 1020px; box-sizing: border-box; padding: 60px; background: #f3cfa6; font-family: Nunito, \'Trebuchet MS\', sans-serif; color: {IK}"><div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 20px">{cards}</div></div>\n'+s[j:]
s=s.replace('"width":1360,"height":820','"width":1060,"height":1020')
D='/home/user/look/project/'; open(D+'ClayCharacters.dc.html','w').write(s)
d=json.load(open(D+'canvas.json')); d['boards']['ClayCharacters.dc.html']={"x":0,"y":940,"w":1060,"h":1020,"title":"11. The six characters","page":"clay"}
if 'ClayCharacters.dc.html' not in d['order']: d['order'].append('ClayCharacters.dc.html')
json.dump(d,open(D+'canvas.json','w'),indent=1)
