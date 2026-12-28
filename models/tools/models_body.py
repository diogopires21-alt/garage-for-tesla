"""Superfície da carroçaria do Model S (2021+, versão de 2025), desenhada de raiz. x frente, y esquerda, z cima (metros); origem a meio dos eixos, no chão.
Medidas da Tesla (manual do proprietário): 5021 mm de comprimento, 1987 de largura, 1431 de altura, 2960 entre eixos, 961 à frente e 1100
atrás dos eixos. As linhas foram medidas em seis imagens públicas do carro, com as câmaras calculadas em conjunto; as tabelas
(models_tab.json) são o ajuste desta fórmula a essas medidas. Nenhuma peça foi copiada de outros modelos."""
import numpy as np, json, os
from surf import *
WB, TR = 1.480, .355                              # meia distância entre eixos, raio do pneu
step = passo                                      # nada de degraus na curvatura
XS = [-2.62, -2.45, -2.25, -2.05, -1.80, -1.48, -1.15, -.80, -.30, .25, .75, 1.05, 1.25, 1.48, 1.72, 1.95, 2.15, 2.32, 2.48]     # lados: posição
ZS = [.18, .28, .38, .48, .58, .68, .78, .88, .98, 1.08]                                                                        # lados: altura
XG = [-2.5, -2.1, -1.7, -1.3, -.8, -.3, .2, .6, .95, 1.25]; ZG = [.85, .95, 1.05, 1.15, 1.25, 1.35, 1.45]                        # habitáculo
XD = [-2.62, -2.3, -1.9, -1.4, -.6, .3, .85, 1.15, 1.45, 1.75, 2.0, 2.2, 2.38]; YD = [0, .20, .40, .56, .70, .82, .94]             # queda do capô e da traseira para os lados
XT = [-2.62, -2.5, -2.38, -2.2, -1.9, -1.4, -.6, .3, .85, 1.05, 1.25, 1.45, 1.65, 1.85, 2.02, 2.16, 2.27, 2.36, 2.44]              # linha do capô e da tampa, a meio
XR = [-2.62, -2.48, -2.36, -2.22, -2.05, -1.85, -1.60, -1.35, -1.10, -.85, -.60, -.35, -.10, .12, .32, .50, .66, .82, .98, 1.15, 1.35]   # tejadilho a meio
XC = [-2.6, -2.2, -1.8, -1.4, -.9, -.4, .1, .5, .85, 1.2]                                                                         # abaulado do tejadilho
ZN = [.10, .16, .20, .24, .28, .33, .38, .43, .48, .53, .58, .63, .68, .75, .90]                                                 # frente, de perfil
ZR = [.10, .20, .28, .34, .40, .46, .52, .58, .64, .70, .76, .82, .87, .91, .945, .975, 1.01, 1.06, 1.15]                                     # traseira, de perfil
ZP = [.15, .30, .45, .62, .80]; ZQ = [.15, .35, .55, .75, .95]                                                                   # alturas onde muda o arco visto de cima (frente, trás)
XB = [-2.62, -2.5, -2.3, -2.1, -1.9, -1.7, 1.7, 1.9, 2.1, 2.3, 2.44]                                                              # fundo, de lado
def _t(x, z, P): return np.array([[np.interp(a, *zip(*P[b])) if isinstance(P, dict) else 0 for b in z] for a in x])
_sx = np.interp(XS, [-2.62, -2.45, -2.25, -2.05, -1.8, -1.48, -1.15, -.8, .75, 1.05, 1.25, 1.48, 1.72, 1.95, 2.15, 2.32, 2.48], [.60, .74, .84, .90, .955, .985, .975, .95, .945, .96, .975, .985, .97, .925, .84, .72, .56])
_sz = np.interp(ZS, [.18, .3, .45, .7, .8, .9, 1.0, 1.08], [-.06, -.03, -.01, 0, -.012, -.05, -.12, -.2])
INI = dict(SIDE=(_sx[:, None] + _sz[None]).tolist(),
    YG=(np.interp(XG, [-2.5, -2.1, -1.7, -1.3, -.8, -.3, .2, .6, .95, 1.25], [.50, .60, .69, .78, .85, .88, .88, .87, .82, .78])[:, None] - .72 * (np.array(ZG)[None] - .95)).tolist(),
    DROP=np.outer(np.ones(len(XD)), np.array(YD) ** 2 * .11 + np.array(YD) ** 6 * .05).tolist(),
    TOP=[.99, 1.01, 1.02, 1.03, 1.04, 1.03, 1.0, .99, .985, .97, .945, .91, .875, .83, .785, .74, .70, .65, .58],
    ROOF=[.90, .98, 1.02, 1.07, 1.14, 1.21, 1.28, 1.335, 1.38, 1.41, 1.427, 1.431, 1.42, 1.395, 1.355, 1.30, 1.23, 1.14, 1.03, .90, .75],
    CROWN=[.10, .12, .12, .10, .09, .08, .08, .09, .10, .11],
    NOSE=[2.40, 2.43, 2.441, 2.42, 2.40, 2.395, 2.40, 2.405, 2.41, 2.415, 2.41, 2.39, 2.36, 2.31, 2.2],
    TAIL=[-2.40, -2.440, -2.485, -2.522, -2.575, -2.58, -2.575, -2.55, -2.51, -2.50, -2.495, -2.49, -2.485, -2.485, -2.49, -2.495, -2.50, -2.50, -2.48],
    PF2=[.18] * 5, PF6=[.45] * 5, PR2=[.18] * 5, PR6=[.35] * 5, BOT=[.24, .225, .205, .185, .165, .155, .150, .152, .158, .166, .176], AMP=[.0045, .010, .012, .020, .004, .042, .004, .004])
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
_f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models_tab.json')
load(json.load(open(_f)) if os.path.exists(_f) else INI)
def Ys(x, z): return S.SIDE(x, z)
CINTA = Line([(-2.4, 1.12), (-1.6, 1.115), (-1.26, 1.035), (-.75, .985), (-.3, .957), (0, .943), (.6, .918), (.95, .912), (1.3, .91)], mono=True)          # linha de baixo das janelas, menos 1 cm
def YG(x, z):
    """meia largura dos vidros; por baixo da linha das janelas recolhe para dentro das portas, sem quebra na inclinação (com a tabela cortada a
    direito aparecia uma aresta falsa a 85 cm de altura, com o reflexo aos degraus). Atrás da ponta das janelas não recolhe: aí o pilar abre para o
    ombro numa curva larga, e recolher fazia uma mossa entre a janela e o farolim (Diogo, 28/12/2026)"""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); z0 = CINTA(x); m = z < z0; y = np.array(S.YG(x, z))
    if m.any(): xc, q, d = np.clip(x[m], XG[0], XG[-1]), z0[m], z[m] - z0[m]; y[m] = S.YG.f.ev(xc, q) + S.YG.f.ev(xc, q, dy=1) * d - 9. * step(-1.62, -1.22, xc) * d * d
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
OMB = _vinco([(1.05, .750), (.72, .757), (.30, .781), (-.03, .801), (-.36, .820), (-.69, .835), (-1.03, .848), (-1.25, .856)], .5)                       # lado: ombro das portas
OM = _vinco([(1.0, .297), (.67, .310), (.39, .321), (.11, .331), (-.16, .342), (-.44, .352), (-.72, .364), (-1.0, .381), (-1.2, .394)], .5)               # lado: vinco de baixo das portas
VF = _vinco([(0, .359), (.2, .359), (.38, .3605), (.50, .3635), (.60, .369), (.72, .383), (.85, .405)], .25)                                              # frente: beira por cima da entrada de ar
LF = _vinco([(0, .216), (.3, .215), (.5, .211), (.65, .206), (.8, .203), (.95, .202)], .25)                                                               # frente: aresta do lábio
VT = _vinco([(0, .541), (.2, .542), (.4, .5405), (.59, .536), (.77, .5225), (.88, .508), (.95, .490)], .25)                                               # trás: vinco do para-choques
HC = _vinco([(.95, .772), (1.0, .766), (1.2, .7405), (1.39, .7095), (1.58, .672), (1.77, .627), (1.96, .571), (2.15, .503), (2.3, .43)], .4)              # capô: aresta do canto do para-brisas ao farol
ARC = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models_arc.json'))) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models_arc.json')) else None
def arco(x, z):
    """distância ao arco da roda mais próxima (negativa dentro da abertura)"""
    d = np.full(np.shape(x), 9.)
    for q in ARC or (): c, zc, t, r = q; m = np.sign(x) == np.sign(c); d = np.where(m, np.hypot(x - c, z - zc) - np.interp(np.arctan2(z - zc, x - c), t, r), d)
    return d
