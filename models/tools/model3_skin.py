"""Chapa, vidros e luzes do Model 3 (2024+): corta a superfície de model3_body.py pelas linhas de model3_lines.py e devolve peças
(nome, material) -> (pontos, triângulos, normais). Desenho de raiz; ver model3.py."""
import numpy as np
from surf import *
from model3_body import F, Ys, YG, Zr, ZC, edge, basis, ang, NF, VF, AB, PT, CT, OM, AF, AR, flare, dq, dif, LZ, FR
import model3_lines as K

G = .0013                                         # meia folga das juntas
def weld(*M):
    V = np.concatenate([m.V for m in M]); o = np.cumsum([0] + [len(m.V) for m in M]); T = np.concatenate([m.F + a for m, a in zip(M, o)])
    _, i, inv = np.unique(np.round(V, 7), axis=0, return_index=True, return_inverse=True); T = inv.ravel()[T]; T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; return Mesh(V[i], T).clean()
def where(mask, f):
    """a função f só onde mask é verdade (fora: 1, isto é, 'fora do recorte')"""
    def g(V): o = np.ones(len(V)); m = mask(V); o[m] = f(V[m]) if m.any() else 0; return o
    return g
def crease(M, f, mask, n=2, emin=.011):
    """põe pontos da malha em cima de uma aresta da chapa (f = 0), para ela sair direita"""
    q = where(mask, f); return weld(*split(refine(M, q, F, n, emin), q, F))
def area(L, d, mask=lambda V: V[:, 0] > -9):
    """recorte pelo contorno L (pontos 3D), visto na direção d"""
    B = basis(d); q = np.array(L) @ B; return where(mask, lambda V: (lambda P: np.where(inside(P, q), -1, 1) * dist(P, q, True))(V @ B))
def flat2(L, ax, mask=lambda V: V[:, 0] > -9): q = np.array(L, float); return where(mask, lambda V: (lambda P: np.where(inside(P, q), -1, 1) * dist(P, q, True))(V[:, ax]))
def cut(M, f, g=G, fine=1):
    """tira da chapa a zona f < 0 com folga g. Devolve (peça, resto, junta)"""
    if fine: M = refine(M, f, F, fine, .013 if fine < 2 else .0075)
    a, r = split(M, lambda V: f(V) + g, F); j, r = split(r, lambda V: f(V) - g, F) if g else (Mesh(np.zeros((0, 3)), np.zeros((0, 3), int)), r); return a, r, j
def seam(M, L, d, mask, w=.0014, fine=4):
    """risco (junta) ao longo da linha L"""
    B = basis(d); q = np.array(L) @ B; f = where(mask, lambda V: dist(V @ B, q) - w); M = refine(M, where(mask, lambda V: dist(V @ B, q)), F, fine, .0032); return split(M, f, F)
def nrm(V, e=4e-4): g = grad(F, V, e); g[np.abs(V[:, 1]) < 1e-6, 1] = 0; return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)
def fnorm(V, T):
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); return f / np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-12)

OUT = {}
def put(name, mat, V, T, N, sides=(1, -1)):
    """guarda a peça nos dois lados; name pode ser (esquerda, direita)"""
    for s in sides:
        n = name if isinstance(name, str) else name[0 if s > 0 else 1]; OUT.setdefault((n, mat), []).append((V * [1, s, 1] + 0., T if s > 0 else T[:, ::-1], N * [1, s, 1] + 0.))   # + 0.: o meio do carro (y = 0) fica igual dos dois lados e solda
