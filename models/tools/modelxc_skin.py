"""Chapa, vidros, plásticos e luzes do Model X (2016–2020): os cortes do nosso 2021+ (modelx_skin.py) na chapa deste carro (modelxc_body.py), com as
peças que são diferentes no carro real desenhadas aqui: faróis de nevoeiro com as barras cromadas, entrada de ar, lábio, para-choques de trás e
cromados. Linhas em modelxc_lines.py. Desenho de raiz; ver modelxc.py."""
import numpy as np
import modelxc_body as C
from surf import *
import modelx_skin as X, modelxc_lines as K
from modelx_skin import skin, cut, area, flat2, where, crease, refine, split, seam, back, put, nrm, fnorm, sfx, grid, path, sp, basis, funda, recolhe, fino, lisa, ate_meio, OUT, Mesh, rim
F = C.F; M = 'Cromado'
F0, nrm0 = F, nrm
X.K = K; X.CANEL, X.CREFL = (0, 7, 9, 10, 12, 19), (0, 3, 4)
X.MF = X.MP = X.MB = X.MC = M; X.PONTA = 0.
# ---- vidro das janelas: atrás acaba redondo e o resto da ponta é cromado
_v = sp(K.vig[::-1]); _V = np.concatenate([_v[:, [0, 2]], [(-1.2, 1.80), (1.4, 1.80), (1.4, .9), (-1.2, .9)]])
_V = np.concatenate([_v[:, [0, 2]], [(_v[-1, 0] + .04, 1.85), (1.4, 1.85), (1.4, .90), (_v[0, 0] + .03, .90)]])
X.VIDRO = lambda V: np.where(V[:, 0] < -1.62, np.where(inside(V[:, [0, 2]], _V), 1, -1) * dist(V[:, [0, 2]], _V, True), 9.)
# ---- malha mais fina no rebaixo e à volta da entrada de ar
def extra(B):
    ay = lambda V: np.abs(V[:, 1]); z = lambda V: V[:, 2]
    vf = lambda V: C.VF(np.minimum(ay(V), .87)); perto = lambda V: (V[:, 0] > 1.98) & (V[:, 1] < .90) & (np.abs(V[:, 2] - vf(V)) < .045)
    for o in (0, .007, -.007, .016, -.016): B = crease(B, lambda V, o=o: V[:, 2] - vf(V) - o, perto, 2, .0075)          # o vinco inteiro, do meio à aresta do rebaixo: sem isto o reflexo saía aos degraus
    return refine(B, where(lambda V: (V[:, 0] > 2.10) & (V[:, 2] > .28) & (V[:, 2] < .45) & (V[:, 1] < .66), lambda V: np.maximum(np.abs(C.grelha(ay(V), z(V)) - .022) - .030, 0)), F, 2, .0065)
X.EXTRA = extra
X.VF = C.VF; X.fundura = lambda V: np.zeros(len(V))
# ---- nariz: a boca do 2021+ com a tira cromada por baixo
def boca(Mm, bv):
    X.paredes(recolhe(Mm), .036, 'Gloss'); db = lambda V: dist(V[:, 1:], bv); Mm = refine(Mm, lambda V: db(V) - .0072, F, 2, .005); a, r = split(Mm, lambda V: db(V) - .0072, F); a, b = split(refine(a, lambda V: db(V) - .0010, F, 1, .004), lambda V: .0010 - db(V), F); skin(a, M, M, .0016, .010); skin(b, 'Gloss', 'Gloss', 0, .010)
    r = fino(r, .0055); V = r.V; n = nrm(V); V2 = V - n * (.0060 + .022 * passo(.005, .037, db(V)))[:, None]; T, N = lisa(V2, r.F, n); put('Boca', 'Boca', V2, T, N)