PLY = Line([(.62, .300), (.655, .318), (.690, .338), (.74, .356), (.80, .378), (.86, .398)])                                                               # trás: beira do recorte da matrícula (z -> y)
def placa(ay, z):
    """distância para dentro do recorte da matrícula (negativa fora)"""
    a, b = (PLY(z) - ay) * .95, z - .664 - .012 * np.maximum(ay - .20, 0) / .1; return -fair(-a, -b, .020)
LIPZ = Line([(0, 1.0175), (.15, 1.0148), (.30, 1.0068), (.46, .994), (.62, .975), (.70, .964)])                                                             # aresta do bico da tampa
def relief(x, ay, z):
    """quanto a chapa sobressai (metros) por causa dos vincos; A: alturas medidas (tabela AMP)"""
    A = S.T['AMP']; D = np.zeros(np.shape(x)); m = (ay > .6) & (z < 1.0) & (np.abs(x) < 1.35)
    if m.any(): X, Z = x[m], z[m]; D[m] += A[0] * step(1.10, .75, X) * step(-1.30, -.70, X) * crest(Z - OMB(X), .13, .13, .0015) + A[1] * step(1.0, .70, X) * step(-1.15, -.85, X) * crest(Z - OM(X), .20, .12, .004)
    m = (x > 1.75) & (z < .60)
    if m.any(): Y, Z = ay[m], z[m]; D[m] += A[2] * step(.86, .60, Y) * crest(Z - VF(np.minimum(Y, .85)), .14, .09, .006) + A[5] * step(1.0, .80, Y) * crest(Z - LF(np.minimum(Y, .95)), .055, .06, .006)
    m = (x < -1.80) & (z < .80)
    if m.any(): Y, Z = ay[m], z[m]; D[m] += A[3] * step(-1.82, -2.34, x[m]) * crest(Z - VT(np.minimum(Y, .95)), .15, .16, .006)
    m = (x < -2.05) & (z > .60) & (z < 1.06) & (ay < .74)
    if m.any(): Y, Z = ay[m], z[m]; D[m] += .011 * step(.70, .42, Y) * crest(Z - LIPZ(Y) + .012, .030, .085, .008) - .0085 * step(0, .026, placa(Y, Z)) * step(.836, .812, Z)
    m = (x > .9) & (x < 2.35) & (z > .5) & (ay < .95)
    if m.any(): X, Y = x[m], ay[m]; D[m] += A[4] * step(.95, 1.15, X) * step(2.32, 2.05, X) * crest(Y - HC(X), .13, .20, .010)
    if ARC is not None:
        m = (ay > .6) & (np.abs(np.abs(x) - 1.48) < .56) & (z < .90)
        if m.any(): X, Z = x[m], z[m]; d = arco(X, Z); D[m] += np.where(X > 0, A[6], A[7]) * step(.055, .012, d) * step(.14, .30, Z)
    return D
