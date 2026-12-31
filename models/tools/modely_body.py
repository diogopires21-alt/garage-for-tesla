"""Superfície da carroçaria do Model Y (2025+), desenhada de raiz. x frente, y esquerda, z cima (metros); origem a meio dos eixos, no chão.
Medidas da Tesla (manual do proprietário, versão Premium): 4790 mm de comprimento, 1920 de largura, 1624 de altura, 2890 entre eixos, 889 à
frente e 1011 atrás dos eixos. As linhas foram medidas em sete fotografias públicas do carro, com as câmaras calculadas em conjunto; as
tabelas (modely_tab.json) são o ajuste desta fórmula a esses pontos. Nenhuma peça foi copiada de outros modelos."""
import numpy as np, json, os
from surf import *
from scipy.ndimage import gaussian_filter, map_coordinates, spline_filter

WB, TR = 1.445, .356                              # meia distância entre eixos, raio do pneu
# ---- onde estão as linhas e colunas das tabelas
XS = [-2.50, -2.25, -2.05, -1.80, -1.445, -1.10, -.70, -.25, .25, .65, .95, 1.20, 1.445, 1.75, 2.00, 2.20, 2.40]        # lados: posição
ZS = [.20, .30, .40, .50, .60, .70, .80, .90, 1.00, 1.10, 1.20]                                                            # lados: altura
XG = [-2.50, -2.10, -1.70, -1.30, -.80, -.30, .20, .60, 1.00, 1.30]; ZG = [1.00, 1.10, 1.20, 1.30, 1.40, 1.50, 1.60]       # habitáculo
XD = [-2.5, -2.0, -1.4, -.6, .3, .95, 1.25, 1.55, 1.80, 2.00, 2.16, 2.32]; YD = [0, .22, .42, .58, .70, .80, .92]          # queda do capô para os lados
XT = [-2.6, -2.2, -1.7, -1.0, 0, .95, 1.10, 1.25, 1.42, 1.59, 1.76, 1.89, 2.02, 2.12, 2.20, 2.27, 2.34]                     # linha do capô a meio
XR = [-2.7, -2.345, -2.27, -2.205, -2.13, -2.00, -1.80, -1.60, -1.35, -1.09, -.83, -.58, -.32, -.06, .13, .33, .52, .71, .90, 1.10, 1.25, 1.42]   # tejadilho a meio
XC = [-2.6, -2.34, -2.13, -1.8, -1.3, -.6, 0, .5, .9, 1.3]                                                                         # abaulado do tejadilho
ZN = [.10, .20, .25, .29, .34, .39, .43, .47, .52, .58, .66, .70, .75, .80, .95]                                            # nariz, de perfil
ZR = [.10, .20, .25, .30, .36, .45, .52, .575, .62, .66, .70, .80, .90, 1.00, 1.10, 1.16, 1.20, 1.23, 1.32]                 # traseira, de perfil
ZT_ = [.10, .25, .40, .55, .66, .75]                                                                                            # traseira nos cantos, sem a saliência preta do meio
INI = dict(
    SIDE=[[.60, .63, .66, .67, .67, .66, .64, .61, .57, .52, .46], [.70, .74, .77, .78, .775, .765, .75, .73, .69, .64, .57], [.80, .84, .862, .868, .865, .855, .84, .82, .79, .74, .66], [.88, .90, .915, .925, .93, .93, .92, .895, .86, .80, .70],
          [.90, .915, .925, .935, .945, .95, .95, .93, .89, .82, .72], [.87, .89, .905, .918, .925, .932, .935, .925, .885, .81, .71], [.85, .87, .895, .91, .91, .912, .915, .908, .875, .80, .70], [.84, .86, .889, .905, .894, .896, .902, .896, .86, .80, .70],
          [.845, .87, .895, .91, .905, .905, .905, .892, .85, .78, .70], [.86, .885, .908, .922, .915, .915, .908, .888, .84, .77, .68], [.875, .901, .922, .931, .922, .92, .905, .875, .81, .74, .66], [.885, .905, .922, .932, .932, .928, .91, .87, .79, .71, .63],
          [.89, .91, .925, .938, .945, .948, .93, .87, .77, .68, .60], [.885, .902, .918, .93, .935, .925, .885, .81, .71, .62, .54], [.83, .85, .86, .868, .868, .858, .82, .74, .65, .56, .48], [.74, .76, .77, .775, .775, .765, .73, .66, .58, .50, .42], [.62, .64, .65, .655, .655, .645, .61, .55, .48, .41, .34]],
    YG=[[.62, .56, .50, .44, .38, .32, .26], [.72, .66, .60, .54, .48, .42, .36], [.78, .72, .67, .61, .55, .49, .42], [.83, .77, .715, .66, .605, .55, .48], [.86, .80, .745, .69, .635, .58, .52], [.875, .82, .765, .71, .655, .60, .54], [.865, .81, .757, .705, .653, .60, .54], [.845, .79, .737, .685, .633, .58, .52], [.80, .745, .69, .635, .58, .525, .47], [.76, .70, .64, .58, .52, .46, .40]],
    DROP=[[0, .01, .03, .06, .09, .13, .20], [0, .005, .015, .03, .05, .08, .15], [0, .003, .01, .02, .035, .06, .12], [0, .003, .01, .02, .035, .06, .12], [0, .003, .01, .02, .035, .06, .12], [0, .003, .012, .025, .04, .07, .14], [0, .002, .008, .018, .035, .075, .15], [0, .002, .008, .02, .045, .09, .17], [0, .004, .014, .035, .07, .12, .20], [0, .006, .022, .05, .09, .14, .22], [0, .008, .03, .06, .10, .15, .22], [0, .01, .035, .07, .11, .16, .23]],
    TOP=[1.200, 1.208, 1.205, 1.14, 1.12, 1.10, 1.09, 1.075, 1.043, 1.011, .971, .931, .882, .836, .785, .73, .66],
    ROOF=[1.206, 1.2125, 1.2195, 1.2445, 1.2790, 1.329, 1.395, 1.4545, 1.5165, 1.5685, 1.6035, 1.6215, 1.623, 1.603, 1.569, 1.508, 1.433, 1.342, 1.24, 1.12, 1.03, .92],
    CROWN=[.040, .045, .124, .11, .085, .08, .08, .09, .10, .11],
    NOSE=[2.20, 2.27, 2.30, 2.305, 2.32, 2.331, 2.333, 2.318, 2.301, 2.301, 2.303, 2.304, 2.303, 2.300, 2.27],
    TAIL=[-2.15, -2.27, -2.34, -2.385, -2.41, -2.428, -2.446, -2.455, -2.42, -2.409, -2.3985, -2.3750, -2.3525, -2.3305, -2.3235, -2.332, -2.342, -2.346, -2.346],
    TS=[-2.27, -2.35, -2.392, -2.410, -2.409, -2.388], PF=[.16, .42, .30], PG=[.16, .42, .30], PR=[.15, .30, .45], PS=[.15, .30, .45])
