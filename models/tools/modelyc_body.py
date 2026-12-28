"""Superfície da carroçaria do Model Y (2020–2024), desenhada de raiz. x frente, y esquerda, z cima (metros); origem a meio dos eixos, no chão.
O habitáculo, as portas, os vidros e as cavas são os do Model Y (2025+) nosso (modely_body.py): no carro real são as mesmas peças e as
fotografias confirmaram-no (diferenças de milímetros). O nariz, o capô à frente, a tampa da mala e os dois para-choques são outros e estão
aqui. Medidas da Tesla: 4751 mm de comprimento, 1921 de largura, 1624 de altura, 2890 entre eixos. Linhas medidas em sete fotografias com as
câmaras calculadas em conjunto; as tabelas (modelyc_tab.json) são o ajuste desta fórmula a esses pontos. Nenhuma peça foi copiada."""
import numpy as np, json, os
from surf import *
from modely_body import WB, TR, ang, crest, OM, CAM, AR, ARi, _arc, XS, ZS, XG, ZG, XD, YD, XT, XR, XC
import modely_body as N0
# cava da frente: a beira de trás é a do 2025+; a de diante é mais recolhida
_AFF = np.array([(.18, 1.902), (.258, 1.9045), (.348, 1.904), (.436, 1.890), (.52, 1.859), (.596, 1.813), (.665, 1.757), (.729, 1.694), (.775, 1.620), (.805, 1.535)])
AF = np.concatenate([[(1.902, .20)], _AFF[1:, ::-1], N0.AF[N0.AF[:, 0] < 1.46]])
AFi = np.array([(x - (.0 if x < 1.5 else np.interp(z, [.25, .348, .436, .52, .596, .665, .729, .78], [.003, .004, .008, .018, .030, .036, .034, .015])), z) for x, z in N0.AFi])
ARC = [(c, *_arc(A, c)) for A, c in ((AF, WB), (AR, -WB))]
def flare(x, z):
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
ZN = [.10, .155, .173, .19, .207, .225, .242, .259, .272, .284, .31, .345, .38, .410, .432, .466, .50, .535, .570, .604, .639, .673, .705, .76, .95]                        # nariz, de perfil
ZR = [.10, .20, .237, .272, .29, .307, .325, .342, .377, .412, .447, .482, .534, .569, .604, .639, .674, .700, .726, .761, .796, .848, .900, .953, .990, 1.005, 1.04, 1.075, 1.11, 1.145, 1.18, 1.214, 1.32]    # traseira, de perfil
ZT_ = [.10, .25, .40, .55, .66, .75]
_J = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'modely_tab.json')))
INI = {k: _J[k] for k in ('SIDE', 'YG', 'DROP', 'TOP', 'ROOF', 'CROWN', 'PF', 'PG', 'PR', 'PS')} | dict(
    NOSE=[1.95, 2.092, 2.174, 2.217, 2.250, 2.275, 2.293, 2.303, 2.296, 2.288, 2.291, 2.300, 2.305, 2.309, 2.312, 2.303, 2.295, 2.292, 2.295, 2.299, 2.302, 2.305, 2.310, 2.32, 2.35],
    TAIL=[-1.95, -2.113, -2.240, -2.333, -2.377, -2.412, -2.403, -2.390, -2.409, -2.424, -2.437, -2.445, -2.450, -2.443, -2.443, -2.443, -2.440, -2.434, -2.416, -2.400, -2.389, -2.381, -2.375, -2.372, -2.374, -2.386, -2.374, -2.363, -2.353, -2.356, -2.368, -2.383, -2.39],
    TS=[-2.16, -2.27, -2.36, -2.41, -2.425, -2.41])
