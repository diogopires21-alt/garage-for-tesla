"""Chapa, vidros e luzes do Model Y (2025+): corta a superfície de modely_body.py pelas linhas de modely_lines.py. As ferramentas de corte são
as do Model 3 (2024+) nosso (model3_skin.py). Desenho de raiz; ver modely.py."""
import numpy as np
from surf import *
import model3_skin as S, modely_lines as K
from modely_body import F, Ys, YG, Zr, edge, ang, NF, BL, VF, PT, CT, OM, CAM, AF, AR, AFi, ARi, flare, cortina, cortina2, ABA, CORT, F0, Zb, WB, TR
S.F, S.flare = F, flare                                                         # as ferramentas passam a trabalhar sobre esta chapa
from model3_skin import weld, where, crease, area, flat2, cut, seam, nrm, fnorm, put, skin, rise, wall, back, basis, OUT

sp = lambda p, **k: spline(p, 6, **k)
xz = lambda L: [(p[0], p[2]) for p in L]
ZS = Line([(1.003, .254), (.917, .2605), (.64, .2675), (.31, .273), (-.06, .278), (-.25, .281), (-.54, .287), (-.97, .2975)], mono=True)          # beira de baixo da chapa, entre as rodas
LB = Line([(-.02, .303), (.3, .306), (.5, .308), (.64, .306), (.81, .297), (1.0, .287), (1.15, .279), (1.3, .276)], mono=True)                # beira de cima do lábio preto da frente (ang, z)
HX = Line([(0, .229), (.178, .228), (.368, .217), (.522, .204), (.62, .194)])                                                                   # junta entre o para-brisas e o tejadilho
XJL = Line([(0, -1.3936), (.1, -1.3919), (.2, -1.3871), (.3, -1.3793), (.4, -1.3690), (.5, -1.3568), (.53, -1.3505), (.548, -1.3425), (.567, -1.3350), (.585, -1.3275), (.612, -1.3150)], mono=True)               # junta entre o tejadilho e o vidro da mala, por largura: uma linha só, do meio do vidro à moldura das janelas (Diogo, 27/12/2026)
LATERAL = (spline([(1.146, .8515), (.989, .8545), (.990, .846), (1.078, .799), (1.097, .7955), (1.110, .801)], 6, closed=True, corners=(0, 1, 3)), [(1.146, .8515), (.989, .8510), (1.095, .7955)])          # câmara do guarda-lamas: contorno e cantos
def sfx(y, z, s=1):
    """x da superfície para (y, z): s = 1 frente, -1 trás"""
    y, z = np.broadcast_arrays(np.asarray(y, float), np.asarray(z, float)); lo, hi = np.full(y.shape, s * 1.2), np.full(y.shape, s * 2.6)
    for _ in range(40): m = (lo + hi) / 2; ins = F(np.stack([m, y, z], -1).reshape(-1, 3)).reshape(y.shape) < 0; lo = np.where(ins, m, lo); hi = np.where(ins, hi, m)
    return lo
def lado(x, z):
    """y da chapa, do lado do carro, para (x, z)"""
    lo, hi = np.full(len(x), .6), np.full(len(x), 1.1)
    for _ in range(40): m = (lo + hi) / 2; ins = F(np.stack([x, m, z], 1)) < 0; lo = np.where(ins, m, lo); hi = np.where(ins, hi, m)
    return lo
def forro(A, cx, tras=.66):
    """forro da cava da roda (A: beira da abertura, cx: eixo, tras: parede de dentro da cava de trás)"""
    L = sp(A); L = L[L[:, 1] > np.where(L[:, 0] < -1.6, .245, np.where(L[:, 0] < 0, .180, .172))]; ys = lado(L[:, 0], L[:, 1]); yi = .60 if cx > 0 else tras; n = len(L); i = np.arange(n - 1); em = lambda k, y: (lambda q: np.c_[q[:, 0], np.broadcast_to(y, n), q[:, 1]])(L + (L - [cx, TR]) * k)
    V = np.concatenate([em(.018, ys - .003), em(-.014, ys - .028), em(.004, ys - .050), em(.004, yi), [[cx, yi, .16]]])          # nasce por trás da moldura preta e cruza-lhe a aba: vedado de qualquer ângulo (a compressão abria uma frincha)
    T = np.concatenate([np.stack([i + r, i + r + 1, i + r + n + 1], 1) for r in (0, n, 2 * n)] + [np.stack([i + r, i + r + n + 1, i + r + n], 1) for r in (0, n, 2 * n)] + [np.stack([i + 3 * n, i + 3 * n + 1, np.full(n - 1, 4 * n)], 1)]); put('Under', 'Under', V, T, np.zeros_like(V))
def grid(P, name, mat, out, sides=(1, -1)):
    """superfície a partir de uma grelha de pontos (linhas, colunas), com normais suaves, virada para out"""
    P = np.asarray(P, float); n, m = P.shape[:2]; i = np.arange(n * m).reshape(n, m); a, b, c, d = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel(); T = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); V = P.reshape(-1, 3)
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    if (f.sum(0) @ np.asarray(out, float)) < 0: T, f = T[:, ::-1], -f
    N = np.zeros_like(V); [np.add.at(N, T[:, k], f) for k in range(3)]; N[np.abs(V[:, 1]) < 1e-6, 1] = 0; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); put(name, mat, V, T, N, sides)
