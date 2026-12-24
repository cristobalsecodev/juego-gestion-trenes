"""Lo que comparten personas y animales. Guarda en modelos/vida y datos/vida.
Se dibuja en metros, con x = derecha, y = fondo y z = altura; pies en z = 0 y la cara mira a -y (+Z en el juego)."""
import os, sys; AQV = os.path.dirname(os.path.abspath(__file__)); VID = os.path.abspath(os.path.join(AQV, '..')); sys.path[:0] = [AQV, os.path.join(VID, '..', 'naturaleza', 'comun')]
import nat, telas; from obra import *; from nat import *
nat.SALIDA, nat.PREFIJO, nat.NDATOS = VID, 'modelos/vida', os.path.join(RAIZ, 'datos', 'vida'); _y = 0
for _n, (_p, _k) in telas.TIRAS_V.items(): TIRAS[_n] = ('Vida', _y+telas.BORDE, _p, _k, telas.W, telas.A); _y += _p+2*telas.BORDE
_ruta = kit.RUTA; kit.RUTA = lambda n: os.path.join(VID, 'texturas', n+'.jpg') if n.startswith('Vida') else _ruta(n)
class _V(nat._Modelo):
    anima_todo = True
    def pieza(s, *a, **k): M = super().pieza(*a, **k); M.ang = 75; return M
kit.Modelo = _V
from scipy.interpolate import PchipInterpolator
TELA = {'tela', 'vaquero', 'punto'}
def carne(M, P, R, tira, c, n=10, tapas=True, gira=0, cx=(1, 0, 0), liso=False, pliegue=None):
    """volumen blando a lo largo de una linea de puntos P. R: (radio a lo ancho, radio a lo alto) en cada uno; con 3 numeros, (ancho, arriba, abajo).
    De cerca se redondea entre punto y punto y la ropa hace pliegues; liso lo evita. pliegue: cuanto se arruga, en parte del radio"""
    P = [V(p) for p in P]; R = [(r, r, r) if isinstance(r, (int, float)) else (r[0], r[1], r[2] if len(r) > 2 else r[1]) for r in R]; X = V(cx)
    if M.lv == 2 and len(P) > 3: i_ = (0, len(P)//2, len(P)-1); P, R = [P[i] for i in i_], [R[i] for i in i_]
    if M.lv == 0 and not liso:
        n = round(n*1.75); L = np.concatenate([[0], np.cumsum([max(1e-5, (b-a).length) for a, b in zip(P, P[1:])])]); g = max(max(max(r) for r in R), .004); k = max(2, min(7, round(L[-1]/max(len(P)-1, 1)/(g*.42)))) if len(P) > 2 else max(1, min(5, round(L[-1]/(g*.6)))); s = np.concatenate([np.linspace(a, b, k, endpoint=False) for a, b in zip(L, L[1:])]+[[L[-1]]])
        f = (lambda D: PchipInterpolator(L, D, axis=0)(s)) if len(P) > 2 else (lambda D: np.array([np.interp(s, L, q) for q in np.array(D, float).T]).T); P = [V(tuple(v)) for v in f([p[:] for p in P])]; R = [tuple(map(float, r)) for r in f(R)]
    n = max(4, round(n*(1, .62, .42)[M.lv])); an = []; amp = (.030 if tira in TELA else 0) if pliegue is None else pliegue; amp = amp if M.lv == 0 and not liso else 0; r_ = np.random.default_rng(int(sum(abs(v) for v in P[0])*997) % 9973); q = r_.uniform(0, 6.28, 6)
    for i, p in enumerate(P):
        d = (P[min(i+1, len(P)-1)]-P[max(i-1, 0)]).normalized(); x = (X-d*X.dot(d)).normalized(); w = x.cross(d); a, b, e = R[i]; A = [2*pi*(k+.5)/n+gira for k in range(n)]; u = p.dot(d); g = max(a, b, .01)
        z = lambda t: 1+amp*(sin(u/g*3.1+2*sin(t+q[0])+q[1])*.6+sin(3*t+u/g*1.7+q[2])*.5+.4*sin(5*t-u/g*2.3+q[3])) if amp else 1
        an.append([p+x*a*z(t)*cos(t)+w*(b if sin(t) > 0 else e)*z(t)*sin(t) for t in A])
    M.piel(an, tira, c, tapas)
def redondo(p, r, k=3):
    """extremo redondeado: anade a una punta unos anillos que se cierran. Devuelve factores de radio"""
    return [(cos(pi/2*i/k), sin(pi/2*i/k)) for i in range(1, k+1)]
def bola(M, p, r, tira, c, n=10, k=5):
    """elipsoide; r = (rx, ry, rz)"""
    p = V(p); r = (r, r, r) if isinstance(r, (int, float)) else r; k = max(3, k-M.lv); carne(M, [p+Z*r[2]*-cos(pi*i/k) for i in range(k+1)], [(max(.0015, r[0]*sin(pi*i/k)), max(.0015, r[1]*sin(pi*i/k))) for i in range(k+1)], tira, c, n)
_exporta = nat.exporta
def exporta(ob, r):
    """la postura de reposo es la dibujada, no el primer paso de la animacion, que es la que deja el exportador"""
    pos = {o.name: o.location.copy() for o in ob if o.animation_data}; res = _exporta(ob, r); b = open(r, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+n]); bn = b[20+n:]
    for q in j['nodes']:
        if q.get('name') in pos: v = pos[q['name']]; q['translation'] = [v.x, v.z, -v.y]; q.pop('rotation', None); q.pop('matrix', None)
    t = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode(); t += b' '*(-len(t) % 4); open(r, 'wb').write(struct.pack('<4sII', b'glTF', 2, 20+len(t)+len(bn))+struct.pack('<I4s', len(t), b'JSON')+t+bn); return res
nat.exporta = exporta