# ---- alisar (Diogo, 28/12/2026: "o nosso chassi dá a ideia de ter ondas pelo reflexo da luz"). Cada valor medido tem 2 a 5 mm de erro; a chapa passa
# o mais perto possível deles com a curvatura a mudar devagar. Ver com zebra.py. Os valores medidos ficam como estão em modelyc_tab.json
def step(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * t * (t * (6 * t - 15) + 10)          # sem degraus na curvatura
def _dif(x, o=3):
    x = np.asarray(x, float); M, n = np.eye(len(x)), len(x)
    for k in range(1, o + 1): M = np.diff(M, axis=0) / ((x[k:] - x[:-k]) / k)[:, None]
    return M * np.sqrt((x[o:] - x[:-o]) / o * n / np.ptp(x))[:, None]
def liso1(x, v, L, w=1.):
    D = _dif(x) * L ** 3; W = np.diag(np.ones(len(x)) * w); return np.linalg.solve(W + D.T @ D, W @ np.asarray(v, float))
def liso2(x, y, T, Lx, Ly):
    T = np.asarray(T, float); a, c = T.shape; Dx, Dy = np.kron(_dif(x) * Lx ** 3, np.eye(c)), np.kron(np.eye(a), _dif(y) * Ly ** 3); return np.linalg.solve(np.eye(a * c) + Dx.T @ Dx + Dy.T @ Dy, T.ravel()).reshape(a, c)
LISO = dict(SIDE=(.45, .075), YG=(.30, .10), DROP=(.16, .12), TOP=.10, NOSE=.050, TAIL=.045, TS=.05)
_HX = [1.05, 1.20, 1.30, 1.40, 1.50, 1.60, 1.70, 1.80, 1.85, 1.90, 1.95, 2.00, 2.05, 2.10, 2.15, 2.20, 2.26, 2.34, 2.42]; _HM = liso1(_HX, np.array([0, 0, 0, -2.5, -6, -4, -1, -1, -3, -7, -10, -10, -7.5, -3, 1, 4, 9, 9, 6]) / 1000, .05)
HM = Line(list(zip(_HX, _HM)))
class Shape: pass
S = Shape()
def load(T):
    T = dict(T); T['TOP'] = np.asarray(T['TOP'], float) + np.where((np.array(XT) > 1.05) & (np.array(XT) < 2.42), HM(np.clip(XT, 1.05, 2.42)), 0); ax = dict(SIDE=(XS, ZS), YG=(XG, ZG), DROP=(XD, YD), TOP=XT, NOSE=ZN, TAIL=ZR, TS=ZT_)
    for n, L in LISO.items():
        if L: T[n] = liso2(*ax[n], T[n], *L) if isinstance(L, tuple) else liso1(ax[n], np.asarray(T[n]) + (.004 * step(.14, .26, np.array(ZN)) * (step(.62, .46, np.array(ZN)) + step(.52, .42, np.array(ZN))) if n == 'NOSE' else .024 * step(.50, .385, np.array(ZR)) if n == 'TAIL' else 0), L, np.where(np.array(ax[n]) < .30, 30., 1.) if n in ('NOSE', 'TAIL') else 1.)
    S.T = T; d = np.asarray(T['DROP'], float); d = d - d[:, :1]; S.SIDE = Tab(XS, ZS, T['SIDE']); S.YG = Tab(XG, ZG, T['YG']); S.DROP = Tab(XD, [-v for v in YD[:0:-1]] + YD, np.c_[d[:, :0:-1], d])
    for n, x in (('TOP', XT), ('ROOF', XR), ('CROWN', XC), ('TS', ZT_), ('NOSE', ZN), ('TAIL', ZR)): setattr(S, n, Line(list(zip(x, T[n]))))
    for n in ('PF', 'PG', 'PR', 'PS'): a, b, c = T[n]; setattr(S, n, lambda y, a=a, b=b, c=c: a * y ** 2 + b * y ** 4 + c * y ** 8)
_f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'modelyc_tab.json')
load(json.load(open(_f)) if os.path.exists(_f) else INI)