class Shape: pass
S = Shape()
# alisar (Diogo, 28/12/2026): os valores medidos ficam como estão em modely_tab.json; ver com zebra.py
LISO = dict(YG=(.30, .10), DROP=(.16, .12), TOP=.10, NOSE=.025, TAIL=.025, TS=.05); PESO = {}; step = passo          # SIDE já vem liso do ajuste (lisa.py)
# guarda-lamas da frente, acima do meio da roda: a largura é a do nosso Model Y (2020–2024) (modelyc_tab.json), porque a peça preta à volta da roda é a
# mesma nos dois carros reais. A medida daqui ficava 2 a 5 cm estreita e era tapada com um "músculo" só por cima da roda, que acabava antes do farol e
# deixava uma cova (Diogo, 31/12/2026: "uma parte do juniper que parece distorcida/amolgada")
_LARGO = np.array(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'modelyc_tab.json')))['SIDE'], float)
def _guarda(SIDE):
    X, Z = np.meshgrid(XS, ZS, indexing='ij'); k = passo(1.05, 1.40, X) * passo(.50, .72, Z); return np.asarray(SIDE, float) * (1 - k) + _LARGO * k
def load(T):
    T = dict(T); T['SIDE'] = _guarda(T['SIDE']); ax = dict(SIDE=(XS, ZS), YG=(XG, ZG), DROP=(XD, YD), TOP=XT, NOSE=ZN, TAIL=ZR, TS=ZT_)
    for n, L in LISO.items(): T[n] = liso2(*ax[n], T[n], *L, PESO.get(n, 1.)) if isinstance(L, tuple) else liso1(ax[n], T[n], L, PESO.get(n, 1.))
    S.T = T; d = np.asarray(T['DROP'], float); d = d - d[:, :1]; S.SIDE = Tab(XS, ZS, T['SIDE']); S.YG = Tab(XG, ZG, T['YG']); S.DROP = Tab(XD, [-v for v in YD[:0:-1]] + YD, np.c_[d[:, :0:-1], d])   # espelhada: sem aresta a meio do carro
    for n, x in (('TOP', XT), ('ROOF', XR), ('CROWN', XC), ('TS', ZT_), ('NOSE', ZN), ('TAIL', ZR)): setattr(S, n, Line(list(zip(x, T[n]))))
    for n in ('PF', 'PG', 'PR', 'PS'): a, b, c = T[n]; setattr(S, n, lambda y, a=a, b=b, c=c: a * y ** 2 + b * y ** 4 + c * y ** 8)       # curva única: a direito ao meio, a fechar nos cantos
