"""Superfície da carroçaria do Model X (2021+), desenhada de raiz. x frente, y esquerda, z cima (metros); origem a meio dos eixos, no chão.
Medidas da Tesla: 5057 mm de comprimento, 1999 de largura (2271 com espelhos), 1684 de altura, 2965 entre eixos, 988 à frente e 1104 atrás dos
eixos. As linhas foram medidas em onze imagens públicas do carro, com as câmaras calculadas em conjunto; as tabelas (modelx_tab.json) são o
ajuste desta fórmula a essas medidas. Nenhuma peça foi copiada de outros modelos."""
import numpy as np, json, os
from surf import *
WB, TR, TRR = 1.4825, .369, .378                  # meia distância entre eixos, raio dos pneus da frente e de trás
step = passo                                      # nada de degraus na curvatura
XS = [-2.66, -2.5, -2.3, -2.1, -1.82, -1.48, -1.15, -.80, -.30, .25, .75, 1.05, 1.25, 1.48, 1.75, 2.0, 2.2, 2.36, 2.52]          # lados: posição
ZS = [.18, .30, .42, .54, .66, .78, .90, 1.02, 1.14, 1.26]                                                                      # lados: altura
XG = [-2.6, -2.2, -1.8, -1.35, -.85, -.35, .15, .6, .95, 1.3]; ZG = [.98, 1.08, 1.18, 1.28, 1.38, 1.50, 1.64]                    # habitáculo
XD = [-2.66, -2.35, -1.95, -1.45, -.6, .3, .85, 1.15, 1.45, 1.75, 2.0, 2.2, 2.42]; YD = [0, .20, .40, .56, .70, .82, .94]         # queda do capô e da traseira para os lados
XT = [-2.66, -2.55, -2.45, -2.3, -2.0, -1.45, -.6, .3, .85, 1.05, 1.25, 1.45, 1.65, 1.85, 2.05, 2.2, 2.32, 2.42, 2.52]            # linha do capô e da tampa, a meio
XR = [-2.66, -2.52, -2.38, -2.22, -2.05, -1.85, -1.60, -1.35, -1.10, -.85, -.60, -.35, -.10, .15, .38, .58, .76, .93, 1.08, 1.25, 1.45]   # tejadilho a meio
XC = [-2.6, -2.2, -1.8, -1.4, -.9, -.4, .1, .5, .85, 1.25]                                                                       # abaulado do tejadilho
ZN = [.12, .18, .22, .26, .30, .36, .42, .48, .54, .60, .66, .72, .78, .86, 1.0]                                                 # frente, de perfil
ZR = [.10, .20, .30, .36, .42, .48, .54, .62, .70, .78, .86, .93, .99, 1.05, 1.10, 1.15, 1.19, 1.24, 1.32]                         # traseira, de perfil
ZP = [.17, .32, .48, .66, .84]; ZQ = [.20, .42, .64, .90, 1.14]                                                                  # alturas onde muda o arco visto de cima (frente, trás)
XB = [-2.66, -2.5, -2.3, -2.1, -1.9, -1.7, 1.7, 1.9, 2.1, 2.3, 2.46]                                                             # fundo, de lado
_sx = np.interp(XS, [-2.66, -2.5, -2.3, -2.1, -1.82, -1.48, -1.15, -.8, .75, 1.05, 1.25, 1.48, 1.75, 2.0, 2.2, 2.36, 2.52], [.62, .75, .86, .92, .955, .97, .965, .955, .945, .95, .955, .96, .945, .91, .82, .70, .55])
_sz = np.interp(ZS, [.18, .3, .42, .54, .78, .9, 1.02, 1.14, 1.26], [-.05, -.02, -.01, 0, -.003, -.012, -.045, -.10, -.2])
_zg = np.array(ZG) - 1.08
INI = dict(SIDE=(_sx[:, None] + _sz[None]).tolist(),
    YG=(np.array([.62, .70, .77, .83, .87, .885, .885, .87, .84, .79])[:, None] - (.30 * _zg + .35 * np.maximum(_zg, 0) ** 2)[None]).tolist(),
    DROP=(np.interp(XD, [-2.66, -2.35, -1.5, .3, .9, 1.24, 1.6, 2.0, 2.42], [.18, .17, .11, .10, .08, .07, .13, .22, .38])[:, None] * np.array(YD)[None] ** 2).tolist(),
    TOP=[1.205, 1.245, 1.265, 1.285, 1.285, 1.26, 1.20, 1.15, 1.14, 1.145, 1.15, 1.128, 1.09, 1.045, .985, .925, .865, .80, .72],
    ROOF=[1.17, 1.245, 1.315, 1.385, 1.45, 1.51, 1.57, 1.615, 1.65, 1.672, 1.683, 1.684, 1.672, 1.645, 1.60, 1.545, 1.48, 1.405, 1.325, 1.225, 1.10],
    CROWN=[.13, .12, .11, .10, .09, .09, .09, .10, .11, .13],
    NOSE=[2.36, 2.43, 2.465, 2.4705, 2.455, 2.45, 2.462, 2.468, 2.452, 2.447, 2.452, 2.445, 2.42, 2.34, 2.15],
    TAIL=[-2.38, -2.43, -2.50, -2.55, -2.578, -2.585, -2.583, -2.575, -2.56, -2.55, -2.545, -2.545, -2.54, -2.535, -2.535, -2.55, -2.565, -2.585, -2.59],
    PF2=[.31] * 5, PF6=[.22] * 5, PR2=[.17] * 5, PR6=[.40] * 5, BOT=[.30, .27, .235, .21, .19, .18, .165, .17, .175, .185, .20], AMP=[.005, .010, .012, .012, .004, .030, .035, .035])
