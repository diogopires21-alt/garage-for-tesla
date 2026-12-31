"""Superfície da carroçaria do Model 3 (2024+), desenhada de raiz. x frente, y esquerda, z cima (metros); origem a meio dos eixos, no chão.
Medidas: distância entre eixos 2875 mm, comprimento 4720 mm, altura 1441 mm (Tesla); as linhas foram medidas em fotografias públicas do
carro (três pontos de vista calculados em conjunto) e as proporções conferidas com cortes de outros modelos. Nenhuma peça foi copiada."""
import numpy as np
from surf import *
from scipy.ndimage import map_coordinates, spline_filter

# ---- perfil do cimo a meio (x, z): do nariz ao fim da mala
TOP = Line([(2.30, .534), (2.235, .600), (2.147, .677), (2.059, .728), (1.971, .766), (1.883, .796), (1.795, .821), (1.707, .842), (1.531, .874), (1.355, .897), (1.179, .914), (1.0, .925), (.8, .930), (.4, .93), (0, .93), (-.8, .93), (-1.6, .93), (-2.4, .93)])
ROOF = Line([(1.40, .740), (1.28, .822), (1.126, .922), (1.002, 1.000), (.914, 1.055), (.825, 1.107), (.737, 1.154), (.648, 1.197), (.56, 1.236), (.383, 1.300), (.206, 1.351), (.028, 1.390), (-.150, 1.417), (-.327, 1.434), (-.504, 1.441), (-.682, 1.440), (-.86, 1.429),
             (-1.037, 1.410), (-1.216, 1.386), (-1.395, 1.354), (-1.574, 1.311), (-1.753, 1.258), (-1.932, 1.199), (-2.112, 1.133), (-2.24, 1.080), (-2.36, 1.036), (-2.6, .95)])
# ---- lados: meia largura por posição (x) e altura (z), sem a dobra de baixo
XS = [-2.50, -2.20, -1.90, -1.65, -1.4375, -1.15, -.80, -.24, .35, .85, 1.15, 1.4375, 1.70, 1.95, 2.30]
ZS = [.12, .22, .32, .42, .52, .62, .72, .82, .90, .97, 1.05]
SIDE = Tab(XS, ZS, [
    [.700, .755, .790, .800, .800, .790, .775, .755, .735, .705, .660],
    [.770, .812, .842, .852, .850, .838, .818, .796, .774, .738, .680],
    [.835, .868, .890, .898, .896, .882, .860, .834, .808, .764, .700],
    [.866, .898, .921, .931, .932, .924, .902, .872, .842, .800, .735],
    [.868, .898, .920, .932, .936, .930, .912, .886, .860, .822, .760],
    [.864, .892, .912, .922, .926, .924, .912, .890, .868, .834, .775],
    [.862, .890, .909, .918, .920, .918, .910, .890, .862, .822, .760],
    [.858, .885, .902, .908, .909, .911, .908, .894, .869, .832, .772],
    [.856, .882, .898, .903, .904, .907, .907, .896, .872, .835, .775],
    [.856, .882, .898, .905, .906, .908, .907, .894, .871, .834, .775],
    [.858, .886, .904, .911, .914, .915, .911, .893, .866, .825, .765],
    [.862, .892, .912, .921, .924, .922, .911, .880, .838, .785, .720],
    [.858, .888, .908, .917, .919, .912, .892, .850, .800, .745, .680],
    [.826, .854, .873, .880, .872, .848, .814, .772, .715, .660, .595],
    [.760, .785, .800, .805, .800, .782, .745, .690, .635, .580, .520]], 2e-4)
ZC = Line([(1.2, .335), (.81, .356), (-.24, .390), (-.933, .431), (-1.3, .455)])          # altura da dobra de baixo das portas
def fold(x, z):
    """dobra de baixo das portas: por cima a chapa avança até à linha, por baixo recolhe"""
    k = step(1.0, .45, x) * step(-1.25, -.62, x); d = z - ZC(x)
    return k * (.021 * np.exp(-soft(d, .003) / .046) * step(-.10, .0, d) - .16 * soft(-d, .004) * step(-.35, -.05, d) * 1.0)
