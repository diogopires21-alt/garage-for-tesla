"""Chapa, vidros e luzes do Model 3 (2017–2023): corta a superfície de model3c_body.py pelas linhas de model3c_lines.py. As ferramentas de
corte e as linhas do habitáculo e das portas são as do Model 3 (2024+) nosso (model3_skin.py, model3_lines.py). Desenho de raiz."""
import numpy as np
from surf import *
import model3_skin as S, model3_lines as K0, model3c_lines as KC
from model3c_body import F, Ys, YG, Zr, ZC, edge, basis, ang, NF, VF, AB, PT, CT, OM, AF, AR, flare, LIP, YPIL
S.F, S.flare = F, flare                                                         # as ferramentas passam a trabalhar sobre esta chapa
from model3_skin import weld, where, crease, area, flat2, cut, seam, nrm, fnorm, put, skin, wall, back, OUT

# ---- linhas médias (duas ou três fotografias de carros diferentes)
FAROL = [(2.106, .474, .634), (2.055, .491, .665), (2.006, .523, .693), (1.965, .560, .713), (1.923, .608, .733), (1.856, .657, .762), (1.803, .685, .782), (1.750, .712, .799), (1.692, .748, .812), (1.649, .787, .813), (1.670, .817, .790), (1.694, .826, .775), (1.748, .834, .742), (1.828, .836, .696),
         (1.855, .834, .683), (1.904, .821, .661), (1.957, .791, .645), (2.019, .721, .628), (2.062, .645, .616), (2.085, .580, .613), (2.102, .520, .621)]
LAMINA = [(1.655, .778, .815), (1.667, .786, .807), (1.698, .781, .799), (1.729, .776, .791), (1.759, .771, .782), (1.789, .765, .772), (1.819, .755, .763), (1.845, .738, .757), (1.868, .712, .752), (1.885, .685, .746), (1.898, .658, .741), (1.890, .646, .747), (1.864, .662, .758), (1.836, .673, .770), (1.807, .684, .781), (1.778, .694, .791), (1.750, .707, .800), (1.721, .721, .808), (1.692, .737, .814), (1.668, .757, .817)]           # luz diurna: a lâmina larga de cima, a única que fica sempre acesa
FAIXA_C, FAIXA_B = [(1.905, .790, .690), (1.947, .746, .685), (1.983, .698, .675), (2.010, .644, .667), (2.025, .590, .665), (2.034, .540, .669), (2.047, .502, .669)], [(1.901, .806, .679), (1.945, .768, .671), (1.985, .722, .662), (2.022, .670, .651), (2.046, .620, .646), (2.058, .570, .647), (2.060, .527, .654)]           # refletor prateado de baixo (não acende): beira de cima e de baixo
FAROLIM = [(-1.8488, 0.7799, 0.9421), (-1.9114, 0.7668, 0.9432), (-1.972, 0.752, 0.944), (-2.024, 0.738, 0.944), (-2.073, 0.723, 0.9445), (-2.117, 0.699, 0.945), (-2.154, 0.663, 0.9435), (-2.179, 0.62, 0.9415), (-2.201, 0.575, 0.939), (-2.222, 0.53, 0.9365), (-2.243, 0.482, 0.93), (-2.254, 0.459, 0.9235), (-2.265, 0.438, 0.9125), (-2.276, 0.4225, 0.898), (-2.289, 0.4065, 0.878), (-2.298, 0.3915, 0.856), (-2.3021, 0.377, 0.8324), (-2.2954, 0.4, 0.8312), (-2.286, 0.43, 0.8298), (-2.2741, 0.465, 0.8279), (-2.2613, 0.5, 0.8254), (-2.2526, 0.522, 0.8219), (-2.2451, 0.54, 0.8169), (-2.2372, 0.558, 0.8094), (-2.2291, 0.576, 0.8004), (-2.2195, 0.597, 0.7889), (-2.197, 0.644, 0.79), (-2.175, 0.688, 0.791), (-2.15, 0.735, 0.793), (-2.121, 0.775, 0.792), (-2.103, 0.792, 0.795), (-2.084, 0.804, 0.803), (-2.062, 0.813, 0.815), (-2.039, 0.819, 0.828), (-2.017, 0.821, 0.842), (-1.972, 0.819, 0.871), (-1.932, 0.813, 0.896), (-1.891, 0.8, 0.92)]           # contorno, ajustado a quatro fotografias; por baixo segue a dobra da tampa (LIP)
VERM_T = [(-2.1904, 0.6033, 0.9324), (-2.2052, 0.5729, 0.9308), (-2.2193, 0.5422, 0.9292), (-2.2331, 0.5115, 0.9263), (-2.2466, 0.4809, 0.9214), (-2.2606, 0.4519, 0.911), (-2.2762, 0.4288, 0.8923), (-2.2922, 0.4104, 0.8689), (-2.2984, 0.3921, 0.8412), (-2.293, 0.4102, 0.8409), (-2.2876, 0.4272, 0.8654), (-2.2741, 0.4447, 0.8861), (-2.2596, 0.4667, 0.9007), (-2.2469, 0.4932, 0.9081), (-2.2347, 0.5207, 0.9119), (-2.2223, 0.5484, 0.9144), (-2.2097, 0.5759, 0.9158), (-2.1966, 0.6033, 0.9172)]           # tira vermelha de dentro: a 8 mm do contorno, 16 de largura
from model3_skin import Lateral
CAMARA = [(1.112, .726), (1.087, .7285), (.948, .7325), (.952, .727), (1.058, .678), (1.066, .675), (1.074, .680)]
LATERAL = Lateral(spline(CAMARA, 6, closed=True, corners=(0, 2, 3)), [(1.112, .726), (.948, .7325), (1.066, .675)])          # cunha da câmara: o contorno é o deste carro
MALA = [(-1.608, .615, 1.156), (-1.718, .621, 1.118), (-1.819, .626, 1.081), (-1.906, .630, 1.052), (-1.957, .636, 1.030), (-1.991, .646, 1.008), (-2.012, .665, .982), (-2.040, .695, .961), (-2.067, .726, .9455)]
PCT = [(-2.112, .784, .792), (-2.106, .793, .741), (-2.100, .800, .689), (-2.096, .812, .645), (-2.093, .826, .614), (-2.083, .841, .601), (-2.060, .858, .5945), (-2.0, .890, .588), (-1.916, .913, .580), (-1.80, .925, .571), (-1.70, .93, .564)]
MB = [(-2.221, .594, .788), (-2.223, .588, .751), (-2.227, .574, .708), (-2.235, .558, .668), (-2.248, .540, .642), (-2.265, .515, .629), (-2.291, .454, .622), (-2.322, .368, .620), (-2.355, .20, .619), (-2.366, 0, .619)]
VT = [(-1.0, .566), (-1.1, .5325), (-1.282, .5537)]
def sfx(y, z, s=1):
    """x da superfície para (y, z): s = 1 frente, -1 trás"""
    y, z = np.broadcast_arrays(np.asarray(y, float), np.asarray(z, float)); lo, hi = np.full(y.shape, s * 1.2), np.full(y.shape, s * 2.6)
    for _ in range(40): m = (lo + hi) / 2; ins = F(np.stack([m, y, z], -1).reshape(-1, 3)).reshape(y.shape) < 0; lo = np.where(ins, m, lo); hi = np.where(ins, hi, m)
    return lo
