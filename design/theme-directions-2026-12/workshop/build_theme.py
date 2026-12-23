# Writes theme.css from theme.src.css: works out where each product stands, using the same camera as render_room.py
I={'cnc':(552/1000,1.9),'bench':(1000/813,1.56),'cab':(844/1000,1.1),'rack':(1000/780,2.16),'lock':(836/1000,1.18),'hang':(906/1000,1.68)}
def box(n,x,z,q,FW,CY,CZ):
    ar,h=I[n]; s=CZ/(CZ-z); X=x*s; foot=CY*(1-s); ht=h*q*s; return X,foot,ht,ht*ar
desk=[('cnc',-1.54,1.25),('bench',.04,1.9),('cab',1.56,1.45),('rack',-3.43,1.35),('lock',2.68,1.2),('hang',4.01,1.2)]
phone=[('cnc',.527,.9),('bench',-.917,4.2),('cab',.387,4.2),('rack',-1.252,.9),('lock',1.301,4.2),('hang',1.783,.9)]
d=p=''
for i,(n,x,z) in enumerate(desk,1):
    X,f,h,w=box(n,x,z,.86,10.8,1.9,13.4); k=1440/10.8; top=.775*780-f*k-h*k
    u=lambda v:f'calc({v:.1f} * var(--k))'
    d+=f'.lineup-row li:nth-child({i}) {{ left: {u(720+(X-w/2)*k)}; top: calc(({top:.1f} - var(--dy)) * var(--k)); width: {u(w*k)}; height: {u(h*k)}; z-index: {round(z*10)}; }} .lineup-row li:nth-child({i}) span {{ top: {u(696-top)}; }}\n'
for i,(n,x,z) in enumerate(phone,1):
    X,f,h,w=box(n,x,z,.84,5.6,5.2,12); k=100/5.6; b=(f-(-(2900*(1-.7476))/(1170/5.6)))*k   # cqw above the bottom of the picture
    p+=f'  .lineup-row li:nth-child({i}) {{ left: {50+(X-w/2)*k:.2f}cqw; top: auto; bottom: {b:.2f}cqw; width: {w*k:.2f}cqw; height: {h*k:.2f}cqw; z-index: {round(z*10)}; }} .lineup-row li:nth-child({i}) span {{ top: 101%; }}\n'
s=open('theme.src.css',encoding='utf8').read().replace('/*DESK*/',d).replace('/*PHONE*/',p); open('theme.css','w',encoding='utf8',newline='\n').write(s); print(len(s))
