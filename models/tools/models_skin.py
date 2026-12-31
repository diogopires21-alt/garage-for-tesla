"""Chapa, vidros e luzes do Model S (2021+): corta a superfície de models_body.py pelas linhas de models_lines.py. As ferramentas de corte são
as dos nossos Model 3 e Model Y (model3_skin.py, modely_skin.py). Desenho de raiz; ver models.py."""
import numpy as np
from surf import *
import model3_skin as S, modely_skin as Y, models_lines as K
from models_body import F, Ys, YG, Zr, Zt, edge, arco, cava, OM, OMB, VF, VT, LF, HC, Zb, WB, TR
S.F, S.flare, Y.F = F, arco, F                                                   # as ferramentas passam a trabalhar sobre esta chapa
from model3_skin import weld, where, crease, area, flat2, cut, seam, nrm, fnorm, put, skin, wall, back, basis, OUT
from modely_skin import sfx, lado, grid, path, paredes, sp, xz
yz = lambda L: [(p[1], p[2]) for p in L]
CANTOS_CAM = [(1.1685, .7559), (.9832, .7692), (1.0990, .7070)]          # câmara do guarda-lamas: frente em cima, trás, baixo
def meio(L, i=-1):
    """põe a ponta da linha exatamente no meio do carro"""
    L = [tuple(p) for p in L]; L[i] = (L[i][0], 0., L[i][2]); return L