def grid(P, name, mat, flip=False, sides=(1, -1), out=None, fora=None):
    """superfície a partir de uma grelha de pontos (linhas, colunas), com normais suaves; out: para onde fica virada; fora: quadrados a deixar de fora"""
    P = np.asarray(P, float); n, m = P.shape[:2]; i = np.arange(n * m).reshape(n, m); a, b, c, d = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel(); T = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); V = P.reshape(-1, 3)
    if fora is not None: k = ~np.asarray(fora).ravel(); T = T[np.r_[k, k]]
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    if flip if out is None else (f.sum(0) @ np.asarray(out, float)) < 0: T, f = T[:, ::-1], -f
    N = np.zeros_like(V); [np.add.at(N, T[:, k], f) for k in range(3)]; N[np.abs(V[:, 1]) < 1e-6, 1] = 0; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); put(name, mat, V, T, N, sides)
# ---- entrada de ar da frente: buraco na chapa e uma cova por dentro, com a grelha a meio e a fenda escura junto ao canto
ZT, ZB = (lambda y: VF(ang(sfx(y, .333), y, 1))), Line([(0, .2245), (.40, .2255), (.60, .230), (.70, .238), (.743, .244), (.80, .252)], mono=True)
FUNDO = Line([(.2245, 0), (.228, .012), (.234, .027), (.241, .042), (.251, .066), (.262, .066), (.277, .057), (.303, .041), (.322, .018), (.329, .006), (.333, 0)], mono=True)       # profundidade da cova, por altura (vista de lado)
GRY = Line([(.240, .512), (.247, .512), (.262, .498), (.285, .474), (.302, .448), (.309, .425)], mono=True)                                        # ponta da grelha, por altura
def cova():
    """entrada de ar: grelha de pontos na chapa (P), direção para dentro (n) e profundidade (d). Junto ao canto sobe até ao farol de nevoeiro"""
    ua, ub = np.linspace(0, 1, 9), np.linspace(0, 1, 34)[1:]; t = np.r_[np.linspace(0, .88, 25), np.linspace(.90, 1, 14)]; Z = np.zeros((len(ua) + len(ub), len(t))); Y = Z.copy(); D = Z.copy()
    for j, tt in enumerate(t):
        zt = zv = .333; zb = .24
        for _ in range(16): z = np.r_[zt + (zv - zt) * ua, zv + (zb - zv) * ub]; yy = YPIL(z) * tt; yv = yy[len(ua) - 1]; zv = float(ZT(np.array([yv]))[0]); zt = zv + (.3862 - zv) * float(step(.925, .992, tt)); zb = float(ZB(yy[-1]))
        e = .013 * float(step(.90, .992, tt)); Z[:, j], Y[:, j] = z, yy; D[:, j] = np.r_[e * np.minimum(1, ua / .12), e * np.minimum(1, (1 - ub) / .15) + FUNDO(.333 - ub * (.333 - .2245))]
    X = sfx(Y, Z); P = np.stack([X, Y, Z], -1); n = nrm(P.reshape(-1, 3)).reshape(P.shape) * [1, 1, 0]; n /= np.linalg.norm(n, axis=-1, keepdims=True); return P, n, D * (1 - .25 * step(.55, .80, Y)), Z, Y
