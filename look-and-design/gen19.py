# the generic Survivor card, same size and style as the character cards (board 34, left of board 11)
import json,re
D='/home/user/look/project/'; T=open(D+'ClayCharacters.dc.html').read(); i=T.index('<div style="width: 1060px'); j=T.index('</x-dc>')
c=re.split(r'(?=<div style="position: relative; flex: none; width: 300px)',T)[4]
c=c.replace('/_blob/4abea81bc69b2b8304ed2c681fd5a343','/_blob/d18ae13edaa9e87f7bdaa783dfefa8c4').replace('Clay Healer in a white coat with a heart badge and a medical bag','Clay Survivor in a woolly hat, scarf and patched coat, holding a knife beside a small tent and a backpack').replace('#17745a','#4f5a78').replace('>Healer<','>Survivor<')
c=re.sub(r'<svg role="img" aria-label="2 health".*?</svg>','<svg role="img" aria-label="1 health" width="26" height="30" viewBox="0 0 26 30" style="display: block; flex: none"><path d="M10 8c-5 -8 -15 -1 -8 7l8 8l8 -8c7 -8 -3 -15 -8 -7Z" fill="#d0342a" transform="translate(2 1)"/></svg>',c)
pip=''.join(f'<div style="width: 27px; height: 27px; border-radius: 50%; background: #fff4e0; color: #3a2a30; display: flex; align-items: center; justify-content: center; font-size: 17px; font-weight: 700; line-height: 1">{k}</div>' for k in(1,2,3))
c=re.sub(r'<svg aria-hidden="true" width="24".*?</svg>','',c); c=c.replace('>Free skill<','>In training<')
c=re.sub(r'<svg role="img" aria-label="1 healing cube".*?</svg>',f'<div role="img" aria-label="Three training turns" style="display: flex; gap: 5px">{pip}</div>',c)
c=c.replace('Heal anyone by 1. Costs 1 healing cube.','Knife only, for 1 damage. Takes over when a character dies, and learns any class.')
assert c.count('Survivor')==2 and 'Three training' in c and 'Knife only' in c
h='<div style="width: 420px; height: 560px; box-sizing: border-box; padding: 60px; background: #f3cfa6; font-family: Nunito, \'Trebuchet MS\', sans-serif; color: #3a2a30">'+c.rstrip()+'</div>\n'
y=(T[:i]+h+T[j:]).replace('"width":1060,"height":1020','"width":420,"height":560').replace('<title>The six characters','<title>Survivor card')
f='ClaySurvivor.dc.html'; open(D+f,'w').write(y); d=json.load(open(D+'canvas.json'))
d['boards'][f]={'x':-500,'y':940,'w':420,'h':560,'title':'34. Survivor card','page':'clay'}; d['launch']['page']='clay'
if f not in d['order']: d['order'].append(f)
json.dump(d,open(D+'canvas.json','w'),ensure_ascii=False,indent=1)
