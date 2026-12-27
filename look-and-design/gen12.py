import json
D='/home/user/look/project/'; T=open(D+'ClayCharacters.dc.html').read()
i=T.index('<div style="width: 1060px'); j=T.index('</x-dc>')
C=[('The Titan','#b0421c','7e03b4a774dafdd36f672c229072ba21','A giant war machine that stomps right up to the camp.','a towering grey robot with mismatched eyes standing behind the camp'),
('The Grey','#8a4760','16673618edbf1cafd042bf9bf29f21b1','A cloud of tiny machines that eats everything.','a swarm of tiny grey machines pouring down onto a house'),
('The Plague','#5f6b10','d07c5929ed73795c09003672f9ffee68','A disease the AI designed, and it spreads.','a green germ covered in purple blobs and plugs above the camp, with two fallen birds'),
('The Voice','#4b3a96','bac71eb0df53f00d690126f2c840cbb5','A signal that gets inside your head and calls you away from camp.','a red and white signal tower with a cable head and two horns, and the camp staring up at it'),
('The Copies','#1f6d64','c46d41fbc36456de049015308ee44fee','Machines that look just like people you know.','one real farmer in front of six fake farmers with metal teeth and cables'),
('The Long Dark','#2b3a86','fd3064818e97d20793b34014c72df917','The AI blocks out the sun, and things move in the dark.','two huge cable hands covering the sun over a dark camp')]
F="font-family: 'Gochi Hand', cursive; font-weight: 400"
cards=''.join(f'<div style="width: 420px; height: 580px; overflow: hidden; background: #fff4e0; border-radius: 20px; box-shadow: 0 10px 22px rgba(60, 35, 25, .28)"><img src="/_blob/{b}" alt="Clay model of {n}: {a}" style="display: block; width: 420px; height: 420px"><div style="padding: 16px 24px; display: flex; flex-direction: column; gap: 8px"><h2 style="margin: 0; {F}; font-size: 45px; line-height: 1; color: {c}">{n}</h2><p style="margin: 0; font-size: 18px; line-height: 1.35; font-weight: 600">{t}</p></div></div>' for n,c,b,t,a in C)
h=f'<div style="width: 1430px; height: 1300px; box-sizing: border-box; padding: 58px 60px; background: #f3cfa6; font-family: Nunito, \'Trebuchet MS\', sans-serif; color: #3a2a30"><div style="display: grid; grid-template-columns: repeat(3, 420px); gap: 24px 25px">{cards}</div></div>\n'
open(D+'ClayITs.dc.html','w').write((T[:i]+h+T[j:]).replace('"width":1060,"height":1020','"width":1430,"height":1300').replace('<title>The six characters','<title>The six versions of IT'))
d=json.load(open(D+'canvas.json')); d['boards']['ClayITs.dc.html']={"x":0,"y":3360,"w":1430,"h":1300,"title":"18. The six versions of IT","page":"clay"}
if 'ClayITs.dc.html' not in d['order']: d['order'].append('ClayITs.dc.html')
json.dump(d,open(D+'canvas.json','w'),indent=1)