def Ys(x, z): return SIDE(x, z) + fold(x, z)
# ---- capô e ombros por cima (queda em relação à linha do meio, por meia largura)
XT = [-2.5, -2.1, -1.7, -1.3, -.8, 0, .8, 1.1, 1.4375, 1.75, 2.0, 2.2, 2.35]; YT = [0, .2, .4, .55, .68, .78, .88, .98]
DROP = Tab(XT, YT, [
    [0, 0, .005, .01, .02, .03, .05, .08],
    [0, 0, .000, .00, -.010, -.005, .02, .06],
    [0, 0, .000, -.01, -.030, -.030, .000, .05],
    [0, 0, .000, -.01, -.025, -.028, .000, .04],
    [0, 0, .005, .01, .010, .012, .03, .06],
    [0, 0, .005, .01, .012, .016, .03, .06],
    [0, .002, .008, .016, .026, .038, .056, .09],
    [0, .003, .011, .018, .022, .027, .046, .08],
    [0, .003, .012, .017, .018, .027, .055, .10],
    [0, .003, .013, .019, .024, .040, .080, .14],
    [0, .004, .020, .038, .058, .088, .142, .21],
    [0, .006, .031, .064, .102, .150, .215, .30],
    [0, .010, .044, .086, .134, .190, .265, .36]], 1e-5)
def Zt(x, y): return TOP(x) - DROP(x, np.abs(y))
# ---- habitáculo
YG = Tab([-2.4, -1.9, -1.55, -1.25, -.9, -.4, .1, .5, .9, 1.3], [.85, .95, 1.05, 1.15, 1.25, 1.35, 1.45], [
    [.690, .640, .590, .540, .490, .440, .390],
    [.735, .685, .632, .578, .525, .470, .415],
    [.782, .733, .680, .627, .574, .520, .465],
    [.822, .762, .714, .672, .630, .580, .525],
    [.850, .808, .763, .714, .664, .612, .558],
    [.862, .821, .779, .736, .692, .648, .600],
    [.862, .822, .781, .739, .695, .651, .602],
    [.857, .817, .776, .734, .690, .645, .596],
    [.845, .805, .762, .717, .670, .620, .570],
    [.825, .783, .738, .690, .640, .590, .540]])
CROWN = Line([(-2.4, .172), (-2.1, .155), (-1.8, .135), (-1.3, .108), (-.6, .098), (0, .100), (.5, .110), (1.0, .120), (1.4, .125)])
def Zr(x, y): y = np.abs(y); return ROOF(x) - CROWN(x) * (y * y * 1.05 + .55 * y ** 4)
# ---- frente e traseira vistas de cima (recuo por meia largura) e de perfil
NOSE = Line([(.05, 2.05), (.10, 2.10), (.135, 2.215), (.165, 2.268), (.19, 2.276), (.22, 2.262), (.27, 2.262), (.305, 2.274), (.34, 2.270), (.38, 2.262), (.45, 2.266), (.52, 2.277), (.56, 2.284), (.62, 2.292), (.75, 2.30)])
TAIL = Line([(.10, -2.05), (.16, -2.24), (.22, -2.35), (.30, -2.385), (.38, -2.402), (.46, -2.414), (.53, -2.420), (.575, -2.396), (.62, -2.366), (.68, -2.336), (.76, -2.314), (.84, -2.306), (.92, -2.304), (.98, -2.312), (1.03, -2.340), (1.10, -2.342)])
def Xf(y, z): y = np.abs(y); return NOSE(z) - .16 * y ** 2 - .42 * y ** 4.2 - step(.66, .95, y) * .05
def Xr(y, z): y = np.abs(y); return TAIL(z) + .22 * y ** 2 + .26 * y ** 4.5 + 2.6 * step(.88, .50, z) * soft(y - .60, .03) ** 2
def Zb(x, y): return .135 + .042 * step(1.87, 2.0, x) + .03 * step(-1.9, -2.4, x)

def rear(y, z):
    """face de trás já em distância (dividida pela inclinação), para o arredondado dos cantos sair regular"""
    e = 2e-3; a = Xr(y, z); gy, gz = (Xr(y + e, z) - Xr(y - e, z)) / (2 * e), (Xr(y, z + e) - Xr(y, z - e)) / (2 * e); return a, 1 / np.sqrt(1 + gy * gy + .5 * gz * gz)
# ---- vincos da chapa: linhas onde a superfície faz aresta. ang: posição à volta do para-choques (0 = meio, ~1,2 = junto à roda)
def ang(x, ay, s): return np.arctan2(ay, np.maximum(s * x - 1.5, .02))
def crest(v, up, dn, r=.003):
    """perfil de um vinco: 1 na linha, a descer para cima (up) e para baixo (dn); r arredonda a aresta"""
    t = np.sqrt(v * v + r * r) - r; return np.clip(1 - t / np.where(v > 0, up, dn), 0, 1) ** 3
