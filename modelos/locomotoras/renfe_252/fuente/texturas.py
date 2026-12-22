"""Atlas 4096: color, ORM (oclusion/rugosidad/metal) y normales."""
import os, numpy as np, cv2, math
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI,'salida'); os.makedirs(SAL,exist_ok=True)
N = 4096; K = 4096/9.85                      # px por metro en laterales y testero
ZS = (1.0, 3.8); HS = int((ZS[1]-ZS[0])*K)   # alto de cada tira lateral
FY = 2*HS+24; FW = int(3.0*K); FH = int((3.85-1.3)*K)
RY = 3560; RH = 512; KR = N/19.7             # techo
PAL = {  # nombre: (hex, rugosidad, metal)
 'negro':('#17191a',.62,0),'bastidor':('#403e3a',.68,.1),'gris':('#4a5557',.40,0),'faldon':('#6b7475',.42,.1),'blanco':('#e6e8e6',.34,0),
 'acero':('#8b8e90',.36,.9),'pulido':('#c3c6c8',.2,1),'rueda':('#352f2c',.7,.3),'muelle':('#4a4a47',.5,.3),'barra':('#5c221f',.5,.1),
 'aislador':('#43221c',.22,0),'aislclaro':('#b9b6ad',.35,0),'rojo':('#a81f22',.4,0),'azul':('#2358a5',.4,0),'goma':('#101112',.85,0),
 'crema':('#c6b78f',.45,0),'alu':('#a9adaf',.42,.75),'interior':('#7c8078',.7,0),'asiento':('#28344a',.85,0),'mesa':('#33373a',.6,0),
 'panto':('#8f9393',.45,.5),'carbon':('#1c1c1d',.5,.2),'marco':('#0b0c0c',.72,0),'lente':('#dfe4e6',.08,.6),'optica':('#c9ced0',.12,.9),
 'optroja':('#7c0f12',.12,.2),'cable':('#0f1011',.6,0),'piso':('#5d6163',.75,.2),'polvo':('#4a443e',.8,.1),'cortina':('#a8a48f',.8,0),'hierro':('#5d5751',.6,.5),'pantalla':('#0b1a24',.15,0),'grisclaro':('#8e979b',.45,.1)}
names = list(PAL); PX, PY, PC = 1300, FY+10, 72
def sw(name):
    i = names.index(name); return ((PX+(i%16)*PC+PC/2)/N, 1-(PY+(i//16)*PC+PC/2)/N)
GR = (2500, FY+10, 760, 340)                 # rejilla de aletas
AD = (3300, FY+10, 340, 340)                 # chapa antideslizante
def uv_side(u, z):                           # u = y vista desde +X (cabina 1 a la izquierda)
    row = 0 if u < 0 else 1; uu = u+9.85 if u < 0 else u
    return (min(max(uu*K,1),N-1)/N, 1-(row*(HS+8)+(ZS[1]-z)*K)/N)
def uv_front(x, z): return ((x+1.5)*K/N, 1-(FY+(3.85-z)*K)/N)
def uv_roof(x, y): return ((y+9.85)*KR/N, 1-(RY+(x+1.25)*KR)/N)
def uv_rect(R, a, b): return ((R[0]+3+a*(R[2]-6))/N, 1-(R[1]+3+(1-b)*(R[3]-6))/N)

CIF = {'1': (3660, FY+10, 90, 130), '2': (3760, FY+10, 90, 130)}       # numero de cabina, para la puerta
def suave(p, n=8):
    """curva que pasa por todos los puntos"""
    if len(p)<3: return [tuple(q) for q in p]
    p=np.float64(p); q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); o=[]
    for i in range(1,len(q)-2):
        a,b,c,d=q[i-1:i+3]
        for t in np.arange(n)/n: o.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)))
    return o+[tuple(p[-1])]