AX = dict(SIDE=(XS, ZS), YG=(XG, ZG), DROP=(XD, YD), TOP=XT, ROOF=XR, CROWN=XC, NOSE=ZN, TAIL=ZR, PF2=ZP, PF6=ZP, PR2=ZQ, PR6=ZQ, BOT=XB, AMP=list(range(8)))
class Shape: pass
S = Shape()
LISO = {}                                         # alisamento ao carregar (posição, altura), afinado depois do ajuste
def load(T):
    T = {k: np.asarray(v, float) for k, v in {**INI, **T}.items()}
    for n, L in LISO.items(): T[n] = liso2(*AX[n], T[n], *L) if isinstance(L, tuple) else liso1(AX[n], T[n], L)
    S.T = T; d = T['DROP'] - T['DROP'][:, :1]; S.SIDE = Tab(XS, ZS, T['SIDE']); S.YG = Tab(XG, ZG, T['YG']); S.DROP = Tab(XD, [-v for v in YD[:0:-1]] + YD, np.c_[d[:, :0:-1], d])
    for n, x in AX.items():
        if not isinstance(x, tuple) and n != 'AMP': setattr(S, n, Line(list(zip(x, T[n]))))
_f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'modelx_tab.json')
load(json.load(open(_f)) if os.path.exists(_f) else INI)
def Ys(x, z): return S.SIDE(x, z)
CINTA = Line([(-2.6, 1.28), (-1.95, 1.272), (-1.70, 1.200), (-1.49, 1.172), (-1.03, 1.131), (-.37, 1.087), (.30, 1.049), (.92, 1.012), (1.12, 1.006), (1.4, 1.0)], mono=True)          # linha de baixo das janelas, menos 1 cm
def YG(x, z):
    """meia largura dos vidros; por baixo da linha das janelas recolhe para dentro das portas, sem quebra na inclinação (com a tabela cortada a
    direito aparecia uma aresta falsa a 85 cm de altura, com o reflexo aos degraus). Atrás da ponta das janelas não recolhe: aí o pilar abre para o
    ombro numa curva larga, e recolher fazia uma mossa entre a janela e o farolim (Diogo, 28/12/2026)"""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); z0 = CINTA(x); m = z < z0; y = np.array(S.YG(x, z))
    if m.any(): xc, q, d = np.clip(x[m], XG[0], XG[-1]), z0[m], z[m] - z0[m]; y[m] = S.YG.f.ev(xc, q) + S.YG.f.ev(xc, q, dy=1) * d - 9. * step(-1.98, -1.55, xc) * d * d
    return y
