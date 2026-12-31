"""Chapa, vidros, plásticos e luzes do Model X (2021+): corta a superfície de modelx_body.py pelas linhas de modelx_lines.py. As ferramentas de
corte são as dos nossos Model 3, Model Y e Model S. Desenho de raiz; ver modelx.py."""
import numpy as np, math
from surf import *
import model3_skin as S, modely_skin as Y, modelx_lines as K
from modelx_body import F, Ys, YG, Zr, Zt, edge, arco, cava, placa, ARC, OM, OMB, VF, VT, LF, HC, Zb, WB, TR
S.F, S.flare, Y.F = F, arco, F                                                   # as ferramentas passam a trabalhar sobre esta chapa
from model3_skin import weld, where, crease, area, flat2, cut, seam, nrm, fnorm, put, skin, wall, back, basis, OUT
from modely_skin import sfx, lado, grid, path, sp, xz
import models_skin as M_                                                         # covas e linhas: iguais às do Model S
yz = lambda L: [(p[1], p[2]) for p in L]; ay_ = lambda V: np.abs(V[:, 1])
S.F, S.flare, Y.F, M_.F = F, arco, F, F                                          # (o import acima voltou a pô-las no Model S)
meio, recolhe, funda, corrida, paredes = M_.meio, M_.recolhe, M_.funda, M_.corrida, M_.paredes
CANTOS_CAM = [(1.1825, .8768), (1.0253, .8860), (1.1315, .8265)]          # câmara do guarda-lamas: frente em cima, trás, baixo
def ate_meio(L):
    """linha até ao meio do carro (y = 0), venha de que lado vier"""
    L = [tuple(p) for p in L]; L = L if L[0][1] > L[-1][1] else L[::-1]; k = next((i for i, p in enumerate(L) if p[1] <= 1e-3), len(L) - 1); a, b = L[k - 1], L[k]; t = a[1] / max(a[1] - b[1], 1e-9); return L[:k] + [(a[0] + (b[0] - a[0]) * t, 0., a[2] + (b[2] - a[2]) * t)]
def crista(y):
    """ponto da aresta do bico da tampa à distância y do meio"""
    x = np.linspace(-2.20, -2.62, 1200); z = np.full(len(x), 1.30); lo, hi = np.full(len(x), 1.05), z
    for _ in range(34): m = (lo + hi) / 2; ins = F(np.stack([x, np.full(len(x), y), m], 1)) < 0; lo = np.where(ins, m, lo); hi = np.where(ins, hi, m)
    i = int(np.where(lo > 1.10)[0][-1]); return float(x[i]), float(y), float(lo[i])
CR_ = crista(.681)                                                               # a junta da mala dobra exatamente em cima da aresta
MALA = corrida([K.dlo_t[-1]] + [q for q in K.mala[:-1] if K.dlo_t[-1][0] - .02 > q[0] > CR_[0] + .03] + [CR_], .0045)          # da ponta da janela até à aresta                               # junta da mala, da ponta das janelas ao risco por cima do farolim
ZS = Line(sorted([(p[0], p[2]) for p in K.soleira[::3]]))                         # beira de baixo da chapa das portas
HX = -.369                                                                        # junta entre o para-brisas e as portas falcão
XF_, XJ_ = -1.4925, -1.585                                                        # fim do vidro das portas falcão; junta do vidro da mala
ESP = .108                                                                        # meia largura da coluna do meio do tejadilho, entre as portas falcão
PRETO = [(-1.93, 1.00, .397)] + ate_meio(K.preto_t)                               # traseira: beira de baixo da chapa
LB = Line(sorted([(p[1], p[2]) for p in ate_meio(K.lab_b)] + [(1.02, .265)]))      # frente: fim da chapa pintada por baixo (y -> z)
TD = (-1, .55, .02)                                                              # direção de onde se vê o farolim inteiro
FD_ = (.72, .58, .38)                                                             # e o farol
FUNDO = -.0170                                                                    # fundo do farol
FT, FB = K.farol_t, K.farol_c[::-1][1:] + K.farol_b[::-1][1:-1]
FAROL = np.concatenate([sp(FT)[:-1], sp([FT[-1]] + FB + [FT[0]])[:-1]])
LAMP = np.concatenate([sp(K.farolim_t)[:-1], np.array([K.farolim_t[-1], K.lam_f[1], K.lam_f[2]]), sp(K.farolim_i[::-1][1:-1] + [K.farolim_b[-1]])[:-1], sp(K.farolim_b[::-1][:-1] + [K.farolim_t[0]])[:-1]])

# o que muda entre os dois carros (o de 2016–2020, modelxc_skin.py, troca isto)
MF, MP, MC, MB = 'Friso', 'Friso', 'Gloss', 'Gloss'                              # frisos das janelas, puxadores, câmara do guarda-lamas e barra de trás
CANEL, CREFL = (0, 10, 11, 18, 20, 21), (0, 1, 2, 3)                              # cantos vivos da luz em C e do refletor dos farolins
PONTA, VIDRO, EXTRA = .040, None, None                                           # painel preto na ponta de trás das janelas; contorno próprio do vidro; malha mais fina noutras zonas

def fim(k, x):
    """altura a que acaba a moldura da roda: do lado da embaladeira vai até ao fundo dela"""
    c = (WB, -WB)[k]; return np.where((x < c) if k == 0 else (x > c), .180, .198 if k == 0 else .222)
def forro(k):
    """forro da cava da roda: nasce por trás da moldura preta e vai até à parede de dentro"""
    cx = (WB, -WB)[k]; L = cava(k); L = L[L[:, 1] > fim(k, L[:, 0])]; ys = lado(L[:, 0], L[:, 1]); yi = .60 if k == 0 else .62; n = len(L); i = np.arange(n - 1); em = lambda d, y: np.c_[(L + (L - [cx, .40]) * d)[:, 0], np.broadcast_to(y, n), (L + (L - [cx, .40]) * d)[:, 1]]
    V = np.concatenate([em(.030, ys - .010), em(.002, ys - .024), em(.020, ys - .050), em(.020, yi), [[cx, yi, .16]]])
    T = np.concatenate([np.stack([i + r, i + r + 1, i + r + n + 1], 1) for r in (0, n, 2 * n)] + [np.stack([i + r, i + r + n + 1, i + r + n], 1) for r in (0, n, 2 * n)] + [np.stack([i + 3 * n, i + 3 * n + 1, np.full(n - 1, 4 * n)], 1)]); put('Under', 'Under', V, T, np.zeros_like(V))