def build(h=.027):
    M = polygonize(F, (-2.6, -.03, .06), (2.45, 1.02, 1.50), h); M.V = project(F, M.V, 5); _, B = split(M, lambda V: V[:, 1], F); B.V[np.abs(B.V[:, 1]) < 1e-4, 1] = 0
    B = crease(B, edge, lambda V: (V[:, 0] < -1.9) & (V[:, 2] > .9) & (V[:, 1] < .74), 2, .010); B = crease(B, lambda V: V[:, 2] - ZC(V[:, 0]), lambda V: (np.abs(V[:, 0] + .1) < 1.15) & (V[:, 1] > .6), 2, .009)
    fs = lambda V: ang(V[:, 0], V[:, 1], 1); rs = lambda V: ang(V[:, 0], V[:, 1], -1)
    for L in (NF, VF, AB): B = crease(B, lambda V, L=L: V[:, 2] - L(fs(V)), lambda V: (V[:, 0] > 1.80) & (V[:, 2] < .66))
    for L in (PT, CT): B = crease(B, lambda V, L=L: V[:, 2] - L(rs(V)), lambda V: (V[:, 0] < -1.83) & (V[:, 2] < .66))
    B = crease(B, lambda V: V[:, 2] - OM(V[:, 0]), lambda V: (V[:, 0] < 1.02) & (V[:, 0] > -1.2) & (V[:, 1] > .7) & (V[:, 2] > .66) & (V[:, 2] < .87), 1, .014)
    for o in (.0005, -.0075): B = crease(B, lambda V, o=o: V[:, 2] - LIP(V[:, 1]) - o, lambda V: (V[:, 0] < -2.1) & (V[:, 1] < .60) & (np.abs(V[:, 2] - .82) < .06), 2, .009)
    B = crease(B, lambda V: flare(V[:, 0], V[:, 2]) - .054, lambda V: (V[:, 1] > .6) & (V[:, 2] > .12) & (V[:, 2] < .85), 2, .011)
    for q in (lambda V: (V[:, 0] > 1.85) & (V[:, 2] < .66), lambda V: (V[:, 0] < -2.05) & (V[:, 2] > .33) & (V[:, 2] < 1.06)): B = refine(B, where(q, lambda V: 0 * V[:, 0]), F, 1, .016)
    side = lambda V: V[:, 1] > .45; sp = lambda p, **k: spline(p, 6, **k); J = []; DR = []
    for A in (AF, AR): _, B, _ = cut(B, flat2(sp(A), (0, 2), lambda V: V[:, 1] > .5), 0, 2)
    # vidros dos lados, com o friso à volta (cromado até 2020, preto desde 2021)
    top = [(.873, .878), (.770, .960), (.691, 1.020), (.611, 1.071), (.530, 1.117), (.449, 1.156), (.367, 1.192), (.285, 1.223), (.203, 1.253), (.121, 1.279), (.038, 1.299), (-.044, 1.316), (-.210, 1.340), (-.376, 1.349), (-.541, 1.349), (-.707, 1.337), (-.873, 1.316), (-1.040, 1.290), (-1.207, 1.257), (-1.375, 1.218), (-1.544, 1.171), (-1.646, 1.141)]
    bot = [(-1.604, 1.119), (-1.534, 1.086), (-1.443, 1.058), (-1.305, 1.030), (-1.185, 1.010), (-1.018, .991), (-.60, .966), (-.292, .950), (.10, .925), (.45, .902), (.75, .884)]
    DLO = np.concatenate([sp(top)[:-1], sp([top[-1]] + bot + [top[0]])[:-1]]); W, B, j = cut(B, flat2(DLO, (0, 2), side), .0012, 1); J.append(j)
    dw = lambda V: dist(V[:, [0, 2]], DLO, True); LB = sp([top[-1]] + bot + [top[0]]); db = lambda V: dist(V[:, [0, 2]], LB); fw = lambda V: .0115 + .0105 * step(.045, .020, db(V)) * step(.80, .60, V[:, 0]) + .012 * step(-1.50, -1.62, V[:, 0])        # largura do friso: mais alto em baixo e na ponta de trás
    fr_, W, _ = cut(W, lambda V: dw(V) - fw(V), 0, 1); skin(fr_, 'Friso', 'Friso', .0022, .010); skin(fr_, 'Ceu', 'Ceu', -.030, 0)
    bar = lambda a, b, V: a[0] + (b[0] - a[0]) * (V[:, 2] - a[1]) / (b[1] - a[1]); P1, P2, T3 = lambda V: bar((-.248, .95), (-.342, 1.33), V), lambda V: bar((-.364, .95), (-.424, 1.33), V), lambda V: bar((-1.196, 1.02), (-1.228, 1.25), V)
    def pane(lo, hi): return lambda V: np.maximum(fw(V) + .006 - dw(V), np.maximum(lo(V) - V[:, 0] if lo else -9, V[:, 0] - hi(V) if hi else -9))
    rest = W
    for lo, hi in ((lambda V: P1(V) + .004, None), (lambda V: T3(V) + .012, lambda V: P2(V) - .004), (None, lambda V: T3(V) - .012)): a, rest, _ = cut(rest, pane(lo, hi), 0, 1); skin(a, 'Glass', 'Glass', -.0035, 0)
    skin(rest, 'Gloss', 'Gloss', .0004, .0315, ('Ceu', .030))
    # para-brisas, tejadilho e vidro de trás
    pb = np.array(K0.parabrisas); pb[0, 1] = 0; tt = [(-1.282, .5537), (-1.435, .5605), (-1.591, .565), (-1.70, .5665), (-1.80, .562), (-1.860, .555), (-1.919, .541), (-1.972, .507), (-2.024, .432), (-2.059, .33), (-2.083, .20)]
    rail = [tuple(p) for p in pb[6:, :2]] + [(-.42, .588), (-.72, .575), (-1.0, .564)] + tt; cowl = [(1.178 - .285 * y * y, y) for y in (0, .12, .24, .36, .48, .60, .69)] + [tuple(p) for p in pb[5:6, :2]]
    CIMO = np.concatenate([sp(cowl), sp([(.975, .764)] + rail + [(-2.097, 0)]), [(-2.097, -.2), (1.178, -.2)]]); Wt, B, j = cut(B, flat2(CIMO, (0, 1), lambda V: V[:, 2] > .85), .0015, 1); J.append(j)
    dc = lambda V: dist(V[:, :2], CIMO, True); hx = Line([(0, .243), (.151, .242), (.456, .192), (.637, .104)])
    a, r, _ = cut(Wt, lambda V: np.maximum(hx(V[:, 1]) + .055 - V[:, 0], .030 + .045 * step(.95, 1.10, V[:, 0]) - dc(V)), 0, 1); skin(a, 'Glass', 'Glass', -.0005, 0)
    a, r, _ = cut(r, lambda V: np.maximum(np.maximum(V[:, 0] - hx(V[:, 1]) + .012, -.40 - V[:, 0]), .030 - dc(V)), 0, 1); skin(a, 'GlassRoof', 'GlassRoof', 0, 0)
    a, r, _ = cut(r, lambda V: np.maximum(V[:, 0] + .46, .030 + .020 * step(-1.65, -2.0, V[:, 0]) - dc(V)), 0, 1); skin(a, 'GlassRoof', 'GlassRoof', 0, 0); skin(r, 'Gloss', 'Gloss', 0, .0315, ('Ceu', .030))
    # capô: desce até perto do nariz e acaba numa curva larga, com um risco do canto até ao farol
    L = np.concatenate([sp([(2.190, 0), (2.187, .07), (2.173, .17), (2.150, .265), (2.118, .348), (2.078, .413), (2.024, .452), (1.951, .499), (1.856, .556), (1.759, .603), (1.62, .652), (1.444, .688), (1.20, .730), (.981, .772)]), [(.955, .772), (.90, .70), (.90, -.2), (2.190, -.2)]]); a, B, j = cut(B, flat2(L, (0, 1), lambda V: (V[:, 2] > .55) & (V[:, 0] > .9))); J.append(j); skin(a, 'Paint_frunk', 'Paint')
    # faróis: vidro por cima, fundo escuro, três células, a lâmina da luz diurna em cima e o refletor prateado, com dois riscos, em baixo
    d = (.70, .60, .38); fm = lambda V: (V[:, 0] > 1.50) & (V[:, 1] > .35) & (V[:, 2] > .5); hl = np.array(FAROL); a, B, j = cut(B, area(sp(hl, closed=True, corners=(0, 9)), d, fm), .0012, 2); J.append(j); H0 = a
    M = basis(d); hq = sp(hl, closed=True, corners=(0, 9)) @ M; ab = area(sp(LAMINA, closed=True, corners=(0, 10)), d, fm); lf = lambda V: np.maximum(ab(V), where(fm, lambda V: .0055 - dist(V @ M, hq))(V))
    led, r, _ = cut(H0, lf, 0, 2); skin(H0, 'Lens', 'Lens', 0, 0); skin(led, 'HeadLight', 'HeadLight', -.014, .012); skin(r, 'Lamp', 'Lamp', -.040, 0); wall(H0, .042); faixa(); celulas()
    # portas, puxadores e câmara (como no 2024+; puxadores e câmara acompanham o friso)
    fr = [(.873, .882), (.885, .856), (.901, .791), (.905, .711), (.905, .611), (.897, .470), (.889, .370), (.878, .275)]; pB = [(-.289, .956), (-.265, .872), (-.253, .771), (-.245, .630), (-.241, .509), (-.241, .388), (-.246, .264)]
    tr = [(-1.276, 1.030), (-1.313, .985), (-1.345, .936), (-1.293, .860), (-1.172, .695), (-1.050, .541), (-.929, .395), (-.880, .343), (-.828, .307), (-.767, .282), (-.686, .274)]; sill = [(.862, .252), (.60, .2525), (-.246, .264)]
    f1 = np.concatenate([sp(fr), sp(sill), sp(pB[::-1])[1:], [(-.30, 1.02), (.60, 1.0), (.80, .90)]]); f2 = np.concatenate([sp(tr), sp([(-.686, .274), (-.246, .264)])[1:], sp(pB[::-1])[1:], [(-.30, 1.02), (-1.2, 1.06)]])
    HS = [(0, 0), (-.0125, .0130), (-.1339, .0206), (-.1483, .0271), (-.1639, .0353), (-.2094, .0368), (-.2134, .0314), (-.2086, .0206), (-.1896, .0076), (-.1743, .0054), (-.0031, -.0047)]; HH = lambda x, z: [(x + a, z + b) for a, b in HS]
    for f, n, h_ in ((f1, 'front', HH(.0257, .8183)), (f2, 'rear', HH(-.9782, .8497))):
        a, B, j = cut(B, flat2(f, (0, 2), side)); J.append(j); k, a, j2 = cut(a, flat2(sp(h_, closed=True, corners=tuple(range(11))), (0, 2), side), .001, 2); J.append(j2); skin(k, 'Friso', 'Friso', .0015, .006); skin(a, (f'Paint_{n}L', f'Paint_{n}R'), 'Paint'); DR.append(split(a, lambda V: V[:, 2] - .76, F)[1])
    a, B, j = cut(B, flat2(sp(CAMARA, closed=True, corners=(0, 2, 3)), (0, 2), side), .001, 2); J.append(j); S.camara(a, LATERAL, 'Friso')
    # farolins: a ponta escura com o refletor (na esquerda é a porta de carga), a luz vermelha em C e, por dentro, o fundo fumado
    d = (-.70, .70, .10); tm = lambda V: (V[:, 0] < -1.75) & (V[:, 1] > .3) & (V[:, 2] > .7); ar = lambda L, c=(): area(sp(L, closed=True, corners=c), d, tm); a, B, j = cut(B, ar(FAROLIM, (0, 16, 25)), .0012, 2); J.append(j); T0 = a
    gap = [area_line(L, d, tm, w) for L, w in ((KC.divisao, .0022), (KC.divisao2, .0017))]
    for g in gap: k, a, _ = cut(a, g, 0, 3); skin(k, 'Under', 'Under', -.0035, 0)
    rf, a, _ = cut(a, ar(KC.refletor, (0, 1, 3, 4)), 0, 1); skin(rf, 'RedLens', 'RedLens', -.0008, .002)
    ponta, a = split(a, where(tm, lambda V: lado(V, KC.divisao2, d)), F); skin(ponta, 'Lamp', 'Lamp', 0, .008)
    c1, a, _ = cut(a, ar(KC.verm_f, (0, 7, 10, 11, 13, 18)), 0, 2); c2, a, _ = cut(a, ar(VERM_T, (0, 8, 9, 17)), 0, 2)
    for c in (c1, c2): skin(c, 'TailLight', 'TailLight', -.0045, .006, None, 'Fumado')
    miolo = lambda V: np.maximum(np.maximum(V[:, 2] - .912, .842 - V[:, 2] + .012 * step(.55, .40, V[:, 1])), np.maximum(.425 - V[:, 1] + (V[:, 2] - .842) * .55, V[:, 1] - .735 + (V[:, 2] - .85) * .5))
    mi, a, _ = cut(a, where(tm, miolo), 0, 1); skin(a, 'Lamp', 'Lamp', -.004, .0185, None, 'Fumado'); m2 = mi
    f_, m2, _ = cut(m2, lambda V: np.abs(V[:, 2] - .8705 + .010 * (.62 - V[:, 1])) - .0085, 0, 2); skin(f_, 'Fumado', 'Fumado', -.010, .0125)             # uma prateleira escura a meio, só relevo: apagado, o interior é fumado e não tem riscas claras (Diogo, 25/12/2026)
    skin(m2, 'Fumado', 'Fumado', -.020, 0); V0 = split(T0, where(tm, lambda V: lado(V, KC.divisao2, d)), F)[1]; skin(V0, 'Lens', 'Lens', 0, 0); skin(V0, 'Fumado', 'Fumado', -.024, 0)          # vidro, e um fundo inteiro por trás: sem ele via-se luz pelas frinchas
    # juntas da mala e dos para-choques
    for L, d, m in ((MALA, (-.3, .5, .8), lambda V: (V[:, 0] < -1.55) & (V[:, 2] > .93)), ([(-1.600, .616, 1.158), (-1.646, .588, 1.191), (-1.685, .566, 1.205)], (-.2, .5, .8), lambda V: (V[:, 0] < -1.55) & (V[:, 0] > -1.75) & (V[:, 2] > 1.1)), (PCT, (-.6, .8, .1), lambda V: (V[:, 0] < -1.6) & (V[:, 1] > .7) & (V[:, 2] < .81)), ([*MB, (MB[-1][0], -.06, MB[-1][2])], (-1, .3, .05), lambda V: (V[:, 0] < -2.) & (V[:, 1] < .68) & (V[:, 2] < .81)),
                    ([(1.893, .820, .6695), (1.869, .830, .6715), (1.80, .862, .679), (1.735, .890, .679), (1.69, .905, .669), (1.636, .922, .646), (1.600, .932, .628)], (.3, .9, .2), lambda V: (V[:, 0] > 1.5) & (V[:, 1] > .75) & (V[:, 2] > .6)), ([(2.079, .409, .665), (2.075, .45, .658), (2.066, .492, .655)], (.6, .2, .8), lambda V: (V[:, 0] > 1.95) & (V[:, 1] > .39) & (V[:, 1] < .52) & (V[:, 2] > .6))):
        j, B = seam(B, sp(L), d, m); J.append(j)
    ring = np.array([(.462 + .0265 * np.cos(t), .436 + .0265 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 33)]); m = lambda V: (V[:, 0] > 2.05) & (np.abs(V[:, 1] - .462) < .06) & (np.abs(V[:, 2] - .436) < .06); B = refine(B, where(m, lambda V: dist(V[:, 1:], ring)), F, 3, .004); ht, B = split(B, where(m, lambda V: dist(V[:, 1:], ring) - .0013), F)
    # faróis de nevoeiro: abertura escura com vidro
    fg = [(1.93, .849, .437), (1.939, .839, .388), (2.04, .722, .387), (2.088, .650, .386), (2.106, .614, .396), (2.119, .589, .408), (2.128, .570, .421), (2.08, .665, .427), (2.0, .78, .433)]; a, B, j = cut(B, flat2(np.array(sp(fg, closed=True, corners=(0, 1, 6)))[:, 1:], (1, 2), lambda V: (V[:, 0] > 1.85) & (V[:, 2] < .5) & (V[:, 2] > .33)), 0, 3); skin(a, 'Lamp', 'Lamp', -.030, 0); wall(a, .030, 'Lamp'); skin(a, 'Lens', 'Lens', -.004, 0); lamp_nev()
    # entrada de ar
    P, n, dep, Z, Y = cova(); H = np.concatenate([[(-.1, .333)], P[0][:, 1:], P[1:, -1][:, 1:], P[-1][::-1][1:, 1:], [(-.1, .2245)]])
    a, B, j = cut(B, flat2(H, (1, 2), lambda V: (V[:, 0] > 1.8) & (V[:, 2] < .40)), 0, 3)
    C = P - n * dep[..., None]; gr = (Y < GRY(Z)) & (Z < .3085) & (Z > .2475); i0 = np.argmax(gr[:, 0]); i1 = len(gr) - 1 - np.argmax(gr[::-1, 0])
    rec = P - n * np.minimum(dep, 9)[..., None]; k = 31                                                              # a parede do canto é preta: só se vê do outro lado do carro
    g4 = gr[:-1, :-1] & gr[1:, :-1] & gr[:-1, 1:] & gr[1:, 1:]; r2 = np.concatenate([(P[0] - n[0] * .0035 + [0, 0, .0045])[None], rec, (P[-1] - n[-1] * .0035 - [0, 0, .0045])[None]]); grid(r2, 'Paint_body', 'Paint', out=(1, 0, 0), fora=np.pad(g4, ((1, 1), (0, 0))))        # uma fila a mais em cima e em baixo entra por trás da chapa: sem frestas; wallp = np.stack([P[:, -1] - n[:, -1] * .0004, (P[:, -1] + rec[:, -1]) / 2 - n[:, -1] * .002, rec[:, -1] - n[:, -1] * .006], 1); grid(wallp, 'Fenda', 'Fenda', out=(0, -1, 0))
    grelha(rec, n, Y, Z)
    # refletores de trás e difusor
    s, B, j = cut(B, area(sp(KC.refl_pc, closed=True, corners=(0, 6)), (-.8, .55, 0), lambda V: (V[:, 0] < -2.) & (V[:, 1] > .38) & (V[:, 2] < .46)), .0008, 3); J.append(j); skin(s, 'RedLens', 'RedLens', -.003, .004); wall(s, .006, 'Lamp')
    dz = Line([(0, .2975), (.20, .2972), (.36, .2955), (.449, .294), (.54, .2905), (.607, .2865), (.646, .2815), (.673, .272), (.688, .255), (.692, .235), (.70, .205)], mono=True); a, B, _ = cut(B, lambda V: np.where((V[:, 0] < -1.95) & (V[:, 2] < .4) & (V[:, 1] < .70), V[:, 2] - dz(V[:, 1]), 1.), 0, 2); skin(a, 'Plastic', 'Plastic', -.007, .004); wall(a, .010, 'Under')
    # saias
    zl = Line([(-2.4, .205), (-2.114, .222), (-2.013, .206), (-1.842, .186), (-1.83, .172), (-1.03, .160), (1.03, .160), (1.80, .142), (1.96, .141), (2.09, .143), (2.18, .148), (2.3, .15)], mono=True)
    a, B, _ = cut(B, lambda V: V[:, 2] - zl(V[:, 0]), 0, 2); a, _ = split(a, lambda V: np.abs(V[:, 0]) - 1.2, F); u, a = split(a, lambda V: nrm(V)[:, 2] + .72); skin(a, 'Cladding', 'Cladding', -.003, 0); skin(u, 'Under', 'Under', -.003, 0)       # à frente e atrás a chapa vai até ao fim
    j, B = seam(B, [(1.035, .80, .2505), (.862, .9, .2505)], (0, 1, 0), lambda V: side(V) & (np.abs(V[:, 0] - .95) < .12) & (V[:, 2] < .30), .0014); J.append(j)
    skin(B, 'Paint_body', 'Paint', 0, .014)
    for j in J: back(j, .010, 'Gap')
    N = nrm(ht.V); T = ht.F if (fnorm(ht.V, ht.F) * N[ht.F].mean(1)).sum() > 0 else ht.F[:, ::-1]; put('Gap', 'Gap', ht.V - N * .006, T, N, (1,)); put('Paint_body', 'Paint', ht.V, T, N, (-1,))
    # forro por dentro e cavas
    _, I = split(B, lambda V: V[:, 2] - np.where(V[:, 0] > -1.95, .80, .98), F); I, _ = split(I, lambda V: V[:, 0] - 1.0, F); _, I = split(I, lambda V: V[:, 0] + 2.20, F); lo, hi = split(I, lambda V: V[:, 2] - np.interp(V[:, 0], [-2.3, -1.6, -1.2, -.3, .75, .9, 1.0], [1.02, 1.00, .985, .945, .892, .90, .90]), F); skin(lo, 'x', 'x', 0, 0, ('interior', .022)); skin(hi, 'x', 'x', 0, 0, ('Ceu', .022))
    for m in DR + [split(j, lambda V: V[:, 2] - .80, F)[1] for j in J if len(j.F)]: skin(m, 'x', 'x', 0, 0, ('interior', .0215))
    OUT.pop(('x', 'x'), None)
    for A, cx in ((AF, 1.4375), (AR, -1.4375)):
        L = sp(A[1:-1]); L = L + (L - [cx, .334]) * .004; ya = Ys(L[:, 0], L[:, 1]) - .012 - .012 * step(.34, .20, L[:, 1]); yi = .56 if cx > 0 else .665; V = np.concatenate([np.c_[L[:, 0], ya, L[:, 1]], np.c_[L[:, 0], np.full(len(L), yi), L[:, 1]], [[cx, yi, .16]]]); n = len(L); i = np.arange(n - 1); T = np.concatenate([np.stack([i, i + 1, i + n + 1], 1), np.stack([i, i + n + 1, i + n], 1), np.stack([i + n, i + n + 1, np.full(n - 1, 2 * n)], 1)]); put('Under', 'Under', V, T, np.zeros_like(V))
    return {k: (lambda o: (np.concatenate([p[0] for p in v]), np.concatenate([p[1] + a for p, a in zip(v, o)]), np.concatenate([p[2] for p in v])))(np.cumsum([0] + [len(p[0]) for p in v])) for k, v in OUT.items()}