def Ys(x, z): return S.SIDE(x, z)
def YG(x, z): return S.YG(x, z)
# capô: correção em altura, por comprimento e largura. A tabela do ajuste fazia uma lomba ao lado dos faróis e uma covinha antes do nariz (Diogo, 27/12/2026: "esta silhueta na frente parece-me estranha")
_dy = [0, .05, .10, .15, .20, .25, .30, .35, .40, .45, .52, .60, .95]; DESCE = Line(list(zip(_dy, liso1(_dy, np.array([7, 8, 10, 12, 12, 10, 6, 3, 1, 3, 20, 20, 20]) / 1000, .035))))
def Zt(x, y):
    a = np.abs(y); x0 = x; e = step(.62, .40, a) * (ARCO(a) - S.PG(y)); x = x + e * step(-.015, .075, x - 2.250 + ARCO(a)); q = np.clip(x, 1.05, 2.42)          # para lá da junta, a ponta do capô acompanha o arco
    return S.TOP(x) - HM(q) * step(.36, .66, a) - S.DROP(x, a) - DESCE(a) * step(.66, .48, a) * step(2.252, 2.314, x0 + ARCO(a))          # entre a junta e a aresta, o capô desce até à altura medida
def Zr(x, y): y = np.abs(y); return S.ROOF(x) - S.CROWN(x) * (y * y * 1.05 + .55 * y ** 4)
# frente vista de cima: um só arco, a toda a altura do para-choques (Diogo, 28/12/2026: "não faz um arco suave", "parece que é reto em vez de curvado").
# Contorno medido numa fotografia tirada a direito de cima (drone.py) e nos nevoeiros e na aresta, em três fotografias. Sem pontos: só potências, para não ondular
_AR = (.300, .205, 5.0)
def ARCO(y): y = np.abs(y); return _AR[0] * y ** 2 + _AR[1] * y ** _AR[2]
def _wa(z): return step(.86, .70, z)          # por cima, ao lado dos faróis, manda a forma medida
def Xf(y, z): k = step(.40, .72, z); w = _wa(z); return S.NOSE(z) - (S.PF(y) * (1 - k) + S.PG(y) * k) * (1 - w) - ARCO(y) * w
# para-choques de trás, visto de cima: mais arredondado do que o ajuste o deixou. Visto de lado, por baixo do vinco saía 4 a 5 cm a mais (Diogo, 28/12/2026: a câmara dessa fotografia estava mal calculada)
def PLR(y): return .043 * step(.04, .50, y) * step(.84, .46, y)
def PLZ(z): return step(.92, .54, z)
def Xr(y, z): k = step(.50, .95, z); q = step(.46, .69, np.abs(y)) * step(.70, .62, z); return S.TAIL(z) * (1 - q) + S.TS(z) * q + S.PR(y) * (1 - k) + S.PS(y) * k + PLR(np.abs(y)) * PLZ(z)
ZBX = Line([(-2.5, .292), (-2.35, .275), (-2.20, .250), (-2.05, .243), (-1.93, .232), (-1.83, .190), (-1.6, .165), (0, .165), (1.6, .160), (1.85, .140), (1.95, .138), (2.05, .146), (2.15, .172), (2.25, .210), (2.40, .225)], mono=True)       # fundo, de lado, junto às rodas
ZBM = Line([(1.5, .165), (1.75, .185), (1.95, .205), (2.15, .215), (2.40, .228)], mono=True)                                                          # e a meio da frente: o lábio preto é baixo e só desce ao pé das rodas
LABT = Line([(-.1, .3035), (0, .3035), (.10, .3037), (.17, .3055), (.235, .3125), (.285, .3230), (.335, .3335), (.386, .3395), (.45, .3415), (.512, .3405), (.56, .3380), (.61, .3345), (.71, .3215)], mono=True)          # lábio do difusor, beira de cima …
LABB = Line([(-.1, .2845), (0, .2845), (.10, .2850), (.17, .2870), (.235, .2945), (.285, .3060), (.335, .3185), (.386, .3260), (.45, .3290), (.512, .3285), (.56, .3260), (.61, .3225), (.71, .3090)], mono=True)          # … e de baixo
def Zb(x, y):
    q = ZBX(x); m = np.asarray(x) > 1.5; k = step(.70, .98, ang(x, np.abs(y), 1)) if np.ndim(y) else step(.70, .98, np.where(m, .4, 1.)); t = step(.805, .670, np.abs(y)) * step(-1.98, -2.16, x); return np.where(m, ZBM(x) * (1 - k) + q * k, q * (1 - t) + (LABB(np.abs(y)) + .006) * t)          # atrás, a carroçaria acaba no lábio