def build(h=.027):
    M = polygonize(F, (-2.75, -.03, .08), (2.6, 1.15, 1.75), h); M.V = project(F, M.V, 5); _, B = split(M, lambda V: V[:, 1], F); B.V[np.abs(B.V[:, 1]) < 1e-4, 1] = 0; ay = ay_
    # malha em cima dos vincos
    for o in (-.0058, -.0024, 0, .0024, .0058): B = crease(B, lambda V, o=o: edge(V) - o, lambda V: (V[:, 0] < -2.2) & (V[:, 2] > 1.10) & (V[:, 1] < .84), 3, .0064)
    B = crease(B, lambda V: V[:, 2] - VF(np.minimum(ay(V), .85)), lambda V: (V[:, 0] > 1.95) & (V[:, 2] < .60) & (V[:, 2] > .42) & (V[:, 1] < .82), 2, .010)
    for o in (-.006, 0, .006): B = crease(B, lambda V, o=o: V[:, 2] - LF(np.minimum(ay(V), .95)) - o, lambda V: (V[:, 0] > 1.90) & (V[:, 2] < .37) & (V[:, 2] > .23), 2, .008)
    for o in (-.005, .005): B = crease(B, lambda V, o=o: V[:, 2] - VT(np.minimum(ay(V), .95)) - o, lambda V: (V[:, 0] < -1.95) & (V[:, 2] < .74) & (V[:, 2] > .52), 2, .009)
    B = crease(B, lambda V: V[:, 2] - OM(V[:, 0]), lambda V: (V[:, 0] < .99) & (V[:, 0] > -1.05) & (V[:, 1] > .7) & (V[:, 2] > .30) & (V[:, 2] < .50), 2, .011)
    for o in (-.0028, 0, .0028): B = crease(B, lambda V, o=o: V[:, 2] - OMB(V[:, 0]) - o, lambda V: (V[:, 0] < 1.18) & (V[:, 0] > -1.30) & (V[:, 1] > .7) & (np.abs(V[:, 2] - .92) < .10), 3, .0090)
    for o in (-.006, 0, .006): B = crease(B, lambda V, o=o: ay(V) - HC(V[:, 0]) - o, lambda V: (V[:, 0] > 1.12) & (V[:, 0] < 2.25) & (V[:, 2] > .74) & (V[:, 1] > .40) & (V[:, 1] < .84), 2, .009)
    for d in (.150, .020): B = crease(B, lambda V, d=d: arco(V[:, 0], V[:, 2]) - d, lambda V: (V[:, 1] > .6) & (V[:, 2] > .16) & (V[:, 2] < 1.02), 2, .011)
    for q in (lambda V: (V[:, 0] > 1.86) & (V[:, 2] < .82), lambda V: (V[:, 0] < -2.0) & (V[:, 2] > .30) & (V[:, 2] < 1.24)): B = refine(B, where(q, lambda V: 0 * V[:, 0]), F, 1, .016)
    from modelx_body import grelha
    B = refine(B, where(lambda V: (V[:, 0] > 2.15) & (V[:, 2] > .29) & (V[:, 2] < .46) & (V[:, 1] < .64), lambda V: np.maximum(np.abs(grelha(ay(V), V[:, 2]) - .017) - .022, 0)), F, 2, .0065)
    B = refine(B, where(lambda V: (V[:, 0] < -2.3) & (V[:, 2] > .74) & (V[:, 2] < 1.06) & (V[:, 1] < .48), lambda V: np.maximum(np.abs(placa(ay(V), V[:, 2]) - .02) - .026, 0)), F, 2, .0065)
    if EXTRA: B = EXTRA(B)
    side = lambda V: V[:, 1] > .50; J = []; DR = []
    # cavas das rodas: moldura de plástico à volta da abertura
    for k, n in ((0, 'cava_f'), (1, 'cava_r')):
        A = cava(k); L = xz(getattr(K, n)); W, B, _ = cut(B, flat2(np.concatenate([sp(L), [(L[-1][0], .0), (L[0][0], .0)]]), (0, 2), side), .0006, 2); _, a, _ = cut(W, flat2(np.concatenate([A, [(A[-1][0], .0), (A[0][0], .0)]]), (0, 2), side), 0, 2)
        _, a = split(a, lambda V: V[:, 2] - fim(k, V[:, 0]), F); moldura(a, k, desce(sp(L)), desce(A))
    # vidros dos lados, com o friso preto à volta
    T_, U_ = xz(K.dlo_t), [(1.030, 1.0225), (.930, 1.0265), (.720, 1.0370)] + xz(K.dlo_b)[1:]; U_ = U_[::-1]; DLO = np.concatenate([sp(T_)[:-1], sp([T_[-1]] + U_[1:] + [T_[0]])[:-1]]); W, B, j = cut(B, flat2(DLO, (0, 2), side), .0012, 1); J.append(j)
    dw = lambda V: dist(V[:, [0, 2]], DLO, True); LBx = sp([T_[-1]] + U_[1:]); db = lambda V: dist(V[:, [0, 2]], LBx); fw = lambda V: .0150 + .0080 * step(.045, .020, db(V)) * step(.95, .75, V[:, 0])
    vd = (lambda V: np.minimum(dw(V) - fw(V), VIDRO(V))) if VIDRO else lambda V: dw(V) - fw(V); fr_, W, _ = cut(W, vd, 0, 2 if VIDRO else 1); skin(fr_, MF, MF, .0020, .010); skin(fr_, 'Ceu', 'Ceu', -.030, 0)
    bar = lambda L, V: L[0][0] + (L[1][0] - L[0][0]) * (V[:, 2] - L[0][2]) / (L[1][2] - L[0][2]); P1, P2, P3, P4, P5, VE = [lambda V, L=L: bar(L, V) for L in (K.p1, K.p2, K.p3, K.p4, K.p5, K.vela)]
    fe = lambda V: dw(V) - vd(V) + .006 + PONTA * step(-1.72, -1.86, V[:, 0])                                   # a ponta de trás é um painel preto, sem vidro
    def pane(lo, hi): return lambda V: np.maximum(fe(V) - dw(V), np.maximum(lo(V) - V[:, 0] if lo else -9, V[:, 0] - hi(V) if hi else -9))
    rest = W
    for lo, hi in ((lambda V: VE(V) + .008, None), (lambda V: P1(V) + .004, lambda V: VE(V) - .010), (lambda V: P4(V) + .010, lambda V: P3(V) - .006), (lambda V: P5(V) + .004, lambda V: P4(V) - .008), (None, lambda V: P5(V) - .004)): a, rest, _ = cut(rest, pane(lo, hi), 0, 1); skin(a, 'Glass', 'Glass', -.0035, 0)
    sm = lambda V: np.abs(V[:, 0] - P2(V)) < .03; fj = lambda V: V[:, 0] - P2(V); rest = crease(refine(rest, where(sm, fj), F, 2, .006), fj, sm, 1, .004); k, rest = split(rest, where(sm, lambda V: np.abs(fj(V)) - .0020), F); skin(k, 'Fumado', 'Fumado', -.0016, 0)          # junta entre a porta da frente e a falcão, na coluna preta
    skin(rest, 'Gloss', 'Gloss', .0004, .0315, ('Ceu', .030))
    # (AGlassRoof: o cartão pinta os vidros por ordem alfabética; com os de cima primeiro, o da mala continua escuro visto pela janela de trás. Ao contrário parecia um buraco atrás da terceira fila; Diogo, 29/12/2026)
    # vidros de cima: para-brisas até às portas falcão, um vidro em cada porta, a coluna do meio e o vidro da mala
    xy = lambda L: [(p[0], p[1]) for p in L]; cowl = xy(meio(K.pb))[::-1]; rail = [(1.175, .8035)] + xy(K.vid_f)[::2] + xy(K.vid_t)[:-1:2]; vid = xy(meio(K.vidro_b))
    CIMO = np.concatenate([sp(cowl), sp(rail[:-1] + [(vid[0][0] + .045, vid[0][1] + .0045)])[:-1], sp([(vid[0][0] + .045, vid[0][1] + .0045), (vid[0][0] + .012, vid[0][1] - .004), (vid[1][0] + .006, vid[1][1] - .006)])[:-1], sp([(vid[1][0] + .006, vid[1][1] - .006)] + vid[2:]), [(vid[-1][0], -.2), (cowl[0][0], -.2)]]); Wt, B, j = cut(B, flat2(CIMO, (0, 1), lambda V: V[:, 2] > 1.06), .0015, 1); J.append(j)
    dc = lambda V: dist(V[:, :2], CIMO, True); r = Wt
    def risca(r, f, m, w=.0022):
        """junta fina e direita no vidro"""
        r = crease(refine(r, where(m, f), F, 2, .006), f, m, 1, .004); j, r = split(r, where(m, lambda V: np.abs(f(V)) - w), F); skin(j, 'Fumado', 'Fumado', -.0015, 0); return r
    a, r, _ = cut(r, lambda V: np.maximum(HX + .045 - V[:, 0], .028 + .045 * step(1.05, 1.24, V[:, 0]) - dc(V)), 0, 1); skin(a, 'Glass', 'Glass', -.0005, 0)
    for x0 in (HX, XF_, XJ_): r = risca(r, lambda V, x0=x0: V[:, 0] - x0, lambda V, x0=x0: np.abs(V[:, 0] - x0) < .03)
    r = risca(r, lambda V: V[:, 1] - ESP, lambda V: (V[:, 0] < HX) & (V[:, 0] > XF_) & (np.abs(V[:, 1] - ESP) < .03))
    a, r, _ = cut(r, lambda V: np.maximum(np.maximum(V[:, 0] - HX + .030, XF_ + .030 - V[:, 0]), np.maximum(ESP + .020 - V[:, 1], .026 - dc(V))), 0, 1); skin(a, 'AGlassRoof', 'GlassRoof', 0, 0)
    a, r, _ = cut(r, lambda V: np.maximum(V[:, 0] - XJ_ + .030, .030 + .030 * step(-2.15, -2.36, V[:, 0]) - dc(V)), 0, 1); skin(a, 'AGlassRoof', 'GlassRoof', 0, 0)
    skin(r, 'Gloss', 'Gloss', 0, .0315, ('Ceu', .030))
    # forro contínuo por trás de todas as juntas (portas, pilares, tejadilho): sem ele viam-se de dentro fios de luz nas juntas da porta falcão
    _, I0 = split(B, lambda V: V[:, 2] - np.where(V[:, 0] > -1.95, .95, .82), F); I0, _ = split(I0, lambda V: V[:, 0] - 1.12, F); _, I0 = split(I0, lambda V: V[:, 0] + 2.30, F); skin(I0, 'x', 'x', 0, 0, ('Ceu', .0290))
    # faróis: moldura preta, vidro, fundo escuro, luz diurna e módulos
    fm = lambda V: (V[:, 0] > 1.72) & (V[:, 1] > .38) & (V[:, 2] > .66); a, B, j = cut(B, area(FAROL, FD_, fm), .0012, 2); J.append(j); H0 = a; E = basis(FD_); hq = FAROL @ E
    ab = area(sp(K.drl, closed=True, corners=(0, 12, 13, 14, 24)), FD_, fm); lf = lambda V: np.maximum(ab(V), where(fm, lambda V: .0066 - dist(V @ E, hq, True))(V))
    mold, H1, _ = cut(H0, where(fm, lambda V: dist(V @ E, hq, True) - .0058), 0, 2); skin(mold, 'Gloss', 'Gloss', -.0004, .022)
    led, r, _ = cut(H1, lf, 0, 2); skin(H1, 'Lens', 'Lens', -.0008, 0); skin(led, 'HeadLight', 'HeadLight', -.0075, .012); skin(r, 'Lamp', 'Lamp', FUNDO, 0); modulos()
    # boca do nariz, com o símbolo no V
    bc, bv = yz(meio(K.boca_c)), yz(meio(K.boca_v)); G_ = np.concatenate([[(-.1, bc[-1][1])], sp(bc[::-1])[:-1], sp(bv), [(-.1, bv[-1][1])]]); nm = lambda V: (V[:, 0] > 2.2) & (V[:, 2] > .60) & (V[:, 2] < .80); a, B, j = cut(B, flat2(G_, (1, 2), nm), 0, 2); boca(a, sp(bv))
    # capô: da boca ao farol, e do farol ao canto do para-brisas
    fd = sp(FT); ch = K.capo[-1]; ch = tuple(fd[int(np.argmin(np.linalg.norm(fd - np.array(ch), axis=1)))]); ft = [q for q in FT if q[1] < ch[1] - .012]
    Q = np.concatenate([[(2.46, -.2, .77)], sp(meio(K.boca_c)[::-1])[:-1], np.array([meio(K.boca_c)[0], ft[0]])[:-1], sp(ft + [ch])[:-1], sp([ch] + K.capo[::-1][1:])[:-1], sp([K.capo[0]] + K.capo_c[::-1][1:]), [(1.19, .74, 1.16), (1.25, -.2, 1.2)]])
    a, B, j = cut(B, area(Q, (.55, 0, .84), lambda V: (V[:, 0] > 1.08) & (V[:, 2] > .66) & (V[:, 1] < .90))); J.append(j); skin(a, 'Paint_frunk', 'Paint')
    # portas e puxadores; a falcão leva também a faixa do tejadilho
    PF_, PB_, PT_ = xz(K.porta_f), xz(K.porta_b), xz(K.porta_t); zs = lambda x: (x, float(ZS(x)) - .001)
    f1 = np.concatenate([[(.85, 1.09)], sp(PF_[:-1] + [zs(PF_[-1][0])])[:-1], [zs(x) for x in np.linspace(PF_[-1][0], PB_[-1][0], 12)], sp(PB_[:-1] + [zs(PB_[-1][0])])[::-1][1:], [(-.300, 1.16), (.30, 1.12)]])
    f2 = np.concatenate([[(-1.50, 1.25)], sp(PT_), [(-1.44, .80), (-1.30, .60), (-1.02, float(ZS(-1.0)) - .001)], [zs(x) for x in np.linspace(-1.0, PB_[-1][0], 10)], sp(PB_[:-1] + [zs(PB_[-1][0])])[::-1][1:], [(-.300, 1.16), (-.80, 1.20)]])
    for f, n, h_ in ((f1, 'front', K.pux_f), (f2, 'rear', K.pux_t)):
        a, B, j = cut(B, flat2(f, (0, 2), side)); J.append(j); k, a, j2 = cut(a, flat2(np.array(xz(h_)), (0, 2), side), .0010, 2); J.append(j2); skin(k, MP, MP, .0012, .006); skin(a, (f'Paint_{n}L', f'Paint_{n}R'), 'Paint'); DR.append(split(a, lambda V: V[:, 2] - .95, F)[1])
    q1, q2 = xz(K.porta_bc), xz(K.porta_tc); fx = flat2(np.array([(q1[0][0] - .004, 1.80)] + q1 + [(q1[-1][0] + .004, 1.52), (q2[-1][0], 1.40)] + q2[::-1] + [(q2[0][0] + .002, 1.80)]), (0, 2), lambda V: (V[:, 2] > 1.36) & (V[:, 1] > .45)); a, B, j = cut(B, fx); J.append(j); skin(a, ('Paint_rearL', 'Paint_rearR'), 'Paint'); DR.append(a)
    # câmara do guarda-lamas
    a, B, j = cut(B, flat2(np.array(xz(K.camara)), (0, 2), side), .001, 2); J.append(j); S.camara(a, S.Lateral(np.array(xz(K.camara)), CANTOS_CAM), 'CamPreto' if MC == 'Gloss' else MC)
    farolins(B, J); B = farolins.B
    # juntas: guarda-lamas da frente, mala, para-choques de trás
    ML = ate_meio(K.mala_l); tj = K.tras_j[:-1] + [ML[int(np.argmin(np.linalg.norm(np.array(ML) - np.array(K.tras_j[-1]), axis=1)))]]; mv = [MALA[-1], tuple(LAMP[int(np.argmin(np.linalg.norm(LAMP - np.array(K.mala_v[-1]), axis=1)))])]
    GU = [tuple(FAROL[int(np.argmin(np.linalg.norm(FAROL - np.array(K.farol_t[-1]), axis=1)))])] + K.guarda[2:]          # nasce mesmo na ponta do farol (acabava 7 mm acima; Diogo, 29/12/2026)
    for L, d, m in ((GU, (.2, .8, .6), lambda V: (V[:, 0] > 1.60) & (V[:, 0] < 1.84) & (V[:, 1] > .8) & (V[:, 2] > .76)), (MALA, (-.4, .5, .8), lambda V: (V[:, 0] < -1.90) & (V[:, 2] > 1.12) & (V[:, 1] > .5)), (mv, (-1, .4, .1), lambda V: (V[:, 0] < -2.3) & (V[:, 2] > 1.08) & (V[:, 2] < 1.20) & (V[:, 1] > .6)),
                    (tj, (-.6, .8, .1), lambda V: (V[:, 0] < -1.80) & (V[:, 1] > .60) & (V[:, 2] < .82) & (V[:, 2] > .64)), (ML, (-1, .35, .05), lambda V: (V[:, 0] < -2.3) & (V[:, 1] < .74) & (V[:, 2] < .95) & (V[:, 2] > .64))):
        j, B = seam(B, sp(L), d, m); J.append(j)
    B = traseira(B); B, nv = frente(B)
    # embaladeira: plástico por baixo das portas, com o degrau, e as juntas das portas
    a, B, _ = cut(B, where(lambda V: np.abs(V[:, 0]) < 1.10, lambda V: V[:, 2] - ZS(V[:, 0])), .0006, 2); u, a = split(a, lambda V: V[:, 2] - .178, F)
    for x0, x1 in ((K.porta_f[-1][0], .945), (K.porta_b[-1][0], -.190)): k, a = seam(a, np.array([(x0, .93, .345), (x1, .92, .238)]), (0, 1, 0), lambda V, x0=x0: np.abs(V[:, 0] - x0) < .06); back(k, .006, 'Under')
    dg = lambda V: V[:, 2] - .2325 - .004 * np.clip(-V[:, 0], 0, 1); c, a = split(refine(a, dg, F, 2, .008), dg, F); skin(a, 'Cladding', 'Cladding', .0035, .012); skin(c, 'Cladding', 'Cladding', -.0045, .010); skin(u, 'Under', 'Under', 0, 0)
    ZF = Line([(-2.55, .285), (-2.30, .252), (-2.10, .222), (-1.95, .207), (-1.10, .190), (0, .176), (1.10, .182), (1.95, .190), (2.45, .212)]); u, B = split(refine(B, lambda V: V[:, 2] - ZF(V[:, 0]), F, 2, .008), lambda V: V[:, 2] - ZF(V[:, 0]), F); skin(u, 'Under', 'Under', 0, 0)
    u, B = split(B, lambda V: np.maximum(nrm(V)[:, 2] + .93, (V[:, 2] - .32) * 20)); skin(u, 'Under', 'Under', 0, 0)
    rim_ = S.rim; S.rim = lambda M: (lambda e: e[nv((M.V[e[:, 0]] + M.V[e[:, 1]]) / 2) > .0025])(rim_(M)); i0 = len(OUT.get(('Paint_body', 'Paint'), [])); skin(B, 'Paint_body', 'Paint', 0, .014); S.rim = rim_; OUT[('Paint_body', 'Paint')][i0:] = [afunda(*q) for q in OUT[('Paint_body', 'Paint')][i0:]]; g_ = ('Gap', 'Gap'); OUT[g_][-2:] = [afunda(*q) for q in OUT[g_][-2:]]
    for j in J: back(j, .010, 'Gap')
    # forro por dentro: escuro nas portas, claro nos pilares e no tejadilho
    zl = lambda V: np.interp(V[:, 0], [-2.35, -1.95, -1.5, -.3, .6, 1.1], [1.20, 1.24, 1.18, 1.10, 1.04, 1.02]); _, I = split(B, lambda V: V[:, 2] - np.where(V[:, 0] > -1.95, .95, .82), F); I, _ = split(I, lambda V: V[:, 0] - 1.12, F); _, I = split(I, lambda V: V[:, 0] + 2.30, F); lo, hi = split(I, lambda V: V[:, 2] - zl(V), F); skin(lo, 'x', 'x', 0, 0, ('interior', .022)); skin(hi, 'x', 'x', 0, 0, ('Ceu', .022))
    for m in DR + [split(split(j, lambda V: V[:, 2] - .96, F)[1], lambda V: V[:, 0] + 2.30, F)[1] for j in J if len(j.F)]: q, t = split(m, lambda V: V[:, 2] - 1.40, F) if len(m.F) else (m, m); skin(q, 'x', 'x', 0, 0, ('interior', .0215)); skin(t, 'x', 'x', 0, 0, ('Ceu', .0215))
    OUT.pop(('x', 'x'), None); [forro(k) for k in (0, 1)]
    return {k: (lambda o: (np.concatenate([p[0] for p in v]), np.concatenate([p[1] + a for p, a in zip(v, o)]), np.concatenate([p[2] for p in v])))(np.cumsum([0] + [len(p[0]) for p in v])) for k, v in OUT.items()}
