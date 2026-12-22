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
        for yy in np.arange(-6.5,6.6,.1625):                                 # tornillos bajo y sobre rejillas
            for zz in (3.247,3.752):
                x=(yy+(9.85 if row==0 else 0))*K
                if 3<x<N-3: cv2.circle(H,(int(x*8),int((ZS[1]-zz)*K*8)),int(3*8),1.2,-1,cv2.LINE_AA,3)
        hgt[sl]=H; col[sl] *= (1-.55*np.clip(-H,0,1))[...,None]
        # rotulos tecnicos
        im = Image.fromarray(np.uint8(np.clip(col[sl],0,255))); dr = ImageDraw.Draw(im); ft = lambda s:ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',s)
        X = lambda y:(y+(9.85 if row==0 else 0))*K; Zp = lambda zz:(ZS[1]-zz)*K; g=(70,74,76)
        if row==0:
            dr.text((X(-1.25),Zp(1.17)),'200',font=ft(22),fill=g)
            dr.text((X(-.72),Zp(1.18)),'252-064-1',font=ft(32),fill=g)
        else:
            for k in range(3): dr.text((X(.12),Zp(1.178-.028*k)),('86 t      20,38 m','Bo\u2019Bo\u2019  3 kV / 25 kV','R  P  H'[:7])[k],font=ft(11),fill=g)
            dr.rectangle((X(.10),Zp(1.183),X(.48),Zp(1.088)),outline=g)
        col[sl] = np.asarray(im,np.float32)
    # ---- testero
    x = (np.arange(FW)+.5)/K-1.5; z = 3.85-(np.arange(FH)+.5)/K; X_,Z_ = np.meshgrid(x.astype(np.float32),z.astype(np.float32))
    c = mix(np.broadcast_to(G,X_.shape+(3,)),W,aa(2.198-Z_)); s1=streak(FH,FW,3,90,31); s2=streak(FH,FW,45,45,32)
    c = mix(c,hexrgb('#5b5145'),np.clip(.02+(.01+.018*s1+.02*s2)*np.clip((1.25-np.abs(X_))/.25,0,1)+.05*np.clip((1.75-Z_)/.35,0,1),0,.4))
    im = Image.fromarray(np.uint8(np.clip(c,0,255))); dr=ImageDraw.Draw(im)
    dr.text(((1.5-1.02)*K,(3.85-1.545)*K),'252-064-1',font=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',int(.105*K*1.35)),fill=(58,64,68))
    fr = (slice(FY,FY+FH),slice(0,FW)); col[fr]=np.asarray(im,np.float32); kt=np.clip((Z_-3.0)/.4,0,1); rough[fr]=(.36+.02*s2)*(1-kt)+.42*kt
    H = np.zeros((FH,FW),np.float32); cv2.line(H,(0,int((3.85-2.198)*K)),(FW,int((3.85-2.198)*K)),-.15,1); hgt[fr]=H
    # ---- techo
    y = (np.arange(N)+.5)/KR-9.85; xx=(np.arange(RH)+.5)/KR-1.25; s1=streak(RH,N,40,30,41); s2=streak(RH,N,5,5,42)
    Y,Xr=np.meshgrid(y,xx); fd=np.clip((8.55-np.abs(Y))/.7,0,1)*np.clip((1.08-np.abs(Xr))/.3,0,1); c = mix(np.broadcast_to(G,Y.shape+(3,)),hexrgb('#4c4238'),np.clip((.16+.07*s1+.03*s2+.14*np.exp(-(Xr/.5)**2))*fd,0,.6))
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
