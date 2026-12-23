# Renders the empty workshop (blue wall + white-paint wall for the lettering) with product shadows. numpy only.
# python render_room.py <scale> <outdir> [desk|phone|wall]
import numpy as np, sys, time
from PIL import Image
t0=time.time(); SC=float(sys.argv[1]) if len(sys.argv)>1 else 1.0; OUT=sys.argv[2] if len(sys.argv)>2 else '.'
V_=sys.argv[3] if len(sys.argv)>3 else 'desk'
w0,h0,FW,CAM,BASE,LY=dict(desk=(1920,1040,10.8,[0,1.9,13.4],.775,6.3),phone=(1170,2900,5.6,[0,5.2,12.0],.7476,13.0),wall=(1920,900,10.8,[0,1.9,13.4],.88,6.3))[V_]
W,H=int(w0*SC),int(h0*SC); CAM=np.array(CAM)   # wall base sits at 77.5% of the height
PPM=W/FW; rng=np.random.default_rng(3); f32=np.float32
def rays(w,h):
    k=w/FW; x=(np.arange(w)+.5-w/2)/k; y=(h*BASE-(np.arange(h)+.5))/k
    X,Y=np.meshgrid(x,y); return X.astype(f32),Y.astype(f32)
def surf(w,h):
    X,Y=rays(w,h); wall=Y>=0
    s=np.where(wall,1,CAM[1]/np.maximum(CAM[1]-Y,1e-6)); P=np.stack([X*s,CAM[1]+(Y-CAM[1])*s,CAM[2]*(1-s)],-1); P[wall]=np.stack([X,Y,X*0],-1)[wall]
    return P.astype(f32),wall
# product stand-ins that throw the shadows: x0,x1,y0,y1,z0,z1
def rack(x,z): 
    b=[]
    for i in range(4): b+= [(x-1.25+i*.8,x-1.19+i*.8,0,2.0,z-.62,z-.5),(x-1.25+i*.8,x-1.19+i*.8,0,1.9,z-.08,z)]
    return b+[(x-1.25,x+1.2,h,h+.07,z-.62,z) for h in (.12,.68,1.24,1.9)]
q=.86
def at(x,z,bx): return [(x+a*q,x+b*q,c*q,d*q,z-e*q,z-f*q) for a,b,c,d,e,f in bx]
RK=[(a+3.75,b+3.75,c,d,1.35-e,1.35-f) for a,b,c,d,e,f in rack(-3.75,1.35)]; CN=[(-.42,.42,.02,1.78,.5,0)]; TC=[(-.38,.38,.12,.98,.5,0)]; LK=[(-.42,.42,.02,1.07,.45,0)]; HR=[(-.45,.45,.15,1.55,.4,.3),(-.52,.52,.08,.2,.6,0)]
WB=[(-.87,.87,.72,.78,.72,0),(-.82,-.68,0,.72,.7,.05),(.68,.82,0,.72,.7,.05),(-.87,-.57,.78,1.36,.72,.4),(.57,.87,.78,1.36,.72,.4),(-.87,.87,1.28,1.36,.72,.4)]
if V_=='desk': P_=at(-3.43,1.35,RK)+at(-1.54,1.25,CN)+at(.04,1.9,WB)+at(1.56,1.45,TC)+at(2.68,1.2,LK)+at(4.01,1.2,HR)
elif V_=='phone': q=.84; P_=at(-1.252,.9,RK)+at(.527,.9,CN)+at(1.783,.9,HR)+at(-.917,4.2,WB)+at(.387,4.2,TC)+at(1.301,4.2,LK)
else: P_=[]
B=np.array(P_,f32)
def occ(P,D,tmax=1e9):
    o=np.zeros(P.shape[:-1],bool); inv=1/np.where(np.abs(D)<1e-6,1e-6,D)
    for b in B:
        a=(b[[0,2,4]]-P)*inv; c=(b[[1,3,5]]-P)*inv; n=np.minimum(a,c).max(-1); x=np.maximum(a,c).min(-1); o|=(x>np.maximum(n,1e-3))&(n<tmax)
    return o
def up(a,w,h): return np.stack([np.asarray(Image.fromarray(a[...,i].astype(f32)).resize((w,h),Image.BICUBIC)) for i in range(a.shape[-1])],-1)
# --- soft ceiling light, low resolution
w,h=W//5,H//5; P,wall=surf(w,h); N=np.where(wall[...,None],[0,0,1],[0,1,0]).astype(f32); soft=np.zeros((h,w,1),f32); K=0
for lx in (-6,-2,2,6):
    for _ in range(14):
        L=np.array([lx+rng.uniform(-.35,.35),LY,rng.uniform(1.0,8.0)],f32); D=L-P; r2=(D**2).sum(-1); D/=np.sqrt(r2)[...,None]
        soft[...,0]+=np.maximum((D*N).sum(-1),0)*np.maximum(D[...,1],0)/r2*(~occ(P,D)); K+=1
soft*=62/K*(LY/6.3)**2
# ambient occlusion near products and in the wall/floor corner
ao=np.zeros((h,w,1),f32); M=26
for _ in range(M):
    v=rng.normal(size=P.shape).astype(f32); v/=np.linalg.norm(v,axis=-1,keepdims=True); v=v+N; v/=np.linalg.norm(v,axis=-1,keepdims=True); ao[...,0]+=~occ(P,v,1.6)
