"""Ferramentas para desenhar chapa curva: uma carroçaria é uma função F(x, y, z) (negativa por dentro), feita de superfícies suaves
combinadas com arredondamentos. Daqui sai a malha com normais exatas (reflexos lisos), que se recorta por linhas desenhadas
(portas, vidros, luzes). Só numpy/scipy/scikit-image; nada vem de modelos de terceiros."""
import numpy as np
from scipy.interpolate import RectBivariateSpline, CubicSpline, PchipInterpolator
from skimage.measure import marching_cubes

def fair(a, b, k):
    """como smax, mas a curvatura também entra e sai a zero: na chapa, um degrau na curvatura parte os reflexos (1,5 k dá o mesmo arredondado no meio)"""
    k = 1.5 * k; h = np.maximum(k - np.abs(a - b), 0) / k; return np.maximum(a, b) + h ** 3 * k / 6
def smax(a, b, r):
    """máximo com arredondamento de raio ~r"""
    h = np.clip(.5 + .5 * (a - b) / r, 0, 1); return b * (1 - h) + a * h + r * h * (1 - h)
def smin(a, b, r): return -smax(-a, -b, r)
def soft(t, w):
    """rampa max(t, 0) com a dobra arredondada em w"""
    return .5 * (t + np.sqrt(t * t + w * w))
def step(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
class Tab:
    """superfície suave a partir de uma tabela (linhas = u, colunas = v)"""
    def __init__(s, u, v, T, sm=0.): u, v, T = map(np.asarray, (u, v, T)); s.f = RectBivariateSpline(u, v, T, kx=3, ky=3, s=sm); s.b = u[0], u[-1], v[0], v[-1]
    def __call__(s, u, v): return s.f.ev(np.clip(u, s.b[0], s.b[1]), np.clip(v, s.b[2], s.b[3]))
class Line:
    """curva suave por pontos (t, valor); fora dos limites continua a direito"""
    def __init__(s, pts, mono=False): p = np.array(sorted(pts), float); s.a, s.b = p[0, 0], p[-1, 0]; s.f = (PchipInterpolator if mono else CubicSpline)(*p.T, **({} if mono else {'bc_type': 'natural'})); s.d = s.f.derivative()
    def __call__(s, t): c = np.clip(t, s.a, s.b); return s.f(c) + s.d(c) * (t - c)

class Mesh:
    def __init__(s, V, F): s.V, s.F = np.asarray(V, float), np.asarray(F, int)
    def clean(s):
        u, inv = np.unique(s.F, return_inverse=True); return Mesh(s.V[u], inv.reshape(-1, 3)) if len(s.F) else Mesh(np.zeros((0, 3)), np.zeros((0, 3), int))

def grad(F, V, e=4e-4):
    G = np.empty_like(V)
    for i in range(3): d = np.zeros(3); d[i] = e; G[:, i] = (F(V + d) - F(V - d)) / (2 * e)
    return G
def project(F, V, n=4, lock_y=None, tol=.02):
    """leva os pontos para F = 0 (lock_y: os que estão no plano do meio ficam lá)"""
    V = V.copy()
    for _ in range(n):
        g = grad(F, V)
        if lock_y is not None: g[lock_y, 1] = 0
        d = (F(V) / np.maximum((g * g).sum(1), .05))[:, None] * g; l = np.linalg.norm(d, axis=1, keepdims=True); V -= d * np.minimum(1, tol / np.maximum(l, 1e-9))
    return V
def polygonize(F, lo, hi, h):
    n = [int(np.ceil((b - a) / h)) + 1 for a, b in zip(lo, hi)]; ax = [a + h * np.arange(k) for a, k in zip(lo, n)]
    P = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3); val = F(P).reshape(n)
    V, T, _, _ = marching_cubes(val, 0., spacing=(h,) * 3); return Mesh(V + np.array(lo), T[:, ::-1])

