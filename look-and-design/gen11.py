import sys,re
ids=dict(a.split('=') for a in sys.argv[1:])   # base0 base1 pb0 pb1 pb2 weap
# player boards, with damage badges already in the pictures
g=open('gen9.py').read().replace("txt(1032,528,'Rifle')","txt(1032,528,'Sniper, Hunter only')").replace('a rifle and','a sniper rifle and').replace("txt(640,528,'Knife')","txt(625,528,'Knife')")
g=g.replace("B=sys.argv[1:4]","B=[ids['pb0'],ids['pb1'],ids['pb2']]").replace("import json,sys,re","import json,re")
exec(g)
# camp board, now wide enough for the decks
h=open('gen8.py').read().replace("A,B=sys.argv[1:3]","A,B=ids['base0'],ids['base1']").replace('width: 1360px','width: 2040px').replace('"width":1360','"width":2040').replace('"w":1360','"w":2040').replace(',13,2580)',',13,3260)')
h=re.sub(r"\((\d+),(\d+),'",lambda m:f"({int(m[1])+340},{m[2]},'",h)
D2="[(262,146,'IT'),(1735,50,'Weapons'),(175,942,'Events'),(415,942,'Used events'),(1625,942,'Supplies'),(1865,942,'Used supplies'),(250,797,'Spring'),(700,797,'Summer'),(1340,797,'Fall'),(1790,797,'Winter'),(245,575,'Used cubes'),"
h=h.replace(' five weapon','five weapon')
h=h.replace(" [("," "+D2+"("); assert h.count("'Used events'")==2
h=h.replace('A clay forest clearing seen from above','A wide clay game board with spaces for the event, supply and IT cards, used cubes, 12 turns in four seasons and five weapon stacks around a forest clearing')
exec(h)
# all weapons
names=[('Knife',360,165),('Handgun',1000,165),('M15',360,430),('Shotgun',1000,430),('Sniper, Hunter only',360,695),('Grenade, Hunter only',1000,695)]
T=open(D+'ClayCharacters.dc.html').read(); i=T.index('<div style="width: 1060px'); j=T.index('</x-dc>')
src=re.search(r"def tag\(x,y,n,s=26\).*",open('gen9.py').read()).group(0); exec(src)
b=f'<div style="position: relative; width: 1360px; height: 860px; overflow: hidden; color: #3a2a30"><img src="/_blob/{ids["weap"]}" alt="Six clay weapon pieces, each with its damage on a red disc: knife 1, handgun 2, M15 3, shotgun 4, sniper 5, grenade 6" style="display: block; width: 1360px; height: 860px">'+''.join(tag(x-20,y-92,n) for n,x,y in names)+'</div>\n'
open(D+'ClayWeapons.dc.html','w').write((T[:i]+b+T[j:]).replace('"width":1060,"height":1020','"width":1360,"height":860').replace('<title>The six characters','<title>Weapons'))
d=json.load(open(D+'canvas.json')); d['boards']['ClayWeapons.dc.html']={"x":4320,"y":2380,"w":1360,"h":860,"title":"17. Weapons, with their damage","page":"clay"}
if 'ClayWeapons.dc.html' not in d['order']: d['order'].append('ClayWeapons.dc.html')
json.dump(d,open(D+'canvas.json','w'),indent=1)
