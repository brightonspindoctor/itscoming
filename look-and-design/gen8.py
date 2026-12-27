import json,sys
A,B=sys.argv[1:3]; D='/home/user/look/project/'; T=open(D+'ClayCharacters.dc.html').read()
i=T.index('<div style="width: 1060px'); j=T.index('</x-dc>')
def tag(x,y,n,sub=''):
    return f'<div style="position: absolute; left: {x}px; top: {y}px; transform: translate(-50%, -50%); background: #fff4e0; border-radius: 12px; padding: 5px 14px 6px; text-align: center; white-space: nowrap; box-shadow: 0 4px 10px rgba(60, 35, 25, .35)"><div style="font-family: \'Gochi Hand\', cursive; font-size: 27px; line-height: 1">{n}</div>'+(f'<div style="font-size: 15px; font-weight: 700; line-height: 1.25">{sub}</div>' if sub else '')+'</div>'
def board(f,title,img,alt,tags,num,x):
    h=f'<div style="position: relative; width: 1360px; height: 1320px; overflow: hidden; font-family: Nunito, \'Trebuchet MS\', sans-serif; color: #3a2a30"><img src="/_blob/{img}" alt="{alt}" style="display: block; width: 1360px; height: 1320px">'+''.join(tag(*t) for t in tags)+'</div>\n'
    s=(T[:i]+h+T[j:]).replace('"width":1060,"height":1020','"width":1360,"height":1320').replace('<title>The six characters','<title>'+title)
    open(D+f,'w').write(s)
    d['boards'][f]={"x":x,"y":940,"w":1360,"h":1320,"title":f"{num}. {title}","page":"clay"}
    if f not in d['order']: d['order'].append(f)
d=json.load(open(D+'canvas.json'))
board('ClayBaseStart.dc.html','The base on turn 1',A,'A clay forest clearing seen from above, with a campfire, eight log seats, four roped-off empty plots and three trays of cubes, and a path to a cracked old car park with a wrecked car and a ruined shop',
 [(400,345,'Lodgings'),(960,345,'Common room'),(262,560,'Food store'),(1085,560,'Infirmary'),(415,712,'Food'),(680,112,'Bricks'),(945,712,'Healing'),(680,585,'Survivors','one on each log'),(680,1222,'Out scavenging')],12,1140)
board('ClayBaseBuilt.dc.html','The base with everything built',B,'The same clearing with a blue-roofed lodgings, purple round common room, green food store and red infirmary around the fire, inside a ring of log walls, with two characters out by the wrecked car beyond the gate',
 [(400,345,'Lodgings'),(945,330,'Common room'),(225,540,'Food store'),(1130,560,'Infirmary'),(415,712,'Food'),(680,112,'Bricks'),(945,712,'Healing'),(680,30,'Walls'),(680,1222,'Out scavenging')],13,2580)
json.dump(d,open(D+'canvas.json','w'),indent=1)
