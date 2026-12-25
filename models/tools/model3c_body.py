"""Superfície da carroçaria do Model 3 (2017–2023), desenhada de raiz. x frente, y esquerda, z cima (metros); origem a meio dos eixos, no chão.
O habitáculo, as portas e as cavas são os do Model 3 (2024+) nosso (model3_body.py): no carro real são as mesmas peças, e as fotografias
confirmaram-no. O nariz, os ombros, a tampa da mala e os dois para-choques são outros e estão aqui. Medidas da Tesla: 4694 mm de comprimento
(841 mm à frente do eixo, 978 mm atrás), 1443 mm de altura. Linhas medidas em oito fotografias calculadas em conjunto. Nenhuma peça foi copiada."""
import numpy as np
from surf import *
from model3_body import ZC, fold, YG, AF, AR, flare, ang, crest, OM, basis, Grid, XS, ZS, SIDE as _S, DROP as _D, XT, YT

TOP = Line([(2.30, .575), (2.262, .606), (2.213, .638), (2.147, .673), (2.059, .714), (1.971, .752), (1.883, .787), (1.795, .816), (1.707, .840), (1.531, .874), (1.355, .897), (1.179, .914), (1.0, .925), (.8, .930), (.4, .93), (0, .93), (-.8, .93), (-1.6, .93), (-2.4, .93)])
ROOF = Line([(1.40, .740), (1.28, .822), (1.126, .922), (1.002, 1.000), (.914, 1.055), (.825, 1.107), (.737, 1.154), (.648, 1.197), (.56, 1.236), (.383, 1.300), (.206, 1.351), (.028, 1.390), (-.150, 1.417), (-.327, 1.434), (-.504, 1.4425), (-.682, 1.441), (-.86, 1.430),
             (-1.037, 1.411), (-1.216, 1.387), (-1.395, 1.353), (-1.574, 1.305), (-1.70, 1.262), (-1.83, 1.212), (-1.96, 1.160), (-2.06, 1.122), (-2.15, 1.092), (-2.24, 1.066), (-2.32, 1.048), (-2.40, 1.035), (-2.6, 1.01)])
CROWN = Line([(-2.6, .16), (-2.36, .150), (-2.2, .125), (-2.05, .105), (-1.9, .100), (-1.7, .105), (-1.3, .108), (-.6, .098), (0, .100), (.5, .110), (1.0, .120), (1.4, .125)])
def Zr(x, y): y = np.abs(y); return ROOF(x) - CROWN(x) * (y * y * 1.05 + .55 * y ** 4)
# ---- lados: iguais ao Highland a meio; os cantos de trás são mais cheios e os da frente recuam mais acima
XC = [-2.50, -2.20, -2.03, -1.90, -1.78, -1.65, -1.4375, -1.15, -.80, -.24, .35, .85, 1.15, 1.4375, 1.70, 1.95, 2.30]
def _rows():
    T = np.array([[float(_S(np.array([x]), np.array([z]))[0]) for z in ZS] for x in XC])
    add = {1: (-.010, -.004, .004, .008, .008, .006, .004, .004, .004, .002, 0), 2: (0, .006, .014, .020, .022, .018, .010, .008, .010, .012, .01), 3: (.004, .012, .022, .028, .030, .024, .014, .010, .014, .018, .014), 4: (.004, .010, .018, .022, .024, .020, .012, .008, .010, .014, .012), 5: (.002, .004, .008, .010, .010, .008, .004, .002, .004, .006, .006),
           14: (0, .002, .004, .006, .008, .000, -.010, -.010, -.004, 0, 0), 15: (.004, .008, .016, .022, .022, -.004, -.028, -.034, -.03, -.03, -.03)}
    for i, a in add.items(): T[i] += a
    return T