_f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'modely_tab.json')
load(json.load(open(_f)) if os.path.exists(_f) else INI)

def Ys(x, z): return S.SIDE(x, z)
def YG(x, z): return S.YG(x, z)
def Zt(x, y): return S.TOP(x) - S.DROP(x, np.abs(y))
def Zr(x, y): y = np.abs(y); return S.ROOF(x) - S.CROWN(x) * (y * y * 1.05 + .55 * y ** 4)
def Xf(y, z): k = step(.36, .72, z); return S.NOSE(z) - S.PF(y) * (1 - k) - S.PG(y) * k              # a planta da frente e a de trás mudam com a altura
def Xr(y, z): k = step(.50, .95, z); q = step(.46, .69, np.abs(y)) * step(.70, .62, z); return S.TAIL(z) * (1 - q) + S.TS(z) * q + S.PR(y) * (1 - k) + S.PS(y) * k
ZBX = Line([(-2.5, .290), (-2.35, .292), (-2.16, .278), (-1.95, .226), (-1.83, .180), (-1.6, .165), (0, .165), (1.6, .165), (1.88, .166), (1.95, .190), (2.07, .212), (2.17, .226), (2.25, .234), (2.40, .238)], mono=True)       # fundo, de lado
def Zb(x, y): return ZBX(x)
def rear(y, z):
    """face de trás já em distância (dividida pela inclinação), para o arredondado dos cantos sair regular"""
    e = 2e-3; a = Xr(y, z); gy, gz = (Xr(y + e, z) - Xr(y - e, z)) / (2 * e), (Xr(y, z + e) - Xr(y, z - e)) / (2 * e); return a, 1 / np.sqrt(1 + gy * gy + .5 * np.minimum(gz * gz, 1.5))
# ---- vincos da chapa: linhas onde a superfície faz aresta. ang: posição à volta do para-choques (0 = meio, ~1,2 = junto à roda)
def _vinco(P, L): x, v = np.array(P, float).T; return Line(list(zip(x, liso1(x, v, L))))
def ang(x, ay, s): return np.arctan2(ay, np.maximum(s * x - 1.5, .02))
def crest(v, up, dn, r=.003):
    """perfil de um vinco: 1 na linha, a descer para cima (up) e para baixo (dn); r arredonda a aresta"""
    t = np.sqrt(v * v + r * r) - r; return np.clip(1 - t / np.where(v > 0, up, dn), 0, 1) ** 3