def modulos():
    """dentro do farol: a linha prateada e, quase escondidos no fundo escuro, os dois projetores redondos"""
    L = project(F, np.array(K.sobrancelha), 4); q = project(F, path(L, 40), 4); n = nrm(q); up = np.array([0, 0, .0016]); f = -FUNDO; grid(np.array([q - n * (f - .0010) + up, q - n * (f - .0040), q - n * (f - .0010) - up]), 'Clear', 'Clear', (.7, .6, .3))
    c = [project(F, np.array([p]), 4)[0] for p in K.proj]; a = np.linspace(0, 2 * np.pi, 41)
    for o, b in ((c[0], c[1]), (c[2], c[3])):
        r = min(np.linalg.norm(b - o), .021); n0 = nrm(o[None])[0]; u = np.cross([0, 0, 1.], n0); u /= np.linalg.norm(u); w = np.cross(n0, u)
        def anel(k, h): p = project(F, o + (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w) * r * k, 4); return p - nrm(p) * (f - h)
        grid(np.array([anel(1.0, .0003), anel(.985, .0010), anel(.955, .0010), anel(.94, .0004)]), 'Reflector', 'Reflector', (.7, .6, .3)); grid(np.array([anel(k, h) for k, h in ((.94, .0004), (.80, .0009), (.50, .0014), (.20, .0016), (.01, .0016))]), 'Fumado', 'Fumado', (.7, .6, .3))