def skin(M, name, mat, off=0., hem=.012, inner=None, hemmat=None):
    """peça da chapa: normais exatas da superfície, deslocada off para fora, com aba para dentro nas arestas"""
    if not len(M.F): return
    N = nrm(M.V); T = M.F; V = M.V + N * off
    if (fnorm(M.V, T) * N[T].mean(1)).sum() < 0: T = T[:, ::-1]
    put(name, mat, V, T, N)
    if hem:
        e = rim(Mesh(M.V, T)); m = (np.abs(M.V[e][:, :, 1]).max(1) > 1e-6); e = e[m]
        a, b = V[e[:, 0]], V[e[:, 1]]; na, nb = N[e[:, 0]], N[e[:, 1]]; c, d = a - na * hem, b - nb * hem; n = len(e)
        Q = np.concatenate([a, b, d, c]); i = np.arange(n); H = np.concatenate([np.stack([i, i + 2 * n, i + n], 1), np.stack([i, i + 3 * n, i + 2 * n], 1)])
        out = np.cross(b - a, na); out /= np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9); f = fnorm(Q, H)[:n]; H = H if (f * out).sum() > 0 else H[:, ::-1]; ac = np.zeros_like(M.V); np.add.at(ac, e[:, 0], out); np.add.at(ac, e[:, 1], out); ac /= np.maximum(np.linalg.norm(ac, axis=1, keepdims=True), 1e-9)
        sm = lambda k: np.where(((ac[e[:, k]] * out).sum(1) > .85)[:, None], ac[e[:, k]], out); oa, ob = sm(0), sm(1); NH = np.concatenate([oa, ob, ob, oa]); q = (a + b) / 2; k = np.abs(flare(q[:, 0], q[:, 2])) < .0025 if mat == 'Paint' else np.ones(n, bool)      # na chapa só a aba das cavas é pintada; a das juntas é escura
        for z, nm, mt in ((k, hemmat or name, hemmat or mat), (~k, 'Gap', 'Gap')): z2 = np.r_[z, z]; put(nm, mt, Q, H[z2], NH) if z.any() else None        # normais lisas ao longo da aba (faz canto só onde a linha faz canto)
    if inner: Vi = M.V - N * inner[1]; put(inner[0], inner[0], Vi, T[:, ::-1], -N)
def rise(M, D, mat, hem=0):
    """peça em relevo: cada ponto anda D(ponto) ao longo da normal, e a normal roda com a inclinação do relevo"""
    if not len(M.F): return
    N = nrm(M.V); g = grad(D, M.V, 5e-4); g -= (g * N).sum(1, keepdims=True) * N; n = N - g; n[np.abs(M.V[:, 1]) < 1e-6, 1] = 0; n /= np.linalg.norm(n, axis=1, keepdims=True); T = M.F
    if (fnorm(M.V, T) * N[T].mean(1)).sum() < 0: T = T[:, ::-1]
    V = M.V + N * D(M.V)[:, None]; put(mat, mat, V, T, n)
    if hem: e = rim(Mesh(M.V, T)); e = e[np.abs(M.V[e][:, :, 1]).max(1) > 1e-6]; a, b = V[e[:, 0]], V[e[:, 1]]; c, d = a - N[e[:, 0]] * hem, b - N[e[:, 1]] * hem; k = len(e); i = np.arange(k); Q = np.concatenate([a, b, d, c]); H = np.concatenate([np.stack([i, i + 2 * k, i + k], 1), np.stack([i, i + 3 * k, i + 2 * k], 1)]); f = fnorm(Q, H)[:k]; put(mat, mat, Q, H, np.tile(f, (4, 1)))
def wall(M, h, mat='Lamp'):
    """parede para dentro à volta da peça"""
    N = nrm(M.V); e = rim(M); a, b = M.V[e[:, 0]], M.V[e[:, 1]]; c, d = a - N[e[:, 0]] * h, b - N[e[:, 1]] * h; n = len(e); i = np.arange(n); Q = np.concatenate([a, b, d, c]); T = np.concatenate([np.stack([i, i + n, i + 2 * n], 1), np.stack([i, i + 2 * n, i + 3 * n], 1)]); f = fnorm(Q, T)[:n]; put(mat, mat, Q, T, np.tile(f, (4, 1)))
