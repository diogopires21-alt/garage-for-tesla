"""Chapa, vidros e luzes do Model Y (2020–2024): corta a superfície de modelyc_body.py. Portas, vidros, puxadores e cavas seguem as linhas do
Model Y (2025+) nosso (no carro são as mesmas peças); faróis, farolins, capô, tampa e para-choques vêm de modelyc_lines.py. Desenho de raiz."""
import numpy as np
from surf import *
import model3_skin as S, modely_skin as Y, modely_lines as K, modelyc_lines as KC
from modelyc_body import F, Ys, YG, Zr, edge, ang, NF, VF, AB, PT, LIP, OM, CAM, AF, AR, AFi, ARi, flare, Zb, WB, TR, LABT, LABB
S.F, S.flare, Y.F = F, flare, F                                                 # as ferramentas passam a trabalhar sobre esta chapa
from model3_skin import weld, where, crease, area, flat2, cut, seam, nrm, fnorm, put, skin, wall, back, basis, OUT
from modely_skin import sfx, grid, path, paredes, sp, xz, ZS, HX

LB = Line([(-.02, .2465), (.10, .2470), (.275, .2500), (.42, .2540), (.55, .2555), (.66, .2550), (.86, .2540), (.96, .2540), (1.05, .2555), (1.3, .2555)], mono=True)          # beira de cima do lábio preto da frente (ang, z)
XJL = Line([(0, -1.3936), (.1, -1.3919), (.2, -1.3871), (.3, -1.3793), (.4, -1.3690), (.5, -1.3568), (.53, -1.3505), (.548, -1.3425), (.567, -1.3350), (.585, -1.3275), (.612, -1.3150)], mono=True)               # junta entre o tejadilho e o vidro da mala, por largura: uma linha só, do meio do vidro à moldura das janelas (Diogo, 27/12/2026)
TD = (-1, .7, .02)
FAROL = KC.farol_t[:-1] + KC.farol_b[:0:-1]                                     # contorno: ponta de dentro, beira de cima, ponta de trás, beira de baixo
LAMINA = KC.lamina_b[:-1] + KC.lamina_t[:0:-1]                                  # luz diurna: a lâmina larga de cima, a que fica sempre acesa
FAROLIM = [(-1.885, .788, 1.1022), (-1.93, .771, 1.1030), (-1.977, .7607, 1.1032), (-2.040, .748, 1.1038)] + KC.farolim_d[:-1] + [(-2.3255, .3925, .9905)] + [(-2.300, .468, .9880), (-2.289, .507, .9866), (-2.278, .542, .9840), (-2.272, .560, .9792), (-2.268, .576, .9722), (-2.263, .592, .9625), (-2.2585, .6055, .9533)] + KC.farolim_b[-2:0:-1]
MIOLO = [(-2.180, .690, 1.0675), (-2.170, .714, 1.056), (-2.166, .728, 1.030), (-2.163, .738, .9930), (-2.250, .612, .9925), (-2.312, .447, .9975), (-2.303, .467, 1.030), (-2.289, .485, 1.050), (-2.281, .505, 1.0565), (-2.254, .576, 1.0630), (-2.222, .640, 1.0670)]          # dentro do C de luz
PRETO = [(-1.90, .903, .3440)] + KC.preto_c[:-1] + [(-2.2125, .7225, .3808)] + KC.preto_t[1:10] + [(-2.4375, 0, .5595)]
DENTRO = [(-2.442, 0, .5415), (-2.439, .133, .5405), (-2.429, .264, .537), (-2.411, .399, .5325), (-2.393, .485, .5270), (-2.362, .553, .5150), (-2.325, .610, .4940), (-2.292, .648, .4600), (-2.262, .677, .4160), (-2.222, .702, .3650), (-2.180, .720, .3200)]
def assenta(L):
    """pontos da traseira medidos nas fotografias: ficam com a largura e a altura, e o comprimento passa a ser o da chapa"""
    return [(float(sfx(abs(y), z, -1)), y, z) if y < .74 and x < -2.05 else (x, y, z) for x, y, z in L]