def split(M, f, F=None, refine=0.):
    """corta a malha pela linha f = 0 (f: função dos pontos). Devolve (lado f < 0, lado f > 0). F: volta a pôr os pontos novos na superfície"""
    V, T = M.V, M.F
    if not len(T): return M, M
    s = f(V); s = np.where(np.abs(s) < 2e-5, 0., s); sg = np.sign(s).astype(int)
    t = sg[T]; lo, hi = t.min(1), t.max(1); neg, pos, mix = hi <= 0, (lo >= 0) & (hi > 0), (lo < 0) & (hi > 0)
    Tm = T[mix]
    E = np.sort(np.concatenate([Tm[:, [0, 1]], Tm[:, [1, 2]], Tm[:, [2, 0]]]), 1); E = np.unique(E[sg[E[:, 0]] * sg[E[:, 1]] < 0], axis=0)
    a, b = V[E[:, 0]].copy(), V[E[:, 1]].copy(); fa, fb = s[E[:, 0]], s[E[:, 1]]; q = fa / (fa - fb)
    for _ in range(5):   # secante com limites: a linha pode ser curva dentro do triângulo
        p = a + (b - a) * q[:, None]
        if F is not None: p = project(F, p, 1)
        fp = f(p); m = fp * fa > 0; a[m], fa[m] = (a + (b - a) * q[:, None])[m], fp[m]; b[~m], fb[~m] = (a + (b - a) * q[:, None])[~m], fp[~m]; d = fa - fb; q = np.where(np.abs(d) > 1e-12, fa / np.where(np.abs(d) > 1e-12, d, 1), .5); q = np.clip(q, .02, .98)
    N = a + (b - a) * q[:, None]
    if F is not None and len(N): N = project(F, N, 2, np.abs(N[:, 1]) < 1e-7)
    idx = {(i, j): len(V) + k for k, (i, j) in enumerate(E)}; g = lambda i, j: idx[(i, j) if i < j else (j, i)]; A, B = [], []
    for tri in Tm.tolist():
        k = [sg[i] for i in tri]
        if 0 in k:
            z = k.index(0); i, j, l = tri[z], tri[(z + 1) % 3], tri[(z + 2) % 3]; m = g(j, l); (A if sg[j] < 0 else B).append((i, j, m)); (A if sg[l] < 0 else B).append((i, m, l))
        else:
            o = next(z for z in range(3) if k[z] != k[(z + 1) % 3] and k[z] != k[(z + 2) % 3]); i, j, l = tri[o], tri[(o + 1) % 3], tri[(o + 2) % 3]; p, r = g(i, j), g(i, l)
            (A if sg[i] < 0 else B).append((i, p, r)); W = A if sg[j] < 0 else B; W.append((p, j, l)); W.append((p, l, r))
    W = np.concatenate([V, N]) if len(N) else V; f3 = lambda L: np.array(L, int).reshape(-1, 3)
    return Mesh(W, np.concatenate([T[neg], f3(A)])).clean(), Mesh(W, np.concatenate([T[pos], f3(B)])).clean()

def refine(M, near, F, n=1, emin=0.):
    """divide em quatro os triângulos perto de uma linha (near: distância com sinal no ponto), para os recortes saírem finos; emin: não mexe nos que já são mais pequenos"""
    for _ in range(n):
        V, T = M.V, M.F; e = np.linalg.norm(V[T] - V[np.roll(T, 1, 1)], axis=2).max(1); d = np.abs(near(V))[T].min(1); S = (d < e * 1.1) & (e > emin)
        ed = np.sort(np.concatenate([T[S][:, [0, 1]], T[S][:, [1, 2]], T[S][:, [2, 0]]]), 1)
        if not len(ed): return M
        ed = np.unique(ed, axis=0); key = ed[:, 0] * len(V) + ed[:, 1]; mid = (V[ed[:, 0]] + V[ed[:, 1]]) / 2; mid = project(F, mid, 2, np.abs(mid[:, 1]) < 1e-7) if F else mid
        def look(a, b): k = np.minimum(a, b) * len(V) + np.maximum(a, b); i = np.minimum(np.searchsorted(key, k), len(key) - 1); return np.where(key[i] == k, len(V) + i, -1)
        a, b, c = T.T; m = np.stack([look(a, b), look(b, c), look(c, a)], 1); out = [T[(m < 0).all(1)]]; cnt = (m >= 0).sum(1)
        q = cnt == 3; a1, b1, c1 = T[q].T; x, y, z = m[q].T; out += [np.stack(t, 1) for t in ((a1, x, z), (x, b1, y), (z, y, c1), (x, y, z))]
        for r in range(3):   # uma ou duas arestas partidas
            R = np.roll(T, -r, 1); mr = np.roll(m, -r, 1); q = (cnt == 1) & (mr[:, 0] >= 0); a1, b1, c1 = R[q].T; x = mr[q, 0]; out += [np.stack(t, 1) for t in ((a1, x, c1), (x, b1, c1))]
            q = (cnt == 2) & (mr[:, 0] >= 0) & (mr[:, 1] >= 0); a1, b1, c1 = R[q].T; x, y = mr[q, 0], mr[q, 1]; out += [np.stack(t, 1) for t in ((x, b1, y), (a1, x, y), (a1, y, c1))]
        M = Mesh(np.concatenate([V, mid]), np.concatenate(out))
    return M