X.boca = boca
# ---- farol de nevoeiro, visto de esquina
FD = (.74, .67, .05); FT, FL, FE_, LED = [np.array(q) for q in (K.c_fog_t, K.c_fog_f, K.c_fog_d, K.c_fog_led)]
def liso(L, tol=.004): return np.array(X.corrida([tuple(p) for p in L], tol))
FL = liso(FL); LED = liso(LED); FT = liso(FT); FE_ = np.linspace(FE_[0], FE_[-1], 12); FT = np.stack([sfx(FT[:, 1], C.RT(FT[:, 1])), FT[:, 1], C.RT(FT[:, 1])], 1); FL[0] = FT[-1]; FE_[0] = FL[-1]; FE_[-1] = FT[0]
FOG = np.concatenate([FT[:-1], FL[:-1], FE_[:-1]])
def barra(P, r0, w=.0036, h=.0029, d=.034, m=M, pont=True, fora=.0010):
    """barra cromada à face da chapa: P pontos; meia altura w, saída h, a entrar d para dentro; com pont a ponta afina"""
    q = project(F0, path(np.asarray(P, float), 46), 4); n = nrm0(q); t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); u = np.cross(n, t); u *= np.sign(u[:, 2:]); s = np.linspace(0, 1, len(q))
    d = (C.rebaixo(q[:, 1], q[:, 2]) + .0035)[:, None] if m == M and pont else d          # a lâmina vai só até ao painel
    k = (np.sqrt(np.clip(1 - (1 - np.minimum(s / .06, 1)) ** 2, .02, 1)) if pont else np.ones(len(q)))[:, None]; a = np.linspace(-.5, .5, 9) * np.pi
    R = [q - n * d + u * w * k] + [q + n * (fora + h * np.cos(b) - (1 - k) * .003) - u * w * k * np.sin(b) for b in a] + [q - n * d - u * w * k]; grid(np.array(R), m, m, tuple(n.mean(0)))
C.YE = Line(sorted([(p[2], p[1]) for p in FE_]), mono=True)
def ext(L, a, b):
    """linha prolongada a direito, a no princípio e b no fim"""
    L = np.asarray(L); u, v = L[0] - L[1], L[-1] - L[-2]; return np.concatenate([[L[0] + u / np.linalg.norm(u) * a], L, [L[-1] + v / np.linalg.norm(v) * b]])
def releva(Mm, D, name, m):
    """peça da chapa recuada D(y, z), com as normais a acompanhar"""
    N = nrm(Mm.V); f = lambda V: -D(np.abs(V[:, 1]), V[:, 2]); g = grad(f, Mm.V, 5e-4); g -= (g * N).sum(1, keepdims=True) * N; n = N - g; n /= np.linalg.norm(n, axis=1, keepdims=True); T = Mm.F
    if (fnorm(Mm.V, T) * N[T].mean(1)).sum() < 0: T = T[:, ::-1]
    put(name, m, Mm.V + N * f(Mm.V)[:, None], T, n)
def nevoeiro(L):
    """farol à face da chapa: vidro, luz em L na beira de fora e de baixo, aro cromado, projetor e fundo escuro"""
    E = basis(FD); q = FOG @ E; dq = lambda V: dist(V @ E, q, True); fm = lambda V: (V[:, 0] > 1.95) & (V[:, 1] > .60)
    L = fino(L, .011); ar, r = split(refine(L, lambda V: dq(V) - .0030, F, 2, .003), lambda V: dq(V) - .0030, F); skin(ar, 'Gloss', 'Gloss', .0002, .036); skin(r, 'Lens', 'Lens', -.0006, 0)
    li = np.concatenate([ext(FL, .012, .014), ext(LED, .016, .016)[::-1]]); la = area(li, FD, fm); led, r2 = split(refine(r, la, F, 2, .003), la, F); skin(led, 'HeadLight', 'HeadLight', -.0060, .016)
    f = fino(r2, .0055); n = nrm(f.V); le = ext(LED, .02, .02) @ E; h = .0085 + .0165 * passo(-.004, .034, dist(f.V @ E, le)); V2 = f.V - n * h[:, None]; T, N = lisa(V2, f.F, n); put('Fundo', 'Fundo', V2, T, N)
    # aro cromado (a continuação das barras) e projetor
    A = np.array(K.c_aro); at = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; A = path(A, 60)
    def tubo(P, w, h0, h1, m):
        q = project(F0, P, 4); n = nrm0(q); t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); u = np.cross(n, t); u /= np.linalg.norm(u, axis=1, keepdims=True); grid(np.array([q - n * h1 - u * w, q - n * h0 - u * w * .8, q - n * (h0 - .0012), q - n * h0 + u * w * .8, q - n * h1 + u * w]), m, m, tuple(n.mean(0)))
    tubo(A, .0030, .0048, .0190, M)
    o = project(F0, np.array(K.c_proj), 4)[0]; n0 = nrm0(o[None])[0]; U = np.cross([0, 0, 1.], n0); U /= np.linalg.norm(U); W = np.cross(n0, U); an = np.linspace(0, 2 * np.pi, 41); sq = lambda c: np.sign(c) * np.abs(c) ** .5
    anel = lambda ru, rw, h: o + sq(np.cos(an))[:, None] * U * ru + sq(np.sin(an))[:, None] * W * rw - n0 * h
    grid(np.array([anel(.0200, .0125, .0245), anel(.0195, .0120, .0120), anel(.0178, .0106, .0116), anel(.0168, .0098, .0150)]), 'Reflector', 'Reflector', n0); grid(np.array([anel(.0168, .0098, .0150), anel(.0110, .0062, .0128), anel(.0001, .0001, .0120)]), 'Clear', 'Clear', n0)