def build(h=.027):
    global PRETO, DENTRO; PRETO, DENTRO = assenta(PRETO), assenta(DENTRO)
    M = polygonize(F, (-2.6, -.03, .06), (2.45, 1.06, 1.72), h); M.V = project(F, M.V, 5); _, B = split(M, lambda V: V[:, 1], F); B.V[np.abs(B.V[:, 1]) < 1e-4, 1] = 0
    fs = lambda V: ang(V[:, 0], V[:, 1], 1); rs = lambda V: ang(V[:, 0], V[:, 1], -1)
    for o in (-.009, 0, .009): B = crease(B, lambda V, o=o: edge(V) - o, lambda V: (V[:, 0] < -2.0) & (V[:, 2] > 1.11) & (V[:, 1] < .74), 2, .009)
    for L, z in ((NF, (.62, .74)), (VF, (.38, .55)), (AB, (.22, .30))): B = crease(B, lambda V, L=L: V[:, 2] - L(fs(V)), lambda V, z=z: (V[:, 0] > 1.80) & (V[:, 2] > z[0]) & (V[:, 2] < z[1]))
    for o in (-.0045, .0045, 0): B = crease(B, lambda V, o=o: V[:, 2] - NF(fs(V)) - o, lambda V: (V[:, 0] > 2.05) & (V[:, 1] < .62) & (V[:, 2] > .64) & (V[:, 2] < .73), 3, .0035)          # a aresta do nariz é viva (6 mm): malha à medida
    B = crease(B, lambda V: V[:, 2] - PT(rs(V)), lambda V: (V[:, 0] < -1.80) & (V[:, 2] < .80) & (V[:, 2] > .55))
    for o in (.0005, -.0075): B = crease(B, lambda V, o=o: V[:, 2] - LIP(V[:, 1]) - o, lambda V: (V[:, 0] < -2.15) & (V[:, 1] < .61) & (np.abs(V[:, 2] - .975) < .05), 2, .009)
    B = crease(B, lambda V: V[:, 2] - OM(V[:, 0]), lambda V: (V[:, 0] < .99) & (V[:, 0] > -1.12) & (V[:, 1] > .7) & (V[:, 2] > .30) & (V[:, 2] < .65), 2, .011)
    B = crease(B, lambda V: V[:, 2] - CAM(V[:, 0]), lambda V: (V[:, 0] < 1.2) & (V[:, 0] > .5) & (V[:, 1] > .7) & (np.abs(V[:, 2] - .86) < .06), 1, .011)
    B = crease(B, lambda V: flare(V[:, 0], V[:, 2]) - .054, lambda V: (V[:, 1] > .6) & (V[:, 2] > .16) & (V[:, 2] < .98), 2, .011)
    for q in (lambda V: (V[:, 0] > 1.80) & (V[:, 2] < .85), lambda V: (V[:, 0] < -1.95) & (V[:, 2] > .28) & (V[:, 2] < 1.28)): B = refine(B, where(q, lambda V: 0 * V[:, 0]), F, 1, .016)
    side = lambda V: V[:, 1] > .50; J = []; DR = []
    # cavas das rodas: a chapa acaba no plástico preto
    for A, Ai in ((AF, AFi), (AR, ARi)):
        W, B, _ = cut(B, flat2(np.concatenate([sp(A), [(A[-1][0], .02), (A[0][0], .02)]]), (0, 2), side), .0006, 2); _, a, _ = cut(W, flat2(np.concatenate([sp(Ai), [(Ai[-1][0], .02), (Ai[0][0], .02)]]), (0, 2), side), 0, 2); skin(a, 'Cladding', 'Cladding', .004, .022)
    # vidros dos lados, com o friso preto à volta (iguais aos do 2025+)
    top = [(.905, 1.031)] + xz(K.dlo_t)[1:-1]; tip = (-1.6885, 1.3315); bot = xz(K.dlo_b)[::-1][1:]; bot = [p for p in bot if p[0] < .50] + [(.60, 1.0475), (.76, 1.0400), (.885, 1.0310)]
    DLO = np.concatenate([sp(top + [tip])[:-1], sp([tip] + bot + [top[0]])[:-1]]); W, B, j = cut(B, flat2(DLO, (0, 2), side), .0012, 1); J.append(j)
    dw = lambda V: dist(V[:, [0, 2]], DLO, True); LBx = sp([tip] + bot + [top[0]]); db = lambda V: dist(V[:, [0, 2]], LBx); fw = lambda V: .0135 + .0085 * step(.045, .020, db(V)) * step(.86, .62, V[:, 0]) + .012 * step(-1.52, -1.66, V[:, 0])
    fr_, W, _ = cut(W, lambda V: dw(V) - fw(V), 0, 1); skin(fr_, 'Friso', 'Friso', .0020, .010); skin(fr_, 'Ceu', 'Ceu', -.030, 0)
    bar = lambda L, V: L[0][0] + (L[1][0] - L[0][0]) * (V[:, 2] - L[0][2]) / (L[1][2] - L[0][2]); P1, P2, T3, VE = [lambda V, L=L: bar(L, V) for L in (K.p1, K.p2, K.p3, [K.vela[0], K.vela[2]])]
    def pane(lo, hi): return lambda V: np.maximum(fw(V) + .006 - dw(V), np.maximum(lo(V) - V[:, 0] if lo else -9, V[:, 0] - hi(V) if hi else -9))
    rest = W
    for lo, hi in ((lambda V: P1(V) + .004, lambda V: VE(V) - .006), (lambda V: T3(V) + .008, lambda V: P2(V) - .004), (None, lambda V: T3(V) - .008)): a, rest, _ = cut(rest, pane(lo, hi), 0, 1); skin(a, 'Glass', 'Glass', -.0035, 0)
    skin(rest, 'Gloss', 'Gloss', .0004, .0315, ('Ceu', .030))
    # vidros de cima
    rail = [(1.012, .702), (.93, .697), (.80, .686), (.69, .668), (.51, .652), (.33, .628), (.187, .611), (-.10, .587), (-.40, .562), (-.633, .544), (-.889, .533), (-1.138, .530), (-1.342, .529), (-1.52, .532), (-1.69, .533), (-1.82, .528), (-1.91, .5165), (-1.98, .502), (-2.040, .483), (-2.085, .460), (-2.120, .430), (-2.147, .391), (-2.171, .337), (-2.192, .269), (-2.208, .19), (-2.219, .10)]
    cowl = [(1.215, 0), (1.213, .12), (1.207, .24), (1.196, .36), (1.177, .48), (1.144, .60), (1.108, .67)]; CIMO = np.concatenate([sp(cowl), sp([(1.085, .698)] + rail + [(-2.223, 0)]), [(-2.223, -.2), (1.215, -.2)]]); Wt, B, j = cut(B, flat2(CIMO, (0, 1), lambda V: V[:, 2] > 1.0), .0015, 1); J.append(j)
    dc = lambda V: dist(V[:, :2], CIMO, True); XJ = lambda V: XJL(np.abs(V[:, 1]))
    a, r, _ = cut(Wt, lambda V: np.maximum(HX(V[:, 1]) + .060 - V[:, 0], .034 + .050 * step(1.02, 1.17, V[:, 0]) - dc(V)), 0, 1); skin(a, 'Glass', 'Glass', -.0005, 0)
    j, r = split(refine(r, where(lambda V: np.abs(V[:, 0] - .21) < .06, lambda V: V[:, 0] - HX(V[:, 1])), F, 2, .006), where(lambda V: np.abs(V[:, 0] - .21) < .06, lambda V: np.abs(V[:, 0] - HX(V[:, 1])) - .0022), F); skin(j, 'Fumado', 'Fumado', .0022, 0)
    a, r, _ = cut(r, lambda V: np.maximum(np.maximum(V[:, 0] - HX(V[:, 1]) + .014, XJ(V) + .012 - V[:, 0]), .030 - dc(V)), 0, 1); skin(a, 'GlassRoof', 'GlassRoof', 0, 0)
    jm = lambda V: np.abs(V[:, 0] + 1.39) < .10; j, r = split(refine(r, where(jm, lambda V: V[:, 0] - XJ(V)), F, 2, .006), where(jm, lambda V: np.abs(V[:, 0] - XJ(V)) - .0022), F); skin(j, 'Fumado', 'Fumado', .0022, 0)
    a, r, _ = cut(r, lambda V: np.maximum(V[:, 0] - XJ(V) + .012, .030 + .022 * step(-1.9, -2.15, V[:, 0]) - dc(V)), 0, 1); skin(a, 'GlassRoof', 'GlassRoof', 0, 0)
    skin(r, 'Gloss', 'Gloss', 0, .0315, ('Ceu', .030))
    # capô: acaba numa curva larga perto do nariz, com um risco do canto até ao farol
    CP = [(2.2530, 0), (2.2527, .060), (2.2510, .110), (2.2465, .165), (2.2385, .215), (2.2295, .255), (2.2195, .290), (2.2080, .325), (2.1935, .358), (2.1780, .385), (2.1605, .410), (2.1410, .433), (2.1080, .458), (2.0660, .488), (2.006, .526), (1.915, .566), (1.80, .605), (1.66, .6355), (1.537, .652), (1.41, .6695), (1.26, .686), (1.09, .698)]
    L = np.concatenate([sp(CP), [(1.0, .70), (1.0, -.2), (2.2530, -.2)]]); a, B, j = cut(B, flat2(L, (0, 1), lambda V: (V[:, 2] > .73) & (V[:, 0] > 1.0))); J.append(j); skin(a, 'Paint_frunk', 'Paint')
    # faróis: vidro por cima, fundo escuro, células, a lâmina da luz diurna em cima e o refletor prateado com riscos em baixo
    d = (.72, .58, .38); fm = lambda V: (V[:, 0] > 1.60) & (V[:, 1] > .40) & (V[:, 2] > .6); hq_ = sp(FAROL, closed=True, corners=(0, 12)); a, B, j = cut(B, area(hq_, d, fm), .0012, 2); J.append(j); H0 = a
    E = basis(d); hq = hq_ @ E; ab = area(sp(LAMINA, closed=True, corners=(0, 12)), d, fm); lf = lambda V: np.maximum(ab(V), where(fm, lambda V: .0060 - dist(V @ E, hq))(V))
    led, r, _ = cut(H0, lf, 0, 2); skin(H0, 'Lens', 'Lens', 0, 0); skin(led, 'HeadLight', 'HeadLight', -.014, .012); skin(r, 'Lamp', 'Lamp', -.040, 0); wall(H0, .042); faixa(); celulas()
    # portas e puxadores
    PF_, PB_, PT_ = xz(K.pf)[1:-1], xz(K.pb_)[1:-1], xz(K.pt)[1:]; xf0 = PF_[-1][0] - .003
    f1 = np.concatenate([[(.84, 1.055)], sp([(.898, 1.0315)] + PF_ + [(xf0, float(ZS(xf0)) - .004)]), [(-.246, .24)], sp([(-.247, float(ZS(-.247)) - .004)] + PB_[::-1] + [(-.317, 1.100)]), [(-.34, 1.16), (.60, 1.12), (.80, 1.07)]])
    f2 = np.concatenate([sp([(-1.281, 1.180)] + PT_ + [(-1.262, .780)]), [(-1.15, .60), (-.990, .40), (-.990, .24), (-.246, .24)], sp([(-.247, float(ZS(-.247)) - .004)] + PB_[::-1] + [(-.317, 1.100)]), [(-.34, 1.16), (-1.24, 1.24)]])
    a, B, _ = cut(B, where(lambda V: (V[:, 0] < 1.05) & (V[:, 0] > -1.05), lambda V: V[:, 2] - ZS(V[:, 0])), .0006, 2); u, a = split(a, lambda V: V[:, 2] - .1745, F); skin(a, 'Cladding', 'Cladding', .003, .010); skin(u, 'Under', 'Under', 0, 0)
    HF = [(.0290, .9430), (.0225, .9525), (-.078, .9580), (-.121, .9610), (-.137, .9740), (-.181, .9750), (-.176, .9640), (-.164, .9520), (-.143, .9470), (.008, .9380), (.022, .9372)]; HT = [(p[0] - 1.0190, p[1] + .0540 + (p[0] * -.012)) for p in HF]
    for f, n, h_ in ((f1, 'front', HF), (f2, 'rear', HT)):
        a, B, j = cut(B, flat2(f, (0, 2), side)); J.append(j); k, a, j2 = cut(a, flat2(sp(h_, closed=True, corners=tuple(range(11))), (0, 2), side), .001, 2); J.append(j2); skin(k, 'Friso', 'Friso', .0015, .006); skin(a, (f'Paint_{n}L', f'Paint_{n}R'), 'Paint'); DR.append(split(a, lambda V: V[:, 2] - .90, F)[1])
    a, B, j = cut(B, flat2(sp([(1.146, .8515), (.989, .8545), (.990, .846), (1.078, .799), (1.097, .7955), (1.110, .801)], closed=True, corners=(0, 1, 3)), (0, 2), side), .001, 2); J.append(j); k, a, _ = cut(a, flat2([(1.122, .8435), (1.030, .8455), (1.086, .8080), (1.098, .8065)], (0, 2), side), 0, 2); skin(a, 'Friso', 'Friso', .0025, .012); skin(k, 'Gloss', 'Gloss', -.004, .004)          # câmara do guarda-lamas
    farolins(B, J, tm := lambda V: (V[:, 0] < -1.80) & (V[:, 1] > .3) & (V[:, 2] > .90) & (V[:, 2] < 1.16)); B = farolins.B
    B = refine(B, lambda V: np.where((V[:, 0] < -1.74) & (V[:, 2] > .30) & (V[:, 2] < 1.0), 0., 9.), F, 1, .008)          # malha mais fina no vinco de trás: o reflexo saía aos bocados
    # juntas
    GU = KC.guarda; MA = [(-1.6885, .59, 1.3315), (-1.758, .592, 1.301), (-1.836, .596, 1.266), (-1.902, .606, 1.232), (-1.945, .622, 1.206), (-1.998, .657, 1.168), (-2.045, .695, 1.134), (-2.089, .727, 1.104)]
    TJ = [(-2.1285, .7757, .952), (-2.1245, .783, .912), (-2.118, .7912, .870), (-2.110, .8009, .828), (-2.101, .813, .787), (-2.0915, .826, .750), (-2.073, .840, .7255), (-2.043, .852, .7115), (-1.96, .872, .7015), (-1.888, .893, .694), (-1.78, .922, .686)]; ML = [(-2.259, .605, .953), (-2.264, .602, .923), (-2.268, .5925, .876), (-2.280, .586, .829), (-2.297, .577, .782), (-2.320, .5665, .738), (-2.345, .552, .698), (-2.367, .526, .665), (-2.384, .486, .647), (-2.400, .420, .6400), (-2.413, .335, .6380), (-2.425, .24, .6370), (-2.434, .12, .6365), (-2.4375, 0, .6365)]
    yq = np.linspace(.518, .606, 9); RQ = project(F, np.c_[XJL(yq), yq, 1.49 - 7. * np.maximum(yq - .53, 0) ** 1.75], 6)
    for L, d, m in ((GU, (.2, .8, .6), lambda V: (V[:, 0] > 1.62) & (V[:, 0] < 1.95) & (V[:, 1] > .8) & (V[:, 2] > .72)), ([(2.138, .4365, .787)] + KC.risco[1:], (.6, .2, .8), lambda V: (V[:, 0] > 2.0) & (V[:, 1] > .41) & (V[:, 1] < .53) & (V[:, 2] > .72)), (MA, (-.4, .5, .8), lambda V: (V[:, 0] < -1.64) & (V[:, 2] > 1.08)), (TJ, (-.6, .8, .1), lambda V: (V[:, 0] < -1.7) & (V[:, 1] > .72) & (V[:, 2] < .97) & (V[:, 2] > .66)), (ML, (-1, .3, .05), lambda V: (V[:, 0] < -2.1) & (V[:, 1] < .70) & (V[:, 2] < .98) & (V[:, 2] > .60)), (RQ, (0, .5, .9), lambda V: (np.abs(V[:, 0] + 1.33) < .06) & (V[:, 2] > 1.40) & (V[:, 1] > .50))):
        j, B = seam(B, sp(assenta(L) if L is ML else L), d, m); J.append(j)
    # para-choques de trás: canto e moldura pretos, painel recuado, refletores, lábio
    bm = lambda V: (V[:, 0] < -1.80) & (V[:, 2] < .60); n = len(KC.preto_c); pr = np.concatenate([sp(PRETO, corners=(n,)), [(-2.4375, -.15, .5595), (-2.35, -.15, .03), (-1.88, .87, .03)]]); a, B, _ = cut(B, area(pr, TD, bm), .0008, 2); back(a, .050, 'Under')
    de = np.concatenate([sp(DENTRO), [(-2.13, .76, .03), (-2.40, -.15, .03), (-2.442, -.15, .5415)]]); p_, a, _ = cut(a, area(de, TD, bm), 0, 2); u, a = split(a, lambda V: V[:, 2] - Zb(V[:, 0], V[:, 1]) - .010, F); skin(a, 'Plastic', 'Plastic', 0, .020); skin(u, 'Under', 'Under', 0, 0)
    r_, p_, _ = cut(p_, area(sp(assenta([(-2.327, .604, .4975), (-2.342, .584, .5075), (-2.363, .552, .5140), (-2.402, .440, .5275), (-2.4205, .327, .5350), (-2.417, .352, .5160), (-2.402, .456, .5070), (-2.362, .548, .5005)]), closed=True, corners=(0, 4, 5)), TD, bm), 0, 2); skin(r_, 'RedLens', 'RedLens', -.0085, .006)
    u, p_ = split(p_, lambda V: V[:, 2] - LABB(V[:, 1]) - .014, F); skin(u, 'Under', 'Under', -.010, 0); skin(p_, 'Plastic', 'Plastic', -.0125, 0); labio()
    # nevoeiros: cova no canto do para-choques, com a faixa encaixada por cima e a fenda da entrada de ar junto à parede do canto
    B = refine(B, lambda V: np.where((V[:, 0] > 1.86) & (V[:, 2] < .62), 0., 9.), F, 1, .009)          # malha mais fina e igual em toda a frente de baixo: onde muda de tamanho o reflexo sai aos bocados
    B, nv = nevoeiros(B)
    # entrada de ar da frente e lábio preto
    G_ = np.concatenate([[(-.1, .4025)], sp([(0, .4025), (.18, .4022), (.285, .4012), (.36, .3992), (.415, .3955), (.460, .3865), (.488, .3740), (.508, .3570), (.526, .3270), (.545, .2905)]), sp([(.545, .2905), (.488, .2895), (.40, .2920), (.28, .2945), (.14, .2968), (0, .2985)])[1:], [(-.1, .2985)]]); boca, B, _ = cut(B, flat2(G_, (1, 2), lambda V: (V[:, 0] > 2.) & (V[:, 2] < .45)), 0, 2)
    a, B, _ = cut(B, where(lambda V: (V[:, 0] > 1.55) & (V[:, 2] < .40), lambda V: V[:, 2] - LB(fs(V))), .0006, 2); u, a = split(a, lambda V: V[:, 2] - Zb(V[:, 0], V[:, 1]) - .009, F); skin(a, 'Plastic', 'Plastic', 0, .012); skin(u, 'Under', 'Under', 0, 0); fundo(boca, .085)
    for z in (.3085, .3235, .3385, .3535, .3685, .3835):                                  # lâminas da grelha
        ym = float(np.interp(z, [.290, .327, .357, .374, .390], [.545, .526, .508, .488, .445])) - .012; ys = np.linspace(0, ym, 40); q = np.stack([sfx(ys, np.full(40, .345)), ys, np.full(40, z)], 1); n = nrm(np.stack([q[:, 0], ys, np.full(40, .345)], 1)) * [1, 1, 0]; n /= np.linalg.norm(n, axis=1, keepdims=True); up = np.array([0, 0, 1.])
        grid(np.array([q - n * .075 + up * .0022, q - n * .038 + up * .0022, q - n * .036, q - n * .038 - up * .0022, q - n * .075 - up * .0022]), 'Plastic', 'Plastic', (1, 0, 0))
    for y0 in (0, .105, .21, .315): ys = np.array([y0 - .0015, y0 + .0015]) if y0 else np.array([0, .0015]); grid(np.array([[[float(sfx(y, .345)) - .050, y, z] for y in ys] for z in (.300, .398)]), 'Plastic', 'Plastic', (1, 0, 0))
    t = np.linspace(0, 2 * np.pi, 49); A_ = []                                              # tampa do gancho de reboque: do lado esquerdo do carro
    for r in (.0268, .0286): y, z = .472 + r * np.cos(t), .5225 + r * np.sin(t); q = np.stack([sfx(y, z), y, z], 1); A_.append(q + nrm(q) * .0004)
    grid(np.array(A_), 'Fumado', 'Fumado', (1, 0, 0), (1,))
    u, B = split(B, lambda V: np.maximum(nrm(V)[:, 2] + .80, (V[:, 2] - .34) * 20)); skin(u, 'Under', 'Under', 0, 0); rim_ = S.rim; S.rim = lambda M: (lambda e: e[~((lambda q: (nv(q) < .0025))((M.V[e[:, 0]] + M.V[e[:, 1]]) / 2))])(rim_(M)); skin(B, 'Paint_body', 'Paint', 0, .014); S.rim = rim_          # sem aba à volta da cova dos nevoeiros: a parede e o fundo já a fecham
    for j in J: back(j, .010, 'Gap')
    # forro por dentro: escuro nas portas, claro nos pilares e no tejadilho
    _, I = split(B, lambda V: V[:, 2] - np.where(V[:, 0] > -1.95, .94, 1.12), F); I, _ = split(I, lambda V: V[:, 0] - 1.06, F); _, I = split(I, lambda V: V[:, 0] + 2.24, F); lo, hi = split(I, lambda V: V[:, 2] - np.interp(V[:, 0], [-2.3, -1.7, -1.3, -.3, .6, .9, 1.06], [1.20, 1.19, 1.165, 1.095, 1.045, 1.03, 1.03]), F); skin(lo, 'x', 'x', 0, 0, ('interior', .022)); skin(hi, 'x', 'x', 0, 0, ('Ceu', .022))
    for m in DR + [split(j, lambda V: V[:, 2] - .92, F)[1] for j in J if len(j.F)]: skin(m, 'x', 'x', 0, 0, ('interior', .0215))
    OUT.pop(('x', 'x'), None)
    for A, cx in ((AFi, WB), (ARi, -WB)):
        L = sp(A); L = L[L[:, 1] > np.where(L[:, 0] < -1.6, .245, np.where(L[:, 0] < 0, .180, .172))]; L = L + (L - [cx, TR]) * .004; ya = Ys(L[:, 0], L[:, 1]) - .012; yi = .60 if cx > 0 else .672; V = np.concatenate([np.c_[L[:, 0], ya, L[:, 1]], np.c_[L[:, 0], np.full(len(L), yi), L[:, 1]], [[cx, yi, .16]]]); n = len(L); i = np.arange(n - 1); T = np.concatenate([np.stack([i, i + 1, i + n + 1], 1), np.stack([i, i + n + 1, i + n], 1), np.stack([i + n, i + n + 1, np.full(n - 1, 2 * n)], 1)]); put('Under', 'Under', V, T, np.zeros_like(V))
    return {k: (lambda o: (np.concatenate([p[0] for p in v]), np.concatenate([p[1] + a for p, a in zip(v, o)]), np.concatenate([p[2] for p in v])))(np.cumsum([0] + [len(p[0]) for p in v])) for k, v in OUT.items()}