def farolins(B, J):
    """barra preta com as letras, peça saída por cima da chapa que acaba em bico sobre o farolim; farolim em duas peças (guarda-lamas e tampa) com a luz em C e o refletor na ponta"""
    ys = np.r_[np.linspace(0, .42, 43), .42 + (BPT[0] - .42) * np.sin(np.linspace(0, np.pi / 2, 30))[1:]]; grid(np.array([np.stack([barra_p(y, u, o) for y in ys]) for u, o in BSEC]), MB, MB, (-1, 0, .1))
    for i in (-2, -1): V, T, N = OUT[(MB, MB)][i]; N = N.copy(); m = np.abs(V[:, 1]) > .556; N[m] = np.array([-.93, 0, -.10]) + np.sign(V[m][:, 1:2]) * [0, .35, 0]; OUT[(MB, MB)][i] = (V, T, N)          # no bico as normais ao acaso davam um brilho
    tm = lambda V: (V[:, 0] < -1.98) & (V[:, 1] > .30) & (V[:, 2] > .86) & (V[:, 2] < 1.18); ar = lambda L, c=(): area(sp(L, closed=True, corners=c), TD, tm); E = basis(TD); a, B, j = cut(B, area(LAMP, TD, tm), .0012, 2); J.append(j); T0 = a
    q = sp(K.div1) @ E; k, a, _ = cut(a, where(tm, lambda V: dist(V @ E, q) - .0030), 0, 3); skin(k, 'Under', 'Under', -.0035, 0)
    led, a, _ = cut(a, ar(K.anel, CANEL), 0, 2); skin(led, 'TailLight', 'TailLight', -.0050, .005)
    rf, a, _ = cut(a, ar(K.refl, CREFL), 0, 1); skin(rf, 'RedLens', 'RedLens', -.0012, .002); skin(a, 'Lamp', 'Lamp', -.0004, .008, None, 'Under'); back(T0, .030, 'Under')
    for L in (K.risco1, K.risco2): L = project(F, np.array(L), 4); q = project(F, path(L, 24), 4); n = nrm(q); up = np.array([0, 0, .0030]); grid(np.array([q + n * .0010 + up, q + n * .0018, q + n * .0010 - up]), 'Clear', 'Clear', (-1, .5, 0))
    farolins.B = B
