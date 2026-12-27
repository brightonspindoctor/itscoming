# IT cards with their three phases and hearts (replaces gen12.py)
import re,sys,subprocess
D='/home/user/look/project/'; T=open(D+'ClayCharacters.dc.html').read(); i=T.index('<div style="width: 1060px'); j=T.index('</x-dc>')
O='(or 2 others)'
C=[('Titan','#a83c18','#f8ddcb','7e03b4a774dafdd36f672c229072ba21','a towering grey robot with mismatched eyes standing behind the camp','50% 0%',
 [(f'Lose the Defences {O}. Then fight 8 machines.',8),('Two Air strikes. Roll the die for each.',0),('It hits first for 4, then 8, then 16, or you give up 1, 2, then 3 buildings. You hit back after each one.',24)]),
('Grey','#8a4760','#f2dbe0','16673618edbf1cafd042bf9bf29f21b1','a swarm of tiny grey machines pouring down onto a house','50% 30%',
 [(f'Lose the Food store {O} and half your cubes.',0),('Take 5 damage, or lose 1 building.',0),('Take 26 damage. Each cube you throw in stops 1.',0)]),
('Plague','#566110','#e8ebc4','d07c5929ed73795c09003672f9ffee68','a green germ covered in purple blobs and plugs above the camp, with two fallen birds','50% 12%',
 [(f'Lose the Infirmary {O} and 2 healing cubes.',0),('Take 5 damage. Each healing cube you pay stops 1.',0),('Everyone takes 3 damage. Each healing cube you pay protects one person.',0)]),
('Voice','#4b3a96','#e2dcf2','bac71eb0df53f00d690126f2c840cbb5','a red and white signal tower with a cable head and two horns, and the camp staring up at it','50% 4%',
 [(f'Lose the Common room {O} and 3 Survivors.',0),('Every mood goes low, or take 3 damage.',0),('Bring down the tower. Anyone with a low mood can’t fight.',20)]),
('Copies','#1f6d64','#d5e8e2','c46d41fbc36456de049015308ee44fee','one real farmer in front of six fake farmers with metal teeth and cables','50% 42%',
 [(f'Lose the Classroom {O}.',0),('5 copies hit first for 5 damage. Then fight them.',5),('Everyone in camp has a copy, holding the same weapon. The copies hit first with those weapons. Whoever is still alive beats them.',0)]),
('Long Dark','#2b3a86','#dbe0f2','fd3064818e97d20793b34014c72df917','two huge cable hands covering the sun over a dark camp','50% 10%',
 [(f'Lose the Lodgings {O}.',0),('Fight 9 machines, with knives only.',9),('One Air strike. Then fight 25 machines.',25)])]
F="font-family: 'Gochi Hand', cursive; font-weight: 400"
def chip(n): return '' if not n else f'<div role="img" aria-label="{n} hearts" style="flex: none; display: flex; align-items: center; gap: 5px; background: #fff; border-radius: 999px; padding: 5px 11px 5px 8px; font-size: 23px; font-weight: 700; line-height: 1; color: #b3261c"><svg aria-hidden="true" width="24" height="24" viewBox="0 0 24 24" style="display: block; flex: none"><path d="M12 7c-5 -8 -15 -1 -8 7l8 8l8 -8c7 -8 -3 -15 -8 -7Z" fill="#d0342a"/></svg>{n}</div>'
def card(n,c,t,b,a,pos,ph):
    r=''.join(f'<div style="display: flex; align-items: center; gap: 12px; background: {t}; border-radius: 14px; padding: 8px 12px 8px 9px; min-height: 58px; box-sizing: border-box"><div style="flex: none; width: 38px; height: 38px; border-radius: 50%; background: {c}; color: #fff; display: flex; align-items: center; justify-content: center; font-size: 22px; font-weight: 700; line-height: 1">{"ABC"[k]}</div><p style="flex: 1; margin: 0; font-size: 17px; line-height: 1.24; font-weight: 700">{x}</p>{chip(h)}</div>' for k,(x,h) in enumerate(ph))
    return f'<div style="width: 420px; height: 612px; overflow: hidden; background: #fff4e0; border-radius: 20px; box-shadow: 0 10px 22px rgba(60, 35, 25, .28)"><img src="/_blob/{b}" alt="Clay model of The {n}: {a}" style="display: block; width: 420px; height: 262px; object-fit: cover; object-position: {pos}"><div style="padding: 14px 16px; display: flex; flex-direction: column; gap: 8px"><h2 style="margin: 0 6px 4px; {F}; font-size: 45px; line-height: 1; color: {c}">The {n}</h2>{r}</div></div>'
h=f'<div style="width: 1430px; height: 1364px; box-sizing: border-box; padding: 58px 60px; background: #f3cfa6; font-family: Nunito, \'Trebuchet MS\', sans-serif; color: #3a2a30"><div style="display: grid; grid-template-columns: repeat(3, 420px); gap: 24px 25px">{"".join(card(*q) for q in C)}</div></div>\n'
y=(T[:i]+h+T[j:]).replace('"width":1060,"height":1020','"width":1430,"height":1364').replace('<title>The six characters','<title>The six versions of IT')
open(D+'ClayITs.dc.html','w').write(y)
s=open(D+'canvas.json').read(); m=re.sub(r'("ClayITs\.dc\.html"\s*:\s*\{[^}]*"h"\s*:\s*)1300',r'\g<1>1364',s); assert m!=s or '1364' in s; open(D+'canvas.json','w').write(m)
nm=dict(zip([c[3] for c in C],'titan grey plague voice copies dark'.split()))
z=re.sub(r'<script src.*?</script>','',y).replace('<style>',"<style>@font-face{font-family:'Gochi Hand';src:url(/home/user/clay/gochi.ttf)}",1)
for a,b in nm.items(): z=z.replace('/_blob/'+a,f'/home/user/clay/it_{b}.jpg')
open('/tmp/lay/q.html','w').write(z)
subprocess.run('google-chrome --headless --no-sandbox --disable-gpu --allow-file-access-from-files --window-size=1430,1364 --screenshot=/tmp/lay/it.png file:///tmp/lay/q.html',shell=True,capture_output=True)