def area_line(L, d, m, w): q = spline(L, 6) @ basis(d); return where(m, lambda V: dist(V @ basis(d), q) - w)
def lado(V, L, d, far):
    """negativo do lado da frente da linha L (vista na direção d)"""
    B = basis(d); q = spline(L, 6) @ B; f = np.array(far) @ B; q = np.concatenate([(q[0] + (q[0] - q[1]) * 12)[None], q, (q[-1] + (q[-1] - q[-2]) * 12)[None], f[::-1]]); return np.where(inside(V @ B, q), -1, 1) * dist(V @ B, q, True)
def farolins(B, J, tm):
    """farolins em duas peças: a da chapa (com a ponta escura, que na esquerda é a porta de carga) e a da tampa da mala; a luz é um C vermelho"""
    d = TD; ar = lambda L, c=(): area(sp(L, closed=True, corners=c), d, tm); n = len(FAROLIM); ib = n - len(KC.farolim_b[-2:0:-1]) - 1; it = 4 + len(KC.farolim_d) - 1
    a, B, j = cut(B, ar(FAROLIM, (0, it, ib)), .0012, 2); J.append(j); T0 = a
    for L, w in ((KC.divisao, .0016), (KC.divisao2, .0036)): k, a, _ = cut(a, area_line(L, d, tm, w), 0, 3); skin(k, 'Under', 'Under', -.0035, 0)
    rf, a, _ = cut(a, ar(KC.refletor, (0, 1, 2, 3)), 0, 1); skin(rf, 'RedLens', 'RedLens', -.0008, .002)
    ld = where(tm, lambda V: lado(V, KC.divisao, d, [(-1.80, .80, 1.16), (-1.80, .80, .93)])); ponta, a = split(a, ld, F); skin(ponta, 'Lamp', 'Lamp', 0, .008)
    c1, a, _ = cut(a, ar(KC.verm_f, (0, 6, 7, 13, 14, 15)), 0, 2); c2, a, _ = cut(a, ar(KC.verm_t, (0, 6, 7, 12)), 0, 2)
    for c in (c1, c2): skin(c, 'TailLight', 'TailLight', -.0045, .006, None, 'Fumado')
    mi, a, _ = cut(a, ar(MIOLO, (0, 3, 4, 5)), 0, 1); skin(a, 'Lamp', 'Lamp', -.004, .0185, None, 'Fumado')
    for z0, w, o in ((1.0345, .0055, -.009), (1.0125, .0050, -.0105)): f_, mi, _ = cut(mi, lambda V: np.abs(V[:, 2] - z0 - .000 * V[:, 1]) - w, 0, 2); skin(f_, 'Fumado', 'Fumado', o, .012)          # duas prateleiras fumadas, só relevo
    skin(mi, 'Fumado', 'Fumado', -.020, 0); V0 = split(T0, ld, F)[1]; skin(V0, 'Lens', 'Lens', 0, 0); skin(V0, 'Fumado', 'Fumado', -.024, 0); back(T0, .072, 'Under'); farolins.B = B