def _upper(x, y, z):
    ay = np.sqrt(y * y + 1e-8); xf, kf = face(Xf, y, z)
    w = fair(ay - Ys(x, z), (x - xf) * kf, .06)                                                    # lados + frente
    a = fair(w, (z - Zt(x, y)) * (.97 - .08 * step(1.7, 2.3, x)), .045)                               # + capô, ombros e tampa
    b = fair((ay - YG(x, z)) * .82, (z - Zr(x, y)) * (.86 + .12 * step(.6, -.1, x) - .06 * step(-1.0, -1.8, x)), .045) + 1.5 * soft(x - 1.30, .02) * (x > 1.18)   # vidros + tejadilho
    return -fair(-a, -b, .016 + .064 * step(-.9, -1.65, x)), ay
def F(P):
    x, y, z = P.T; c, ay = _upper(x, y, z); r, k = face(Xr, y, z)
    return smax(fair(c, (r - x) * k, .012 + .05 * step(.40, .78, ay)) - relief(x, ay, z), Zb(x, y) - z, .015)
def edge(P):
    """aresta de trás da tampa (o bico): negativa por cima, positiva na face de trás"""
    x, y, z = P.T; c, _ = _upper(x, y, z); r, k = face(Xr, y, z); return (r - x) * k - c
def cava(k):
    """beira da cava da roda (k = 0 frente, 1 trás) em (x, z), da frente para trás"""
    c, zc, t, r = ARC[k]; g = np.radians(np.arange(-34, 215, 4.)); q = np.interp((g + np.pi) % (2 * np.pi) - np.pi, t, r); return np.c_[c + q * np.cos(g), zc + q * np.sin(g)]