ao/=M; corner=np.where(wall,1-.42*np.exp(-P[...,1]/.35),1-.38*np.exp(-P[...,2]/.45))[...,None]
low=soft*(.56 if V_!='phone' else .30)+ao*corner*(.30 if V_!='phone' else .24)
low=up(low,W,H)
# --- sun through a window grid, half resolution
w,h=W//2,H//2; P,wall=surf(w,h); N=np.where(wall[...,None],[0,0,1],[0,1,0]).astype(f32); sun=np.zeros((h,w,1),f32); S0=np.array([-.80,.62,.72],f32)
for _ in range(12):
    D=S0+rng.normal(size=3).astype(f32)*.012; D/=np.linalg.norm(D); t=(11-P[...,2])/D[2]; u=P[...,0]+D[0]*t; v=P[...,1]+D[1]*t
    V=(v-8.9)/1.15 if V_!='phone' else (v-11.6)/1.6; U=(u+(19.0 if V_!='phone' else 14.9))/1.25-.55*V; ok=(U>0)&(U<(6.9 if V_!='phone' else 4.0))&(V>0)&(V<4); ok&=(np.abs((U%1)-.5)<.445)&(np.abs((V%1)-.5)<.45)&(np.abs((U/3)%1-.5)<.46)
    sun[...,0]+=ok*np.maximum((D*N).sum(-1),0)*(~occ(P,np.broadcast_to(D,P.shape)))
sun=np.clip(up(sun/12,W,H),0,None)
# --- materials, full resolution
P,wall=surf(W,H); X,Y,Z=P[...,0],P[...,1],P[...,2]
bw,bh=.42,.21; row=np.floor(Y/bh); xo=X/bw+(row%2)*.5; col=np.floor(xo); fx=np.minimum(xo%1,1-xo%1)*bw; fy=np.minimum((Y/bh)%1,1-(Y/bh)%1)*bh
var=(np.sin(row*127.1+col*311.7)*43758.5453)%1; joint=np.exp(-(np.minimum(fx,fy)/.0065)**2); lip=np.exp(-(((Y/bh)%1*bh-.195)/.006)**2)*(1-joint)
grain=rng.normal(size=(H,W)).astype(f32); g2=np.asarray(Image.fromarray(rng.normal(size=(H//6,W//6)).astype(f32)).resize((W,H),Image.BICUBIC))
wallmod=(1-.36*joint)*(1+.10*(var-.5))*(1+.10*lip)*(1+.012*grain+.008*g2)
blue=np.array([.018,.085,.40],f32); white=np.array([.86,.87,.86],f32); warm=np.array([1.0,.86,.62],f32); cool=np.array([.93,.97,1.0],f32)
light=low*cool+sun*(1.12 if V_!='phone' else .95)*warm
def wallcol(a): 
    c=a*wallmod[...,None]*light; k=np.clip(1-Y/.14,0,1)>0; c[k&wall]=(np.array([.02,.022,.026])*light)[k&wall]; return c
fl=np.array([.36,.355,.35],f32)*(1+.03*grain)[...,None]
yel=np.array([.93,.56,.01],f32)
aa=lambda d,w_: np.clip((w_-np.abs(d))/(.004)+.5,0,1)
bay=np.zeros((H,W),f32); R_=dict(desk=[(2.45,.42,(-4.86,-2.1,-.93,1.0,2.1,3.24,4.86))],phone=[(1.95,.3,(-2.5,-.03,1.03,2.52)),(4.72,2.75,(-1.76,-.06,.83,1.77))],wall=[])[V_]
for zf,zb,_ in R_: bay=np.maximum(bay,aa(Z-zf,.05))
for zf,zb,xs in R_:
  for x in xs: bay=np.maximum(bay,aa(X-x,.045)*((Z<zf+.05)&(Z>zb)))
fl=fl*(1-bay[...,None])+yel*bay[...,None]*(1+.03*grain[...,None])
# floor mirror of the wall: flip the wall about its base, stretch and blur
def compose(a):
    wc=wallcol(a); out=wc.copy(); b=int(H*BASE); fr=H-b; src=wc[max(0,b-int(fr*1.75)):b][::-1]; im=np.stack([np.asarray(Image.fromarray(src[...,i].astype(f32)).resize((W//10,fr//6),Image.BOX).resize((W,fr),Image.BICUBIC)) for i in range(3)],-1)
    cosv=np.abs((P-CAM)[...,1])/np.linalg.norm(P-CAM,axis=-1); F=(.05+.95*(1-cosv)**5)[b:,:,None]*.6+.03
    out[b:]=(fl*light)[b:]*(1-F)+im*F*1.15; return out
def tone(c): c=np.clip(c*1.22,0,None); c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14); return (np.clip(np.where(c<=.0031308,c*12.92,1.055*np.clip(c,1e-9,None)**(1/2.4)-.055),0,1)*255+.5).astype(np.uint8)
Image.fromarray(tone(compose(blue))).save(OUT+'/'+V_+'-blue.png'); Image.fromarray(tone(wallcol(white)*wall[...,None])).save(OUT+'/'+V_+'-white.png'); print(W,H,round(time.time()-t0,1),'s')