def Zt(x, y): return S.TOP(x) - S.DROP(x, np.abs(y))
def Zr(x, y): y = np.abs(y); return S.ROOF(x) - S.CROWN(x) * (y * y * 1.05 + .55 * y ** 4)
def Xf(y, z): y2 = y * y; return S.NOSE(z) - S.PF2(z) * y2 - S.PF6(z) * y2 ** 3
def Xr(y, z): y2 = y * y; return S.TAIL(z) + S.PR2(z) * y2 + S.PR6(z) * y2 ** 3
def Zb(x, y): return S.BOT(x)
def face(f, y, z):
    """face da frente ou de trás já em distância (dividida pela inclinação), para o arredondado dos cantos sair regular"""
    e = 2e-3; a = f(y, z); gy, gz = (f(y + e, z) - f(y - e, z)) / (2 * e), (f(y, z + e) - f(y, z - e)) / (2 * e); return a, 1 / np.sqrt(1 + gy * gy + .5 * np.minimum(gz * gz, 1.5))
def crest(v, up, dn, r=.003):
    """perfil de um vinco: 1 na linha, a descer para cima (up) e para baixo (dn); r arredonda a aresta"""
    t = np.sqrt(v * v + r * r) - r; return np.clip(1 - t / np.where(v > 0, up, dn), 0, 1) ** 3
# ---- vincos da chapa: linhas medidas onde a superfície faz aresta
def _vinco(P, L): x, v = np.array(sorted(P), float).T; return Line(list(zip(x, liso1(x, v, L))))
OMB = _vinco([(1.05, .868), (.70, .876), (.50, .891), (.28, .906), (.07, .918), (-.15, .931), (-.35, .941), (-.57, .952), (-.78, .961), (-1.0, .969), (-1.3, .978)], .5)          # lado: ombro das portas
OM = _vinco([(1.0, .357), (.70, .365), (.41, .375), (.11, .387), (-.20, .401), (-.50, .419), (-.8, .438), (-1.1, .455)], .5)                                                       # lado: vinco de baixo das portas
VF = _vinco([(0, .469), (.2, .470), (.38, .4735), (.50, .479), (.60, .488), (.72, .503), (.85, .52)], .25)                                                                      # frente: beira por cima da entrada de ar
LF = _vinco([(0, .283), (.3, .287), (.5, .292), (.65, .297), (.8, .305), (.95, .315)], .25)                                                                                     # frente: aresta do lábio
VT = _vinco([(0, .668), (.14, .666), (.27, .664), (.40, .657), (.53, .649), (.66, .636), (.80, .615), (.95, .59)], .25)                                                            # trás: vinco do para-choques
HC = _vinco([(1.1, .815), (1.33, .783), (1.50, .745), (1.725, .688), (1.95, .603), (2.08, .536), (2.25, .43)], .4)                                                                  # capô: aresta do canto do para-brisas ao farol
ARC = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'modelx_arc.json'))) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'modelx_arc.json')) else None
def arco(x, z):
    """distância ao arco da roda mais próxima (negativa dentro da abertura)"""
    d = np.full(np.shape(x), 9.)
    for q in ARC or (): c, zc, t, r = q; m = np.sign(x) == np.sign(c); d = np.where(m, np.hypot(x - c, z - zc) - np.interp(np.arctan2(z - zc, x - c), t, r), d)
    return d
PLY = Line([(.66, .22), (.70, .275), (.74, .325), (.80, .365), (.88, .395), (.96, .425), (1.04, .455)])                                                                   # trás: beira do recorte da matrícula (z -> y)
def placa(ay, z):
    """distância para dentro do recorte da matrícula (negativa fora)"""
    a, b = (PLY(z) - ay) * .95, z - .762 - .012 * np.maximum(ay - .20, 0) / .1; return -fair(-a, -b, .030)
GRY = Line([(.30, .598), (.33, .580), (.36, .559), (.39, .535), (.41, .508), (.425, .47), (.44, .40)])                                                       # frente: aresta à volta da entrada de ar (z -> y)
def grelha(ay, z):
    """distância para dentro da moldura da entrada de ar (negativa fora)"""
    a, b = (GRY(z) - ay) * .85, .437 - z; return -fair(-a, -b, .020)