def cells(q, led):
    """dentro do farol (fotografias de perto): duas janelas pretas com moldura fina, separadas por um traço inclinado; na de dentro, as lentes da matriz"""
    def at(L, u): d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; return np.stack([np.interp(np.asarray(u) * d[-1], d, L[:, i]) for i in range(3)], -1)
    top, bot = np.array(K.farol)[1:10], led[:9]
    def pt(uv, h): uv = np.atleast_2d(uv); v = uv[:, 1:]; p = project(F, at(top, uv[:, 0]) * (1 - v) + at(bot, uv[:, 0]) * v, 4); return p - nrm(p) * h
    def pele(A, B, mat, fecho=False):
        """faixa entre dois contornos (ou tampa, se fecho)"""
        k = len(A); Q, T = [], []
        for i in range(k - (B is None)):
            j = (i + 1) % k; b = len(Q)
            if B is None: Q += [A.mean(0), A[i], A[j]]; T += [(b, b + 1, b + 2)]
            else: Q += [A[i], A[j], B[j], B[i]]; T += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
        if B is None: b = len(Q); Q += [A.mean(0), A[-1], A[0]]; T += [(b, b + 1, b + 2)]
        Q, T = np.array(Q), np.array(T); f = fnorm(Q, T); s = np.sign((f * nrm(Q[T[:, 0]])).sum(1)); T = np.where(s[:, None] < 0, T[:, ::-1], T); f = fnorm(Q, T); N = np.zeros_like(Q); N[T.ravel()] = np.repeat(f, 3, 0); put(mat, mat, Q, T, N)
    def contorno(C, n=7, r=.18):
        C = np.array(C, float); out = []
        for a, b, c in zip(np.roll(C, 1, 0), C, np.roll(C, -1, 0)): u, w = b + (a - b) * r, b + (c - b) * r; out += [(1 - s) ** 2 * u + 2 * s * (1 - s) * b + s * s * w for s in np.linspace(0, 1, n)]
        return np.array(out)
    enc = lambda C, k: C.mean(0) + (C - C.mean(0)) * k
    for C in ([(.23, .24), (.60, .13), (.53, .80), (.17, .76)], [(.70, .14), (.885, .24), (.83, .78), (.640, .80)]):
        C = contorno(C); c1 = enc(C, [.965, .90]); c2 = enc(C, [.93, .80]); pele(pt(C, .0115), pt(c1, .0110), 'Reflector'); pele(pt(c1, .0110), pt(c2, .0165), 'FarolD'); pele(pt(c2, .0165), None, 'Lamp')
    for u in (.262, .335, .408, .481): L = contorno([(u + .012, .34), (u + .050, .32), (u + .036, .70), (u - .002, .70)], 5, .25); pele(pt(L, .0162), pt(enc(L, .66), .0135), 'FarolD'); pele(pt(enc(L, .66), .0135), None, 'Reflector')
    pele(pt([(.648, .06), (.660, .06), (.602, .95), (.588, .95)], .0085), None, 'Reflector')
COVA = spline([(.9665, .7290), (1.062, .7236), (1.0735, .7190), (1.0725, .7090), (1.0590, .6790), (1.0500, .6785), (1.0400, .6850)], 6, closed=True, corners=(0, 5))
CAMF = np.array(spline([(1.1085, .7262), (.9600, .7333), (.9555, .7300), (.9590, .7235), (1.0440, .6785), (1.0560, .6735), (1.0690, .6728), (1.0800, .6785), (1.1095, .7215)], 12, closed=True, corners=(0, 1, 3, 4, 7, 8)))
BASE_ = np.array([(.950, .7300), (1.040, .680), (1.066, .672)]); CANTOS = np.array([(1.1090, .7258), (.9565, .7320), (1.0630, .6725)])
class Lateral:
    """câmara do guarda-lamas: cunha preta que nasce à face, sobe até uma crista perto da frente e em cima (2 cm) e cai para a cova onde está a lente,
    virada para trás; morre na ponta de trás e na beira de baixo. Desenhada para o Model 3 (2024+); noutro carro as contas fazem-se nas medidas dele
    e levam-se para o contorno do carro. cantos: ponta da frente em cima, ponta de trás, ponta de baixo, em (x, z)"""
    def __init__(s, contorno=CAMF, cantos=CANTOS):
        h = lambda P: np.c_[np.asarray(P, float), np.ones(len(P))]; s.M = np.linalg.solve(h(cantos), np.asarray(CANTOS, float)); s.I = np.linalg.solve(h(CANTOS), np.asarray(cantos, float)); s.k = float(np.linalg.norm(np.subtract(cantos[0], cantos[1])) / np.linalg.norm(CANTOS[0] - CANTOS[1]))
        s.contorno = np.asarray(contorno, float); s.C = h(s.contorno) @ s.M
    def para_carro(s, P): P = np.asarray(P, float); return np.c_[P, np.ones(len(P))] @ s.I
    def aqui(s, V): return np.c_[V[:, [0, 2]], np.ones(len(V))] @ s.M
    def cova(s, V): p = s.aqui(V); return np.maximum(np.where(inside(p, COVA), -1, 1) * dist(p, COVA, True), np.where(inside(p, s.C), -1, 1) * dist(p, s.C, True) + .0028)
    def alto(s, V):
        p = s.aqui(V); do, c = dist(p, s.C, True), s.cova(V); dp = np.abs(c); topo = .0215 * step(.952, 1.050, p[:, 0]) * step(.001, .017, dist(p, BASE_)); r = do / np.maximum(do + dp, 1e-6)
        return s.k * (.0014 + np.where(c < 0, topo * (1 - step(-.002, .0145, dp)) - .0010 * step(.004, .012, dp), topo * (1 - (1 - np.clip(r, 0, 1)) ** 1.35)))
    def pisca(s, V): p = s.aqui(V); zt = .7290 + (p[:, 0] - .9665) * (.7236 - .7290) / (1.062 - .9665); return np.maximum(np.maximum(p[:, 1] - zt + .0030, zt - .0082 - p[:, 1]), np.maximum(.985 - p[:, 0], p[:, 0] - 1.050))