def fundo(M, h):
    """fundo e paredes de uma abertura, para dentro na horizontal (seguindo a normal, o fundo furava o lábio por baixo)"""
    N = nrm(M.V) * [1, 1, 0]; N /= np.linalg.norm(N, axis=1, keepdims=True); T = M.F if (fnorm(M.V, M.F) * N[M.F].mean(1)).sum() > 0 else M.F[:, ::-1]; put('Under', 'Under', M.V - N * h, T, N)
    e = rim(M); e = e[np.abs(M.V[e][:, :, 1]).max(1) > 1e-6]; a, b = M.V[e[:, 0]], M.V[e[:, 1]]; c, d = a - N[e[:, 0]] * h, b - N[e[:, 1]] * h; n = len(e); i = np.arange(n); T = np.concatenate([np.stack([i, i + n, i + 2 * n], 1), np.stack([i, i + 2 * n, i + 3 * n], 1)]); Q = np.concatenate([a, b, d, c]); f = fnorm(Q, T)[:n]; put('Under', 'Under', Q, T, np.tile(f, (4, 1)))
# ---- cova dos nevoeiros (oito fotografias de perto; profundidades de duas delas cruzadas): por altura, a beira do canto (C) e a ponta de fora do
# fundo (E). Entre as duas há uma parede pintada até meio e, daí para dentro, a fenda escura por onde entra o ar (Diogo, 27/12/2026)
CANTO = np.array([(.4820, 2.0060, .8520), (.4700, 2.0080, .8516), (.4600, 2.0110, .8511), (.4500, 2.0140, .8517), (.4400, 2.0165, .8523), (.4300, 2.0190, .8518), (.4200, 2.0220, .8501), (.4100, 2.0250, .8480), (.4000, 2.0270, .8453), (.3900, 2.0290, .8420), (.3750, 2.0330, .8360), (.3600, 2.0400, .8270), (.3500, 2.0470, .8165), (.3430, 2.0540, .8070), (.3380, 2.0600, .7985), (.3335, 2.0670, .7900)])
FUNDO_Y = Line([(.3335, .7900), (.3380, .7903), (.3430, .7912), (.3500, .7932), (.3600, .7972), (.3750, .8050), (.3900, .8110), (.4100, .8175), (.4300, .8215), (.4500, .8260), (.4700, .8300), (.4840, .8320)], mono=True); FUNDO_X = Line([(.3335, 2.0670), (.3380, 2.0420), (.3430, 2.0315), (.3500, 2.0240), (.3600, 2.0145), (.3750, 2.0050), (.3900, 2.0000), (.4100, 1.9945), (.4300, 1.9890), (.4500, 1.9870), (.4840, 1.9850)], mono=True)
CRISTA = Line([(.550, .2915), (.562, .2920), (.583, .2935), (.619, .2970), (.655, .3010), (.688, .3060), (.721, .3125), (.752, .3205), (.775, .3280), (.790, .3335), (.80, .3390)], mono=True)          # beira de baixo da cova: a aresta de cima do lábio, por largura
_ft = np.array(KC.fog_t); _fp = np.polyfit(_ft[:, 1], _ft[:, 2], 3); CIMA = lambda y: np.polyval(_fp, y) - .0020; BAIXO = Line([(.590, .4575), (.600, .4530), (.613, .4490), (.636, .4430), (.659, .4385), (.681, .4355), (.704, .4335), (.747, .4322), (.804, .4322), (.856, .4345)], mono=True)          # faixa: beiras de cima e de baixo
PAREDE = Line([(.3335, .47), (.3900, .47), (.4100, .45), (.4340, .38), (.4580, .22), (.4840, .06)], mono=True)          # quanto da parede do canto é pintado, por altura; daí para dentro é a faixa (em cima) e a fenda (em baixo), numa só linha (Diogo, 27/12/2026)
_ct = spline(CANTO[:, [0, 2]], 5)
def canto_nev(z): y = np.interp(z, _ct[::-1, 0], _ct[::-1, 1]); return np.stack([sfx(y, z), y, z], -1)
def fim_nev(z): c = canto_nev(z); e = np.stack([FUNDO_X(z), FUNDO_Y(z), z], -1); return c + (e - c) * PAREDE(z)[..., None]
def vidro_nev(t, s, d=0.):
    """vidro da faixa: t de dentro (0) para fora (1), s de cima (0) para baixo (1), d para trás do vidro. Quase à face do lado de dentro; para fora afunda até acabar na parede do canto"""
    t, s = np.broadcast_arrays(np.asarray(t, float), np.asarray(s, float)); y = .5905 + .2610 * t; z = CIMA(y) + (BAIXO(y) - CIMA(y)) * s; h = lambda y, z: (lambda p: (lambda n: (p, n / np.linalg.norm(n, axis=-1, keepdims=True)))(nrm(p.reshape(-1, 3)).reshape(p.shape) * [1, 1, 0]))(np.stack([sfx(y, z), y, z], -1))
    p, n = h(y, z); q, m = h(np.full_like(z, .8515), z); b = (np.clip((t - .30) / .70, 0, 1) ** 2)[..., None]; return p - n * .0045 + (fim_nev(z) - q + m * .0045) * b - n * np.asarray(d)[..., None]