# ---- linhas desenhadas em 2D
def spline(pts, n=14, closed=False, corners=()):
    """linha suave pelos pontos; corners: índices onde faz canto"""
    p = np.array(pts, float); N = len(p)
    if closed: k = sorted(corners) or [0]; segs = [[(k[i] + j) % N for j in range((k[(i + 1) % len(k)] - k[i]) % N + 1 or N + 1)] for i in range(len(k))]
    else: k = [0] + sorted(c for c in corners if 0 < c < N - 1) + [N - 1]; segs = [list(range(k[i], k[i + 1] + 1)) for i in range(len(k) - 1)]
    out = []
    for s in segs:
        q = p[s]; d = np.r_[0, np.cumsum(np.sqrt(np.linalg.norm(np.diff(q, axis=0), axis=1)))]
        if len(q) == 2: c = q
        else: per = closed and not corners; c = CubicSpline(d, q, bc_type='periodic' if per else 'natural')(np.linspace(0, d[-1], n * (len(q) - 1) + 1))
        out.append(c[:-1])
    if not closed: out.append(p[-1:])
    return np.concatenate(out)
def dist(P, L, closed=False):
    """distância de cada ponto 2D à linha L"""
    A = L; B = np.roll(L, -1, 0)
    if not closed: A, B = A[:-1], B[:-1]
    best = np.full(len(P), 1e9)
    for i in range(0, len(A), 64):
        a, d = A[i:i + 64][None], (B - A)[i:i + 64][None]; w = P[:, None] - a; t = np.clip((w * d).sum(2) / np.maximum((d * d).sum(2), 1e-14), 0, 1); best = np.minimum(best, np.linalg.norm(w - d * t[..., None], axis=2).min(1))
    return best
def inside(P, L):
    x, y = P.T; r = np.zeros(len(P), bool); A, B = L, np.roll(L, -1, 0)
    for (x0, y0), (x1, y1) in zip(A, B):
        if y0 != y1: r ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
    return r
def poly(L, ax=(0, 2), grow=0.):
    """função para split: negativa dentro do contorno fechado L, visto no plano ax"""
    L = np.asarray(L)
    def f(V): P = V[:, ax]; return np.where(inside(P, L), -1, 1) * dist(P, L, True) - grow
    return f
def rim(M):
    """arestas do contorno da peça, com o sentido da malha"""
    T = M.F; e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); k = np.sort(e, 1); _, inv, c = np.unique(k, axis=0, return_inverse=True, return_counts=True); return e[c[inv.ravel()] == 1]
# ---- alisar tabelas medidas: cada valor tem 2 a 5 mm de erro; a chapa passa o mais perto possível deles com a curvatura a mudar devagar
def passo(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * t * (t * (6 * t - 15) + 10)          # como step, sem degraus na curvatura
def _dif(x, o=3):
    x = np.asarray(x, float); M, n = np.eye(len(x)), len(x)
    for k in range(1, o + 1): M = np.diff(M, axis=0) / ((x[k:] - x[:-k]) / k)[:, None]
    return M * np.sqrt((x[o:] - x[:-o]) / o * n / np.ptp(x))[:, None]
def liso1(x, v, L, w=1.):
    D = _dif(x) * L ** 3; W = np.diag(np.ones(len(x)) * w); return np.linalg.solve(W + D.T @ D, W @ np.asarray(v, float))
def liso2(x, y, T, Lx, Ly, w=1.):
    T = np.asarray(T, float); a, c = T.shape; Dx, Dy = np.kron(_dif(x) * Lx ** 3, np.eye(c)), np.kron(np.eye(a), _dif(y) * Ly ** 3); w = np.ravel(np.ones((a, c)) * w); return np.linalg.solve(np.diag(w) + Dx.T @ Dx + Dy.T @ Dy, w * T.ravel()).reshape(a, c)          # w: peso de cada valor