_lb = sorted((p[1], p[2]) for p in K.c_lab); LB = Line([(0, .2995), (.25, .2985), (.45, .2945)] + _lb[::3] + [(1.02, _lb[-1][1] + .002)], mono=True)          # beira de cima do lábio preto (y -> z)
G1 = [(0, .3795), (.15, .3795), (.30, .3790), (.42, .3775), (.4665, .3755), (.4860, .3620), (.5400, .2990)]          # entrada de ar: beira de cima e canto
def frente(B):
    """nevoeiros à face, coluna preta e barras cromadas, entrada de ar e lábio"""
    fm = lambda V: (V[:, 0] > 1.95) & (V[:, 2] > .325) & (V[:, 2] < .56) & (V[:, 1] > .60); L, B, _ = cut(B, area(FOG, FD, fm), 0, 3); nevoeiro(L)
    # painel pintado que recua até ao farol: recorte com a aresta de cima viva; nas outras beiras nasce à face
    yt = np.linspace(.56, FT[0][1] + .004, 40); top = np.c_[yt, C.RT(yt)]; pk = np.concatenate([top, [(.7800, .522), (.7780, .470), (.7680, .3560), (.7620, .3500), (.735, .3440), (.70, .335), (.66, .375), (.625, .415), (.590, .450), (.545, .480)]]); fp = flat2(pk, (1, 2), lambda V: (V[:, 0] > 1.95) & (V[:, 2] < .56) & (V[:, 1] > .50)); a, B, _ = cut(B, fp, 0, 3); a = fino(a, .0085)
    b1, b2 = np.array(K.c_barra1), np.array(K.c_barra2); c1, c2 = np.array(K.c_col1), np.array(K.c_col2); pe = lambda z: np.array([np.interp(z, FE_[:, 2][::1], FE_[:, i]) for i in range(3)])
    # coluna preta entre o painel e o farol, por cima e por baixo das barras
    c1, c2 = [c_[np.argsort(-c_[:, 2])] for c_ in (c1, c2)]; dy = lambda c_: c_ + np.array([[0, .27 * (float(C.YE(q[2])) - q[1]), 0] for q in c_]); c1, c2 = dy(c1), dy(c2); T0 = c1[0] + (c1[0] - c1[1]) * .5; c2[1][2] = .3510; B0 = c2[1]; d1, d2 = pe(b1[1][2]), pe(b2[1][2])
    P1 = np.array([T0, c1[1], [d1[0], d1[1] + .012, c1[1][2]], pe(.545) + [0, .012, .02]]); P2 = np.array([c2[0], B0, [pe(.351)[0], pe(.351)[1] + .012, .3510], [d2[0], d2[1] + .012, c2[0][2]]])
    for P in (P1, P2):
        P = P[:, 1:]; k_, a, _ = cut(a, flat2(P, (1, 2)), 0, 3); n = nrm(k_.V) if len(k_.F) else 0
        if len(k_.F): V2 = k_.V - n * (C.rebaixo(k_.V[:, 1], k_.V[:, 2]) + .022)[:, None]; T, N = lisa(V2, k_.F, n); put('Under', 'Under', V2, T, N); e = rim(k_); u = lambda i: k_.V[i] - n[i] * C.rebaixo(k_.V[i][:, 1], k_.V[i][:, 2])[:, None]; A, D = u(e[:, 0]), u(e[:, 1]); q = len(e); i = np.arange(q); Q = np.concatenate([A, D, D - n[e[:, 1]] * .022, A - n[e[:, 0]] * .022]); H = np.concatenate([np.stack([i, i + q, i + 2 * q], 1), np.stack([i, i + 2 * q, i + 3 * q], 1)]); put('Under', 'Under', Q, np.concatenate([H, H[:, ::-1]]), np.tile(fnorm(Q, H)[:q], (4, 1)))
    releva(a, C.rebaixo, 'Paint_body', 'Paint')
    y = np.linspace(.56, FT[0][1] + .004, 60); z = C.RT(y); q = np.stack([sfx(y, z), y, z], 1); n = nrm(q); w = C.rebaixo(y, z)[:, None]; q[:, 2] -= .0008; grid(np.array([q - n * .0002, q - n * w * .5, q - n * (w + .001)]), 'Paint_body', 'Paint', (.3, 0, -1))          # parede por baixo da aresta
    for P in (b1, b2): d = P[1] - P[0]; barra([P[0] - d * .02, P[0] + d * .33, P[0] + d * .66, P[1] + d * .035], 0)
    # entrada de ar
    g = np.array(G1); G_ = np.concatenate([[(-.1, g[0][1])], canto2(g), [(.5405, .2960), (-.1, .2960)]]); gf = flat2(G_, (1, 2), lambda V: (V[:, 0] > 2.0) & (V[:, 2] < .46)); bc, B, _ = cut(B, gf, 0, 2)
    # lábio de plástico: segue a chapa, com a junta de cada lado; a parte do meio sobressai
    a, B, _ = cut(B, where(lambda V: (V[:, 0] > 1.55) & (V[:, 2] < .36), lambda V: V[:, 2] - LB(np.abs(V[:, 1]))), .0006, 2); zc = lambda V: V[:, 2] - C.Zb(V[:, 0], V[:, 1]) - .010; u, a = split(refine(a, zc, F, 2, .006), zc, F); skin(u, 'Under', 'Under', 0, 0)
    JL = np.array(K.c_junta_l); yj = Line(sorted([(p[2], p[1]) for p in JL[::3]]), mono=True); fj = lambda V: np.abs(V[:, 1]) - yj(np.clip(V[:, 2], .20, .31)); m_, l_ = split(refine(a, fj, F, 2, .006), fj, F); k, l_ = split(l_, lambda V: fj(V) - .0022, F); back(k, .006, 'Under')
    skin(m_, 'Cladding', 'Cladding', .0050, .016); skin(l_, 'Cladding', 'Cladding', .0002, .012)
    # prateleira do lábio até à grelha, e o fundo com as lâminas
    ys = np.linspace(-.531, .531, 61); xs = sfx(np.abs(ys), np.full(61, .296)); grid(np.array([np.stack([xs + dx, ys, np.full(61, z)], 1) for dx, z in ((.0045, .2935), (.0030, .2985), (-.004, .3010), (-.060, .3060), (-.100, .3080))]), 'Cladding', 'Cladding', (0, 0, 1), (1,)); funda(bc, .100)
    for z in (.3190, .3320, .3450, .3580, .3700):
        ym = float(np.interp(z, [.2990, .3620, .3755, .3795], [.5400, .4860, .4665, .42])) - .110; y = np.linspace(0, ym, 40); q = np.stack([sfx(y, np.full(40, .40)), y, np.full(40, z)], 1); n = np.array([1., 0, 0]); up = np.array([0, 0, 1.]); grid(np.array([q - n * .110 + up * .0018, q - n * .062 + up * .0018, q - n * .060, q - n * .062 - up * .0018, q - n * .110 - up * .0018]), 'Friso', 'Friso', (1, 0, 0))
    for y0 in (0, .125, .25): yv = np.array([y0 - .0015, y0 + .0015]) if y0 else np.array([0, .0015]); grid(np.array([[[float(sfx(y, .40)) - .070, y, z] for y in yv] for z in (.308, .378)]), 'Friso', 'Friso', (1, 0, 0))
    return B, lambda q: np.where(q[:, 2] < C.RT(np.abs(q[:, 1])) - .0015, np.abs(fp(q * [1, 1, 1])), 9.)          # nas beiras suaves do rebaixo a chapa é contínua: sem aba escura (via-se um fio)