def nevoeiros(B):
    d = (.72, .69, 0); m = lambda V: (V[:, 0] > 1.9) & (V[:, 2] < .52) & (V[:, 2] > .26) & (V[:, 1] > .5); yc = np.linspace(.562, .790, 40); on = lambda y, z: np.stack([sfx(y, z), y, z], -1)
    ct = on(*(lambda q: (q[:, 1], q[:, 0]))(spline(CANTO[:, [0, 2]], 5))); yt = np.linspace(.8515, .5905, 48); top = on(yt, CIMA(yt)); cr = on(yc, CRISTA(yc)); yi = np.linspace(.5905, .562, 9); zi = np.linspace(CIMA(.5905), CRISTA(.562), 9); inn = on(yi, zi)
    H = np.concatenate([top, inn[1:-1], cr, ct[::-1][1:-1]]); near = lambda q: where(m, lambda V: dist(V @ basis(d), q @ basis(d))); B = refine(B, near(np.concatenate([cr, ct[::-1]])), F, 3, .006); a, B, _ = cut(B, area(H, d, m), 0, 3)
    # a faixa: vidro com borracha preta à volta, e a caixa dela para trás
    N = lambda P: (lambda n: n / np.linalg.norm(n, axis=1, keepdims=True))(nrm(P) * [1, 1, 0]); t = np.r_[np.linspace(0, .97, 50), .984, 1.]; hh = np.maximum(CIMA(.5905 + .2610 * t) - BAIXO(.5905 + .2610 * t), 1e-5); g = np.minimum(.0026 / hh, .3); o = (.7, .7, 0)
    row = lambda s, d=0., u=t: vidro_nev(u, s, np.full(len(u), d)); grid(np.stack([row(g + (1 - 2 * g) * x)[:51] for x in np.linspace(0, 1, 9)]), 'Lens', 'Lens', o)
    for a_, b_ in ((0 * g, g), (1 - g, 0 * g + 1)): grid(np.stack([row(a_, -.0006), row((a_ + b_) / 2, -.0009), row(b_, -.0002)]), 'Fumado', 'Fumado', o)
    grid(np.stack([vidro_nev(np.linspace(.984, 1, 4), np.full(4, x), np.array([-.0002, -.0009, -.0009, -.0006])) for x in np.linspace(0, 1, 9)]), 'Fumado', 'Fumado', o)
    for x, o in ((1., (0, 0, -1)), (0., (0, 0, 1))): grid(np.stack([row(0 * t + x, -.0006), row(0 * t + x, .003), row(0 * t + x, .040)]), 'Fumado', 'Fumado', o)
    y = np.linspace(.5905, .8515, 48); p = on(y, CIMA(y)); n = N(p); grid(np.stack([p - n * .0025, p - n * .0060, p - n * .046]), 'Fumado', 'Fumado', (0, 0, -1)); optica()          # teto da cova, por cima da faixa
    # fundo da cova: liso, afunda para o canto; em baixo sobe em curva até à aresta do lábio
    CB = lambda y: BAIXO(y) - .0012 * (1 - step(.625, .665, y)) + .0040 * step(.67, .75, y); t = np.linspace(0, 1, 60) ** 1.25; v = np.r_[np.linspace(0, .62, 40), .62 + .38 * np.sin(np.linspace(0, 1, 26)[1:] * np.pi / 2)]; T, V = np.meshgrid(t, v); Yi = .5905 + (.562 - .5905) * V; Y_ = Yi.copy(); Z = np.zeros_like(Y_)
    for _ in range(12): Z = CB(Y_) + (CRISTA(Y_) - CB(Y_)) * V; Y_ = Yi + (FUNDO_Y(Z) - Yi) * T
    dE = sfx(FUNDO_Y(Z), Z) - FUNDO_X(.352 + .007 * np.logaddexp(0, (Z - .352) / .007)); f = 1.14 * T ** 2 / (T + .14); D = np.maximum(dE, 0) * f; q = np.clip((Z - CRISTA(Y_)) / np.maximum(1.25 * D, .008), 0, 1); X = sfx(Y_, Z) - D * (1 - (1 - q) ** 3) ** .62; P = np.stack([X, Y_, Z], -1)
    Q = P; P = P - (.0004 * (1 - step(0, .45, T)))[..., None] * [1, 0, 0]; ab = lambda y, z, h: (lambda p: p - N(p) * h)(on(y, z)); P = np.concatenate([ab(P[:, 0, 1] - .006, P[:, 0, 2], .0004)[:, None], P], 1)
    P = np.concatenate([P, ab(P[-1, :, 1], P[-1, :, 2] - .0025, .0008)[None]]); grid(P, 'Paint_body', 'Paint', (1, 0, 0))
    # parede do canto: pintada até meio, e a fenda preta por trás do fundo
    zf = float(BAIXO(.850)) + .0006; zz = np.r_[np.linspace(.4815, .378, 44), np.linspace(.376, .3336, 64)]; C = on(np.interp(zz, CANTO[::-1, 0], CANTO[::-1, 2]), zz); ct_ = spline(CANTO[:, [0, 2]], 5); C = on(np.interp(zz, ct_[::-1, 0], ct_[::-1, 1]), zz); iz = lambda A: np.array([np.interp(zz, Z[::-1, -1], A[::-1, i]) for i in range(3)]).T
    E = iz(Q[:, -1]); E[:, 2] = zz; h = np.sqrt(1 - np.clip((.3605 - zz) / .0170, 0, 1) ** 2.2); tE = iz(Q[:, -1] - Q[:, -4]) * [1, 1, 0]; tE /= np.maximum(np.linalg.norm(tE, axis=1, keepdims=True), 1e-9); w = PAREDE(zz) + (.74 - PAREDE(zz)) * (1 - h); w = w[:, None]; w2 = (.74 + .26 * h)[:, None]
    u = E - C; L_ = np.linalg.norm(u, axis=1, keepdims=True); e = u / np.maximum(L_, 1e-6); n = N(C); rd = np.minimum(.0030, L_ * .3); g = np.stack([-n[:, 1], n[:, 0], 0 * zz], -1); b = step(.366, .339, zz)[:, None]; M = (C + E) / 2 * (1 - b) + (E + tE * L_ * .5) * b          # por baixo da fenda a parede dobra em curva e segue o fundo
    bz = lambda t: C * (1 - t) ** 2 + 2 * M * t * (1 - t) + E * t * t; W = bz(w); la = np.minimum(.0020, L_ * .3)
    grid(np.stack([C + g * la - n * .0008, C - n * .0003, bz(w * .06) - n * rd * .12, bz(w * .14) - n * rd * .2] + [bz(w * x) for x in (.35, .55, .75, .9, 1.)]), 'Paint_body', 'Paint', (0, -1, 0))
    W2 = bz(w2); grid(np.stack([bz(w2 + (1 - w2) * x) for x in (0, .3, .6, 1.)] + [E - tE * .003 - n * .0008]), 'Paint_body', 'Paint', (1, 0, 0))          # do outro lado da fenda: fecha-lhe a ponta em redondo
    k = np.minimum((w2 - w) * 2, 1); grid(np.stack([W, W + np.array([-.030, .002, 0]) * k, W2 + np.array([-.034, -.004, 0]) * k, W2 - np.array([.0015, .0015, 0]) * k]), 'Under', 'Under', (.7, -.7, 0))
    m_ = np.linspace(0, 1, 9); vy = np.r_[.790 - .007 * (1 - m_), .790 + .0065 * m_[1:]]; vz = np.where(vy <= .790, CRISTA(vy), np.interp(vy, ct_[::-1, 1], ct_[::-1, 0])); s_ = np.sin(np.linspace(0, np.pi, 17)) * .0007
    grid(np.stack([ab(vy - s_ * .7, vz + s_, .0012), ab(vy + .0015, vz - .0030, .0008)]), 'Paint_body', 'Paint', (1, 0, 0))          # remate por trás do vértice de baixo
    return B, near(np.concatenate([inn, cr, ct[::-1]]))