def area_line(L, d, m, w): q = spline(L, 6) @ basis(d); return where(m, lambda V: dist(V @ basis(d), q) - w)
def lado(V, L, d):
    """negativo do lado da frente da linha L (vista na direção d): a ponta do farolim junto à porta de carga"""
    B = basis(d); q = spline(L, 6) @ B; far = np.array([(-1.80, .80, .99), (-1.75, .80, .70)]) @ B; q = np.concatenate([(q[0] + (q[0] - q[1]) * 12)[None], q, (q[-1] + (q[-1] - q[-2]) * 12)[None], far[::-1]]); return np.where(inside(V @ B, q), -1, 1) * dist(V @ B, q, True)
def facet(Q, T, name, up=None):
    Q, T = np.array(Q), np.array(T); f = fnorm(Q, T); s = np.sign((f * (nrm(Q[T[:, 0]]) if up is None else up)).sum(1)); T = np.where(s[:, None] < 0, T[:, ::-1], T); V = Q[T].reshape(-1, 3); f = fnorm(Q, T); put(name, name, V, np.arange(len(V)).reshape(-1, 3), np.repeat(f, 3, 0))
def faixa():
    """refletor prateado ao longo da beira de baixo: três calhas inclinadas, em degraus"""
    a, b = [(lambda q: q[np.linspace(0, len(q) - 1, 49).astype(int)])(spline(L)) for L in (FAIXA_C, FAIXA_B)]; n = lambda t: (lambda P: (P, nrm(P)))(project(F, a * (1 - t) + b * t)); D = lambda t, z: (lambda q: q[0] - q[1] * z)(n(t)); o = nrm(project(F, a[24:25]))[0]
    for k in range(3): u, v = k / 3, (k + 1) / 3; grid(np.stack([D(u, .0245), D((u + v) / 2, .0262), D(v, .0290)]), 'Strip', 'Strip', out=o); grid(np.stack([D(v, .0290), D(v, .0245 if k < 2 else .040)]), 'Lamp', 'Lamp', out=o + [0, 0, .5 if k < 2 else -2])