def renfe():
    """logotipo parecido al de Renfe, dibujado letra a letra sobre la foto rectificada de la 252-064. Contornos en metros:
    x desde el borde izquierdo, altura desde la linea de base; cada letra es (contorno, hueco)"""
    e=[[(697,482),(670,515)],[(670,515),(600,524),(510,528),(440,522),(400,505),(383,470),(386,440),(402,395),(440,330),(500,280),(580,250),(670,235),(740,236),(790,243),(820,262),(828,290),(815,330),(780,365),(730,390),(660,405),(600,410),(490,410)],[(490,410),(483,440),(487,468),(505,483),(550,491),(610,491),(697,482)]]
    ho=[[(520,383),(600,383),(650,375),(700,350),(730,310),(740,280),(728,264),(690,260),(640,265),(590,290),(550,330),(520,383)]]
    L=[([[(38,517)],[(135,352),(170,292),(210,262),(290,240),(370,233),(440,234),(500,241)],[(470,270),(400,268),(330,272),(290,288),(255,320),(238,348),(205,404)],[(140,517)]],[]),(e,ho),
     ([[(780,520),(925,240)],[(1160,240),(1200,243),(1230,258),(1245,285),(1238,325),(1210,378)],[(1135,520),(1040,520)],[(1105,394),(1130,345),(1140,305),(1132,283),(1110,272),(1080,270)],[(1007,270),(882,520)]],[]),
     ([[(1665,43),(1600,50),(1540,75),(1480,120),(1430,180),(1395,240),(1350,330),(1310,405),(1270,480),(1230,570),(1180,635),(1130,670),(1080,690)],[(1050,720),(1120,710),(1190,685),(1250,640),(1310,560),(1350,490),(1395,390),(1420,330),(1450,295),(1490,278),(1535,270)],[(1557,243),(1478,243)],[(1478,243),(1510,170),(1550,105),(1590,75),(1645,64)]],[]),
     ([[(x+1105,y+3) for x,y in t] for t in e],[[(x+1105,y+3) for x,y in t] for t in ho])]
    return [[[((x-38)/450,(520-y)/450) for t in c for x,y in suave(t)] for c in (a,b) if c] for a,b in L]
def pon_renfe(im,x,base,ax,az,color):
    """pinta el logotipo en una imagen: x y base en pixeles; ax, az = pixeles por metro a lo ancho y a lo alto"""
    Q=4; m=np.zeros((im.height,im.width),np.uint8); ys=[]; g=renfe(); x0,x1=int(max(0,x-4)),int(min(im.width,x+4.2*ax+8)); y0,y1=int(max(0,base-1.2*az)),int(min(im.height,base+.6*az))
    if x1<=x0: return
    t=np.zeros(((y1-y0)*Q,(x1-x0)*Q),np.uint8)
    for c in g:
        for i,k in enumerate(c): cv2.fillPoly(t,[np.int32([((x+a*ax-x0)*Q*16,(base-b*az-y0)*Q*16) for a,b in k])],0 if i else 255,cv2.LINE_AA,4)
    im.paste(Image.new('RGB',(x1-x0,y1-y0),color),(x0,y0),Image.fromarray(cv2.resize(t,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)))

AY = [0,3.2,4.2,5.2,6.1,7.094,7.75,8.05,9.25,9.9]
AZ = [3.232,3.226,3.205,3.15,3.045,2.86,2.70,2.60,2.198,2.198]
from bisect import bisect
def arch(y):
    from scipy.interpolate import PchipInterpolator
    y = np.abs(y); g = np.linspace(0,9.9,991); lin = np.interp(g, AY, AZ)
    a = PchipInterpolator([0,3.4,4.6,5.8,7.094,7.75,8.05],[3.232,3.226,3.185,3.075,2.86,2.71,2.60])(np.minimum(g,8.05))
    k = np.hanning(61); k /= k.sum(); a = np.convolve(np.pad(a,30,'edge'),k,'valid')
    m = np.clip((g-7.5)/.5,0,1); s = a*(1-m)+lin*m    # la diagonal de cabina es recta
    return np.interp(y, g, s)

