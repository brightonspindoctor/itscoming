import json,re,sys
A,B=sys.argv[1:3]; D='/home/user/look/project/'; T=open(D+'ClayCharacters.dc.html').read()
i=T.index('<div style="width: 1060px'); j=T.index('</x-dc>')
src=open('gen8.py').read(); exec(src[src.index('def tag('):src.index('def board(')])
def board(f,title,img,alt,tags):
    h=f'<div style="position: relative; width: 2040px; height: 1320px; overflow: hidden; font-family: Nunito, \'Trebuchet MS\', sans-serif; color: #3a2a30"><img src="/_blob/{img}" alt="{alt}" style="display: block; width: 2040px; height: 1320px">'+''.join(tag(*t) for t in tags)+'</div>\n'
    open(D+f,'w').write((T[:i]+h+T[j:]).replace('"width":1060,"height":1020','"width":2040,"height":1320').replace('<title>The six characters','<title>'+title))
C=[(382,22,'Spring'),(808,22,'Summer'),(1232,22,'Fall'),(1656,22,'Winter'),(235,238,'IT'),(1755,146,'Weapons'),(193,668,'Used cubes'),(165,968,'Events'),(402,968,'Used events'),(1640,968,'Supplies'),(1888,968,'Used supplies'),(747,832,'Food'),(1156,692,'Bricks'),(1325,832,'Healing'),(1020,1256,'Out scavenging')]
W='A wide clay game board with 12 turns in four seasons along the top, spaces for the event, supply and IT cards, used cubes and five weapon stacks around a forest clearing, '
board('ClayBaseStart.dc.html','The base on turn 1',A,W+'with a campfire, eight log seats, five roped-off empty plots and three trays of cubes, and a path to a car park with a wrecked car and a ruined shop',C+[(655,418,'Lodgings'),(1290,432,'Common room'),(600,655,'Food store'),(1420,655,'Infirmary'),(1020,334,'Classroom'),(1020,688,'Survivors','one on each log')])
board('ClayBaseBuilt.dc.html','The base with everything built',B,W+'with a blue lodgings, purple common room, green food store, red infirmary and yellow classroom around the fire, inside a ring of log defences, and two characters out by the wrecked car',C+[(650,412,'Lodgings'),(1345,412,'Common room'),(565,650,'Food store'),(1475,655,'Infirmary'),(955,332,'Classroom'),(790,915,'Defences')])