def celulas():
    """dentro do farol: duas cavidades com arestas e, por fora, a lente redonda dos médios"""
    def at(L, u): L = np.array(L); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; return np.stack([np.interp(u * d[-1], d, L[:, i]) for i in range(3)], -1)
    top = [(2.000, .548, .693), (1.950, .610, .713), (1.915, .680, .722), (1.880, .740, .725), (1.840, .790, .722)]; bot = [(2.030, .545, .676), (2.017, .600, .674), (2.000, .650, .677), (1.970, .710, .684), (1.935, .755, .692), (1.890, .795, .698)]
    for u0, u1 in ((.06, .32), (.35, .62)):
        c = project(F, np.array([at(top, u0), at(top, u1), at(bot, u1), at(bot, u0)])); m = c.mean(0); c = project(F, m + (c - m) * [.94, .94, .88]); n = nrm(c); o = c - n * .015; i = m + (c - m) * [.50, .50, .35] - n * .037; g = nrm(m[None])[0]
        for k in range(4): l = (k + 1) % 4; facet([o[k], o[l], i[l], i[k]], [(0, 1, 2), (0, 2, 3)], 'Strip' if k == 2 else 'Reflector', g)
        facet(list(i), [(0, 1, 2), (0, 2, 3)], 'Reflector', g)
    m = project(F, ((at(top, .80) + at(bot, .80)) / 2)[None])[0]; lampada(m, .0175, .020)