def optica():
    """dentro da faixa: fundo escuro e liso, uma lâmina refletora e, na ponta de fora, o farol, de cantos redondos"""
    t = np.linspace(0, 1, 47); y = .5905 + .2610 * t; f = np.clip((CIMA(y) - BAIXO(y)) / .020, 0, 1); q = lambda s, d: vidro_nev(t, np.full(47, s), .0012 + d * f); o = (.7, .7, 0)
    grid(np.stack([q(-.02, 0), q(.14, .011), q(.45, .013), q(.86, .011), q(1.02, 0)]), 'Gloss', 'Gloss', o); r = slice(12, 38); grid(np.stack([q(.62, .0090)[r], q(.70, .0065)[r], q(.80, .0085)[r]]), 'Reflector', 'Reflector', o)
    P = lambda t, s: vidro_nev(np.array([t]), np.array([s]), np.zeros(1))[0]; c = P(.885, .47); s = P(.93, .47) - P(.84, .47); s[2] = 0; s /= np.linalg.norm(s); m = np.cross(s, [0, 0, 1.]); m *= np.sign(m[0]); w = np.linspace(0, 2 * np.pi, 41); g = lambda v: np.sign(v) * np.abs(v) ** .55
    for R, mt in (([(1.10, .0135), (1.10, .0050), (1.0, .0045)], 'Lamp'), ([(1.0, .0045), (.93, .0050)], 'Prata'), ([(.93, .0055), (.80, .0095), (.55, .0115), (.0, .0120)], 'Reflector')): grid(np.stack([[c - m * h + s * .0165 * k * g(np.cos(x)) + np.array([0, 0, 1.]) * .0125 * k * g(np.sin(x)) for x in w] for k, h in R]), mt, mt, m)