def path(P, n):
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, d[-1], n); return np.stack([np.interp(t, d, P[:, i]) for i in range(P.shape[1])], 1)
TD = (-1, .7, .02)                                                              # direção de onde se vê o farolim inteiro, do guarda-lamas ao meio da mala
# ---- farolim e calha: contornos em metros (três fotografias)
LAMP = K.farolim[:4] + [(-2.142, .676, 1.103), (-2.200, .61, 1.105), (-2.274, .471, 1.108), (-2.312, .24, 1.109), (-2.323, .115, 1.109), (-2.326, 0, 1.109), (-2.326, -.12, 1.109), (-2.328, -.12, .989), (-2.328, 0, .989), (-2.325, .114, .989), (-2.305, .33, .991), (-2.276, .475, .991)] + K.farolim[8:]
CALHA = [(-2.194, .713, .990), (-2.192, .711, 1.014), (-2.192, .700, 1.041), (-2.196, .685, 1.056), (-2.206, .662, 1.066), (-2.225, .628, 1.071), (-2.262, .52, 1.0735), (-2.295, .36, 1.074), (-2.323, .115, 1.074), (-2.326, 0, 1.074), (-2.326, -.12, 1.074), (-2.328, -.12, .989), (-2.328, 0, .989), (-2.325, .114, .989), (-2.305, .33, .991), (-2.276, .471, .991), (-2.235, .60, .990)]
# ---- traseira preta: beira da chapa, beira de dentro da moldura, vinco de baixo
PRETO = [(-1.86, .916, .3615), (-1.922, .9058, .3675), (-2.084, .840, .382), (-2.189, .7685, .395), (-2.2165, .749, .4385), (-2.247, .7265, .4935), (-2.276, .706, .5415), (-2.298, .688, .5755), (-2.307, .670, .5915), (-2.3075, .650, .6045), (-2.3135, .6225, .6103), (-2.326, .588, .6139), (-2.370, .440, .6195), (-2.396, .270, .622), (-2.408, 0, .624)]
DENTRO = [(-2.430, 0, .598), (-2.423, .20, .597), (-2.405, .40, .5925), (-2.372, .56, .588), (-2.3634, .6015, .5805), (-2.354, .622, .568), (-2.340, .6355, .547), (-2.3249, .6471, .5096), (-2.2993, .6661, .4638), (-2.2765, .6861, .4172), (-2.2534, .7062, .3682), (-2.218, .7240, .3144), (-2.19, .738, .27)]
LABT = Line([(-.1, .4115), (0, .4115), (.13, .4105), (.235, .4075), (.288, .403), (.322, .394), (.352, .370), (.393, .3315), (.418, .3215), (.483, .3165), (.60, .311), (.71, .303)], mono=True)          # lábio do difusor: vinco de cima (chapa que sai a meio) …
LABB = Line([(-.1, .2940), (0, .2940), (.17, .2955), (.42, .3010), (.60, .2965), (.71, .2880)], mono=True)              # … e beira de baixo
def build(h=.027):
    M = polygonize(F, (-2.6, -.03, .10), (2.45, 1.06, 1.72), h); M.V = project(F, M.V, 5); _, B = split(M, lambda V: V[:, 1], F); B.V[np.abs(B.V[:, 1]) < 1e-4, 1] = 0
    fs = lambda V: ang(V[:, 0], V[:, 1], 1); rs = lambda V: ang(V[:, 0], V[:, 1], -1)
    B = crease(B, edge, lambda V: (V[:, 0] < -2.0) & (V[:, 2] > 1.10) & (V[:, 1] < .74), 2, .009)
    for L, z in ((NF, (.62, .80)), (BL, (.66, .80)), (VF, (.38, .58))): B = crease(B, lambda V, L=L: V[:, 2] - L(fs(V)), lambda V, z=z: (V[:, 0] > 1.78) & (V[:, 2] > z[0]) & (V[:, 2] < z[1]))
    for o in (-.0045, .0045): B = crease(B, lambda V, o=o: V[:, 2] - NF(fs(V)) - o, lambda V: (V[:, 0] > 1.95) & (V[:, 2] > .66) & (V[:, 2] < .77), 2, .005)          # a aresta por baixo da barra de luz é viva: malha à medida
    for L in (PT, CT): B = crease(B, lambda V, L=L: V[:, 2] - L(rs(V)), lambda V: (V[:, 0] < -1.80) & (V[:, 2] < .80) & (V[:, 2] > .36))
    B = crease(B, lambda V: V[:, 2] - OM(V[:, 0]), lambda V: (V[:, 0] < .99) & (V[:, 0] > -1.12) & (V[:, 1] > .7) & (V[:, 2] > .30) & (V[:, 2] < .65), 2, .011)
    B = crease(B, lambda V: V[:, 2] - CAM(V[:, 0]), lambda V: (V[:, 0] < 1.2) & (V[:, 0] > .5) & (V[:, 1] > .7) & (np.abs(V[:, 2] - .86) < .06), 1, .011)
    cm = lambda V: (V[:, 0] > 1.85) & (V[:, 2] < .72) & (V[:, 2] > .30) & (V[:, 1] > .45); B = refine(B, where(cm, lambda V: cortina2(fs(V), V[:, 2]) - .006), F, 2, .0065)
    B = refine(B, where(lambda V: cm(V) & (fs(V) > .56), lambda V: cortina2(fs(V), V[:, 2]) - .0065), F, 2, .0052)
    for d in (.0, .0030, .0060, .0090, .0130): B = crease(B, lambda V, d=d: cortina2(fs(V), V[:, 2]) - d, lambda V: cm(V) & (fs(V) > .56), 1, .0055)          # a dobra é apertada: muitas linhas de pontos, senão o reflexo sai áspero
    B = crease(B, lambda V: flare(V[:, 0], V[:, 2]) - .054, lambda V: (V[:, 1] > .6) & (V[:, 2] > .16) & (V[:, 2] < .98), 2, .011)
    for q in (lambda V: (V[:, 0] > 1.80) & (V[:, 2] < .85), lambda V: (V[:, 0] < -1.95) & (V[:, 2] > .28) & (V[:, 2] < 1.26)): B = refine(B, where(q, lambda V: 0 * V[:, 0]), F, 1, .016)         # malha mais fina onde os reflexos mais se veem
    side = lambda V: V[:, 1] > .50; J = []; DR = []
    # cavas das rodas: a chapa acaba no plástico preto, que tem ~4 cm e fica um pouco saliente
    for A, Ai in ((AF, AFi), (AR, ARi)):
        W, B, _ = cut(B, flat2(np.concatenate([sp(A), [(A[-1][0], .05), (A[0][0], .05)]]), (0, 2), side), .0006, 2); _, a, _ = cut(W, flat2(np.concatenate([sp(Ai), [(Ai[-1][0], .05), (Ai[0][0], .05)]]), (0, 2), side), 0, 2); skin(a, 'Cladding', 'Cladding', .004, .022)
    # vidros dos lados, com o friso preto à volta
    top = [(.905, 1.031)] + xz(K.dlo_t)[1:-1]; tip = (-1.6885, 1.3315); bot = xz(K.dlo_b)[::-1][1:]; bot = [p for p in bot if p[0] < .50] + [(.60, 1.0475), (.76, 1.0400), (.885, 1.0310)]
    DLO = np.concatenate([sp(top + [tip])[:-1], sp([tip] + bot + [top[0]])[:-1]]); W, B, j = cut(B, flat2(DLO, (0, 2), side), .0012, 1); J.append(j)
    dw = lambda V: dist(V[:, [0, 2]], DLO, True); LBx = sp([tip] + bot + [top[0]]); db = lambda V: dist(V[:, [0, 2]], LBx); fw = lambda V: .0135 + .0085 * step(.045, .020, db(V)) * step(.86, .62, V[:, 0]) + .012 * step(-1.52, -1.66, V[:, 0])
    fr_, W, _ = cut(W, lambda V: dw(V) - fw(V), 0, 1); skin(fr_, 'Friso', 'Friso', .0020, .010); skin(fr_, 'interior', 'interior', -.030, 0)
    bar = lambda L, V: L[0][0] + (L[1][0] - L[0][0]) * (V[:, 2] - L[0][2]) / (L[1][2] - L[0][2]); P1, P2, T3, VE = [lambda V, L=L: bar(L, V) for L in (K.p1, K.p2, K.p3, [K.vela[0], K.vela[2]])]
    def pane(lo, hi): return lambda V: np.maximum(fw(V) + .006 - dw(V), np.maximum(lo(V) - V[:, 0] if lo else -9, V[:, 0] - hi(V) if hi else -9))
    rest = W
    for lo, hi in ((lambda V: P1(V) + .004, lambda V: VE(V) - .006), (lambda V: T3(V) + .008, lambda V: P2(V) - .004), (None, lambda V: T3(V) - .008)): a, rest, _ = cut(rest, pane(lo, hi), 0, 1); skin(a, 'Glass', 'Glass', -.0035, 0)
    skin(rest, 'Gloss', 'Gloss', .0004, .0315, ('interior', .030))         # aba até ao forro: os pilares são maciços
    # vidros de cima: para-brisas, tejadilho e vidro da mala (uma superfície só)
    rail = [(1.012, .702), (.93, .697), (.80, .686), (.69, .668), (.51, .652), (.33, .628), (.187, .611), (-.10, .587), (-.40, .562), (-.633, .544), (-.889, .533), (-1.138, .530), (-1.342, .529), (-1.52, .532), (-1.69, .535), (-1.85, .533), (-1.95, .528), (-2.05, .518), (-2.131, .505)]; tras = [(-2.131, .505), (-2.171, .34), (-2.1965, .17), (-2.205, 0)]
    cowl = [(1.215, 0), (1.213, .12), (1.207, .24), (1.196, .36), (1.177, .48), (1.144, .60), (1.108, .67)]; CIMO = np.concatenate([sp(cowl), sp([(1.085, .698)] + rail)[:-1], sp(tras), [(-2.205, -.2), (1.215, -.2)]]); Wt, B, j = cut(B, flat2(CIMO, (0, 1), lambda V: V[:, 2] > 1.0), .0015, 1); J.append(j)
    dc = lambda V: dist(V[:, :2], CIMO, True); XJ = lambda V: XJL(np.abs(V[:, 1]))
    a, r, _ = cut(Wt, lambda V: np.maximum(HX(V[:, 1]) + .060 - V[:, 0], .034 + .050 * step(1.02, 1.17, V[:, 0]) - dc(V)), 0, 1); skin(a, 'Glass', 'Glass', -.0005, 0)
    hm = lambda V: np.abs(V[:, 0] - .21) < .06; j, r = split(crease(refine(r, where(hm, lambda V: V[:, 0] - HX(V[:, 1])), F, 2, .006), lambda V: V[:, 0] - HX(V[:, 1]), hm, 1, .004), where(lambda V: np.abs(V[:, 0] - .21) < .06, lambda V: np.abs(V[:, 0] - HX(V[:, 1])) - .0022), F); skin(j, 'Fumado', 'Fumado', .0022, 0)
    a, r, _ = cut(r, lambda V: np.maximum(np.maximum(V[:, 0] - HX(V[:, 1]) + .014, XJ(V) + .012 - V[:, 0]), .030 - dc(V)), 0, 1); skin(a, 'GlassRoof', 'GlassRoof', 0, 0)
    jm = lambda V: np.abs(V[:, 0] + 1.39) < .10; j, r = split(crease(refine(r, where(jm, lambda V: V[:, 0] - XJ(V)), F, 2, .006), lambda V: V[:, 0] - XJ(V), jm, 1, .004), where(jm, lambda V: np.abs(V[:, 0] - XJ(V)) - .0022), F); skin(j, 'Fumado', 'Fumado', .0022, 0)
    a, r, _ = cut(r, lambda V: np.maximum(V[:, 0] - XJ(V) + .012, .030 + .022 * step(-1.9, -2.15, V[:, 0]) - dc(V)), 0, 1); skin(a, 'GlassRoof', 'GlassRoof', 0, 0)
    skin(r, 'Gloss', 'Gloss', 0, .0315, ('interior', .030))
    # frente: barra de luz e faróis são uma faixa preta só, de um lado ao outro (beiras contínuas), partida por um corte fino e inclinado de cada
    # lado; as duas partes que acendem ficam à mesma distância das beiras e do corte, por isso alinham (Diogo, 26/12/2026)
    fm = lambda V: (V[:, 0] > 1.72) & (V[:, 2] > .66); d = (.90, .40, .30); E = basis(d); tp, bt = K.barra_t[:-1] + [(2.1968, .503, .7512)] + K.farol[1:8], K.farol[7:18] + [(2.2352, .4975, .7178)] + K.barra_b[:-1][::-1]
    TP, BT = sp([(2.223, -.1, .740)] + tp), sp(bt + [(2.279, -.1, .712)]); FX = np.concatenate([TP, BT[1:]]); a, B, j = cut(B, area(FX, d, fm), .0012, 2); J.append(j)
    P_ = lambda V: V @ E; e_ = FX @ E; o_ = sp(K.farol[7:11]) @ E; c_ = path([(2.1935, .5055, .757), (2.2390, .4945, .713)], 20) @ E          # c_: o corte; o_: ponta de fora do farol, que não acende
    def luz(V): q = P_(V); u = np.stack([.0056 - dist(q, e_), .0205 - dist(q, o_), .0046 - dist(q, c_)]); k = .0016; return k * np.log(np.exp(np.clip(u / k, -60, 60)).sum(0))
    lz = where(fm, luz); i_, a = split(refine(a, lz, F, 2, .003), lz, F); skin(i_, 'HeadLight', 'HeadLight', -.0026, .003); rc = where(fm, lambda V: dist(P_(V), c_) - .0011); r_, a = split(refine(a, rc, F, 2, .003), rc, F); back(r_, .006, 'Under'); skin(a, 'Gloss', 'Gloss', -.0008, .008)
    # capô
    side_ = [(2.187, .500), (2.142, .520), (2.034, .555), (1.918, .581), (1.80, .607), (1.66, .635), (1.537, .652), (1.41, .6695), (1.26, .686), (1.09, .698)]; L = np.concatenate([[(2.40, .488), (2.215, .490)], sp(side_), [(1.0, .70), (1.0, -.2), (2.40, -.2)]]); a, B, j = cut(B, flat2(L, (0, 1), lambda V: (V[:, 2] > .729) & (V[:, 0] > 1.0))); J.append(j); skin(a, 'Paint_frunk', 'Paint')
    B = refine(B, lambda V: np.where((V[:, 0] > 1.86) & (V[:, 2] < .72), 0., 9.), F, 1, .009)          # malha mais fina e igual em toda a frente de baixo: onde muda de tamanho o reflexo sai aos bocados
    # luzes de baixo: caixa funda com refletores e tampa transparente
    d = (.78, .62, 0); DS = [(2.236, .646, .625), (2.171, .727, .635), (2.071, .815, .644), (1.978, .877, .6505), (1.988, .874, .616), (2.000, .869, .5815), (2.098, .800, .579), (2.186, .714, .5785)]; ds_ = sp(DS, closed=True, corners=(0, 3, 5, 7)); lm = lambda V: (V[:, 0] > 1.9) & (V[:, 2] > .5) & (V[:, 2] < .72); a, B, j = cut(B, area(ds_, d, lm), .0010, 2); J.append(j); skin(a, 'Lens', 'Lens', -.0015, 0); caixa(DS)
    # entrada de ar: a parede da reentrância é preta, da ponta do farol até pouco antes da curva de baixo, e fica debaixo da aba do canto
    def fenda(V): z = V[:, 2]; d2 = cortina2(fs(V), z); e = np.where(z < .398, z - .398, (.0140 + .080 * np.clip(z - .43, 0, .15)) * np.sqrt(np.clip((z - .398) / .024, 0, 1))) + .012 * step(.5800, .5830, z); return np.maximum(np.maximum(-d2, d2 - e), z - .650)
    fd = where(lambda V: (V[:, 0] > 1.85) & (V[:, 1] > .60) & (V[:, 2] > .36) & (V[:, 2] < .68), fenda); B = refine(B, fd, F, 2, .0035)
    ab, B = split(B, where(cm, lambda V: np.maximum(np.maximum(-cortina2(fs(V), V[:, 2]), cortina(fs(V), V[:, 2])), np.maximum(.374 - V[:, 2], V[:, 2] - .666))), F)          # os mesmos pontos da chapa: não se vê onde a aba começa
    a, B, _ = cut(B, fd, 0, 0); skin(weld(a, ab), 'Under', 'Under', -.0045, 0); ABA_ = aba_do_canto(ab)
    # portas
    PF_, PB_, PT_ = xz(K.pf)[1:-1], xz(K.pb_)[1:-1], xz(K.pt)[1:]; xf0 = PF_[-1][0] - .003
    f1 = np.concatenate([[(.84, 1.055)], sp([(.898, 1.0315)] + PF_ + [(xf0, float(ZS(xf0)) - .004)]), [(-.246, .24)], sp([(-.247, float(ZS(-.247)) - .004)] + PB_[::-1] + [(-.317, 1.100)]), [(-.34, 1.16), (.60, 1.12), (.80, 1.07)]])
    f2 = np.concatenate([sp([(-1.281, 1.180)] + PT_ + [(-1.262, .780)]), [(-1.15, .60), (-.990, .40), (-.990, .24), (-.246, .24)], sp([(-.247, float(ZS(-.247)) - .004)] + PB_[::-1] + [(-.317, 1.100)]), [(-.34, 1.16), (-1.24, 1.24)]])
    # plástico preto por baixo das portas
    a, B, _ = cut(B, where(lambda V: (V[:, 0] < 1.05) & (V[:, 0] > -1.05), lambda V: V[:, 2] - ZS(V[:, 0])), .0006, 2); u, a = split(a, lambda V: V[:, 2] - .1745, F); skin(a, 'Cladding', 'Cladding', .003, .010); skin(u, 'Under', 'Under', 0, 0)
    HF = [(.0290, .9430), (.0225, .9525), (-.078, .9580), (-.121, .9610), (-.137, .9740), (-.181, .9750), (-.176, .9640), (-.164, .9520), (-.143, .9470), (.008, .9380), (.022, .9372)]; HT = [(p[0] - 1.0190, p[1] + .0540 + (p[0] * -.012)) for p in HF]      # medidos na vista de lado: barra quase a direito, só a ponta de trás levanta
    for f, n, h_ in ((f1, 'front', HF), (f2, 'rear', HT)):
        a, B, j = cut(B, flat2(f, (0, 2), side)); J.append(j); k, a, j2 = cut(a, flat2(sp(h_, closed=True, corners=tuple(range(11))), (0, 2), side), .001, 2); J.append(j2); skin(k, 'Friso', 'Friso', .0015, .006); skin(a, (f'Paint_{n}L', f'Paint_{n}R'), 'Paint'); DR.append(split(a, lambda V: V[:, 2] - .90, F)[1])
    # câmara do guarda-lamas
    a, B, j = cut(B, flat2(sp([(1.146, .8515), (.989, .8545), (.990, .846), (1.078, .799), (1.097, .7955), (1.110, .801)], closed=True, corners=(0, 1, 3)), (0, 2), side), .001, 2); J.append(j); S.camara(a, S.Lateral(*LATERAL))
    # farolim, calha e reflector
    tm = lambda V: (V[:, 0] < -1.80) & (V[:, 2] > .90) & (V[:, 2] < 1.16); n = len(LAMP); LP = np.concatenate([sp(LAMP[:10]), np.array(LAMP[10:15]), sp(LAMP[15:] + LAMP[:1])[:-1]]); a, B, j = cut(B, area(LP, TD, tm), .0012, 2); J.append(j); back(a, .072, 'Under')          # fundo escuro: sem ele via-se o vermelho por dentro do carro (Diogo, 26/12/2026)
    C0 = np.concatenate([sp(CALHA[:9]), np.array(CALHA[9:14]), sp(CALHA[14:] + CALHA[:1])[:-1]]); boca, a, _ = cut(a, area(C0, TD, tm), 0, 2)
    r_, a, _ = cut(a, area(sp(K.refletor, closed=True, corners=(0, 1, 2, 3)), TD, tm), 0, 1); skin(r_, 'RedLens', 'RedLens', -.0004, .002)
    q = path(K.divisao, 30) @ basis(TD); dv = where(tm, lambda V: dist(V @ basis(TD), q) - .0022); j, a = split(refine(a, dv, F, 2, .005), dv, F); back(j, .008, 'Gap')
    lb = [(-2.215, .690, .985), (-2.262, .530, .985), (-2.268, .512, .985), (-2.270, .520, .972), (-2.264, .540, .9665), (-2.19, .725, .9665), (-2.18, .735, .972)]; l_, a, _ = cut(a, area(sp(lb, closed=True, corners=(0, 2, 5)), TD, tm), 0, 1); skin(l_, 'Clear', 'Clear', -.0006, .002)
    ci = [(-2.148, .700, 1.092), (-2.152, .728, 1.062), (-2.149, .750, 1.015), (-2.142, .764, .963), (-2.182, .730, .985), (-2.186, .716, 1.022), (-2.188, .693, 1.061), (-2.222, .638, 1.0805), (-2.255, .54, 1.083), (-2.255, .54, 1.092), (-2.215, .60, 1.095)]; s_, a, _ = cut(a, area(sp(ci, closed=True, corners=(0, 3, 4, 8, 9)), TD, tm), 0, 1); skin(s_, 'TailLight', 'TailLight', -.0004, .002)
    skin(a, 'Lamp', 'Lamp', 0, .012); calha(boca)
    # juntas: capô/para-choques à frente, mala e para-choques atrás
    _t = np.array(K.farol[7]) + np.linspace(-.12, .12, 2401)[:, None] * np.array([.90, .40, .30]) / np.linalg.norm([.90, .40, .30]); PF_ = _t[int(np.argmax(np.diff(np.sign(F(_t))) != 0))]          # ponta do farol na chapa: a junta nasce mesmo nela, seja qual for a forma
    GU = [tuple(PF_ + (PF_ - [1.772, .872, .8455]) * .06), tuple(PF_), (1.772, .872, .8455), (1.711, .884, .8425), (1.672, .897, .834), (1.628, .915, .8115), (1.585, .930, .785)]; MA = [(-1.6885, .59, 1.3315), (-1.758, .592, 1.301), (-1.836, .596, 1.266), (-1.902, .606, 1.232), (-1.945, .622, 1.206), (-1.998, .657, 1.168), (-2.045, .695, 1.134), (-2.089, .727, 1.102)]
    TJ = [(-2.121, .778, .949), (-2.112, .791, .885), (-2.099, .809, .815), (-2.085, .824, .754), (-2.071, .834, .726), (-2.042, .846, .7095), (-1.96, .866, .700), (-1.888, .883, .693), (-1.78, .91, .686)]; ML = [(-2.247, .617, .956), (-2.280, .612, .843), (-2.301, .604, .764), (-2.319, .599, .700), (-2.322, .593, .664), (-2.327, .590, .608)]
    yq = np.linspace(.518, .606, 9); RQ = project(F, np.c_[XJL(yq), yq, 1.49 - 7. * np.maximum(yq - .53, 0) ** 1.75], 6)          # a mesma linha, na chapa
    for L, d, m in ((GU, (.2, .8, .6), lambda V: (V[:, 0] > 1.55) & (V[:, 0] < 1.87) & (V[:, 1] > .8) & (V[:, 2] > .76)), (MA, (-.4, .5, .8), lambda V: (V[:, 0] < -1.64) & (V[:, 2] > 1.08)), (TJ, (-.6, .8, .1), lambda V: (V[:, 0] < -1.7) & (V[:, 1] > .72) & (V[:, 2] < .97) & (V[:, 2] > .66)), (ML, (-1, .3, .05), lambda V: (V[:, 0] < -2.1) & (V[:, 1] < .70) & (V[:, 2] < .98)), (RQ, (0, .5, .9), lambda V: (np.abs(V[:, 0] + 1.31) < .07) & (V[:, 2] > 1.40))):
        j, B = seam(B, sp(L), d, m); J.append(j)
    # para-choques de trás: canto e moldura pretos, painel recuado, refletores
    bm = lambda V: (V[:, 0] < -1.80) & (V[:, 2] < .68); pr = np.concatenate([sp(PRETO, corners=(3,)), [(-2.408, -.15, .624), (-2.35, -.15, .05), (-1.86, .87, .05)]]); a, B, _ = cut(B, area(pr, TD, bm), .0008, 2)
    de = np.concatenate([sp(DENTRO), [(-2.15, .76, .05), (-2.40, -.15, .05), (-2.430, -.15, .598)]]); p_, a, _ = cut(a, area(de, TD, bm), 0, 2); u, a = split(a, lambda V: np.maximum(nrm(V)[:, 2] + .80, (V[:, 2] - .30) * 20)); skin(a, 'Cladding', 'Cladding', 0, .034); skin(u, 'Under', 'Under', 0, 0)
    for L, m_ in (([(-2.418, .410, .5790), (-2.376, .578, .5735), (-2.366, .598, .5595), (-2.387, .541, .5535), (-2.417, .433, .5590)], 'RedLens'), ([(-2.385, .546, .5515), (-2.363, .602, .5565), (-2.346, .620, .530), (-2.372, .564, .5315)], 'Lamp')): r_, p_, _ = cut(p_, area(sp(L, closed=True, corners=tuple(range(len(L)))), TD, bm), 0, 2); skin(r_, m_, m_, -.020, .006)
    _, p_ = split(p_, lambda V: V[:, 2] - np.where(V[:, 1] < .69, .304, .270), F); skin(p_, 'Plastic', 'Plastic', -.024, 0)
    labio()
    # entrada de ar da frente e lábio preto
    g = np.array([(p[1], p[2]) for p in K.grelha[:9]]); g[0, 0] = 0; gb = [(.583, .3025), (.50, .3045), (.35, .3055), (.18, .3030), (0, .3010)]; G_ = np.concatenate([[(-.1, g[0, 1])], sp(g, corners=(7,))[:-1], sp(gb), [(-.1, .301)]]); boca, B, _ = cut(B, flat2(G_, (1, 2), lambda V: (V[:, 0] > 2.) & (V[:, 2] < .46)), 0, 2)
    a, B, _ = cut(B, where(lambda V: (V[:, 0] > 1.55) & (V[:, 2] < .40), lambda V: V[:, 2] - LB(fs(V))), .0006, 2); u, a = split(a, lambda V: V[:, 2] - Zb(V[:, 0], V[:, 1]) - .009, F); skin(a, 'Cladding', 'Cladding', 0, .012); skin(u, 'Under', 'Under', 0, 0); back(boca, .085, 'Under')
    for z in (.3255, .3405, .3555, .3705, .3855):                                         # lâminas da grelha
        ym = float(np.interp(z, [.306, .339, .369, .402, .414], [.575, .545, .516, .488, .43])) - .012; ys = np.linspace(0, ym, 40); q = np.stack([sfx(ys, np.full(40, .36)), ys, np.full(40, z)], 1); n = nrm(np.stack([q[:, 0], ys, np.full(40, .36)], 1)) * [1, 1, 0]; n /= np.linalg.norm(n, axis=1, keepdims=True); up = np.array([0, 0, 1.])
        grid(np.array([q - n * .075 + up * .0022, q - n * .036 + up * .0022, q - n * .034, q - n * .036 - up * .0022, q - n * .075 - up * .0022]), 'Plastic', 'Plastic', (1, 0, 0))
    for y0 in (0, .16, .33): ys = np.array([y0 - .0015, y0 + .0015]) if y0 else np.array([0, .0015]); grid(np.array([[[float(sfx(y, .36)) - .050, y, z] for y in ys] for z in (.312, .405)]), 'Plastic', 'Plastic', (1, 0, 0))
    paredes(boca, .085)
    # tampa do gancho de reboque: só do lado direito
    yc, zc = -abs(K.gancho[0][1]), K.gancho[0][2]; t = np.linspace(0, 2 * np.pi, 49); A_ = []
    for r in (.0266, .0286): y, z = yc + r * np.cos(t), zc + r * np.sin(t); q = np.stack([sfx(y, z), y, z], 1); A_.append(q + nrm(q) * .0004)
    grid(np.array(A_), 'Gap', 'Gap', (1, 0, 0), (1,))
    u, B = split(B, lambda V: nrm(V)[:, 2] + .80); skin(u, 'Under', 'Under', 0, 0)
    from scipy.spatial import cKDTree
    kd = cKDTree(ABA_.V); nF = S.nrm
    def nA(V, e=4e-4):          # na aba as normais são as da chapa de fora
        N = nF(V, e); m = kd.query(V)[0] < 1e-6
        if m.any(): g = grad(F0, V[m], e); N[m] = g / np.linalg.norm(g, axis=1, keepdims=True)
        return N
    S.nrm = nA; skin(weld(B, ABA_), 'Paint_body', 'Paint', 0, .014); S.nrm = nF          # soldada à chapa: em peças separadas a compressão abria uma linha entre as duas
    for j in J: back(j, .010, 'Gap')
    # forro por dentro (pilares, tejadilho, portas) para não se ver através da chapa
    _, I = split(B, lambda V: V[:, 2] - np.where(V[:, 0] > -1.95, .94, 1.12), F); I, _ = split(I, lambda V: V[:, 0] - 1.06, F); _, I = split(I, lambda V: V[:, 0] + 2.24, F); skin(I, 'x', 'x', 0, 0, ('interior', .022))
    for m in DR + [split(j, lambda V: V[:, 2] - .92, F)[1] for j in J if len(j.F)]: skin(m, 'x', 'x', 0, 0, ('interior', .0215))
    OUT.pop(('x', 'x'), None)
    for A, cx in ((AFi, WB), (ARi, -WB)): forro(A, cx)          # forro das cavas
    return {k: (lambda o: (np.concatenate([p[0] for p in v]), np.concatenate([p[1] + a for p, a in zip(v, o)]), np.concatenate([p[2] for p in v])))(np.cumsum([0] + [len(p[0]) for p in v])) for k, v in OUT.items()}