def lampada(c, r, z):
    """lente redonda com aro prateado, à profundidade z"""
    n = nrm(c[None])[0]; a = np.cross([0, 0, 1.], n); a /= np.linalg.norm(a); u = np.cross(n, a); t = np.r_[np.linspace(0, 2 * np.pi, 25)[:-1], 0]
    for R, m in (([(1, .020), (1, .003)], 'Lamp'), ([(1, .003), (1, 0), (.82, .001)], 'Prata'), ([(.82, .004), (.70, -.001), (.45, -.004), (0, -.0055)], 'Reflector')):
        P = np.stack([[c - n * (z + h) + r * q * (np.cos(w) * a + np.sin(w) * u) for w in t] for q, h in R]); grid(P, m, m, out=n)
def lamp_nev():
    """a lâmpada redonda do nevoeiro, na ponta de fora"""
    lampada(np.array([sfx(.800, .412), .800, .412]), .0165, .013)
def grelha(rec, n, Y, Z):
    """grelha ao fundo da entrada de ar: caixa preta com lâminas"""
    zs = np.linspace(.3075, .2470, 12); ts = np.linspace(0, 1, 25); Y2 = np.stack([GRY(z) * ts for z in zs]); Z2 = np.repeat(zs[:, None], 25, 1); X = sfx(Y2, Z2); P = np.stack([X, Y2, Z2], -1); m = nrm(P.reshape(-1, 3)).reshape(P.shape) * [1, 1, 0]; m /= np.linalg.norm(m, axis=-1, keepdims=True)
    zn = np.interp(Z2, [.2245, .333], [.2245, .333]); d = FUNDO(zn)[..., None]; out = P - m * (d - .0030); grid(out, 'Under', 'Under', out=(1, 0, 0))
    for z in (.2525, .2625, .2725, .2825, .2925, .3015):
        y = GRY(z) * ts * .985; X = sfx(y, np.full(25, z)); p = np.stack([X, y, np.full(25, z)], -1); k = nrm(p) * [1, 1, 0]; k /= np.linalg.norm(k, axis=1, keepdims=True); f = FUNDO(np.full(25, z))[:, None]
        rows = [p - k * (f - .0026) + [0, 0, .0022], p - k * (f - .0072) + [0, 0, .0012], p - k * (f - .0072) - [0, 0, .0012], p - k * (f - .0026) - [0, 0, .0022]]; grid(np.stack(rows), 'Cladding', 'Cladding', out=(1, 0, 0))
def cached():
    """o mesmo que build(), mas guarda o resultado enquanto estes ficheiros não mudarem (poupa meio minuto a quem só mexe no interior)"""
    import hashlib, os, pickle, tempfile; d = os.path.dirname(os.path.abspath(__file__)); h = hashlib.md5(b''.join(open(f'{d}/{f}', 'rb').read() for f in ('surf.py', 'model3_body.py', 'model3_lines.py', 'model3_skin.py', 'model3c_body.py', 'model3c_lines.py', 'model3c_skin.py'))).hexdigest(); p = f'{tempfile.gettempdir()}/gft_skin_{h}.pkl'
    if os.path.exists(p): return pickle.load(open(p, 'rb'))
    R = build(); pickle.dump(R, open(p, 'wb')); return R
if __name__ == '__main__':
    import sys, time; t = time.time(); R = build(); print('chapa', round(time.time() - t, 1), 's'); D = {'names': np.array([f'{m}_{n}' for n, m in R])}
    for (n, m), (V, T, N) in R.items(): D |= {f'{m}_{n}_V': V, f'{m}_{n}_F': T, f'{m}_{n}_N': N}; print(f'{m}/{n}:{len(T)}', end='  ')
    np.savez(sys.argv[1], **D)