def camara(a, L, moldura='CamPreto'):
    """a: a peça já cortada da chapa; L: Lateral do carro; moldura: material da cunha"""
    a = refine(a, lambda V: 0 * V[:, 0], F, 4, .0030 * L.k); f, a = split(a, L.cova, F); rise(a, L.alto, moldura, .006); s, f = split(f, L.pisca, F); rise(s, lambda V: L.alto(V) + .0005, 'Reflector', .002); rise(f, L.alto, 'CamPreto')
def back(M, d=.010, mat='Under'): skin(M, mat, mat, -d, 0)

def build(h=.027):
    M = polygonize(F, (-2.6, -.03, .06), (2.45, 1.02, 1.50), h); M.V = project(F, M.V, 5); _, B = split(M, lambda V: V[:, 1], F); B.V[np.abs(B.V[:, 1]) < 1e-4, 1] = 0
    for o in (-.0058, -.0022, .0022, .0058): B = crease(B, lambda V, o=o: edge(V) - o, lambda V: (V[:, 0] < -1.9) & (V[:, 2] > .9) & (V[:, 1] < .74), 3, .0090)          # aresta viva: várias linhas de pontos, senão o reflexo sai aos dentes
    for o in (-.0055, 0, .0055): B = crease(B, lambda V, o=o: V[:, 2] - ZC(V[:, 0]) - o, lambda V: (np.abs(V[:, 0] + .1) < 1.15) & (V[:, 1] > .6) & (V[:, 2] < .60), 2, .0105)
    fs = lambda V: ang(V[:, 0], V[:, 1], 1); rs = lambda V: ang(V[:, 0], V[:, 1], -1)                          # vincos da frente e de trás
    for L, z0, z1, q in ((NF, .50, .64, (-.0055, -.0015, .0030)), (VF, .28, .47, (-.0040, 0, .0040)), (AB, .17, .25, (-.0040, .0040))):
        for o in q: B = crease(B, lambda V, L=L, o=o: V[:, 2] - L(fs(V)) - o, lambda V, z0=z0, z1=z1: (V[:, 0] > 1.80) & (V[:, 2] < z1) & (V[:, 2] > z0), 3, .0098)
    for o in (-.0040, 0, .0040): B = crease(B, lambda V, o=o: V[:, 2] - PT(rs(V)) - o, lambda V: (V[:, 0] < -1.83) & (V[:, 2] < .62) & (V[:, 2] > .46), 3, .0098)
    B = crease(B, lambda V: V[:, 2] - CT(rs(V)), lambda V: (V[:, 0] < -1.9) & (V[:, 2] < .40) & (rs(V) > .80) & (rs(V) < 1.06))
    for o in (-.0045, 0, .0045): B = crease(B, lambda V, o=o: V[:, 2] - OM(V[:, 0]) - o, lambda V: (V[:, 0] < 1.15) & (V[:, 0] > -1.2) & (V[:, 1] > .7) & (V[:, 2] > .66) & (V[:, 2] < .87), 2, .0095)
    B = refine(B, where(lambda V: (V[:, 0] < 1.25) & (V[:, 0] > -1.75) & (V[:, 1] > .70) & (V[:, 2] > .69) & (V[:, 2] < .97), lambda V: 0 * V[:, 0]), F, 2, .021)          # faixa por cima do vinco: quase plana, qualquer triângulo grande se nota no preto
    lid = lambda V: (V[:, 0] < -2.1) & (V[:, 1] < .56) & (np.abs(V[:, 2] - .83) < .03)
    for z in (.8335, .8235): B = crease(B, lambda V, z=z: V[:, 2] - z, lid, 2, .010)
    for d in (.054,): B = crease(B, lambda V, d=d: flare(V[:, 0], V[:, 2]) - d, lambda V: (V[:, 1] > .6) & (V[:, 2] > .12) & (V[:, 2] < .85), 2, .011)
    for q in (lambda V: (V[:, 0] > 1.85) & (V[:, 2] < .64), lambda V: (V[:, 0] < -2.05) & (V[:, 2] > .45) & (V[:, 2] < 1.02)): B = refine(B, where(q, lambda V: 0 * V[:, 0]), F, 1, .016)         # malha mais fina onde os reflexos mais se veem
    side = lambda V: V[:, 1] > .45; sp = lambda p, **k: spline(p, 6, **k); J = []; DR = []
    # cavas das rodas
    for A in (AF, AR): L = sp(A); _, B, _ = cut(B, flat2(L, (0, 2), lambda V: V[:, 1] > .5), 0, 2)
    # vidros dos lados: contorno (com friso), vidros da frente, de trás e o terceiro
    top = [(.873, .878), (.770, .960), (.691, 1.020), (.611, 1.071), (.530, 1.117), (.449, 1.156), (.367, 1.192), (.285, 1.223), (.203, 1.253), (.121, 1.279), (.038, 1.299), (-.044, 1.316), (-.210, 1.340), (-.376, 1.349), (-.541, 1.349), (-.707, 1.337), (-.873, 1.316), (-1.040, 1.290), (-1.207, 1.257), (-1.375, 1.218), (-1.544, 1.171), (-1.646, 1.141)]
    bot = [(-1.604, 1.119), (-1.534, 1.086), (-1.443, 1.058), (-1.305, 1.030), (-1.185, 1.010), (-1.018, .991), (-.60, .966), (-.292, .950), (.10, .925), (.45, .902), (.75, .884)]
    DLO = np.concatenate([sp(top)[:-1], sp([top[-1]] + bot + [top[0]])[:-1]]); W, B, j = cut(B, flat2(DLO, (0, 2), side), .0012, 1); J.append(j)
    dw = lambda V: dist(V[:, [0, 2]], DLO, True); bz = Line([(p[0], p[1]) for p in bot + [top[0]]])
    bar = lambda a, b, V: a[0] + (b[0] - a[0]) * (V[:, 2] - a[1]) / (b[1] - a[1])      # divisórias inclinadas
    P1, P2, T3 = lambda V: bar((-.248, .95), (-.342, 1.33), V), lambda V: bar((-.364, .95), (-.424, 1.33), V), lambda V: bar((-1.196, 1.02), (-1.228, 1.25), V)
    frame = lambda V: .017 + .012 * (V[:, 2] < bz(V[:, 0]) + .06) * 0
    def pane(lo, hi): return lambda V: np.maximum(frame(V) - dw(V), np.maximum(lo(V) - V[:, 0] if lo else -9, V[:, 0] - hi(V) if hi else -9))
    rest = W
    for lo, hi in ((lambda V: P1(V) + .004, None), (lambda V: T3(V) + .012, lambda V: P2(V) - .004), (None, lambda V: T3(V) - .012)): a, rest, _ = cut(rest, pane(lo, hi), 0, 1); skin(a, 'Glass', 'Glass', -.0035, 0)
    skin(rest, 'Gloss', 'Gloss', .0008, .0315, ('interior', .030))         # aba até ao forro: os pilares são maciços
    # vidros de cima: para-brisas, tejadilho e vidro de trás (uma superfície só)
    pb, tt = np.array(K.parabrisas), np.array(K.tejadilho_tras); pb[0, 1] = 0
    rail = [tuple(p) for p in pb[6:, :2]] + [(-.42, .588), (-.72, .575), (-1.0, .566)] + [tuple(p) for p in tt[1:, :2]]; cowl = [(1.178 - .285 * y * y, y) for y in (0, .12, .24, .36, .48, .60, .69)] + [tuple(p) for p in pb[5:6, :2]]
    CIMO = np.concatenate([sp(cowl), sp([(.975, .764)] + rail + [(-2.186, 0)]), [(-2.186, -.2), (1.178, -.2)]]); Wt, B, j = cut(B, flat2(CIMO, (0, 1), lambda V: V[:, 2] > .85), .0015, 1); J.append(j)
    dc = lambda V: dist(V[:, :2], CIMO, True); hx = Line([(0, .243), (.151, .242), (.456, .192), (.637, .104)])
    a, r, _ = cut(Wt, lambda V: np.maximum(hx(V[:, 1]) + .055 - V[:, 0], .030 + .045 * step(.95, 1.10, V[:, 0]) - dc(V)), 0, 1); skin(a, 'Glass', 'Glass', -.0005, 0)
    a, r, _ = cut(r, lambda V: np.maximum(np.maximum(V[:, 0] - hx(V[:, 1]) + .012, -.40 - V[:, 0]), .030 - dc(V)), 0, 1); skin(a, 'GlassRoof', 'GlassRoof', 0, 0)
    a, r, _ = cut(r, lambda V: np.maximum(V[:, 0] + .46, .030 + .020 * step(-1.7, -2.1, V[:, 0]) - dc(V)), 0, 1); skin(a, 'GlassRoof', 'GlassRoof', 0, 0)
    skin(r, 'Gloss', 'Gloss', 0, .0315, ('interior', .030))
    # capô
    c = K.capo; L = np.concatenate([sp([(2.2275, 0), (2.226, .147), (2.202, .336), (2.146, .468), (2.046, .538), (1.877, .590), (1.668, .642), (1.444, .688), (1.20, .730), (.981, .772)]), [(.955, .772), (.90, .70), (.90, -.2), (2.2275, -.2)]]); a, B, j = cut(B, flat2(L, (0, 1), lambda V: (V[:, 2] > .55) & (V[:, 0] > .9))); J.append(j); skin(a, 'Paint_frunk', 'Paint')
    # faróis: vidro escuro com a linha de LED por baixo
    d = (.72, .68, .14); fm = lambda V: (V[:, 0] > 1.55) & (V[:, 1] > .35) & (V[:, 2] > .5); hl = np.array(K.farol); q = sp(hl, closed=True, corners=(0, 9)); a, B, j = cut(B, area(q, d, fm), .0012, 2); J.append(j)
    led, a, _ = cut(a, area(sp(K.led, closed=True, corners=(0, 8, 14, 17)), d, fm), 0, 1); skin(led, 'HeadLight', 'HeadLight', -.004, .004); skin(a, 'Lens', 'Lens', 0, 0); skin(a, 'Lamp', 'Lamp', -.0180, 0); cells(q, np.array(K.led)); wall(weld(a, led), .0195)
    # portas
    fr = [(.873, .882), (.885, .856), (.901, .791), (.905, .711), (.905, .611), (.897, .470), (.889, .370), (.878, .275)]; pB = [(-.289, .956), (-.265, .872), (-.253, .771), (-.245, .630), (-.241, .509), (-.241, .388), (-.246, .264)]
    tr = [(-1.276, 1.030), (-1.313, .985), (-1.345, .936), (-1.293, .860), (-1.172, .695), (-1.050, .541), (-.929, .395), (-.880, .343), (-.828, .307), (-.767, .282), (-.686, .274)]; sill = [(.862, .252), (.60, .2525), (-.246, .264)]
    f1 = np.concatenate([sp(fr), sp(sill), sp(pB[::-1])[1:], [(-.30, 1.02), (.60, 1.0), (.80, .90)]]); f2 = np.concatenate([sp(tr), sp([(-.686, .274), (-.246, .264)])[1:], sp(pB[::-1])[1:], [(-.30, 1.02), (-1.2, 1.06)]])
    cam = Line([]) if 0 else None
    HS = [(0, 0), (-.0125, .0130), (-.1339, .0206), (-.1483, .0271), (-.1639, .0353), (-.2094, .0368), (-.2134, .0314), (-.2086, .0206), (-.1896, .0076), (-.1743, .0054), (-.0031, -.0047)]; H = lambda x, z: [(x + a, z + b) for a, b in HS]      # medido na fotografia: barra quase ao nível do chão, só a ponta de trás levanta
    for f, n, h_ in ((f1, 'front', H(.0257, .8183)), (f2, 'rear', H(-.9782, .8497))):
        a, B, j = cut(B, flat2(f, (0, 2), side)); J.append(j); k, a, j2 = cut(a, flat2(sp(h_, closed=True, corners=tuple(range(11))), (0, 2), side), .001, 2); J.append(j2); skin(k, 'Gloss', 'Gloss', .0015, .006); skin(a, (f'Paint_{n}L', f'Paint_{n}R'), 'Paint'); DR.append(split(a, lambda V: V[:, 2] - .76, F)[1])
    # câmara do guarda-lamas
    a, B, j = cut(B, flat2(CAMF, (0, 2), side), .001, 2); J.append(j); camara(a, Lateral())
    # farolins em C
    d = (-.70, .70, .10); tm = lambda V: (V[:, 0] < -1.75) & (V[:, 1] > .3) & (V[:, 2] > .7); a, B, j = cut(B, area(sp(K.farolim, closed=True, corners=(0, 9, 15, 17)), d, tm), .0012, 2); J.append(j)
    L_ = sp(np.array(K.farolim)[9:18]) @ basis(d); dc_ = lambda V: dist(V @ basis(d), L_)                    # risca clara por dentro do C, vermelho à volta
    cl, a, _ = cut(a, where(tm, lambda V: np.abs(dc_(V) - .0052) - .0030), 0, 2); c_, a, _ = cut(a, where(tm, lambda V: np.maximum(area(sp(K.luz_c, closed=True, corners=(0, 9, 16, 18)), d, tm)(V), .0105 - dc_(V))), 0, 1); r_, a, _ = cut(a, area(sp(K.refletor, closed=True, corners=(0, 1, 2, 3)), d, tm), 0, 1)
    skin(c_, 'TailLight', 'TailLight', .001, .006); skin(cl, 'Clear', 'Clear', .0012, .003); skin(r_, 'RedLens', 'RedLens', 0, 0); skin(a, 'Lamp', 'Lamp', -.001, .015)
    # juntas da mala e dos para-choques
    for L, d, m in ((K.mala_lado, (-.3, .5, .8), lambda V: (V[:, 0] < -1.55) & (V[:, 2] > .9)), ([(-1.588, .6235, 1.146), (-1.600, .616, 1.158), (-1.645, .589, 1.184), (-1.692, .561, 1.211)], (-.2, .5, .8), lambda V: (V[:, 0] < -1.55) & (V[:, 0] > -1.75) & (V[:, 2] > 1.1)), (K.pc_tras, (-.6, .8, .1), lambda V: (V[:, 0] < -1.6) & (V[:, 1] > .7) & (V[:, 2] < .83)), (np.r_[K.mala_baixo, [(-2.366, 0, .62)]], (-1, .3, .05), lambda V: (V[:, 0] < -2.) & (V[:, 1] < .68) & (V[:, 2] < .83)), (K.prega_frente, (.3, .9, .2), lambda V: (V[:, 0] > 1.5) & (V[:, 1] > .8) & (V[:, 2] > .6))):
        j, B = seam(B, sp(L), d, m); J.append(j)
    j, B = seam(B, sp(np.r_[K.mala_linha, [(-2.3065, 0, .834)]]), (-1, .2, 0), lambda V: (V[:, 0] < -2.) & (V[:, 1] < .60) & (V[:, 2] > .78) & (V[:, 2] < .88), .0022, 3); back(j, .008)
    ring = [(0, .4775 + .0265 * np.cos(t), .428 + .0265 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 33)]; q = np.array(ring)[:, 1:]; m = lambda V: (V[:, 0] > 2.1) & (np.abs(V[:, 1] - .48) < .06) & (np.abs(V[:, 2] - .428) < .06); f = where(m, lambda V: dist(V[:, 1:], q) - .0017); B = refine(B, where(m, lambda V: dist(V[:, 1:], q)), F, 3, .004); ht, B = split(B, f, F)   # tampa do gancho de reboque
    # grelha de baixo: abertura com fundo escuro e lâminas
    g = np.array(K.grelha)[:, 1:]; g = np.concatenate([[(-.1, .303)], sp([(0, .303), *g[1:12]], corners=(8,)), sp([g[11], *g[12:], (0, .2125)])[1:], [(-.1, .2125)]]); a, B, j = cut(B, flat2(g, (1, 2), lambda V: (V[:, 0] > 2.) & (V[:, 2] < .4)), 0, 2)
    back(a, .075, 'Under'); r = a
    for z in (.232, .247, .262, .277, .292): s, r, _ = cut(r, lambda V, z=z: np.abs(V[:, 2] - z) - .0028, 0, 1); skin(s, 'Cladding', 'Cladding', -.022, .02)
    skin(a, 'Grelha', 'Cladding', -.0005, .07) if 0 else None; GR = a
    # difusor de trás
    dz = lambda V: (V[:, 0] < -2.04) & (V[:, 2] < .45) & (V[:, 1] < .78); dl = lambda V: V[:, 2] - LZ(V[:, 1]); a, B, _ = cut(B, where(dz, dq), 0, 1)
    _, a = split(a, lambda V: -FR + .004 - dq(V), F); lo, a = split(a, lambda V: dl(V) + .020, F); rise(lo, lambda V: dif(V) - .05, 'Under')
    rf = lambda V: np.maximum(.338 - V[:, 2], .312 + (.385 - V[:, 2]) * .9 - V[:, 1]); s, a, j = cut(a, rf, .0008, 3); rise(j, lambda V: dif(V) - .004, 'Under')
    dk, s = split(s, lambda V: V[:, 2] - .350, F); rise(s, lambda V: dif(V) + .002, 'RedLens'); rise(dk, lambda V: dif(V) + .002, 'Lamp'); rise(a, dif, 'Plastic')
    # fundo: lábio da frente, saias e plástico de baixo
    zl = Line([(-2.4, .165), (-2.20, .185), (-2.08, .186), (-1.95, .178), (-1.83, .172), (-1.03, .160), (1.03, .160), (1.80, .206), (1.893, .208), (2.058, .208), (2.183, .203), (2.239, .199), (2.269, .194), (2.3, .19)], mono=True)
    a, B, _ = cut(B, lambda V: V[:, 2] - zl(V[:, 0]), 0, 1); u, a = split(a, lambda V: nrm(V)[:, 2] + .72); skin(a, 'Cladding', 'Cladding', -.003, 0); skin(u, 'Under', 'Under', -.003, 0)
    j, B = seam(B, [(1.035, .80, .2505), (.862, .9, .2505)], (0, 1, 0), lambda V: side(V) & (np.abs(V[:, 0] - .95) < .12) & (V[:, 2] < .30), .0014); J.append(j)
    skin(B, "Paint_body", "Paint", 0, .014)
    for j in J: back(j, .010, 'Gap')
    N = nrm(ht.V); T = ht.F if (fnorm(ht.V, ht.F) * N[ht.F].mean(1)).sum() > 0 else ht.F[:, ::-1]; put('Under', 'Under', ht.V - N * .01, T, N, (1,)); put('Paint_body', 'Paint', ht.V, T, N, (-1,))      # o gancho só existe do lado esquerdo
    # paredes da grelha
    N = nrm(GR.V); e = rim(GR); e = e[np.abs(GR.V[e][:, :, 1]).max(1) > 1e-6]; a, b = GR.V[e[:, 0]], GR.V[e[:, 1]]; c, d = a - N[e[:, 0]] * .075, b - N[e[:, 1]] * .075; n = len(e); i = np.arange(n)
    for T in (np.concatenate([np.stack([i, i + n, i + 2 * n], 1), np.stack([i, i + 2 * n, i + 3 * n], 1)]),): Q = np.concatenate([a, b, d, c]); f = fnorm(Q, T)[:n]; put('Under', 'Under', Q, T, np.tile(f, (4, 1)))
    # forro por dentro (pilares, tejadilho, portas) para não se ver através da chapa
    _, I = split(B, lambda V: V[:, 2] - np.where(V[:, 0] > -1.95, .80, .98), F); I, _ = split(I, lambda V: V[:, 0] - 1.0, F); _, I = split(I, lambda V: V[:, 0] + 2.24, F); skin(I, 'x', 'x', 0, 0, ('interior', .022))
    for m in DR + [split(j, lambda V: V[:, 2] - .80, F)[1] for j in J if len(j.F)]: skin(m, 'x', 'x', 0, 0, ('interior', .0215))             # portas e juntas também forradas: sem frestas de luz
    OUT.pop(('x', 'x'), None)
    # forro das cavas
    for A, cx in ((AF, 1.4375), (AR, -1.4375)):
        L = sp(A[1:-1]); L = L + (L - [cx, .334]) * .004; ya = Ys(L[:, 0], L[:, 1]) - .010; yi = .56 if cx > 0 else .665; V = np.concatenate([np.c_[L[:, 0], ya, L[:, 1]], np.c_[L[:, 0], np.full(len(L), yi), L[:, 1]], [[cx, yi, .16]]]); n = len(L); i = np.arange(n - 1); T = np.concatenate([np.stack([i, i + 1, i + n + 1], 1), np.stack([i, i + n + 1, i + n], 1), np.stack([i + n, i + n + 1, np.full(n - 1, 2 * n)], 1)]); put('Under', 'Under', V, T, np.zeros_like(V))
    return {k: (lambda o: (np.concatenate([p[0] for p in v]), np.concatenate([p[1] + a for p, a in zip(v, o)]), np.concatenate([p[2] for p in v])))(np.cumsum([0] + [len(p[0]) for p in v])) for k, v in OUT.items()}
def lerp(a, b, t): return a + (b - a) * t
if __name__ == '__main__':
    import sys, time; t = time.time(); R = build(); print('chapa', round(time.time() - t, 1), 's'); D = {'names': np.array([f'{m}_{n}' for n, m in R])}
    for (n, m), (V, T, N) in R.items(): D |= {f'{m}_{n}_V': V, f'{m}_{n}_F': T, f'{m}_{n}_N': N}; print(f'{m}/{n}:{len(T)}', end='  ')
    np.savez(sys.argv[1], **D)