def corrida(P, tol):
    """linha seguida a menos de tol dos pontos medidos, com as pontas presas: a média de quatro fotografias tremia"""
    from scipy.interpolate import UnivariateSpline as U
    P = np.array(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; w = np.ones(len(P)); w[[0, -1]] = 30; q = np.linspace(0, d[-1], 24); return [tuple(p) for p in project(F, np.stack([U(d, P[:, i], w=w, s=len(P) * tol ** 2)(q) for i in range(3)], 1), 3)]
MALA = corrida(K.mala[:-1] + [K.div1[0]], .0045)                                 # junta da mala: acaba no risco que divide o farolim
ZS = Line(sorted([(p[0], p[2]) for p in K.soleira[1:-1:3]]))                      # beira de baixo das portas
HX = Line(sorted([(p[1], p[0]) for p in meio(K.hx)]))                             # junta entre o para-brisas e o tejadilho (y -> x)
XJ_ = -1.3495                                                                     # junta entre o tejadilho e o vidro da mala: a direito
LB = Line(sorted([(p[1], p[2]) for p in meio(K.lab_b)]))                          # frente: fim da chapa pintada por baixo (y -> z)
TD = (-1, .55, .02)                                                              # direção de onde se vê o farolim inteiro
FD_ = (.72, .58, .38)                                                             # e o farol
FAROL = K.farol_t[:-1] + K.farol_c[::-1][:-1] + K.farol_q[::-1][:-1] + K.farol_b[::-1][1:-1]; iN = len(K.farol_t) - 1 + len(K.farol_c) - 1


def forro(k):
    """forro da cava da roda: nasce por trás da aba pintada e vai até à parede de dentro"""
    cx = (WB, -WB)[k]; L = cava(k); L = L[L[:, 1] > .185]; ys = lado(L[:, 0], L[:, 1]); yi = .60 if k == 0 else .62; n = len(L); i = np.arange(n - 1); em = lambda d, y: np.c_[(L + (L - [cx, .375]) * d)[:, 0], np.broadcast_to(y, n), (L + (L - [cx, .375]) * d)[:, 1]]
    V = np.concatenate([em(.030, ys - .010), em(.002, ys - .024), em(.020, ys - .050), em(.020, yi), [[cx, yi, .16]]])
    T = np.concatenate([np.stack([i + r, i + r + 1, i + r + n + 1], 1) for r in (0, n, 2 * n)] + [np.stack([i + r, i + r + n + 1, i + r + n], 1) for r in (0, n, 2 * n)] + [np.stack([i + 3 * n, i + 3 * n + 1, np.full(n - 1, 4 * n)], 1)]); put('Under', 'Under', V, T, np.zeros_like(V))
def recolhe(M, d=.0008):
    """peça com o contorno d para dentro: a parede preta da cova não fica no mesmo sítio da aba pintada do buraco (viam-se retalhos)"""
    T = M.F; V = M.V.copy(); N = nrm(M.V); viz = {tuple(sorted((t[i], t[(i + 1) % 3]))): t[(i + 2) % 3] for t in T for i in range(3)}; S = np.zeros_like(V)
    for p, q in rim(M):
        c = M.V[viz[tuple(sorted((p, q)))]]; t = M.V[q] - M.V[p]; t = t / max(np.linalg.norm(t), 1e-9); w = c - M.V[p]; w = w - t * (w @ t); w = w - N[p] * (w @ N[p]); w = w / max(np.linalg.norm(w), 1e-9); S[p] += w; S[q] += w
    S[np.abs(M.V[:, 1]) < 1e-6, 1] = 0; n = np.linalg.norm(S, axis=1); m = n > .2; V[m] += S[m] / n[m, None] * d; return Mesh(V, T)
def funda(M, h, mats=('Under', 'Under'), corte=None, eixo=(-1, 0, 0), fundo=True, tinta=None):
    """cova a direito na direção eixo, com paredes e fundo; corte(y, z): parede de dentro (True, mats[0]) ou de fora (mats[1])"""
    e = rim(M); e = e[np.abs(M.V[e][:, :, 1]).max(1) > 1e-6]; ex = np.array(eixo, float) * h; centro = M.V.mean(0) * [1, 1, 1] if len(M.V) else None; a, b = M.V[e[:, 0]], M.V[e[:, 1]]; m = (a + b) / 2; q = corte(m) if corte else np.zeros(len(m), bool)
    for z, mt in ((q, mats[0]), (~q, mats[1])):
        if not z.any(): continue
        A, B_ = a[z], b[z]; n = len(A); i = np.arange(n); Q = np.concatenate([A, B_, B_ + ex, A + ex]); f = fnorm(Q, np.stack([i, i + n, i + 2 * n], 1)); g = centro - (A + B_) / 2 if centro is not None else -f; sg = (f * g).sum(1) < 0; T = np.concatenate([np.stack([i, i + n, i + 2 * n], 1), np.stack([i, i + 2 * n, i + 3 * n], 1)]); sg2 = np.r_[sg, sg]; T[sg2] = T[sg2][:, ::-1]; f[sg] *= -1; P_ = mt == 'Paint'; u = ex * (tinta / h) if P_ and tinta else ex; put('Paint_body' if P_ else mt, mt, np.concatenate([A, B_, B_ + u, A + u]), T, np.tile(f, (4, 1)))
        if P_ and tinta: put('Under', 'Under', np.concatenate([A + u, B_ + u, B_ + ex, A + ex]), T, np.tile(f, (4, 1)))          # viradas para dentro da cova
    if fundo: V = M.V + ex; T = M.F; N = nrm(M.V); T = T if (fnorm(M.V, T) * N[T].mean(1)).sum() > 0 else T[:, ::-1]; put('Under', 'Under', V, T, N)

def build(h=.027):
    M = polygonize(F, (-2.75, -.03, .08), (2.6, 1.15, 1.50), h); M.V = project(F, M.V, 5); _, B = split(M, lambda V: V[:, 1], F); B.V[np.abs(B.V[:, 1]) < 1e-4, 1] = 0; ay = lambda V: np.abs(V[:, 1])
    # malha em cima dos vincos
    for o in (-.006, 0, .006): B = crease(B, lambda V, o=o: edge(V) - o, lambda V: (V[:, 0] < -2.1) & (V[:, 2] > .90) & (V[:, 1] < .66), 2, .009)
    B = crease(B, lambda V: V[:, 2] - VF(np.minimum(ay(V), .85)), lambda V: (V[:, 0] > 1.95) & (V[:, 2] < .48) & (V[:, 2] > .30) & (V[:, 1] < .86), 2, .010)
    for o in (-.006, 0, .006): B = crease(B, lambda V, o=o: V[:, 2] - LF(np.minimum(ay(V), .95)) - o, lambda V: (V[:, 0] > 1.90) & (V[:, 2] < .27) & (V[:, 2] > .15), 2, .008)
    for o in (-.005, .005): B = crease(B, lambda V, o=o: V[:, 2] - VT(np.minimum(ay(V), .95)) - o, lambda V: (V[:, 0] < -1.85) & (V[:, 2] < .62) & (V[:, 2] > .42), 2, .009)
    B = crease(B, lambda V: V[:, 2] - OM(V[:, 0]), lambda V: (V[:, 0] < .99) & (V[:, 0] > -1.12) & (V[:, 1] > .7) & (V[:, 2] > .24) & (V[:, 2] < .45), 2, .011)
    for o in (-.0028, 0, .0028): B = crease(B, lambda V, o=o: V[:, 2] - OMB(V[:, 0]) - o, lambda V: (V[:, 0] < 1.10) & (V[:, 0] > -1.30) & (V[:, 1] > .7) & (np.abs(V[:, 2] - .81) < .10), 3, .0090)          # aresta viva (5 mm): mais larga, o reflexo das luzes do estúdio saía aos degraus
    B = crease(B, lambda V: ay(V) - HC(V[:, 0]), lambda V: (V[:, 0] > .97) & (V[:, 0] < 2.28) & (V[:, 2] > .62) & (V[:, 1] > .40) & (V[:, 1] < .80), 1, .013)
    for d in (.055, .012): B = crease(B, lambda V, d=d: arco(V[:, 0], V[:, 2]) - d, lambda V: (V[:, 1] > .6) & (V[:, 2] > .16) & (V[:, 2] < .90), 2, .011)
    for q in (lambda V: (V[:, 0] > 1.86) & (V[:, 2] < .70), lambda V: (V[:, 0] < -2.0) & (V[:, 2] > .24) & (V[:, 2] < 1.04)): B = refine(B, where(q, lambda V: 0 * V[:, 0]), F, 1, .016)
    from models_body import placa
    B = refine(B, where(lambda V: (V[:, 0] < -2.2) & (V[:, 2] > .62) & (V[:, 2] < .88) & (V[:, 1] < .46), lambda V: np.maximum(np.abs(placa(ay(V), V[:, 2]) - .013) - .018, 0)), F, 2, .0065)
    side = lambda V: V[:, 1] > .50; J = []; DR = []
    for k in (0, 1): A = cava(k); _, B, _ = cut(B, flat2(np.concatenate([A, [(A[-1][0], .0), (A[0][0], .0)]]), (0, 2), side), 0, 2)
    # vidros dos lados, com o friso preto à volta
    T_, U_ = xz(K.dlo_t), xz(K.dlo_b)[::-1]; DLO = np.concatenate([sp(T_)[:-1], sp([T_[-1]] + U_[1:])]); W, B, j = cut(B, flat2(DLO, (0, 2), side), .0012, 1); J.append(j)
    dw = lambda V: dist(V[:, [0, 2]], DLO, True); LBx = sp([T_[-1]] + U_[1:]); db = lambda V: dist(V[:, [0, 2]], LBx); fw = lambda V: .0130 + .0070 * step(.045, .020, db(V)) * step(.66, .45, V[:, 0])
    fr_, W, _ = cut(W, lambda V: dw(V) - fw(V), 0, 1); skin(fr_, 'Friso', 'Friso', .0020, .010); skin(fr_, 'Ceu', 'Ceu', -.030, 0)
    bar = lambda L, V: L[0][0] + (L[1][0] - L[0][0]) * (V[:, 2] - L[0][2]) / (L[1][2] - L[0][2]); P1, P2, T3, VE = [lambda V, L=L: bar(L, V) for L in (K.p1, K.p2, K.p3, K.vela)]
    fe = lambda V: fw(V) + .006 + .070 * step(-1.36, -1.50, V[:, 0])                                   # a ponta de trás é um painel preto, sem vidro
    def pane(lo, hi): return lambda V: np.maximum(fe(V) - dw(V), np.maximum(lo(V) - V[:, 0] if lo else -9, V[:, 0] - hi(V) if hi else -9))
    rest = W
    for lo, hi in ((lambda V: P1(V) + .004, lambda V: VE(V) - .006), (lambda V: T3(V) + .008, lambda V: P2(V) - .004), (None, lambda V: T3(V) - .008)): a, rest, _ = cut(rest, pane(lo, hi), 0, 1); skin(a, 'Glass', 'Glass', -.0035, 0)
    skin(rest, 'Gloss', 'Gloss', .0004, .0315, ('Ceu', .030))
    # vidros de cima: para-brisas, tejadilho e vidro da mala
    xy = lambda L: [(p[0], p[1]) for p in L]; cowl = xy(meio(K.pb))[::-1]; rail = xy(K.pb_lado)[::-1][1::2] + [(.05, .641), (-.25, .616)] + xy(K.tej_lado)[::-1][::2]; vid = xy(meio(K.vidro_t))[1:]
    CIMO = np.concatenate([sp(cowl), sp(rail + vid), [(vid[-1][0], -.2), (cowl[0][0], -.2)]]); Wt, B, j = cut(B, flat2(CIMO, (0, 1), lambda V: V[:, 2] > .93), .0015, 1); J.append(j)
    dc = lambda V: dist(V[:, :2], CIMO, True); hy = lambda V: HX(np.minimum(ay(V), .66))
    a, r, _ = cut(Wt, lambda V: np.maximum(hy(V) + .055 - V[:, 0], .030 + .045 * step(.90, 1.10, V[:, 0]) - dc(V)), 0, 1); skin(a, 'Glass', 'Glass', -.0005, 0)
    hm = lambda V: np.abs(V[:, 0] - hy(V)) < .03; j, r = split(crease(refine(r, where(hm, lambda V: V[:, 0] - hy(V)), F, 2, .006), lambda V: V[:, 0] - hy(V), hm, 1, .004), where(hm, lambda V: np.abs(V[:, 0] - hy(V)) - .0022), F); skin(j, 'Fumado', 'Fumado', .0022, 0)
    a, r, _ = cut(r, lambda V: np.maximum(np.maximum(V[:, 0] - hy(V) + .014, XJ_ + .012 - V[:, 0]), .026 - dc(V)), 0, 1); skin(a, 'GlassRoof', 'GlassRoof', 0, 0)
    jm = lambda V: np.abs(V[:, 0] - XJ_) < .03; j, r = split(crease(refine(r, where(jm, lambda V: V[:, 0] - XJ_), F, 2, .006), lambda V: V[:, 0] - XJ_, jm, 1, .004), where(jm, lambda V: np.abs(V[:, 0] - XJ_) - .0022), F); skin(j, 'Fumado', 'Fumado', .0022, 0)
    a, r, _ = cut(r, lambda V: np.maximum(V[:, 0] - XJ_ + .012, .030 + .030 * step(-1.9, -2.15, V[:, 0]) - dc(V)), 0, 1); skin(a, 'GlassRoof', 'GlassRoof', 0, 0)
    skin(r, 'Gloss', 'Gloss', 0, .0315, ('Ceu', .030))
    # faróis: vidro, fundo escuro, luz diurna em C e módulos
    fm = lambda V: (V[:, 0] > 1.62) & (V[:, 1] > .38) & (V[:, 2] > .55); hq_ = np.concatenate([sp(FAROL[:len(K.farol_t)]), sp(FAROL[len(K.farol_t) - 1:iN + 1])[1:], sp(FAROL[iN:] + FAROL[:1])[1:-1]]); a, B, j = cut(B, area(hq_, FD_, fm), .0012, 2); J.append(j); H0 = a
    E = basis(FD_); hq = hq_ @ E; ab = area(sp(K.drl, closed=True, corners=(0, 7, 15, 20, 27)), FD_, fm); lf = lambda V: np.maximum(ab(V), where(fm, lambda V: .0066 - dist(V @ E, hq))(V))
    mold, H1, _ = cut(H0, where(fm, lambda V: dist(V @ E, hq) - .0058), 0, 2); skin(mold, 'Gloss', 'Gloss', -.0004, .022)          # moldura preta a toda a volta, à face da chapa
    led, r, _ = cut(H1, lf, 0, 2); skin(H1, 'Lens', 'Lens', -.0008, 0); skin(led, 'HeadLight', 'HeadLight', -.0075, .012); skin(r, 'Lamp', 'Lamp', FUNDO, 0); modulos()          # interior raso: a 4 cm, a beira de baixo tapava-o e o farol parecia entrar pelo carro dentro (Diogo, 28/12/2026)
    # boca do nariz, com o símbolo no V
    bc, bv = yz(meio(K.boca_c)), yz(meio(K.boca_v)); G_ = np.concatenate([[(-.1, bc[-1][1])], sp(bc[::-1])[:-1], sp(bv), [(-.1, bv[-1][1])]]); nm = lambda V: (V[:, 0] > 2.2) & (V[:, 2] > .50) & (V[:, 2] < .68); a, B, j = cut(B, flat2(G_, (1, 2), nm), 0, 2); skin(a, 'Gloss', 'Gloss', -.014, 0); paredes(recolhe(a), .0145, 'Gloss')
    # capô: da boca ao farol, e do farol ao canto do para-brisas
    fd = sp(K.farol_t); ch = K.capo[-1]; ch = tuple(fd[int(np.argmin(np.linalg.norm(fd - np.array(ch), axis=1)))]); L = [(2.38, -.2, .625)] + meio(K.boca_c)[::-1] + K.capo_f[1:-1] + [q for q in K.farol_t if q[1] < ch[1] - .012] + [ch]          # a junta entra a direito no farol, no ponto certo da beira
    Q = np.concatenate([np.array(L[:1]), sp(L[1:len(K.boca_c) + 1])[:-1], sp(L[len(K.boca_c):]), sp([ch] + [q for q in K.capo[::-1] if np.linalg.norm(np.array(q) - ch) > .03])[1:], [(1.00, .74, 1.03), (1.05, -.2, 1.06)]]); a, B, j = cut(B, area(Q, (.55, 0, .84), lambda V: (V[:, 0] > .90) & (V[:, 2] > .56) & (V[:, 1] < .83))); J.append(j); skin(a, 'Paint_frunk', 'Paint')
    # portas e puxadores
    PF_, PB_, PT_ = xz(K.porta_f), xz(K.porta_b), xz(K.porta_t); zs = lambda x: (x, float(ZS(x)) - .001)
    f1 = np.concatenate([[(.70, .940)], sp(PF_[:-1] + [zs(PF_[-1][0])])[:-1], [zs(x) for x in np.linspace(PF_[-1][0], PB_[-1][0], 12)], sp(PB_[:-1] + [zs(PB_[-1][0])])[::-1][1:], [(-.312, 1.00), (.30, .985)]])
    f2 = np.concatenate([[(-1.245, 1.085)], sp(PT_[:-1] + [zs(PT_[-1][0])])[:-1], [zs(x) for x in np.linspace(PT_[-1][0], PB_[-1][0], 10)], sp(PB_[:-1] + [zs(PB_[-1][0])])[::-1][1:], [(-.312, 1.00), (-.80, 1.06)]])
    for f, n, h_ in ((f1, 'front', K.pux_f), (f2, 'rear', K.pux_t)):
        a, B, j = cut(B, flat2(f, (0, 2), side)); J.append(j); k, a, j2 = cut(a, flat2(sp(xz(h_), closed=True, corners=(0, 4)), (0, 2), side), .0010, 2); J.append(j2); skin(k, 'Friso', 'Friso', .0012, .006); skin(a, (f'Paint_{n}L', f'Paint_{n}R'), 'Paint'); DR.append(split(a, lambda V: V[:, 2] - .84, F)[1])
    # câmara do guarda-lamas
    a, B, j = cut(B, flat2(sp(xz(K.camara), closed=True, corners=(0, 2, 4)), (0, 2), side), .001, 2); J.append(j); S.camara(a, S.Lateral(sp(xz(K.camara), closed=True, corners=(0, 2, 4)), CANTOS_CAM))
    farolins(B, J); B = farolins.B
    # juntas: sob o para-lamas da frente, soleira fora das portas, mala, para-choques de trás
    so = lambda a, b: [(x, .93, float(ZS(x))) for x in np.linspace(a, b, 8)]; tj = K.tras2[:-1] + [K.mala_l[int(np.argmin(np.linalg.norm(np.array(K.mala_l) - np.array(K.tras2[-1]), axis=1)))]]
    lim = next(i for i, p in enumerate(K.mala_l) if p[1] <= .0); ML = K.mala_l[:lim] + [(K.mala_l[lim][0], 0., K.mala_l[lim][2])]
    for L, d, m in ((K.guarda, (.2, .8, .6), lambda V: (V[:, 0] > 1.56) & (V[:, 0] < 1.82) & (V[:, 1] > .8) & (V[:, 2] > .66)), (so(1.075, .806), (0, 1, 0), lambda V: (V[:, 0] > .80) & (V[:, 0] < 1.08) & (V[:, 1] > .7) & (V[:, 2] < .32)), (so(-.826, -1.09), (0, 1, 0), lambda V: (V[:, 0] < -.82) & (V[:, 0] > -1.095) & (V[:, 1] > .7) & (V[:, 2] < .32)),
                    (MALA, (-.4, .5, .8), lambda V: (V[:, 0] < -1.58) & (V[:, 2] > .92) & (V[:, 1] > .5)), (tj, (-.6, .8, .1), lambda V: (V[:, 0] < -1.75) & (V[:, 1] > .60) & (V[:, 2] < .70) & (V[:, 2] > .55)), (ML, (-1, .35, .05), lambda V: (V[:, 0] < -2.2) & (V[:, 1] < .72) & (V[:, 2] < .81) & (V[:, 2] > .56)),
                    ([(XJ_, .560, 1.29)] + [(p[0], p[1], p[2]) for p in RG], (-.2, .8, .6), lambda V: (np.abs(V[:, 0] + 1.385) < .06) & (V[:, 2] > 1.18) & (V[:, 1] > .54))):
        j, B = seam(B, sp(L), d, m); J.append(j)
    B = traseira(B); B, nv = frente(B)
    ZF = Line([(-2.42, .252), (-2.30, .239), (-2.10, .215), (-1.88, .196), (-1.10, .1800), (-.9, .1735), (0, .1700), (.9, .1735), (1.10, .1800), (1.9, .150), (2.4, .150)]); u, B = split(refine(B, lambda V: np.where(V[:, 0] < 1.2, V[:, 2] - ZF(V[:, 0]), 9.), F, 2, .008), lambda V: V[:, 2] - ZF(V[:, 0]), F); skin(u, 'Under', 'Under', 0, 0)
    u, B = split(B, lambda V: np.maximum(nrm(V)[:, 2] + .93, (V[:, 2] - .28) * 20)); skin(u, 'Under', 'Under', 0, 0)
    rim_ = S.rim; S.rim = lambda M: (lambda e: e[nv((M.V[e[:, 0]] + M.V[e[:, 1]]) / 2) > .0025])(rim_(M)); skin(B, 'Paint_body', 'Paint', 0, .014); S.rim = rim_
    for j in J: back(j, .010, 'Gap')
    # forro por dentro: escuro nas portas, claro nos pilares e no tejadilho
    zl = lambda V: np.interp(V[:, 0], [-2.2, -1.6, -1.25, -.3, .6, .95], [1.10, 1.10, 1.03, .96, .91, .92]); _, I = split(B, lambda V: V[:, 2] - np.where(V[:, 0] > -1.75, .84, .98), F); I, _ = split(I, lambda V: V[:, 0] - .93, F); _, I = split(I, lambda V: V[:, 0] + 2.16, F); lo, hi = split(I, lambda V: V[:, 2] - zl(V), F); skin(lo, 'x', 'x', 0, 0, ('interior', .022)); skin(hi, 'x', 'x', 0, 0, ('Ceu', .022))
    for m in DR + [split(j, lambda V: V[:, 2] - .85, F)[1] for j in J if len(j.F)]: skin(m, 'x', 'x', 0, 0, ('interior', .0215))
    OUT.pop(('x', 'x'), None); [forro(k) for k in (0, 1)]
    return {k: (lambda o: (np.concatenate([p[0] for p in v]), np.concatenate([p[1] + a for p, a in zip(v, o)]), np.concatenate([p[2] for p in v])))(np.cumsum([0] + [len(p[0]) for p in v])) for k, v in OUT.items()}
RG = [(-1.362, .590, 1.275), (-1.385, .622, 1.245), (-1.418, .648, 1.212)]          # risco do tejadilho à ponta das janelas
FUNDO = -.0170                                                                    # fundo do farol
def modulos():
    """dentro do farol: a linha prateada em S e, quase escondidos no fundo escuro, os dois projetores redondos"""
    L = project(F, np.array(K.sobrancelha), 4); q = path(L, 40); n = nrm(q); up = np.array([0, 0, .0016]); f = -FUNDO; grid(np.array([q - n * (f - .0010) + up, q - n * (f - .0040), q - n * (f - .0010) - up]), 'Clear', 'Clear', (.7, .6, .3))
    c = [project(F, np.array([p]), 4)[0] for p in K.proj]; a = np.linspace(0, 2 * np.pi, 41)
    for o, b in ((c[0], c[1]), (c[2], c[3])):
        r = np.linalg.norm(b - o); n0 = nrm(o[None])[0]; u = np.cross([0, 0, 1.], n0); u /= np.linalg.norm(u); w = np.cross(n0, u)
        def anel(k, h): p = project(F, o + (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w) * r * k, 4); return p - nrm(p) * (f - h)
        grid(np.array([anel(1.0, .0003), anel(.985, .0010), anel(.955, .0010), anel(.94, .0004)]), 'Reflector', 'Reflector', (.7, .6, .3)); grid(np.array([anel(k, h) for k, h in ((.94, .0004), (.80, .0009), (.50, .0014), (.20, .0016), (.01, .0016))]), 'Fumado', 'Fumado', (.7, .6, .3))
def farolins(B, J):
    """farolim em duas peças (a do guarda-lamas e a da tampa), com a luz em anel; na ponta de fora, o refletor (do lado esquerdo é a porta de carga)"""
    tm = lambda V: (V[:, 0] < -1.86) & (V[:, 1] > .30) & (V[:, 2] > .70) & (V[:, 2] < .98); ar = lambda L, c=(): area(sp(L, closed=True, corners=c), TD, tm); E = basis(TD); a, B, j = cut(B, ar(K.far_t, (14, 16, 21)), .0012, 2); J.append(j)
    ln = lambda L, w: (lambda q: where(tm, lambda V: dist(V @ E, q) - w))(sp(L) @ E); T0 = a
    for L, w in ((K.div1, .0030), (K.div2, .0017)): k, a, _ = cut(a, ln(L, w), 0, 3); skin(k, 'Under', 'Under', -.0035, 0)
    fo, de = ar(K.cfora, (0, 11)), ar(K.cdent, (0, 7)); an = lambda V: np.maximum(fo(V), -de(V)); led, a, _ = cut(a, an, 0, 2); skin(led, 'TailLight', 'TailLight', -.0060, .006)
    rf, a, _ = cut(a, ar(K.refl, (0, 1, 3, 4)), 0, 1); skin(rf, 'RedLens', 'RedLens', -.0012, .002); de_, a, _ = cut(a, de, 0, 1); skin(de_, 'Lamp', 'Lamp', -.0100, 0)
    skin(a, 'Lamp', 'Lamp', -.0004, .008, None, 'Under'); back(T0, .030, 'Under')
    # barra preta com as letras
    t, b = yz(meio(K.barra_t)), yz(meio(K.barra_b)); G_ = np.concatenate([[(.50, t[0][1] - .0012)], sp(t)[:-1], [t[-1], (-.1, t[-1][1]), (-.1, b[-1][1])], sp(b[::-1]), [(.50, b[0][1] - .0004)]]); a, B, j = cut(B, flat2(G_, (1, 2), lambda V: (V[:, 0] < -2.2) & (V[:, 2] > .78) & (V[:, 2] < .93)), .0010, 2); J.append(j); skin(a, 'Gloss', 'Gloss', .0010, .008); farolins.B = B
def traseira(B):
    """para-choques de trás: painel preto recuado, refletores e lábio com a chapa que sai a meio"""
    P = meio(K.dif_p); m = lambda V: (V[:, 0] < -1.95) & (V[:, 2] < .50); x0, y0, _z = P[0]; pr = np.concatenate([sp(P), [(P[-1][0], -.15, P[-1][2]), (-2.40, -.15, .0), (x0 + .02, y0 + .02, .0)]]); a, B, _ = cut(B, area(pr, (-1, .45, .02), m), .0008, 2); back(a, .055, 'Under')
    E = basis((-1, .45, .02)); q = sp(P) @ E; mo = where(m, lambda V: dist(V @ E, q) - .013); k, p, _ = cut(a, mo, 0, 2); skin(k, 'Cladding', 'Cladding', 0, .018)
    r_, p, _ = cut(p, area(sp(K.dif_r, closed=True, corners=(0, 3)), (-1, .45, .02), m), 0, 2); skin(r_, 'RedLens', 'RedLens', -.0100, .006); _, p = split(p, lambda V: V[:, 2] - .235, F); skin(p, 'Plastic', 'Plastic', -.0130, 0); labio(); return B
D_ = sorted([(abs(p[1]), p[2]) for p in K.degrau if p[1] > .10 or p[2] > .33]); LT = Line([(0, .3345), (.10, .3335), (.19, .3260), (.25, .3000), (.30, .2790), (.36, .2700), (.45, .2660), (.67, .2600), (.75, .2560)], mono=True); LU = Line([(0, .2300), (.25, .2250), (.45, .2130), (.70, .2020)], mono=True)
def labio():
    y = np.linspace(0, .690, 70); T, Bt = LT(y), LU(y); f = np.minimum(1, (.690 - y) / .07)[:, None]; R = []
    for u, o in ((0, -.034), (0, -.004), (.02, .0070), (.07, .0110), (.16, .0070), (.28, .0010), (.60, -.006), (.92, -.016), (1, -.024), (1, -.070)):
        z = T + (Bt - T) * u; zs = np.maximum(z, .275); q = np.stack([sfx(y, zs, -1), y, zs], 1); n = nrm(q) * [1, 1, 0]; n /= np.linalg.norm(n, axis=1, keepdims=True); q[:, 2] = z; R.append(q + n * (o * f - .024 * (1 - f)) + np.array([1., 0, 0]) * np.maximum(.275 - z, 0)[:, None] * .9)
    grid(np.array(R), 'Cladding', 'Cladding', (-1, 0, .2))
def frente(B):
    """nevoeiros encaixados, fenda da entrada de ar ao lado deles, grelha e lábio"""
    d = (.80, .60, .05); fm = lambda V: (V[:, 0] > 1.92) & (V[:, 2] > .33) & (V[:, 2] < .47) & (V[:, 1] > .55); FG = np.concatenate([sp(K.fog_t)[:-1], sp([K.fog_t[-1], K.fenda[0]])[:-1], sp([K.fenda[0]] + K.fog_b[::-1][1:-1] + [K.fog_t[0]])[:-1]]); a, B, _ = cut(B, area(FG, d, fm), 0, 3); lz, r, _ = cut(a, area(sp(K.fog_luz, closed=True, corners=(0, 4, 6)), d, fm), 0, 1)
    skin(a, 'Lens', 'Lens', -.0010, 0); skin(r, 'Lamp', 'Lamp', -.0085, 0); skin(lz, 'Lamp', 'Lamp', -.0075, .002); paredes(recolhe(a), .0090, 'Lamp'); L_ = np.array(K.fog_luz); T_, U_ = path(L_[:4], 30), path(np.array([L_[6], L_[5], (L_[4] + L_[5]) / 2]), 30)
    for u in (.30, .66): q = T_ * (1 - u) + U_ * u; q = project(F, q, 3); n = nrm(q); up = np.array([0, 0, .0022]); grid(np.array([q - n * .0064 + up, q - n * .0052, q - n * .0064 - up]), 'Clear', 'Clear', (.8, .6, 0))
    FE = [np.array(q) for q in (yz(K.fenda[:5]), yz(K.fenda[5:]))]; md = lambda z: (np.interp(z, FE[0][::-1, 1], FE[0][::-1, 0]) + np.interp(z, FE[1][:, 1], FE[1][:, 0])) / 2; FE = [np.c_[md(q[:, 1]) + (q[:, 0] - md(q[:, 1])) * .72, q[:, 1]] for q in FE]; FE = np.concatenate([sp(FE[0], corners=(0,)), sp(FE[1])]); em = lambda V: (V[:, 0] > 1.92) & (V[:, 2] < .40) & (V[:, 1] > .80); fe = flat2(FE, (1, 2), em); s, B, _ = cut(B, fe, 0, 3)
    c = sorted([(p[2], p[1]) for p in K.fenda[:5]]), sorted([(p[2], p[1]) for p in K.fenda[5:]]); mid = lambda z: (np.interp(z, *zip(*c[0])) + np.interp(z, *zip(*c[1]))) / 2; funda(s, .075, ('Paint', 'Under'), lambda m: m[:, 1] < mid(m[:, 2]), tinta=.009)
    g = yz(meio(meio(K.grelha), 0)); G_ = np.concatenate([[(-.1, g[0][1])], sp(g[:8])[:-1], sp(g[7:]), [(-.1, g[-1][1])]]); gf = flat2(G_, (1, 2), lambda V: (V[:, 0] > 2.) & (V[:, 2] < .40)); boca, B, _ = cut(B, gf, 0, 2)
    a, B, _ = cut(B, where(lambda V: (V[:, 0] > 1.55) & (V[:, 2] < .26), lambda V: V[:, 2] - LB(ay_(V))), .0006, 2); u, a = split(a, lambda V: V[:, 2] - Zb(V[:, 0], V[:, 1]) - .012, F); skin(a, 'Plastic', 'Plastic', 0, .012); skin(u, 'Under', 'Under', 0, 0); funda(boca, .095)
    ry, rz_ = [p[0] for p in g[2:9]][::-1], [p[1] for p in g[2:9]][::-1]
    for z in (.2465, .2620, .2775, .2930, .3085, .3240):                                # lâminas da grelha
        ym = float(np.interp(z, rz_, ry)) - .012; ys = np.linspace(0, ym, 40); q = np.stack([sfx(ys, np.full(40, .285)), ys, np.full(40, z)], 1); n = np.array([1., 0, 0]); up = np.array([0, 0, 1.]); grid(np.array([q - n * .085 + up * .0022, q - n * .040 + up * .0022, q - n * .038, q - n * .040 - up * .0022, q - n * .085 - up * .0022]), 'Plastic', 'Plastic', (1, 0, 0))
    for y0 in (0, .11, .22, .33): ys = np.array([y0 - .0015, y0 + .0015]) if y0 else np.array([0, .0015]); grid(np.array([[[float(sfx(y, .285)) - .052, y, z] for y in ys] for z in (.232, .338)]), 'Plastic', 'Plastic', (1, 0, 0))
    t = np.linspace(0, 2 * np.pi, 49); A_ = []; yc, zc, rr = K.gancho[0][1], K.gancho[0][2], abs(K.gancho[1][1] - K.gancho[0][1])          # tampa do gancho de reboque: só do lado esquerdo
    for r in (rr, rr + .0016): y, z = yc + r * np.cos(t), zc + r * np.sin(t); q = np.stack([sfx(y, z), y, z], 1); A_.append(q + nrm(q) * .0004)
    grid(np.array(A_), 'Fumado', 'Fumado', (1, 0, 0), (1,)); return B, lambda q: np.abs(fe(q))
ay_ = lambda V: np.abs(V[:, 1])
if __name__ == '__main__':
    import sys, time; t = time.time(); R = build(float(sys.argv[2]) if len(sys.argv) > 2 else .027); print('chapa', round(time.time() - t, 1), 's'); D = {'names': np.array([f'{m}_{n}' for n, m in R])}
    for (n, m), (V, T, N) in R.items(): D |= {f'{m}_{n}_V': V, f'{m}_{n}_F': T, f'{m}_{n}_N': N}; print(f'{m}/{n}:{len(T)}', end='  ')
    np.savez(sys.argv[1], **D)