def aba_do_canto(ab):
    """aba do canto do para-choques: segue a chapa de fora (F0), passa por cima da entrada de ar e acaba na linha da reentrância, com a beira redonda"""
    L = spline(CORT, 40); L = L[(L[:, 1] < .672)]; L = L[:np.argmax(L[:, 1] < .368)]; L = path(L, 150); t = np.gradient(L, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); m = np.stack([t[:, 1], -t[:, 0]], 1); m *= np.sign((m * ([.7, .50] - L)).sum(1))[:, None]; w = ABA(L[:, 1])          # m: para dentro da reentrância
    def chapa(q):
        lo, hi = np.full(len(q), .60), np.full(len(q), 1.35); P = lambda r: np.c_[1.5 + r * np.cos(q[:, 0]), r * np.sin(q[:, 0]), q[:, 1]]
        for _ in range(40): r = (lo + hi) / 2; i = F0(P(r)) < 0; lo = np.where(i, r, lo); hi = np.where(i, hi, r)
        return P(lo)
    def normal(V): g = grad(F0, V); return g / np.linalg.norm(g, axis=1, keepdims=True)
    v = chapa(np.c_[ang(ab.V[:, 0], ab.V[:, 1], 1), ab.V[:, 2]]); v = np.where((np.linalg.norm(v - ab.V, axis=1) < .0003)[:, None], ab.V, v); aba = Mesh(v, ab.F)          # onde as duas chapas coincidem os pontos têm de ser os mesmos, senão não soldam
    p = chapa(L); n = normal(p); V, N = [p], [n]; b = np.gradient(p, axis=0); b = np.cross(b, n); b /= np.linalg.norm(b, axis=1, keepdims=True); b *= np.sign((b * (chapa(L + m * .004) - p)).sum(1))[:, None]          # b: para fora da beira da aba
    for c in (30, 60, 90): c = np.radians(c); V.append(p + (b * np.sin(c) - n * (1 - np.cos(c))) * .0016); N.append(n * np.cos(c) + b * np.sin(c))
    V.append(V[-1] - n * .0035); N.append(b); q = V[-1]; V, N = np.array(V), np.array(N); r, k = V.shape[:2]; i = np.arange(r * k).reshape(r, k); T = np.concatenate([np.stack([i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel()], 1), np.stack([i[:-1, :-1].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel()], 1)])
    V, N = V.reshape(-1, 3), N.reshape(-1, 3); T = T if (fnorm(V, T) * N[T].mean(1)).sum() > 0 else T[:, ::-1]; put('Paint_body', 'Paint', V, T, N)
    grid(np.array([q, q - n * .002 - b * np.maximum(w, .002)[:, None]]), 'Under', 'Under', -n.mean(0))          # por baixo da aba: preto
    return aba