NF = Line([(-.02, .551), (.25, .554), (.45, .557), (.61, .563), (.74, .568), (.85, .575), (.96, .581), (1.06, .588), (1.16, .595)], mono=True)                 # frente: aresta do nariz, a passar por baixo dos faróis
VF = Line([(-.02, .3125), (.23, .313), (.47, .317), (.57, .323), (.69, .335), (.81, .357), (.92, .379), (1.03, .400), (1.12, .414), (1.18, .421)], mono=True)      # frente: por cima da grelha, sobe até à roda
AB = Line([(-.02, .202), (.37, .200), (.55, .201), (.69, .202), (.82, .203), (.92, .205), (1.03, .209), (1.12, .213)], mono=True)                                   # frente: aba de baixo
PT = Line([(-.02, .558), (.30, .556), (.52, .552), (.70, .544), (.87, .532), (1.03, .519), (1.19, .509)], mono=True)                                             # trás: de um lado ao outro do para-choques
CT = Line([(.80, .340), (.83, .338), (.90, .331), (.98, .324), (1.06, .318)], mono=True)                                                                         # trás: prega curta no canto
OM = Line([(-1.35, .748), (-1.13, .784), (-.971, .803), (-.78, .810), (-.598, .809), (-.239, .794), (.119, .776), (.516, .753), (.885, .7345), (1.0, .7305)], mono=True)     # lado: vinco suave da câmara até à porta de trás
AF = np.array([(1.798, .02), (1.803, .153), (1.812, .313), (1.797, .392), (1.765, .472), (1.717, .552), (1.638, .628), (1.558, .672), (1.479, .695), (1.399, .699), (1.320, .687), (1.240, .651), (1.161, .588), (1.097, .504), (1.057, .416), (1.038, .332), (1.030, .171), (1.030, .02)])      # cavas das rodas
AR = np.array([(-1.034, .02), (-1.034, .165), (-1.042, .309), (-1.062, .422), (-1.102, .510), (-1.163, .587), (-1.243, .647), (-1.324, .683), (-1.404, .699), (-1.485, .695), (-1.566, .671), (-1.647, .623), (-1.728, .558), (-1.776, .490), (-1.809, .409), (-1.825, .329), (-1.832, .180), (-1.832, .02)])
def _arc(A, c): q = A - [c, .334]; t = np.arctan2(q[:, 1], q[:, 0]); r = np.hypot(*q.T); o = np.argsort(t); return t[o], r[o]
ARC = [(c, *_arc(A, c)) for A, c in ((AF, 1.4375), (AR, -1.4375))]
def flare(x, z):
    """distância para fora do rebordo da cava mais próxima"""
    d = np.full(np.shape(x), 9.)
    for c, t, r in ARC: a = np.arctan2(z - .334, x - c); d = np.where(np.abs(x - c) < .75, np.hypot(x - c, z - .334) - np.interp(a, t, r, period=2 * np.pi), d)
    return d
def relief(x, ay, z):
    """quanto a chapa sobressai (metros) por causa dos vincos"""
    D = np.zeros(np.shape(x)); m = (x > 1.80) & (z < .70)
    if m.any():
        X, Y, Z = x[m], ay[m], z[m]; s = ang(X, Y, 1); D[m] += (.008 + .007 * step(.25, .65, s)) * step(1.20, 1.02, s) * crest(Z - VF(s), .13, .11) + .010 * step(.25, .55, s) * step(1.16, .98, s) * crest(Z - AB(s), .085, .05) + .013 * step(.48, .72, s) * step(1.18, 1.02, s) * crest(Z - NF(s), .075, .12)
    m = (x < -1.80) & (z < .95)
    if m.any():
        X, Y, Z = x[m], ay[m], z[m]; s = ang(X, Y, -1); D[m] += .011 * step(1.24, 1.05, s) * crest(Z - PT(s), .10, .22) + .004 * step(.78, .88, s) * step(1.08, .98, s) * crest(Z - CT(s), .05, .07)
        v = Z - .8335; D[m] -= .011 * step(0, -.010, v) * step(-.19, -.02, v) * step(.575, .50, Y)                       # por baixo da barra entre os farolins a tampa recua
    m = (z < .95) & (ay > .55)
    if m.any():
        X, Z = x[m], z[m]; k = step(1.14, 1.00, X) * step(-1.28, -.75, X); D[m] += k * (.0032 + .0022 * step(.0, .9, X)) * crest(Z - OM(X), .085, .10, .004 + .010 * step(.6, -.4, X))
    if m.any(): D[m] += .13 * soft(.054 - np.maximum(flare(x[m], z[m]), -.012), .012) * step(.10, .28, z[m])                            # friso à volta das rodas: dobra com raio maior do que a malha, para o reflexo não serrilhar
    return D