NF = _vinco([(-.02, .690), (.17, .694), (.32, .699), (.48, .703), (.67, .712), (.78, .721), (.93, .732), (1.08, .744), (1.2, .752)], 0.07)      # frente: aresta por baixo da barra de luz e dos faróis
BL = _vinco([(-.02, .7145), (.18, .716), (.38, .717), (.52, .7185), (.62, .723), (.75, .732), (.84, .738), (.93, .745), (1.02, .754), (1.07, .761), (1.12, .768), (1.2, .775)], 0.07)      # frente: beira de baixo da barra de luz e dos faróis
BD = _vinco([(-.02, .024), (.3, .038), (.5, .046), (.75, .042), (1.0, .030), (1.12, .016), (1.2, .010)], 0.1)      # largura da prateleira entre essa beira e a aresta
VF = _vinco([(-.02, .441), (.2, .444), (.35, .447), (.5, .450), (.6, .453), (.7, .460), (.8, .472), (.9, .485), (1.0, .500), (1.1, .516)], 0.16)  # frente: vinco do para-choques, sobe até à roda
AB = _vinco([(-.02, .290), (.25, .296), (.45, .300), (.65, .300), (.8, .295), (1.1, .290)], 0.16)                                              # frente: aresta do lábio preto
PT = _vinco([(-.02, .698), (.3, .698), (.6, .698), (.75, .694), (.85, .688), (1.0, .672), (1.15, .657), (1.30, .640)], 0.16)                    # trás: de um lado ao outro, por cima do para-choques
CT = _vinco([(.78, .507), (.9, .499), (1.0, .492), (1.1, .483), (1.2, .475)], 0.1)                                                            # trás: prega curta no canto
OM = Line([(-1.1, .568), (-.88, .536), (-.57, .507), (-.22, .471), (.01, .448), (.23, .433), (.515, .413), (.73, .399), (.95, .384)], mono=True)    # lado: vinco de baixo das portas
CAM = Line([(.5, .866), (.95, .857), (1.2, .850)])                                                                                                 # lado: risco que sai da câmara
CORT = np.array([(1.092, .70), (1.082, .652), (1.067, .583), (1.0515, .521), (1.034, .457), (1.011, .400), (.985, .370), (.945, .356), (.86, .347), (.72, .344), (.55, .343)])      # frente: cortina de ar (ang, z)
CORTP = np.concatenate([spline(CORT, 5), [(.45, .343), (.45, .70)]])
AF = np.array([(1.905, .20), (1.907, .285), (1.907, .343), (1.900, .428), (1.880, .513), (1.849, .590), (1.804, .660), (1.750, .718), (1.686, .764), (1.609, .798), (1.530, .814), (1.453, .818), (1.375, .812), (1.295, .795), (1.224, .768), (1.156, .727), (1.096, .674), (1.049, .612), (1.014, .540), (.990, .469), (.974, .397), (.966, .326), (.962, .255), (.961, .18)])      # cavas: beira da chapa
AR = np.array([(-.961, .18), (-.961, .302), (-.966, .364), (-.980, .443), (-1.002, .515), (-1.040, .596), (-1.090, .668), (-1.152, .727), (-1.224, .771), (-1.296, .803), (-1.368, .820), (-1.440, .826), (-1.512, .821), (-1.586, .805), (-1.658, .779), (-1.728, .740), (-1.788, .690), (-1.844, .621), (-1.880, .556), (-1.906, .484), (-1.922, .419), (-1.929, .360), (-1.932, .20)])
AFi = np.array([(1.868, .15), (1.868, .250), (1.867, .342), (1.855, .435), (1.831, .513), (1.793, .586), (1.738, .656), (1.671, .714), (1.595, .755), (1.515, .776), (1.446, .781), (1.368, .775), (1.283, .751), (1.212, .713), (1.148, .662), (1.097, .597), (1.056, .526), (1.028, .455), (1.011, .369), (1.005, .280), (1.003, .15)])      # cavas: beira da abertura (o plástico preto fica entre as duas)
ARi = np.array([(-.997, .15), (-.999, .292), (-1.006, .378), (-1.023, .457), (-1.052, .536), (-1.095, .610), (-1.152, .676), (-1.222, .729), (-1.296, .764), (-1.368, .781), (-1.440, .787), (-1.512, .782), (-1.584, .765), (-1.656, .733), (-1.721, .685), (-1.777, .621), (-1.822, .549), (-1.854, .477), (-1.873, .405), (-1.883, .330), (-1.885, .15)])
def _arc(A, c): A = spline(A, 5); q = A - [c, TR]; t = np.arctan2(q[:, 1], q[:, 0]); r = np.hypot(*q.T); o = np.argsort(t); return t[o], r[o]
ARC = [(c, *_arc(A, c)) for A, c in ((AF, WB), (AR, -WB))]
def flare(x, z):
    """distância para fora do rebordo da cava mais próxima"""
    d = np.full(np.shape(x), 9.)
    for c, t, r in ARC: a = np.arctan2(z - TR, x - c); d = np.where(np.abs(x - c) < .78, np.hypot(x - c, z - TR) - np.interp(a, t, r, period=2 * np.pi), d)
    return d
