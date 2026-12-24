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
def carne(M, P, R, tira, c, n=10, tapas=True, gira=0, cx=(1, 0, 0)):
    """volumen blando a lo largo de una linea de puntos P. R: (radio a lo ancho, radio a lo alto) en cada uno; con 4 numeros, (ancho, arriba, abajo, 0)"""
    P = [V(p) for p in P]; R = list(R)
    if M.lv == 2 and len(P) > 3: i_ = (0, len(P)//2, len(P)-1); P, R = [P[i] for i in i_], [R[i] for i in i_]
    n = max(4, round(n*(1, .62, .42)[M.lv])); X = V(cx); an = []
    for i, p in enumerate(P):
        d = (P[min(i+1, len(P)-1)]-P[max(i-1, 0)]).normalized(); x = (X-d*X.dot(d)).normalized(); w = x.cross(d); r = R[i]; r = (r, r) if isinstance(r, (int, float)) else r; a, b, e = r[0], r[1], r[2] if len(r) > 2 else r[1]
        an.append([p+x*a*cos(t)+w*(b if sin(t) > 0 else e)*sin(t) for t in [2*pi*(k+.5)/n+gira for k in range(n)]])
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