# ---- difusor de trás: moldura saliente em arco, painel recuado e lábio ondulado (tudo em relevo sobre a mesma superfície)
def basis(d):
    d = np.array(d, float); d /= np.linalg.norm(d); a = np.cross([0, 0, 1.], d); a /= np.linalg.norm(a); return np.stack([a, np.cross(d, a)], 1)
DB = basis((-1, .25, .05))
DQ = np.concatenate([spline([(-2.075, .727, .178), (-2.1464, .7021, .2084), (-2.1819, .694, .2335), (-2.2129, .6805, .2677), (-2.239, .6611, .3077), (-2.264, .6402, .3442), (-2.2864, .616, .3738), (-2.3077, .5795, .3928), (-2.3337, .5162, .4041), (-2.3677, .3959, .4081), (-2.4011, .1549, .4098), (-2.408, 0, .4105)], 6), [(-2.408, -.2, .4105), (-2.35, -.2, .02), (-2.075, .727, .02)]]) @ DB
LZ = Line([(-.1, .2895), (0, .2895), (.095, .2891), (.176, .2850), (.249, .2701), (.316, .2566), (.403, .2509), (.558, .2478), (.664, .2405), (.75, .235)], mono=True)
FR = .025                                         # largura da moldura
class Grid:
    """função de dois argumentos guardada numa grelha fina (muito mais rápida do que medir a distância à linha de cada vez)"""
    def __init__(s, f, lo, hi, h): s.lo, s.h = np.array(lo), h; n = [int((b - a) / h) + 2 for a, b in zip(lo, hi)]; P = np.stack(np.meshgrid(*[a + h * np.arange(k) for a, k in zip(lo, n)], indexing='ij'), -1).reshape(-1, 2); s.c = spline_filter(f(P).reshape(n), 3)
    def __call__(s, q): return map_coordinates(s.c, ((q - s.lo) / s.h).T, order=3, prefilter=False, mode='nearest')
_DQ = Grid(lambda q: np.where(inside(q, DQ), -1, 1) * dist(q, DQ, True), DQ.min(0) - .12, DQ.max(0) + .10, .002)
def dq(P):
    """distância ao contorno do difusor (negativa por dentro), vista de trás"""
    return _DQ((P @ DB))
def dif(P):
    """o painel do difusor fica recuado em relação ao para-choques (a moldura e o lábio são peças à parte, em model3.py)"""
    return -(.019 + .006 * step(.40, .26, P[:, 2]))
def NT(x, ay):
    """arredondado entre o cimo e a frente: aresta viva no nariz e por baixo dos faróis, a abrir para o guarda-lamas"""
    s = ang(x, ay, 1); k = step(1.65, 1.90, x); return (.045 + .055 * step(.9, 1.5, x)) * (1 - k) + k * (.010 + .055 * step(.50, .80, s))
def _upper(x, y, z):
    ay = np.sqrt(y * y + 1e-8)
    w = fair(ay - Ys(x, z), x - Xf(y, z), .035 + .05 * step(.55, .80, ay))                                     # lados + frente
    a = fair(w, z - Zt(x, y), NT(x, ay) + .03 * step(-1.2, -1.7, x))                                            # + capô e ombros
    b = fair((ay - YG(x, z)) * .91, (z - Zr(x, y)) * (.80 + .2 * step(.9, .2, x)), .060) + 1.5 * soft(x - 1.42, .02) * (x > 1.30)                        # vidros + tejadilho; acaba no para-brisas: prolongado, furava por baixo do para-choques
    return -fair(-a, -b, .016 + .03 * step(-.4, -1.0, x) + .04 * step(-1.1, -1.9, x) + .02 * step(.8, 1.0, x)), ay
def F(P):
    x, y, z = P.T; c, ay = _upper(x, y, z); r, k = rear(y, z)
    return smax(fair(c, (r - x) * k, .010 + .070 * step(.56, .80, ay) * step(1.02, .9, z)) - relief(x, ay, z), Zb(x, y) - z, .012)
def edge(P):
    """aresta de trás da mala (a asa): negativa por cima, positiva na face de trás"""
    x, y, z = P.T; c, _ = _upper(x, y, z); r, k = rear(y, z); return (r - x) * k - c