def meio(L, n): return path(sp(L), n)
def facet(Q, T, name, up):
    Q, T = np.array(Q), np.array(T); f = fnorm(Q, T); s = np.sign((f * up).sum(1)); T = np.where(s[:, None] < 0, T[:, ::-1], T); V = Q[T].reshape(-1, 3); f = fnorm(Q, T); put(name, name, V, np.arange(len(V)).reshape(-1, 3), np.repeat(f, 3, 0))
def faixa():
    """refletor prateado ao longo da beira de baixo: quatro calhas inclinadas, em degraus"""
    a, b = meio(KC.tira_c[1:], 49), meio(KC.tira_b[1:], 49); n = lambda t: (lambda P: (P, nrm(P)))(project(F, a * (1 - t) + b * t)); D = lambda t, z: (lambda q: q[0] - q[1] * z)(n(t)); o = nrm(project(F, a[24:25]))[0]; m = 4
    for k in range(m): u, v = k / m, (k + 1) / m; grid(np.stack([D(u, .0245), D((u + v) / 2, .0260), D(v, .0285)]), 'Strip', 'Strip', o); grid(np.stack([D(v, .0285), D(v, .0245 if k < m - 1 else .040)]), 'Lamp', 'Lamp', o + [0, 0, .5 if k < m - 1 else -2])