def rear(y, z):
    e = 2e-3; a = Xr(y, z); gy, gz = (Xr(y + e, z) - Xr(y - e, z)) / (2 * e), (Xr(y, z + e) - Xr(y, z - e)) / (2 * e); return a, 1 / np.sqrt(1 + gy * gy + .5 * np.minimum(gz * gz, 1.5))
def _vinco(P, L): x, v = np.array(P, float).T; return Line(list(zip(x, liso1(x, v, L))))
# ---- vincos. ang: posição à volta do para-choques (0 = meio, ~1,2 = junto à roda)
NF = _vinco([(-.02, .7060), (0, .7060), (.12, .7045), (.245, .7000), (.365, .6940), (.484, .6840), (.56, .6700), (.64, .6585), (.74, .6555), (.88, .6600), (1.0, .6720), (1.16, .6950)], .07)          # frente: aresta do nariz; mergulha por baixo dos faróis e volta a subir
VF = _vinco([(-.02, .430), (.25, .430), (.40, .431), (.50, .435), (.62, .447), (.72, .4615), (.80, .4705), (.90, .4765), (1.02, .4835), (1.2, .490)], 0.16)          # frente: aresta por cima da entrada de ar, segue pela beira de cima dos nevoeiros
AB = _vinco([(-.02, .2595), (.3, .261), (.5, .2635), (.7, .266), (.9, .268), (1.2, .270)], 0.16)                                                    # frente: aresta do lábio, por baixo da entrada de ar
PT = _vinco([(-.02, .704), (.25, .705), (.42, .704), (.57, .702), (.68, .700), (.80, .697), (.95, .688), (1.10, .674), (1.30, .652)], 0.16)          # trás: aresta de um lado ao outro, acima do para-choques
LIP = Line([(-.02, .9905), (.30, .9905), (.39, .9905), (.45, .9887), (.506, .9866), (.540, .9840), (.560, .9792), (.576, .9722), (.591, .9627), (.605, .9535), (.63, .9525), (.80, .953)], mono=True)          # beira de baixo da tampa e dos farolins (é a mesma linha), por largura
# canto da frente: por fora e por baixo do farol faltavam 2 a 3 cm de chapa, só se nota visto de cima (Diogo, 28/12/2026). Medido em três fotografias
# (canto_frente.py). Linhas: posição à volta do para-choques (ang); colunas: altura; milímetros para fora
_CS = [0, .25, .45, .62, .78, .92, 1.05, 1.18, 1.32, 1.50]; _CZ = [.20, .32, .42, .49, .555, .62, .67, .715, .76, .84, .92, 1.0]
_CV = [[0] * 12] * 10
CANTO_F = Tab(_CS, _CZ, liso2(_CS, _CZ, np.array(_CV) / 1000, .09, .020))
def relief(x, ay, z):
    D = np.zeros(np.shape(x)); m = (x > 1.55) & (z < 1.0) & (z > .16)
    if m.any(): D[m] += CANTO_F(ang(x[m], ay[m], 1), z[m]) * step(1.55, 1.80, x[m]) * step(1.0, .93, z[m]) * step(.16, .24, z[m]) * (1 - (1 - step(.45, .70, ay[m])) * (1 - step(1.75, 2.02, x[m])))          # nada no meio do capô
    m = (x > 1.72) & (z < .86)
    if m.any():
        X, Y, Z = x[m], ay[m], z[m]; s = ang(X, Y, 1); D[m] += .006 * step(.02, .60, s) * step(1.25, .80, s) * crest(Z - NF(s), .10, .14, .004) + (.0035 + .0045 * step(.15, .80, s)) * step(1.25, .95, s) * crest(Z - VF(s), .11, .06, .009)
    m = (x < -1.72) & (z < 1.05)
    if m.any():
        X, Y, Z = x[m], ay[m], z[m]; s = ang(X, Y, -1); D[m] += .0050 * step(1.30, .80, s) * crest(Z - PT(s), .10, .16)
        D[m] += .003 * step(.45, .78, s) * step(1.30, 1.02, s) * step(.69, .58, Z) * step(.26, .42, Z)          # esquina do para-choques: desce à largura do vinco, sem recolher por baixo dele (Diogo, 27/12/2026)
        D[m] += .0055 * step(.25, .60, s) * step(1.20, .85, s) * np.sin(np.pi * np.clip((Z - .675) / .285, 0, 1)) ** 2          # e, por cima do vinco, alarga aos poucos desde o farolim
        v = Z - LIP(Y); D[m] -= .020 * step(0, -.007, v) * step(-.20, -.02, v) * step(.600, .50, Y)                                  # por baixo da aba a tampa recua
    m = (z < 1.0) & (ay > .60)
    if m.any():
        X, Z = x[m], z[m]; D[m] += .015 * step(.98, .72, X) * step(-1.12, -.80, X) * crest(Z - OM(X), .20, .15, .004) + .0028 * step(.55, .85, X) * step(1.25, 1.1, X) * crest(Z - CAM(X), .05, .05)
        fl = arco(X, Z); D[m] += np.where(X > 0, .026, .007) * step(.20, -.02, fl) * step(.68, .82, Z) * step(.995, .85, Z)          # guarda-lamas: no alto do arco, ao lado do farol, faltavam 1,5 a 3 cm (Diogo, 28/12/2026; pontos cava_ff e gu)
        D[m] += .13 * soft(.054 - np.maximum(flare(X, Z), -.012), .012) * step(.16, .34, Z) * step(.999, .93, Z)
    return D