def traseira(B):
    """para-choques de trás: cantos de plástico, moldura, painel recuado, refletores e lábio com a chapa que sobe a meio"""
    d = (-1, .45, .02); m = lambda V: (V[:, 0] < -1.90) & (V[:, 2] < .62); E = basis(d); P = PRETO; pr = np.concatenate([sp(P[1:]), [(P[-1][0], -.15, P[-1][2]), (-2.50, -.15, .0), (-1.93, 1.05, .0)], [P[0]]]); a, B, _ = cut(B, area(pr, d, m), .0008, 2)
    I_ = ate_meio(K.mold); I_ = [(-2.225, .800, .20)] + I_; ip = np.concatenate([sp(I_), [(I_[-1][0], -.15, I_[-1][2]), (-2.50, -.15, .0), (-2.23, .80, .0)]]); p, k, _ = cut(a, area(ip, d, m), 0, 2)
    # moldura: faixa à volta do painel, um pouco saída; os cantos ficam à face da chapa
    q = sp(I_) @ E; e = sp(K.mold_e + [(-2.31, .79, .24), (-2.27, .80, .19)]) @ E; ce = np.concatenate([sp(P[1:]) [np.argmin(np.linalg.norm(sp(P[1:]) - np.array(K.mold_e[0]), axis=1)):], [(-2.6, -.2, P[-1][2]), (-2.6, -.2, 0)]]); mo = np.concatenate([(np.array(K.mold_e)[::-1]), ce, [(-2.25, .79, .0)]])
    f_, c_, _ = cut(k, area(mo, d, m), 0, 2); zc = lambda V: V[:, 2] - .222; u, c_ = split(refine(c_, zc, F, 3, .005), zc, F); skin(c_, 'Cladding', 'Cladding', .0010, .030); skin(u, 'Under', 'Under', 0, 0); zc = lambda V: V[:, 2] - .232; u, f_ = split(refine(f_, zc, F, 3, .005), zc, F); skin(f_, 'Cladding', 'Cladding', .0050, .022); skin(u, 'Under', 'Under', 0, 0)
    back(p, .055, 'Under'); r_, p, _ = cut(p, area(sp(K.dif_r, closed=True, corners=(0, 5)), d, m), 0, 2); skin(r_, 'RedLens', 'RedLens', -.0070, .006); _, p = split(p, lambda V: V[:, 2] - .285, F); skin(p, 'Plastic', 'Plastic', -.0095, 0); labio(); return B