def celulas():
    """dentro do farol: três cavidades com arestas e, por fora, a lente redonda dos médios"""
    at = lambda L, u: path(L, 201)[int(round(u * 200))]
    for u0, u1 in ((.03, .25), (.28, .50), (.53, .74)):
        c = project(F, np.array([at(KC.cel_t, u0), at(KC.cel_t, u1), at(KC.cel_b, u1), at(KC.cel_b, u0)])); m = c.mean(0); c = project(F, m + (c - m) * [.94, .94, .92]); n = nrm(c); o = c - n * .015; i = m + (c - m) * [.50, .50, .35] - n * .037; g = nrm(m[None])[0]
        for k in range(4): l = (k + 1) % 4; facet([o[k], o[l], i[l], i[k]], [(0, 1, 2), (0, 2, 3)], 'Strip' if k == 2 else 'Reflector', g)
        facet(list(i), [(0, 1, 2), (0, 2, 3)], 'Reflector', g)
    lampada(project(F, ((at(KC.cel_t, .88) + at(KC.cel_b, .88)) / 2)[None])[0], .0170, .020)
def lampada(c, r, z):
    n = nrm(c[None])[0]; a = np.cross([0, 0, 1.], n); a /= np.linalg.norm(a); u = np.cross(n, a); t = np.r_[np.linspace(0, 2 * np.pi, 25)[:-1], 0]
    for R, m in (([(1, .020), (1, .003)], 'Lamp'), ([(1, .003), (1, 0), (.82, .001)], 'Prata'), ([(.82, .004), (.70, -.001), (.45, -.004), (0, -.0055)], 'Reflector')):
        P = np.stack([[c - n * (z + h) + r * q * (np.cos(w) * a + np.sin(w) * u) for w in t] for q, h in R]); grid(P, m, m, n)
def labio():
    """lábio do difusor: fino, sobe dos lados e desce num trapézio a meio"""
    y = np.linspace(0, .712, 74); T, Bt = LABT(y), LABB(y); f = step(0, .07, .712 - y)[:, None]; R = []
    for u, o in ((0, -.095), (0, -.004), (.06, .0080), (.25, .0120), (.60, .0105), (.92, .0040), (1, -.006), (1, -.115)):
        z = T + (Bt - T) * u; zs = np.maximum(z, .3425); q = np.stack([sfx(y, zs, -1), y, zs], 1); n = nrm(q) * [1, 1, 0]; n /= np.linalg.norm(n, axis=1, keepdims=True); q[:, 2] = z; R.append(q + n * (o * f - .018 * (1 - f)))
    grid(np.array(R), 'Cladding', 'Cladding', (-1, 0, .2))
def cached():
    """o mesmo que build(), mas guarda o resultado enquanto estes ficheiros não mudarem"""
    import hashlib, os, pickle, tempfile; d = os.path.dirname(os.path.abspath(__file__)); h = hashlib.md5(b''.join(open(f'{d}/{f}', 'rb').read() for f in ('surf.py', 'model3_body.py', 'model3_skin.py', 'modely_body.py', 'modely_lines.py', 'modely_skin.py', 'modely_tab.json', 'modelyc_body.py', 'modelyc_lines.py', 'modelyc_skin.py', 'modelyc_tab.json'))).hexdigest(); p = f'{tempfile.gettempdir()}/gft_skin_{h}.pkl'
    if os.path.exists(p): return pickle.load(open(p, 'rb'))
    R = build(); pickle.dump(R, open(p, 'wb')); return R
if __name__ == '__main__':
    import sys, time; t = time.time(); R = cached(); print('chapa', round(time.time() - t, 1), 's'); D = {'names': np.array([f'{m}_{n}' for n, m in R])}
    for (n, m), (V, T, N) in R.items(): D |= {f'{m}_{n}_V': V, f'{m}_{n}_F': T, f'{m}_{n}_N': N}; print(f'{m}/{n}:{len(T)}', end='  ')
    np.savez(sys.argv[1], **D)