def _suave(t, r, s=.22):
    g = np.linspace(-np.pi, np.pi, 721)[:-1]; v = np.interp(g, t, r, period=2 * np.pi); k = np.exp(-.5 * (((g + np.pi) % (2 * np.pi) - np.pi) / s) ** 2); k /= k.sum(); return np.r_[g, np.pi], (lambda q: np.r_[q, q[0]])(np.real(np.fft.ifft(np.fft.fft(v) * np.fft.fft(np.roll(k, -360)))))
ARCS = [(c, *_suave(t, r)) for c, t, r in ARC]
def arco(x, z):
    """distância ao arco da roda, sem as esquinas da linha medida"""
    d = np.full(np.shape(x), 9.)
    for c, t, r in ARCS: d = np.where(np.sign(x) == np.sign(c), np.hypot(x - c, z - TR) - np.interp(np.arctan2(z - TR, x - c), t, r), d)
    return d
GUARDA = [.0, .0]          # músculo do guarda-lamas, da frente e de trás: quanto a chapa alarga no alto do arco da roda
def musculo(x, z): return np.where(x > 0, GUARDA[0], GUARDA[1]) * step(.20, -.02, arco(x, z)) * step(.68, .82, z) * step(.995, .85, z)
class Grid:
    """função de dois argumentos guardada numa grelha fina (muito mais rápida do que medir a distância à linha de cada vez)"""
    def __init__(s, f, lo, hi, h, blur=0): s.lo, s.h = np.array(lo), h; n = [int((b - a) / h) + 2 for a, b in zip(lo, hi)]; P = np.stack(np.meshgrid(*[a + h * np.arange(k) for a, k in zip(lo, n)], indexing='ij'), -1).reshape(-1, 2); s.c = spline_filter(gaussian_filter(f(P).reshape(n), blur, mode='nearest') if blur else f(P).reshape(n), 3)          # blur: alisa as arestas, em quadrados da grelha
    def __call__(s, q): return map_coordinates(s.c, ((q - s.lo) / s.h).T, order=3, prefilter=False, mode='nearest')