_lt = sorted({round(abs(p[1]), 3): p[2] for p in K.labio}.items()); LT = Line([(0, .3920)] + [q for q in _lt if q[0] > .10], mono=True); LU = Line([(0, .3050), (.25, .2920), (.45, .2700), (.62, .2560), (.76, .2560)], mono=True)
def labio():
    W_ = .752; y = np.linspace(0, W_, 80); T, Bt = LT(y), np.minimum(LU(y), LT(y) - .012); f = np.minimum(1, (W_ - y) / .05)[:, None]; R = []
    for u, o in ((0, -.030), (0, -.004), (.02, .0050), (.07, .0085), (.16, .0055), (.28, .0000), (.60, -.006), (.92, -.016), (1, -.024), (1, -.070)):
        z = T + (Bt - T) * u; zs = np.maximum(z, .30); q = np.stack([sfx(y, zs, -1), y, zs], 1); n = nrm(q) * [1, 1, 0]; n /= np.linalg.norm(n, axis=1, keepdims=True); q[:, 2] = z; R.append(q + n * (o * f - .020 * (1 - f)) + np.array([1., 0, 0]) * np.maximum(.30 - z, 0)[:, None] * .7)
    grid(np.array(R), 'Cladding', 'Cladding', (-1, 0, .2))
from scipy.interpolate import PchipInterpolator as _Pc
_fp = sorted((p[2], p[1]) for p in K.fenda[:5]); FZ = np.linspace(.3400, .5516, 40); _fy = liso1(FZ, _Pc(*zip(*_fp))(FZ), .05)
def fe_y(z): return np.interp(z, FZ, _fy)                                         # fenda: beira de fora (z -> y)
def fi_y(z): return fe_y(z) - np.interp(z, [.340, .352, .372, .42, .56], [.0012, .0046, .0070, .0092, .0100])      # e beira de dentro
_fb = np.array(sorted((p[1], p[2]) for p in K.fog_b))
def fundura(V):
    """o painel entre a grelha e a fenda está uns 2 cm mais fundo do que o guarda-lamas: a fenda é esse degrau, visto só de frente"""
    y, z = np.abs(V[:, 1]), V[:, 2]; m = (V[:, 0] > 1.98) & (z < np.interp(y, *_fb.T) + .012) & (z > .322) & (y > .66); D = np.zeros(len(V))
    if m.any(): Y, Z = y[m], z[m]; a, b = fi_y(Z), fe_y(Z); D[m] = .021 * passo(.150, .0, a - Y) * np.clip((b - Y) / np.maximum(b - a, 1e-4), 0, 1) * passo(.326, .420, Z)
    return D
def afunda(V, T, N):
    m = fundura(V) > 1e-6
    if not m.any(): return V, T, N
    Vm, e = V[m], 1e-3; sg = np.array([1, 1, 1]); q = Vm.copy(); D = fundura(q); g = np.stack([(fundura(q + d) - fundura(q - d)) / (2 * e) for d in np.eye(3) * e], 1); n = N[m] + np.clip(g - N[m] * (g * N[m]).sum(1, keepdims=True), -.6, .6); V, N = V.copy(), N.copy(); U = nrm(Vm * [1, 1, 1]); V[m] = Vm - U * D[:, None]; N[m] = n / np.linalg.norm(n, axis=1, keepdims=True); return V, T, N
def lisa(V, T, o):
    """normais suaves de uma peça deslocada, viradas para o lado de o"""
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = np.zeros_like(V); [np.add.at(N, T[:, k], f) for k in range(3)]
    if (N * o).sum() < 0: T, N = T[:, ::-1], -N
    N[np.abs(V[:, 1]) < 1e-6, 1] = 0; return T, N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
def fino(M, h, n=3):
    """divide a peça até os triângulos terem menos de h"""
    return refine(M, lambda V: 0 * V[:, 0], F, n, h) if len(M.F) else M