def caixa(DS):
    """interior das luzes de baixo: paredes escuras e três módulos prateados, como se vê pela tampa transparente"""
    at = lambda L, u: path(L, 101)[int(round(u * 100))]; T, Bt = np.array(DS[:4]), np.array([DS[7], DS[6], DS[5]]); T, Bt = project(F, T, 4), project(F, Bt, 4); n = nrm(np.r_[T, Bt]).mean(0); n /= np.linalg.norm(n); us = np.linspace(0, 1, 13)
    up, lo = np.array([at(T, u) for u in us]), np.array([at(Bt, u) for u in us]); dp = np.interp(us, [0, .25, 1], [.012, .034, .040])[:, None]; iu, il = up - n * dp + (lo - up) * .10, lo - n * dp + (up - lo) * .10; o = n
    grid(np.array([up - n * .001, iu]), 'Lamp', 'Lamp', (0, 0, -1)); grid(np.array([lo - n * .001, il]), 'Lamp', 'Lamp', (0, 0, 1)); grid(np.array([iu, il]), 'Lamp', 'Lamp', o); grid(np.array([[up[-1], lo[-1]], [iu[-1], il[-1]]]), 'Lamp', 'Lamp', (.9, -.5, 0)); grid(np.array([[up[0], lo[0]], [iu[0], il[0]]]), 'Lamp', 'Lamp', (.5, .9, 0))
    for a, b in ((.24, .46), (.49, .71), (.74, .95)):
        R = []
        for r, h in ((1, .0015), (.92, .012), (.62, .004), (.30, .0015), (.05, .001)):
            q = []
            for t in np.linspace(0, 2 * np.pi, 25): c, s_ = np.cos(t), np.sin(t); e = .45; u = (a + b) / 2 + (b - a) / 2 * r * np.sign(c) * abs(c) ** e; v = .5 + .5 * .86 * r * np.sign(s_) * abs(s_) ** e; f = lambda A: np.stack([np.interp(u, us, A[:, i]) for i in range(3)]); q.append(f(iu) * (1 - v) + f(il) * v + n * h)
            R.append(q)
        grid(np.array(R), 'Reflector', 'Reflector', o)
