"""Lo que comparten los modelos de agua: rios por tramos, costa, obras y barcos. Guarda en modelos/agua y datos/agua.
Se dibuja en metros, con x = derecha, y = avance y z = altura. En rios y costa, z = 0 es el terreno de la orilla; en los barcos, la linea de flotacion."""
import importlib.util, os, sys; AQA = os.path.dirname(os.path.abspath(__file__)); AGU = os.path.abspath(os.path.join(AQA, '..')); sys.path[:0] = [AQA, os.path.join(AGU, '..', 'naturaleza', 'comun')]
import nat; from obra import *; from nat import *
nat.SALIDA, nat.PREFIJO, nat.NDATOS = AGU, 'modelos/agua', os.path.join(RAIZ, 'datos', 'agua')
_e = importlib.util.spec_from_file_location('rocas_nat', os.path.join(nat.BASE, 'rocas', 'fuente', 'modelo.py')); rocas = importlib.util.module_from_spec(_e); _e.loader.exec_module(rocas)
class _A(nat._Modelo):
    def pieza(s, *a, **k): M = super().pieza(*a, **k); M.mezcla = 1; M.bisel = .014; M.fino = 1.5; return M
kit.Modelo = _A
AGUA = -1.1                                                       # nivel del agua de los rios, bajo el terreno
def onda(y, L, sem, n=3):
    """vaiven suave que se repite cada L metros: asi un tramo casa con el siguiente"""
    r = np.random.default_rng(sem); return sum(r.uniform(.4, 1)/k*sin(2*pi*k*y/L+r.uniform(0, 6.28)) for k in range(1, n+1))/1.4
def banda(M, P, tira, esc=1., c=None, tinte=None, corre=False):
    """superficie por filas de puntos P[i][j]; vista desde arriba, i avanza en y y j hacia la derecha. La textura va en coordenadas del mundo, para que case con la pieza vecina; con corre, a lo largo de las filas (agua que cae)"""
    k = TIRAS[tira][3]/2048*esc; M.n += 1; col = lin(c) if c is not None else (1, 1, 1)
    D = 0
    for A, B in zip(P, P[1:]):
        d0 = D; D += (V(B[len(B)//2])-V(A[len(A)//2])).length
        for j in range(len(A)-1):
            q = [V(A[j]), V(A[j+1]), V(B[j+1]), V(B[j])]; g = [d0, d0, D, D]
            for f, h in (((q[0], q[1], q[2]), g[:3]), ((q[0], q[2], q[3]), (g[0], g[2], g[3]))):
                n = (f[1]-f[0]).cross(f[2]-f[0])
                if n.length < 1e-7: continue
                a = max(range(3), key=lambda i: abs(n[i])*(1, 1, 1.2)[i]); u = [(p.y*k, p.x*k) if a == 2 else (p.y*k, p.z*k) if a == 0 else (p.x*k, p.z*k) for p in f] if not corre else [(w*k, p.x*k) for w, p in zip(h, f)]; t = tinte(sum(f, V((0, 0, 0)))/3) if tinte else 1; M._cara(f, u, tira, tuple(min(1, x*t) for x in col))
def piedra(M, sem, s, pos, tira='s_granito', tope=3, c=None, giro=0, cortes=7):
    """una piedra apoyada en un punto"""
    P, F = rocas.forma(sem, s, cortes, .09, .7, max(1, tope-M.lv)); a = math.radians(giro); R = np.array([[cos(a), -sin(a), 0], [sin(a), cos(a), 0], [0, 0, 1]]); rocas.malla(M, P@R.T+np.array(pos, float), F, tira, c, 1.4)
def ys(L, lv, paso=(1.2, 2.4, 6)): n = round(L/paso[lv]); return [L*i/n for i in range(n+1)]
def tapa(M, p, fondo, tira, atras):
    """cierra el extremo de un tramo: la linea de puntos p y, por debajo, la cota fondo. atras: el lado que mira a -y"""
    p = [V(q) for q in p]; p = p if p[0].x < p[-1].x else p[::-1]; q = [V((p[0].x, p[0].y, fondo)), V((p[-1].x, p[-1].y, fondo))]+p[::-1]; M.poli(q if atras else q[::-1], tira, eje=(1, 0, 0))