def desce(L):
    """prolonga a linha da cava até ao chão, para a moldura acabar direita em baixo"""
    L = np.asarray(L, float); p = lambda q: np.array([(q[0], z) for z in np.arange(q[1] - .02, 0, -.02)]); a, b = p(L[0]), p(L[-1]); return np.concatenate([a[::-1], L, b])
def moldura(M, k, fora, dentro):
    """anel de plástico à volta da roda: peça saída, com o ombro redondo do lado da chapa; atrás sobressai 2,5 cm, como se vê de trás no carro"""
    M = fino(M, .013); V = M.V; q = V[:, [0, 2]]; df, di = dist(q, fora), dist(q, dentro); cx, zc = ARC[k][:2]; g = np.radians(np.arange(-40, 221, 3.)); at = (np.arctan2(V[:, 2] - zc, V[:, 0] - cx) + np.pi / 2) % (2 * np.pi) - np.pi / 2
    r = np.array([np.interp((t + np.pi) % (2 * np.pi) - np.pi, ARC[k][2], ARC[k][3]) for t in g]) + .030; X, Z = cx + r * np.cos(g), zc + r * np.sin(g); y0 = lado(X, np.maximum(Z, .19)); tr = passo(.10, -.45, np.cos(g)) if k else 0 * g          # tr: metade de trás da cava de trás
    H = np.where(tr > 0, np.interp(Z, [.12, .17, .23, .31, .40, .60, .69, .82, .88], [.926, .950, .971, .989, .9985, .9995, .9985, .990, .988]), 0) * tr + (1 - tr) * np.clip(.9985, y0 + .006, y0 + .015)
    from scipy.ndimage import gaussian_filter1d as gf
    H = gf(H, 3, mode='nearest'); alvo = np.maximum(np.minimum(np.interp(at, g, H), V[:, 1] + (.052 if k else .020)), V[:, 1] + .004); red = lambda d, r: np.sqrt(np.clip(1 - (1 - np.minimum(d / r, 1)) ** 2, 0, 1)); V2 = V.copy(); V2[:, 1] += .0012 + (alvo - V[:, 1] - .0012) * red(df, .022) - .005 * (1 - red(di, .011)); T, N = lisa(V2, M.F, nrm(V)); put('Cladding', 'Cladding', V2, T, N)
    e = rim(Mesh(V, T)); a, b = V2[e[:, 0]], V2[e[:, 1]]; c, d = a - [0, .052, 0], b - [0, .052, 0]; n = len(e); i = np.arange(n); Q = np.concatenate([a, b, d, c]); H = np.concatenate([np.stack([i, i + 2 * n, i + n], 1), np.stack([i, i + 3 * n, i + 2 * n], 1)]); f = fnorm(Q, H)[:n]; put('Cladding', 'Cladding', Q, H, np.tile(f, (4, 1)))
def boca(M, bv):
    """boca do nariz: painel preto que mergulha por baixo do capô, com um rebordo à face ao longo do V"""
    paredes(recolhe(M), .036, 'Gloss'); db = lambda V: dist(V[:, 1:], bv); M = refine(M, lambda V: db(V) - .006, F, 2, .005); a, r = split(M, lambda V: db(V) - .0060, F); skin(a, 'Gloss', 'Gloss', .0005, .012); r = fino(r, .0055); V = r.V; n = nrm(V); V2 = V - n * (.0060 + .022 * passo(.004, .036, db(V)))[:, None]; T, N = lisa(V2, r.F, n); put('Boca', 'Boca', V2, T, N)
BPT = (.574, 1.0190)                                                              # bico da barra, em cima do farolim
BSEC = ((0, -.006), (0, .0015), (.03, .0048), (.09, .0080), (.20, .0112), (.36, .0142), (.55, .0166), (.74, .0180), (.87, .0180), (.94, .0166), (.985, .0136), (1, .0100), (1, -.020))      # secção: fração da altura, saída
def _bz(y):
    y = abs(y); t = max(0., (y - .42) / (BPT[0] - .42)); zt = 1.0745 - .0042 * (min(y, .42) / .42) ** 2; zb = 1.0215 - .0010 * (min(y, .42) / .42) ** 2; k = math.sqrt(max(0., 1 - t ** 2.1)); return BPT[1] + (zt - BPT[1]) * k, BPT[1] + (zb - BPT[1]) * k, .04 + .96 * k
_bx = {}
def barra_p(y, u, o, n=False):
    """ponto da barra de trás: y, fração da altura (0 em cima), saída em relação à chapa. A barra assenta numa curva só, sem seguir o recorte da matrícula"""
    zt, zb, k = _bz(y); a = round(abs(y), 5)
    if a not in _bx: q = np.array([[float(sfx(a, 1.082, -1)), a, 1.082]]); m = nrm(q)[0] * [1, 1, 0]; _bx[a] = (q[0, 0], m / np.linalg.norm(m))
    x, m = _bx[a]; m = m * [1, 1 if y >= 0 else -1, 1]; P = np.array([x, y, zt + (zb - zt) * u]) + m * (o * k); return (P, m) if n else P