def labio():
    """peça de baixo do difusor: lábio fino nos lados que sobe a meio e faz uma chapa em trapézio"""
    y = np.linspace(0, .700, 72); T, Bt = LABT(y), LABB(y); f = np.minimum(1, (.700 - y) / .08)[:, None]; R = []
    for u, o in ((0, -.034), (0, -.004), (.015, .0085), (.05, .0120), (.12, .0070), (.20, .0010), (.50, -.004), (.90, -.012), (1, -.018), (1, -.060)):
        z = T + (Bt - T) * u - (.0025 if o == .0085 else 0); zs = np.maximum(z, .325); q = np.stack([sfx(y, zs, -1), y, zs], 1); n = nrm(q) * [1, 1, 0]; n /= np.linalg.norm(n, axis=1, keepdims=True); q[:, 2] = z; R.append(q + n * (o * f - .024 * (1 - f)))
    grid(np.array(R), 'Cladding', 'Cladding', (-1, 0, .2))
def paredes(M, h, mat='Under'):
    N = nrm(M.V); e = rim(M); e = e[np.abs(M.V[e][:, :, 1]).max(1) > 1e-6]; a, b = M.V[e[:, 0]], M.V[e[:, 1]]; c, d = a - N[e[:, 0]] * h, b - N[e[:, 1]] * h; n = len(e); i = np.arange(n); T = np.concatenate([np.stack([i, i + n, i + 2 * n], 1), np.stack([i, i + 2 * n, i + 3 * n], 1)]); Q = np.concatenate([a, b, d, c]); f = fnorm(Q, T)[:n]; put(mat, mat, Q, T, np.tile(f, (4, 1)))