SIDE = Tab(XC, ZS, _rows(), 2e-4)
def Ys(x, z): return SIDE(x, z) + fold(x, z)
# ---- capô e ombros
XD = [-2.5, -2.1, -1.7, -1.3, -.8, 0, .8, 1.1, 1.4375, 1.75, 1.9, 2.0, 2.1, 2.2, 2.35]
DROP = Tab(XD, YT, [[float(_D(np.array([x]), np.array([y]))[0]) for y in YT] for x in XD[:9]] + [
    [0, .003, .013, .021, .027, .042, .082, .14],
    [0, .004, .017, .031, .044, .068, .118, .18],
    [0, .005, .025, .047, .073, .108, .165, .235],
    [0, .008, .040, .079, .122, .172, .238, .31],
    [0, .013, .060, .118, .175, .236, .310, .39],
    [0, .018, .078, .150, .218, .29, .37, .45]], 1e-5)
def Zt(x, y): return TOP(x) - DROP(x, np.abs(y))
# ---- frente e traseira: perfil a meio (sem a entrada de ar e sem o recuo por baixo da aba da mala) e recuo para os lados
NOSE = Line([(.05, 1.80), (.10, 1.95), (.125, 2.070), (.146, 2.176), (.164, 2.212), (.183, 2.240), (.200, 2.2595), (.215, 2.2645), (.235, 2.2645), (.27, 2.266), (.31, 2.270), (.340, 2.271), (.373, 2.2625), (.406, 2.258), (.445, 2.260), (.488, 2.268), (.531, 2.2755), (.569, 2.2785), (.62, 2.282), (.75, 2.29)])
TAIL = Line([(.05, -1.80), (.10, -1.93), (.157, -2.110), (.19, -2.200), (.225, -2.290), (.26, -2.345), (.30, -2.366), (.341, -2.3765), (.369, -2.386), (.413, -2.388), (.441, -2.3965), (.48, -2.408), (.525, -2.4155), (.553, -2.4155), (.575, -2.411), (.595, -2.396), (.632, -2.368), (.68, -2.354), (.76, -2.352), (.82, -2.354), (.850, -2.356), (.870, -2.3545), (.892, -2.345), (.931, -2.334), (.965, -2.330), (.998, -2.334), (1.02, -2.343), (1.045, -2.357), (1.10, -2.36)])
NOSC = Line([(.05, 1.80), (.10, 1.98), (.125, 2.11), (.146, 2.195), (.170, 2.232), (.200, 2.2535), (.235, 2.2620), (.28, 2.2655), (.34, 2.2665), (.406, 2.2640), (.488, 2.2680), (.569, 2.2785), (.75, 2.29)])          # nos cantos o perfil é mais direito
def Xf(y, z): y = np.abs(y); k = step(.45, .80, y); return NOSE(z) * (1 - k) + NOSC(z) * k - .36 * y ** 2 - .12 * y ** 4
def Xr(y, z): y = np.abs(y); a = .385 - .015 * step(.60, .76, z) + .05 * step(.88, 1.0, z); return TAIL(z) + a * y ** 2 + .01 * y ** 4 + 1.6 * step(.62, .40, z) * soft(y - .66, .03) ** 2
def Zb(x, y): return .135 - .008 * step(1.70, 1.85, x) + .03 * step(-1.9, -2.4, x)
def rear(y, z):
    e = 2e-3; a = Xr(y, z); gy, gz = (Xr(y + e, z) - Xr(y - e, z)) / (2 * e), (Xr(y, z + e) - Xr(y, z - e)) / (2 * e); return a, 1 / np.sqrt(1 + gy * gy + .5 * gz * gz)