LIPZ = Line([(0, 1.217), (.15, 1.213), (.30, 1.2075), (.46, 1.2005), (.58, 1.190), (.68, 1.168)])                                                                    # aresta do bico da tampa
def relief(x, ay, z):
    """quanto a chapa sobressai (metros) por causa dos vincos; A: alturas medidas (tabela AMP)"""
    A = S.T['AMP']; D = np.zeros(np.shape(x)); m = (ay > .6) & (z < 1.15) & (np.abs(x) < 1.40)
    if m.any(): X, Z = x[m], z[m]; D[m] += A[0] * step(1.18, .85, X) * step(-1.30, -.75, X) * crest(Z - OMB(X), .13, .13, .0015) + A[1] * step(1.0, .65, X) * step(-1.05, -.60, X) * crest(Z - OM(X), .22, .12, .004)
    m = (x > 1.75) & (z < .72)
    if m.any(): Y, Z = ay[m], z[m]; D[m] += A[2] * step(.80, .50, Y) * crest(Z - VF(np.minimum(Y, .85)), .16, .10, .006) + A[5] * step(1.0, .80, Y) * crest(Z - LF(np.minimum(Y, .95)), .060, .07, .006)
    m = (x > 2.15) & (z > .285) & (z < .46) & (ay < .64)
    if m.any(): Y, Z = ay[m], z[m]; D[m] -= .016 * step(0, .034, grelha(Y, Z)) * step(.288, .312, Z)
    m = (x < -1.80) & (z < .92)
    if m.any(): Y, Z = ay[m], z[m]; D[m] += A[3] * step(-1.88, -2.46, x[m]) * crest(Z - VT(np.minimum(Y, .95)), .15, .18, .006)
    m = (x < -2.05) & (z > .70) & (z < 1.30) & (ay < .74)
    if m.any(): Y, Z = ay[m], z[m]; D[m] -= .012 * step(0, .040, placa(Y, Z)) * step(1.045, 1.015, Z)
    m = (x > 1.0) & (x < 2.35) & (z > .6) & (ay < .95)
    if m.any(): X, Y = x[m], ay[m]; D[m] += A[4] * step(1.10, 1.35, X) * step(2.28, 2.02, X) * crest(Y - HC(X), .13, .20, .010)
    if ARC is not None:
        m = (ay > .6) & (x < 2.17) & (x > -2.45) & (np.abs(x) > .79) & (z < 1.24)
        if m.any(): X, Z = x[m], z[m]; d = arco(X, Z); D[m] += np.where(X > 0, A[6], A[7]) * step(.150 + .19 * step(-1.40, -1.80, X), .020 - .03 * step(-1.40, -1.80, X), d) * step(np.where(X < -WB, .28, .12), np.where(X < -WB, .56, .30), Z)
    return D
def _upper(x, y, z):
    ay = np.sqrt(y * y + 1e-8); xf, kf = face(Xf, y, z)
    w = fair(ay - Ys(x, z), (x - xf) * kf, .06)                                                    # lados + frente
    a = fair(w, (z - Zt(x, y)) * (.97 - .08 * step(1.7, 2.3, x)), .055 - .047 * step(2.00, 2.22, x) * step(.68, .44, ay))   # + capô, ombros e tampa; no nariz a aresta é viva e a frente cai quase a pique
    b = fair((ay - YG(x, z)) * .82, (z - Zr(x, y)) * (.86 + .12 * step(.7, 0, x) - .06 * step(-1.2, -2.0, x)), .045 - .018 * step(.75, .35, x) * step(-2.10, -1.70, x)) + 1.5 * soft(x - 1.47, .02)   # vidros + tejadilho
    return -fair(-a, -b, .016 + .064 * step(-1.3, -2.0, x)), ay
def F(P):
    x, y, z = P.T; c, ay = _upper(x, y, z); r, k = face(Xr, y, z)
    return smax(fair(c, (r - x) * k, .012 + .05 * step(.45, .80, ay) * step(1.145, 1.02, z) + .125 * step(1.06, .88, z) * step(.10, .55, ay)) - relief(x, ay, z), Zb(x, y) - z, .015 + .085 * step(-1.84, -2.02, x) * step(.62, .84, ay))
def edge(P):
    """aresta de trás da tampa (o bico): negativa por cima, positiva na face de trás"""
    x, y, z = P.T; c, _ = _upper(x, y, z); r, k = face(Xr, y, z); return (r - x) * k - c
def cava(k):
    """beira da cava da roda (k = 0 frente, 1 trás) em (x, z), da frente para trás"""
    c, zc, t, r = ARC[k]; g = np.radians(np.arange(-34, 215, 4.)); q = np.interp((g + np.pi) % (2 * np.pi) - np.pi, t, r); return np.c_[c + q * np.cos(g), zc + q * np.sin(g)]