def nevoeiro(M, FG, d, fm):
    """farol de nevoeiro: aro preto à face, vidro, caixa funda e escura com o projetor na ponta de fora e a guia de luz em baixo"""
    E = basis(d); q = FG @ E; dq = lambda V: dist(V @ E, q, True); paredes(recolhe(M), .030, 'Gap'); M = refine(M, where(fm, lambda V: dq(V) - .0042), F, 2, .004); a, r = split(M, where(fm, lambda V: dq(V) - .0042), F); skin(a, 'Gloss', 'Gloss', .0006, .018); skin(r, 'Lens', 'Lens', -.0026, 0)
    r = fino(r, .008); n = nrm(r.V); D = lambda e: .0065 + .0125 * passo(0, .011, e - .0042); V2 = r.V - n * D(dq(r.V))[:, None]; T, N = lisa(V2, r.F, n); put('Fundo', 'Fundo', V2, T, N)
    t, b = path(sp(K.fog_t), 401), path(sp(K.fog_b), 401); at = lambda Q, u: np.array([np.interp(u * 400, np.arange(401), Q[:, i]) for i in range(3)]); L = lambda u, v: project(F, (at(t, u) * (1 - v) + at(b, u) * v)[None], 5)[0]
    o = L(.89, .5); n0 = nrm(o[None])[0]; U = L(.96, .5) - L(.82, .5); U -= n0 * (U @ n0); U /= np.linalg.norm(U); W = np.cross(n0, U); an = np.linspace(0, 2 * np.pi, 49); sq = lambda c: np.sign(c) * np.abs(c) ** .45
    anel = lambda ru, rw, h: o + sq(np.cos(an))[:, None] * U * ru + sq(np.sin(an))[:, None] * W * rw - n0 * h
    grid(np.array([anel(.0225, .0150, .0190), anel(.0220, .0146, .0062), anel(.0200, .0126, .0058), anel(.0188, .0114, .0100)]), 'Reflector', 'Reflector', n0); grid(np.array([anel(.0188, .0114, .0100), anel(.0125, .0076, .0074), anel(.0060, .0036, .0064), anel(.0001, .0001, .0062)]), 'Clear', 'Clear', n0)          # projetor
    g = np.array([L(u, .64) for u in np.linspace(.30, .76, 34)]); n = nrm(g); up = np.cross(n, np.gradient(g, axis=0)); up /= np.linalg.norm(up, axis=1, keepdims=True); up *= np.sign(up[:, 2:]); w = .0026 * np.minimum(1, np.linspace(.35, 4, 34))[:, None]; grid(np.array([g - n * .0190 + up * w, g - n * .0076 + up * w, g - n * .0064, g - n * .0076 - up * w, g - n * .0190 - up * w]), 'Clear', 'Clear', n0)          # guia de luz
    g = np.array([L(u, .36) for u in np.linspace(.42, .76, 26)]); n = nrm(g); up = np.array([0, 0, 1.]); grid(np.array([g - n * .0185 + up * .0040, g - n * .0130 + up * .0034, g - n * .0120 - up * .0034, g - n * .0185 - up * .0040]), 'Reflector', 'Reflector', n0)          # concha do refletor
def frente(B):
    """nevoeiros encaixados, fenda ao lado deles, grelha e lábio"""
    d = (.80, .60, .05); fm = lambda V: (V[:, 0] > 1.98) & (V[:, 2] > .45) & (V[:, 2] < .60) & (V[:, 1] > .55); FG = np.concatenate([sp(K.fog_t)[:-1], np.array([K.fog_t[-1]]), np.array([(float(sfx(fe_y(z) - .001, z)), fe_y(z) - .001, z) for z in np.linspace(.5535, .5105, 9)]), sp(K.fog_b[::-1][1:-1] + [K.fog_t[0]])[:-1]]); a, B, _ = cut(B, area(FG, d, fm), 0, 3); nevoeiro(a, FG, d, fm)
    em = lambda V: (V[:, 0] > 1.98) & (V[:, 2] < .57) & (V[:, 1] > .78); zz = np.linspace(FZ[0], .530, 60); FE = np.concatenate([np.c_[fe_y(zz), zz], np.c_[fi_y(zz), zz][::-1]]); fe = flat2(FE, (1, 2), em); s, B, _ = cut(refine(B, fe, F, 3, .0045), fe, 0, 2)
    s = Mesh(s.V - nrm(s.V) * fundura(s.V)[:, None], s.F); mid = lambda z: (fe_y(z) + fi_y(z)) / 2; funda(s, .060, ('Paint', 'Under'), lambda m: (m[:, 1] < mid(m[:, 2])) & (m[:, 2] > .345), tinta=.006)
    g = yz(meio(meio(K.grelha), 0)); G_ = np.concatenate([[(-.1, g[0][1])], sp(g[:8])[:-1], sp(g[7:]), [(-.1, g[-1][1])]]); gf = flat2(G_, (1, 2), lambda V: (V[:, 0] > 2.1) & (V[:, 2] < .46)); boca, B, _ = cut(B, gf, 0, 2)
    a, B, _ = cut(B, where(lambda V: (V[:, 0] > 1.62) & (V[:, 2] < .36), lambda V: V[:, 2] - LB(ay_(V))), .0006, 2); zc = lambda V: V[:, 2] - Zb(V[:, 0], V[:, 1]) - .014; u, a = split(refine(a, zc, F, 2, .006), zc, F); skin(a, 'Cladding', 'Cladding', 0, .012); skin(u, 'Under', 'Under', 0, 0); funda(boca, .095)
    ry, rz_ = [p[0] for p in g[2:9]][::-1], [p[1] for p in g[2:9]][::-1]
    for z in (.3270, .3430, .3590, .3750, .3900):                                       # lâminas da grelha
        ym = float(np.interp(z, rz_, ry)) - .070; ys = np.linspace(0, ym, 40); q = np.stack([sfx(ys, np.full(40, .36)), ys, np.full(40, z)], 1); n = np.array([1., 0, 0]); up = np.array([0, 0, 1.]); grid(np.array([q - n * .085 + up * .0018, q - n * .044 + up * .0018, q - n * .042, q - n * .044 - up * .0018, q - n * .085 - up * .0018]), 'Plastic', 'Plastic', (1, 0, 0))
    for y0 in (0, .125, .25, .375): ys = np.array([y0 - .0015, y0 + .0015]) if y0 else np.array([0, .0015]); grid(np.array([[[float(sfx(y, .36)) - .052, y, z] for y in ys] for z in (.316, .400)]), 'Plastic', 'Plastic', (1, 0, 0))
    q = [(y, z) for y, z in ((.44, .398), (.505, .392), (.600, .318), (.50, .314))]; V = [np.array([[float(sfx(y, max(z, .33))) - o, y, z] for y, z in q]) for o in (.088,)][0]; V[[0, 3], 0] -= .0; V[[1, 2], 0] += .055; grid(np.array([[V[0], V[1]], [V[3], V[2]]]), 'Plastic', 'Plastic', (1, 0, 0))          # painel inclinado ao lado das lâminas
    return B, lambda q: np.abs(fe(q))
if __name__ == '__main__':
    import sys, time; t = time.time(); R = build(float(sys.argv[2]) if len(sys.argv) > 2 else .027); print('chapa', round(time.time() - t, 1), 's'); D = {'names': np.array([f'{m}_{n}' for n, m in R])}
    for (n, m), (V, T, N) in R.items(): D |= {f'{m}_{n}_V': V, f'{m}_{n}_F': T, f'{m}_{n}_N': N}; print(f'{m}/{n}:{len(T)}', end='  ')
    np.savez(sys.argv[1], **D)