# ---- vincos
NF = Line([(-.02, .574), (.28, .570), (.45, .556), (.60, .524), (.72, .512), (.85, .524), (1.0, .548), (1.16, .575)], mono=True)
VF = Line([(-.02, .333), (.25, .333), (.47, .333), (.69, .334), (.85, .337), (1.03, .342), (1.2, .346)], mono=True)
AB = Line([(-.02, .218), (.25, .2175), (.47, .216), (.69, .213), (.85, .210), (1.03, .207), (1.2, .205)], mono=True)
PT = Line([(-.02, .553), (.30, .551), (.52, .546), (.70, .538), (.87, .528), (1.03, .518), (1.19, .508)], mono=True)
CT = Line([(-.02, .391), (.30, .388), (.52, .382), (.70, .374), (.87, .364), (1.03, .354), (1.19, .345)], mono=True)
YPIL = Line([(.244, .743), (.255, .778), (.272, .799), (.293, .815), (.319, .828), (.340, .834), (.387, .839), (.436, .848)], mono=True)       # beira da coluna do canto da frente, por altura
LIP = Line([(-.02, .8435), (.20, .840), (.30, .8355), (.376, .832), (.417, .830), (.465, .8275), (.500, .825), (.522, .8215), (.540, .8165), (.558, .809), (.576, .8000), (.597, .7885), (.62, .784)], mono=True)       # beira de baixo da tampa e dos farolins (é a mesma linha), por largura
def relief(x, ay, z):
    D = np.zeros(np.shape(x)); m = (x > 1.80) & (z < .75)
    if m.any():
        X, Y, Z = x[m], ay[m], z[m]; s = ang(X, Y, 1)
        D[m] += .005 * step(.10, .45, s) * step(1.10, .80, s) * crest(Z - NF(s), .10, .13, .020) + .006 * step(1.10, .95, s) * crest(Z - VF(s), .10, .05)
    m = (x < -1.80) & (z < .95)
    if m.any():
        X, Y, Z = x[m], ay[m], z[m]; s = ang(X, Y, -1); D[m] += .010 * step(1.24, 1.05, s) * crest(Z - PT(s), .09, .16) + .006 * step(1.16, .98, s) * crest(Z - CT(s), .035, .07)
        v = Z - LIP(Y); D[m] -= .031 * step(0, -.007, v) * step(-.24, -.02, v) * step(.585, .44, Y)                       # por baixo da aba (e da ponta dos farolins) a tampa recua
    m = (z < .95) & (ay > .55)
    if m.any():
        X, Z = x[m], z[m]; k = step(1.02, .93, X) * step(-1.28, -.75, X); D[m] += k * (.0032 + .0022 * step(.0, .9, X)) * crest(Z - OM(X), .085, .10, .004 + .010 * step(.6, -.4, X)); D[m] += .13 * soft(.054 - np.maximum(flare(x[m], z[m]), -.012), .012) * step(.10, .28, z[m])          # dobra com raio maior do que a malha e sem quebra na própria beira: o reflexo não serrilha
    return D
def NT(x, ay): s = ang(x, ay, 1); k = step(1.65, 1.90, x); return (.045 + .055 * step(.9, 1.5, x)) * (1 - k) + k * (.030 + .030 * step(.12, .45, s) + .020 * step(.45, .80, s))
def _upper(x, y, z):
    ay = np.sqrt(y * y + 1e-8); w = fair(ay - Ys(x, z), (x - Xf(y, z)) * (1 - .22 * step(.45, .85, ay)), .035 + .06 * step(.55, .80, ay))
    a = fair(w, z - Zt(x, y), NT(x, ay) + .03 * step(-1.2, -1.7, x)); b = fair((ay - YG(x, z)) * .91, (z - Zr(x, y)) * (.80 + .2 * step(.9, .2, x)), .060) + 1.5 * soft(x - 1.42, .02) * (x > 1.30)          # o habitáculo acaba no para-brisas: prolongado, furava por baixo do para-choques
    return -fair(-a, -b, .016 + .03 * step(-.4, -1.0, x) + .04 * step(-1.1, -1.9, x) + .02 * step(.8, 1.0, x)), ay
def F(P):
    x, y, z = P.T; c, ay = _upper(x, y, z); r, k = rear(y, z)
    return smax(fair(c, (r - x) * k, .010 + .070 * step(.60, .82, ay) * step(1.02, .9, z)) - relief(x, ay, z), Zb(x, y) - z, .012)
def edge(P): x, y, z = P.T; c, _ = _upper(x, y, z); r, k = rear(y, z); return (r - x) * k - c