def main():
    rng = np.random.default_rng(4)
    hexrgb = lambda h: np.array([int(h[i:i+2],16) for i in (1,3,5)], np.float32)
    col = np.zeros((N,N,3),np.float32); col[:] = hexrgb(PAL['gris'][0])
    rough = np.full((N,N),.42,np.float32); metal = np.zeros((N,N),np.float32); hgt = np.zeros((N,N),np.float32); occ = np.ones((N,N),np.float32)
    G,W = hexrgb(PAL['gris'][0]), hexrgb(PAL['blanco'][0]); P = hexrgb('#833a68')
    def streak(h,w,sx,sy,seed):
        r = np.random.default_rng(seed).normal(size=(h//2+1,w//2+1)).astype(np.float32)
        a = cv2.GaussianBlur(r,(0,0),sigmaX=sx/2,sigmaY=sy/2); a/=a.std(); return cv2.resize(a,(w,h))
    mix = lambda a,b,m: a*(1-m[...,None])+b*m[...,None]
    aa = lambda d: np.clip(d*K+.5,0,1)            # borde suavizado de 1 px
    # ---- laterales
    for row in (0,1):
        y0 = row*(HS+8); u = (np.arange(N)+.5)/K - (9.85 if row==0 else 0); z = ZS[1]-(np.arange(HS+8)+.5)/K
        U,Z = np.meshgrid(u.astype(np.float32),z.astype(np.float32)); A = arch(u).astype(np.float32)[None,:]
        c = mix(np.broadcast_to(G,U.shape+(3,)), W, aa(A-Z))
        for a,b in ((1.42,1.52),(1.205,1.377)): c = mix(c,P,np.minimum(np.minimum(aa(Z-a),aa(b-Z)),aa(9.2-np.abs(U))))
        s1 = streak(HS+8,N,3,120,10+row); s2 = streak(HS+8,N,60,50,20+row)
        low = np.clip((1.75-Z)/.75,0,1)**1.6; und = np.clip((3.25-Z)/.5,0,1)*np.clip((Z-2.2)/1.0,0,1)
        q9=1-np.clip((np.abs(U)-8.7)/.5,0,1)*np.clip((Z-2.3)/.3,0,1); d = np.clip(.018+.016*s1*(.4+und)+.012*s2+.075*low*(1+.35*s2),0,.5)*q9+.02*(1-q9)
        c = mix(c,hexrgb('#5b5145'),d); r = .36+.09*low+.03*s2*.6
        lav = np.zeros(U.shape,np.float32)                                    # marcas de pegatinas quitadas y pasadas del cepillo de lavado
        for a0,b0,w0,h0,v0 in ((3.9,2.45,.10,.40,-.5),(-3.3,2.2,.42,.22,.5),(5.3,1.95,.13,.20,.6),(-5.1,2.6,.12,.35,.5)): lav += v0*np.minimum(np.minimum(aa(w0-np.abs(U-a0)),aa(h0-np.abs(Z-b0))),1)
        c *= (1+.012*lav)[...,None]; ce = np.zeros(U.shape,np.float32); rg = np.random.default_rng(77+row)
        for q in range(70): x_=rg.uniform(0,N); z_=rg.uniform(.35,1.9)*K; t_=rg.uniform(120,420); cv2.line(ce,(int(x_),int(z_)),(int(x_+t_),int(z_-t_*rg.uniform(.18,.38))),float(rg.uniform(.2,1)),1,cv2.LINE_AA)
        c = mix(c,hexrgb('#8b8478'),.13*cv2.GaussianBlur(ce,(0,0),1.1))
        for q in (-8.328,-2.36,2.36,8.328,-7.6,7.6):                          # churretes bajo los registros y las cerraduras
            zc = 1.14 if abs(q)>8 else 1.337 if abs(q)<3 else 1.72; c = mix(c,hexrgb('#5a4a38'),np.clip(.30*np.exp(-((U-q)/.05)**2)*np.clip((zc-.07-Z)/.03,0,1)*np.exp(-np.clip(zc-.07-Z,0,9)/.13)*(1+.4*s1),0,.5))
        kt=np.clip((Z-3.0)/.4,0,1); r = r*(1-kt)+.42*kt
        sl = slice(y0,y0+HS+8); col[sl]=c; rough[sl]=r
        H = np.zeros(U.shape,np.float32)
        def line(H,y1,z1,y2,z2,w=2,d=-1.):
            off = 9.85 if row==0 else 0
            p = lambda y,zz:(int((y+off)*K*8),int((ZS[1]-zz)*K*8)); cv2.line(H,p(y1,z1),p(y2,z2),d,w,cv2.LINE_AA,3)
        def rrect(H,ya,yb,za,zb,r,w=2,d=-1.):
            from geometria import roundpoly
            off = 9.85 if row==0 else 0
            q = np.array([((y+off)*K*8,(ZS[1]-zz)*K*8) for y,zz in roundpoly([(ya,za),(yb,za),(yb,zb),(ya,zb)],r,6)],np.int32)
            cv2.polylines(H,[q],True,d,w,cv2.LINE_AA,3)
        sg = -1 if row==0 else 1
        rrect(H,sg*7.749,sg*7.094,1.551,3.199,.07,3)                      # puerta
        for yy in (6.62,): line(H,sg*yy,1.02,sg*yy,3.79,2,-.6)              # junta de la caja
        line(H,-9.8,1.541,9.8,1.541,2,-.35); line(H,-7.0,3.215,7.0,3.215,2,-.7)
        line(H,sg*8.56,3.2,sg*8.62,3.79,2,-.4)
        for yy in (-5.87,-4.63,4.63,5.87): rrect(H,yy-.13,yy+.13,1.05,1.245,.05,2,-.8)     # tapas sobre los tirantes de izado
        for yy in np.arange(-6.5,6.6,.1625):                                 # tornillos bajo y sobre rejillas
            for zz in (3.247,3.752):
                x=(yy+(9.85 if row==0 else 0))*K
                if 3<x<N-3: cv2.circle(H,(int(x*8),int((ZS[1]-zz)*K*8)),int(3*8),1.2,-1,cv2.LINE_AA,3)
        hgt[sl]=H; col[sl] *= (1-.55*np.clip(-H,0,1))[...,None]
        # rotulos tecnicos
        im = Image.fromarray(np.uint8(np.clip(col[sl],0,255))); dr = ImageDraw.Draw(im); ft = lambda s:ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',s)
        X = lambda y:(y+(9.85 if row==0 else 0))*K; Zp = lambda zz:(ZS[1]-zz)*K; g=(70,74,76)
        pon_renfe(im,X(-1.715),Zp(2.045),K,K,tuple(int(v) for v in P))
        nar = lambda q:ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Bold.ttf' if os.path.exists('/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Bold.ttf') else '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',int(q*K*1.38))
        def rot(y,zz,t,q): dr.text((X(y),Zp(zz)),t,font=nar(q),fill=g,anchor='ls')
        def marco(a,b,c,d): dr.rectangle((X(a),Zp(d),X(b),Zp(c)),outline=g)
        rot(-1.17,1.075,'200',.062); marco(-1.20,-.95,1.06,1.15); marco(-.79,-.47,1.055,1.165); rot(-.77,1.13,'Renfe Operadora',.018); rot(-.77,1.10,'TALLER   REV.',.018); rot(-.77,1.07,'MAD',.018); dr.line((X(-.79),Zp(1.125),X(-.47),Zp(1.125)),fill=g)
        rot(-.37,1.072,'252-064-1',.085)
        for i,t in enumerate(('R+Mg 135 t   P 86 t','86 t   Bo’Bo’','3 kV =   25 kV ~')): marco(.40,.88,1.062+.03*(2-i),1.092+.03*(2-i)); rot(.42,1.069+.03*(2-i),t,.017)
        for i,t in enumerate(('20,38 m','10,50 m')):
            zz=1.128-.056*i; rot(1.06,zz,t,.032)
            for q,d in ((1.0,1),(1.30,-1)): x_=X(q); y_=Zp(zz+.016); dr.line((x_-9,y_,x_+9,y_),fill=g,width=2); dr.line((x_+4*d,y_-5,x_+9*d,y_,x_+4*d,y_+5),fill=g,width=2)
        marco(1.42,1.80,1.07,1.135); rot(1.44,1.085,'REV',.035); [dr.line((X(q),Zp(1.07),X(q),Zp(1.135)),fill=g) for q in (1.56,1.68)]
        for e in (1,-1):
            rot(e*5.25-.13,1.095,'3,00 m',.030)
            for q,d in ((-.19,1),(.17,-1)): x_=X(e*5.25+q); y_=Zp(1.11); dr.line((x_-8,y_,x_+8,y_),fill=g,width=2); dr.line((x_+4*d,y_-5,x_+8*d,y_,x_+4*d,y_+5),fill=g,width=2)
            x_=X(e*5.98); y_=Zp(1.12); dr.line((x_-14,y_,x_+14,y_),fill=g,width=3); dr.polygon([(x_-8,y_+4),(x_+8,y_+4),(x_,y_+16)],fill=g)
        col[sl] = np.asarray(im,np.float32)
    # ---- testero
    x = (np.arange(FW)+.5)/K-1.5; z = 3.85-(np.arange(FH)+.5)/K; X_,Z_ = np.meshgrid(x.astype(np.float32),z.astype(np.float32))
    c = mix(np.broadcast_to(G,X_.shape+(3,)),W,aa(2.198-Z_)); s1=streak(FH,FW,3,90,31); s2=streak(FH,FW,45,45,32)
    c = mix(c,hexrgb('#5b5145'),np.clip(.02+(.01+.018*s1+.02*s2)*np.clip((1.25-np.abs(X_))/.25,0,1)+.05*np.clip((1.75-Z_)/.35,0,1),0,.4))
    im = Image.fromarray(np.uint8(np.clip(c,0,255))); dr=ImageDraw.Draw(im)
    dr.text(((1.5-1.02)*K,(3.85-1.545)*K),'252-064-1',font=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',int(.105*K*1.35)),fill=(58,64,68))
    pon_renfe(im,(1.5-.305)*K,(3.85-1.632)*K,.61*K/4.20,.115*K/.62,(96,30,66))
    rg = np.random.default_rng(5); bi = Image.new('L',im.size,0); db = ImageDraw.Draw(bi)                    # mosquitos y picaduras
    for q in range(520): x_=rg.uniform(.35,2.65)*K; z_=(3.85-rg.uniform(1.40,2.60))*K; t_=rg.choice([.8,1.1,1.6,2.4],p=[.45,.3,.2,.05]); db.ellipse((x_-t_,z_-t_,x_+t_,z_+t_),fill=int(rg.uniform(90,220)))
    im.paste(Image.new('RGB',im.size,(74,56,40)),(0,0),bi)
    fr = (slice(FY,FY+FH),slice(0,FW)); col[fr]=np.asarray(im,np.float32); kt=np.clip((Z_-3.0)/.4,0,1); rough[fr]=(.36+.02*s2)*(1-kt)+.42*kt
    H = np.zeros((FH,FW),np.float32); cv2.line(H,(0,int((3.85-2.198)*K)),(FW,int((3.85-2.198)*K)),-.15,1); hgt[fr]=H
    # ---- techo
    y = (np.arange(N)+.5)/KR-9.85; xx=(np.arange(RH)+.5)/KR-1.25; s1=streak(RH,N,40,30,41); s2=streak(RH,N,5,5,42)
    Y,Xr=np.meshgrid(y,xx); fd=np.clip((8.55-np.abs(Y))/.7,0,1)*np.clip((1.08-np.abs(Xr))/.3,0,1); c = mix(np.broadcast_to(G,Y.shape+(3,)),hexrgb('#4c4238'),np.clip((.16+.07*s1+.03*s2+.14*np.exp(-(Xr/.5)**2))*fd,0,.6))
    ho = np.exp(-((np.abs(Y)-5.1)/1.5)**2)*np.exp(-(Xr/.62)**2); c = mix(c,hexrgb('#3a2a1e'),np.clip(ho*(.46+.12*s1+.06*s2),0,.72)*fd)
    s3 = cv2.GaussianBlur(np.random.default_rng(43).standard_normal((RH,N//16)).astype(np.float32),(0,0),14,sigmaY=3); s3 = cv2.resize(s3/s3.std(),(N,RH),interpolation=cv2.INTER_CUBIC)      # regueros a lo largo, joroba abajo
    jo = np.clip((np.abs(Y)-6.5)/.5,0,1); c = mix(c,hexrgb('#9a9684'),np.clip(.17+.10*s3+.05*s1,0,.45)*jo*np.clip((9.0-np.abs(Y))/1.4,0,1)); c = mix(c,hexrgb('#3b342b'),np.clip(-.05-.12*s3,0,.35)*jo)
    H = np.zeros((RH,N),np.float32)
    for yy in (-6.9,-3.95,-1.98,0,1.98,3.95,6.9):
        cv2.line(H,(int((yy+9.85)*KR),0),(int((yy+9.85)*KR),RH),-1,2)
        for q in np.arange(-1.05,1.06,.15): cv2.circle(H,(int((yy+.05+9.85)*KR*8),int((q+1.25)*KR*8)),14,1,-1,cv2.LINE_AA,3)
    rf=(slice(RY,RY+RH),slice(0,N)); col[rf]=c*(1-.4*np.clip(-H,0,1))[...,None]; rough[rf]=.46+(.16+.04*s1)*fd; hgt[rf]=H
    # ---- paleta
    for i,n in enumerate(names):
        h,r,m = PAL[n]; q=(slice(PY+(i//16)*PC,PY+(i//16+1)*PC),slice(PX+(i%16)*PC,PX+(i%16+1)*PC)); col[q]=hexrgb(h); rough[q]=r; metal[q]=m
    # ---- rejilla de aletas verticales con malla
    gx,gy,gw,gh = GR; X2,Y2=np.meshgrid(np.arange(gw),np.arange(gh)); fin=.5+.5*np.cos(X2*2*np.pi/13.1); hz=(Y2%28<2)
    q=(slice(gy,gy+gh),slice(gx,gx+gw)); n2=streak(gh,gw,14,30,51)
    col[q]=hexrgb('#1a1e20')+(fin[...,None]**1.5)*hexrgb('#3a4145')*.8; col[q]=mix(col[q],hexrgb('#6a5c4c'),np.clip(.12+.07*n2,0,.5)); col[q][hz]*=.8
    rough[q]=.7; hgt[q]=fin*3.2
    for x_ in (.25,.5,.75): cv2.line(H_ := np.zeros((gh,gw),np.float32),(int(x_*gw),0),(int(x_*gw),gh),1,5); col[q][H_>0]=hexrgb('#22282b'); hgt[q][H_>0]=4.5; hgt[q][np.roll(H_,5,1)>0]=-1
    sp_ = np.random.default_rng(52); pt = np.zeros((gh,gw),np.float32)
    for i in range(420): x_,y_=sp_.uniform(0,gw),gh*(1-sp_.beta(1.2,2.6)); cv2.ellipse(pt,(int(x_),int(y_)),(1,int(sp_.integers(2,9))),0,0,360,float(sp_.uniform(.15,.6)),-1,cv2.LINE_AA)
    col[q]=mix(col[q],hexrgb('#9a9488'),pt)
    for y_ in (7,gh-8):
        for x_ in range(12,gw,31): cv2.circle(hgt[q],(x_,y_),3,6,-1,cv2.LINE_AA); cv2.circle(col[q],(x_,y_),3,(96,104,108),-1,cv2.LINE_AA)
    # ---- numero de cabina
    for n_,(gx,gy,gw,gh) in CIF.items(): im=Image.new('RGB',(gw,gh),tuple(int(v) for v in W*.985)); ImageDraw.Draw(im).text((gw/2,gh/2),n_,font=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',92),fill=(60,64,68),anchor='mm'); col[gy:gy+gh,gx:gx+gw]=np.asarray(im,np.float32); rough[gy:gy+gh,gx:gx+gw]=.36
    # ---- antideslizante
    gx,gy,gw,gh = AD; X2,Y2=np.meshgrid(np.arange(gw),np.arange(gh)); d=((X2%20)<5)|((Y2%20)<5)
    q=(slice(gy,gy+gh),slice(gx,gx+gw)); col[q]=np.where(d[...,None],hexrgb('#3c3f41'),hexrgb('#0d0e0e')); rough[q]=.7; hgt[q]=cv2.GaussianBlur(d.astype(np.float32),(0,0),1)*2.5
    # ---- guardar
    hb=cv2.GaussianBlur(hgt,(0,0),.8); gx_=cv2.Sobel(hb,cv2.CV_32F,1,0,ksize=3)/8; gy_=cv2.Sobel(hb,cv2.CV_32F,0,1,ksize=3)/8
    n=np.dstack([-gx_*1.6,gy_*1.6,np.ones_like(gx_)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
    cv2.imwrite(SAL+'/T_252_Color.png',np.uint8(np.clip(col+rng.normal(0,.7,(N,N,1)),0,255))[...,::-1])
    cv2.imwrite(SAL+'/T_252_Normal.png',np.uint8(np.round((n*.5+.5)*255))[...,::-1])
    orm=np.dstack([metal,np.clip(rough,.05,1),occ]); cv2.imwrite(SAL+'/T_252_ORM.png',np.uint8(cv2.resize(orm,(2048,2048),interpolation=cv2.INTER_AREA)*255))
if __name__=='__main__': main()