def canto2(g):
    """linha da entrada de ar: a direito, com os cantos arredondados"""
    from scipy.interpolate import PchipInterpolator as Pc
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(g, axis=0), axis=1))]; t = np.linspace(0, d[-1], 60); q = np.stack([np.interp(t, d, g[:, i]) for i in (0, 1)], 1); from scipy.ndimage import gaussian_filter1d as gf; s = gf(q, .9, axis=0, mode='nearest'); s[0], s[-1] = q[0], q[-1]; return s
X.frente = frente
# ---- para-choques de trás: placa preta cheia, cantos com um vinco e lábio a direito em baixo
ZL = .3400                                                                       # altura do lábio
def traseira(B):
    d = (-1, .45, .02); m = lambda V: (V[:, 0] < -1.90) & (V[:, 2] < .62); P = X.PRETO; pr = np.concatenate([sp(P[1:]), [(P[-1][0], -.15, P[-1][2]), (-2.50, -.15, .0), (-1.93, 1.05, .0)], [P[0]]]); a, B, _ = cut(B, area(pr, d, m), .0008, 2)
    I_ = [(-2.30, .790, .24)] + ate_meio(K.mold); ip = np.concatenate([sp(I_), [(I_[-1][0], -.15, I_[-1][2]), (-2.50, -.15, .0), (-2.30, .79, .0)]]); fp = area(ip, d, m); E = basis(d); q = sp(I_) @ E
    # a placa do meio sobe da chapa com o ombro redondo; à volta fica uma calha pouco funda até ao vinco do canto
    ca = sp(K.mold_e + [(-2.24, .776, .225)]) @ E; di = lambda V: dist(V @ E, q); a = refine(refine(a, where(m, lambda V: np.maximum(di(V) - .018, 0)), F, 3, .0042), where(m, lambda V: np.maximum(dist(V @ E, ca) - .012, 0)), F, 2, .006); p, k = split(a, where(m, fp), F)
    zu = lambda V: V[:, 2] - .232 - .06 * passo(.70, .55, np.abs(V[:, 1])) * (V[:, 0] < -2.2); u, k = split(refine(k, zu, F, 2, .006), zu, F); skin(u, 'Under', 'Under', 0, 0)
    dentro_ = lambda V: np.where(inside(V @ E, np.concatenate([ca, [(ca[-1][0], -9), (9 * np.sign(q[-1][0] - ca[0][0] + 1e-9), -9), (9 * np.sign(q[-1][0] - ca[0][0] + 1e-9), ca[0][1]), ]])), 1., 0.)
    X.S.rise(k, lambda V: .0010 + .0040 * np.exp(-(dist(V @ E, ca) / .010) ** 2) * passo(.24, .30, V[:, 2]) * passo(.475, .44, V[:, 2]) - .0035 * np.exp(-(di(V) / .012) ** 2) * passo(.24, .30, V[:, 2]), 'Cladding', .020)
    zl = lambda V: V[:, 2] - ZL; b, p = split(refine(p, zl, F, 2, .006), zl, F); r_, p, _ = cut(p, area(sp(K.dif_r, closed=True, corners=(0, 4)), d, m), 0, 2)
    ombro = lambda V: .0070 * np.sqrt(np.clip(1 - (1 - np.minimum(di(V) / .016, 1)) ** 2, 0, 1)); X.S.rise(p, ombro, 'Cladding', .012); skin(r_, 'RedLens', 'RedLens', .0052, .004)
    # lábio: friso fino a direito e, por baixo, o fundo que foge para a frente
    y = np.linspace(0, .742, 70); f = np.minimum(1, (.742 - y) / .05); R = []
    for z, o in ((ZL + .0015, -.012), (ZL + .0015, .0062), (ZL - .0010, .0092), (ZL - .0050, .0112), (ZL - .0105, .0105), (ZL - .0140, .0060), (ZL - .0150, -.004), (ZL - .0300, -.030), (ZL - .0600, -.070), (ZL - .0850, -.160), (ZL - .0950, -.300)):
        w = sfx(y, np.full(70, ZL), -1); q_ = np.stack([w, y, np.full(70, z)], 1); n = nrm(np.stack([w, y, np.full(70, ZL)], 1)) * [1, 1, 0]; n /= np.linalg.norm(n, axis=1, keepdims=True); R.append(q_ + n * (o * (f if o > 0 else 1) * np.ones(70))[:, None])
    grid(np.array(R[:7]), 'Cladding', 'Cladding', (-1, 0, .2)); grid(np.array(R[6:]), 'Under', 'Under', (-.4, 0, -1)); return B