_CO = Grid(lambda q: np.where(inside(q, CORTP), 1, -1) * dist(q, CORTP, True), (.40, .28), (1.30, .76), .004)      # positiva por dentro da cortina de ar
def cortina(s, z): return _CO(np.stack([s, z], -1))
# a aba do canto passa por cima da reentrância, com a entrada de ar preta por baixo dela, como no carro (Diogo, 31/12/2026: "as entradas de ar estão brancas, não pretas"):
# a parede começa ABA(z) para lá da linha, e a aba (modely_skin.py) cobre-a até à linha. LISO: a chapa como se a reentrância não existisse, que é onde a aba assenta
LISO = [False]
def ABA(z): return .014 * step(.372, .420, z) * step(.668, .645, z)
def cortina2(s, z): return cortina(s, z) + ABA(z)
def relief(x, ay, z):
    """quanto a chapa sobressai (metros) por causa dos vincos"""
    D = np.zeros(np.shape(x)); m = (x > 1.72) & (z < .80)
    if m.any():
        X, Y, Z = x[m], ay[m], z[m]; s = ang(X, Y, 1); D[m] += (.010 + .004 * step(.2, .6, s)) * step(1.25, .85, s) * crest(Z - VF(s), .14, .10, .007) 
        d = cortina(s, Z); D[m] -= (not LISO[0]) * step(0, .013, cortina2(s, Z)) * (.026 * np.exp(-np.maximum(d - .012, 0) / .070) + .010 * np.exp(-np.maximum(d, 0) / .030) * step(.385, .43, Z) * step(.600, .565, Z)) * step(.68, .92, s) * step(-.003, -.024, Z - (.625 + (s - .69) * .071))
    m = (x < -1.72) & (z < .95)
    if m.any(): X, Y, Z = x[m], ay[m], z[m]; s = ang(X, Y, -1); D[m] += .007 * step(1.32, 1.10, s) * crest(Z - PT(s), .10, .16) 
    m = (z < 1.0) & (ay > .60)
    if m.any():
        X, Z = x[m], z[m]; D[m] += .015 * step(.98, .72, X) * step(-1.12, -.80, X) * crest(Z - OM(X), .20, .15, .004) + .0028 * step(.55, .85, X) * step(1.25, 1.1, X) * crest(Z - CAM(X), .05, .05)
        D[m] += musculo(X, Z)
        D[m] += .13 * soft(.054 - np.maximum(flare(X, Z), -.012), .012) * step(.16, .34, Z)                   # friso à volta das cavas: dobra com raio maior do que a malha, para o reflexo não serrilhar
    return D
def _upper(x, y, z):
    ay = np.sqrt(y * y + 1e-8)
    w = fair(ay - Ys(x, z), (x - Xf(y, z)) * .93, .035 + .05 * step(.55, .82, ay))                             # lados + frente
    a = fair(w, (z - Zt(x, y)) * (.97 - .10 * step(1.7, 2.2, x)), .045 + .02 * step(1.6, 1.2, x) - .030 * step(1.95, 2.15, x))                      # + capô e ombros
    m = (x > 1.76) & (z > .58) & (z < .86)                                                                        # prateleira por baixo da barra de luz e dos faróis: quase deitada, acaba numa aresta viva
    if np.any(m):
        t = ang(x[m], ay[m], 1); k = step(1.20, 1.08, t); dd = -w[m] / BD(t); zs = NF(t) + (BL(t) - NF(t)) * np.clip(dd, -1, 1) - .05 * np.maximum(dd - 1, 0); q = fair(w[m], (z[m] - zs) * .9, .0045); a = np.array(a); k = k * step(.58, .64, z[m]); a[m] = a[m] * (1 - k) - fair(-a[m], -q, .004) * k
    b = fair((ay - YG(x, z)) * .88, (z - Zr(x, y)) * (.82 + .16 * step(.7, 0, x)), .055) + 1.5 * soft(x - 1.40, .02) * (x > 1.28)                    # vidros + tejadilho, até ao para-brisas
    return -fair(-a, -b, .016 + .03 * step(-.4, -1.0, x) + .03 * step(-1.1, -1.9, x) + .02 * step(.8, 1.0, x)), ay
def F(P):
    x, y, z = P.T; c, ay = _upper(x, y, z); r, k = rear(y, z)
    return smax(fair(c, (r - x) * k, .008 + .060 * step(.46, .74, ay)) - relief(x, ay, z), Zb(x, y) - z, .012 + .012 * step(1.9, 2.1, x))
def F0(P):
    LISO[0] = True
    try: return F(P)
    finally: LISO[0] = False
def edge(P):
    """aresta de trás do spoiler: negativa por cima, positiva na face de trás"""
    x, y, z = P.T; c, _ = _upper(x, y, z); r, k = rear(y, z); return (r - x) * k - c