def NT(x, ay):
    """raio da dobra entre o capô e o nariz: viva a meio, larga por cima dos faróis"""
    s = ang(x, ay, 1); k = step(1.70, 1.95, x); return (.045 + .02 * step(1.6, 1.2, x)) * (1 - k) + k * (.0035 + .004 * step(.35, .60, s) + .056 * step(.52, .90, s))
def _upper(x, y, z):
    ay = np.sqrt(y * y + 1e-8)
    w = fair(ay - Ys(x, z), (x - Xf(y, z)) * .93, .035 + .05 * step(.55, .82, ay))
    a = fair(w, (z - Zt(x, y)) * (.97 - .10 * step(1.7, 2.2, x)), NT(x, ay))
    b = fair((ay - YG(x, z)) * .88, (z - Zr(x, y)) * (.82 + .16 * step(.7, 0, x)), .055) + 1.5 * soft(x - 1.40, .02) * (x > 1.28)
    return -fair(-a, -b, .016 + .03 * step(-.4, -1.0, x) + .03 * step(-1.1, -1.9, x) + .02 * step(.8, 1.0, x)), ay
def F(P):
    x, y, z = P.T; c, ay = _upper(x, y, z); r, k = rear(y, z)
    return smax(fair(c, (r - x) * k, .0105 + .060 * step(.52, .76, ay)) - relief(x, ay, z), Zb(x, y) - z, .012 + .012 * step(1.9, 2.1, x))
def edge(P):
    """aresta de trás do spoiler: negativa por cima, positiva na face de trás"""
    x, y, z = P.T; c, _ = _upper(x, y, z); r, k = rear(y, z); return (r - x) * k - c