X.traseira = traseira
# ---- barra cromada: no bico as normais passam devagar para uma direção só (ao acaso faziam brilhos)
_far = X.farolins
def farolins(B, J):
    _far(B, J)                                                                    # (deixa o resto da chapa em farolins.B)
    for i in (-2, -1):
        V, T, N = OUT[(M, M)][i]; a = np.abs(V[:, 1]); c = np.array([-.93, 0, -.10]) + np.sign(V[:, 1:2]) * [0, .35, 0]; f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); G = np.zeros_like(V); [np.add.at(G, T[:, k], f) for k in range(3)]; G /= np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-12); G *= np.sign((G * c).sum(1, keepdims=True) + 1e-9)
        w = step_(a)[:, None]; Q = G * (1 - w) + c * w; OUT[(M, M)][i] = (V, T, Q / np.linalg.norm(Q, axis=1, keepdims=True))
def step_(a): return passo(.535, .5715, a)
farolins.B = None; X.farolins = farolins
build = X.build
if __name__ == '__main__':
    import time, sys, pickle; t = time.time(); R = build(); pickle.dump(R, open(sys.argv[1], 'wb')); print('chapa', round(time.time() - t, 1), 's'); print('  '.join(f'{m}/{n}:{len(T)}' for (n, m), (V, T, N) in R.items()))