def calha(boca):
    """concha da traseira: uma peça só, cinzenta e baça. O LED está escondido por cima; o vermelho é luz que cai nela e é o cartão que o pinta
    (scene.js, _tailWash), do teto para baixo, até se perder no cinzento (Diogo, 26/12/2026)"""
    ys = np.r_[np.linspace(0, .56, 29), np.linspace(.58, .712, 12)]; zb = np.interp(ys, [0, .33, .47, .60, .713], [.9895, .9910, .9915, .9905, .9900]); zt = np.interp(ys, [0, .36, .52, .628, .662, .685, .700, .711, .713], [1.0740, 1.0740, 1.0735, 1.0710, 1.0660, 1.0560, 1.0410, 1.0140, .9950])
    U = np.linspace(0, 1, 15); P = []
    for u in U:
        z = zt + (zb - zt) * u; x = sfx(ys, z, -1); q = np.stack([x, ys, z], 1); n = nrm(q) * [1, 1, 0]; n /= np.linalg.norm(n, axis=1, keepdims=True); k = np.minimum(1, (.7135 - ys) / .055) ** .6; P.append(q - n * (DEP(u) * k)[:, None])
    grid(np.array(P), 'Calha', 'Calha', (-1, 0, 0)); z = zt; x = sfx(ys, z, -1); q = np.stack([x, ys, z], 1); n = nrm(q) * [1, 1, 0]; n /= np.linalg.norm(n, axis=1, keepdims=True); grid(np.array([q, q - n * .050 + [0, 0, .002]]), 'Lamp', 'Lamp', (0, 0, -1))          # teto da calha
from scipy.interpolate import PchipInterpolator
DEP = PchipInterpolator([0, .22, .48, .72, 1], [.046, .060, .054, .034, .003])          # recuo da concha, de cima (0) a baixo (1)
if __name__ == '__main__':
    import sys, time; t = time.time(); R = build(); print('chapa', round(time.time() - t, 1), 's'); D = {'names': np.array([f'{m}_{n}' for n, m in R])}
    for (n, m), (V, T, N) in R.items(): D |= {f'{m}_{n}_V': V, f'{m}_{n}_F': T, f'{m}_{n}_N': N}; print(f'{m}/{n}:{len(T)}', end='  ')
    np.savez(sys.argv[1], **D)
