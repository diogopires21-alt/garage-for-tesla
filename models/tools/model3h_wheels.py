"""Rodas do Model 3 (2024+): jantes Nova 19" e Warp 20" redesenhadas por contorno (linhas lidas em fotografias endireitadas, em frações do raio do
aro) e pinças de travão com forma própria em todos os conjuntos, para o cartão lhes poder dar cor. Pneu, tampões Prismata e Photon e a jante sem
tampão vêm de model3_wheels.py; as peças de contorno (placa) de models_wheels.py. As formas são desenhadas aqui."""
import numpy as np, math
from kit import *
import kit, model3_wheels as W
_guarda = (W.TR, W.WB, W.Y0)
import models_wheels as MS                          # muda as medidas para as do Model S: repõem-se logo a seguir
W.TR, W.WB, W.Y0 = _guarda
from model3_wheels import P, turn, tyre, barrel, cap, HW
from models_wheels import placa, dentro, ate, arcoc, rod
from surf import spline, dist, step
R_ = lambda x, y: np.hypot(x, y)

def travao(face=.064):
    """disco ventilado e pinça de quatro êmbolos: corpo em arco com chanfro, dois ressaltos, ponte ao meio, parafusos e sangradores.
    A pinça fica atrás do eixo, com o meio ~4° acima dele (Diogo, 26/12/2026)"""
    turn([(.062, .033), (.086, .036), (.090, .0350), (.166, .0350), (.1685, .033), (.1685, .012)], 'DiscDark', 72); turn([(0, .052), (.050, .052), (.066, .048), (.074, .036), (.078, .030)], 'RimBlack', 36)
    c = 4; q = lambda pts, y: [tuple(P(r, t + c, y)) for r, t in pts]
    def arco(pts, y0, y1, m, b, n=None): k = len(pts); solid(q(pts, y0) + q(pts, y1), [list(range(k)), list(range(2 * k - 1, k - 1, -1))] + [[i, (i + 1) % k, k + (i + 1) % k, k + i] for i in range(k)], m, m, b)
    fora = [(.150, 40), (.170, 39), (.186, 31), (.195, 20), (.199, 7), (.199, -7), (.195, -20), (.186, -31), (.170, -39), (.150, -40)]; dn = [(.134, -34), (.124, -24), (.119, -10), (.119, 10), (.124, 24), (.134, 34)]
    arco(fora + dn, .004, face - .0075, 'Caliper', .005)                                    # corpo
    for s in (1, -1): arco([(r, s * t) for r, t in ((.131, 30), (.150, 33.5), (.172, 31), (.186, 22), (.190, 6), (.180, 4), (.140, 4), (.127, 6), (.129, 18))], .040, face, 'Caliper', .0040)          # ressaltos dos êmbolos
    arco([(.188, 4.6), (.193, 0), (.188, -4.6), (.133, -5.6), (.129, 0), (.133, 5.6)], .040, face - .0035, 'Caliper', .0022)          # ponte
    for t in (35.5, -35.5): v = P(.160, t + c, 0); lathe([(0, 0), (.0042, 0), (.0050, -.0012), (.0050, -.008)], v.x, face - .0040, v.z, 1, 'CaliperDark', 'CaliperDark', 6)
    v = P(.1905, 27 + c, 0); lathe([(0, .006), (.0022, .006), (.0026, 0), (.0040, 0), (.0040, -.006)], v.x, face - .006, v.z, 1, 'CaliperDark', 'CaliperDark', 8)
def estrela(a0, r0, r1, w0, w1, y, m, fundo=.030):
    """miolo da jante: estrela de cinco braços de pontas direitas, entre os raios"""
    L = []
    for k in range(5):
        a = math.radians(a0 + 72 * k); u, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); L += [u * r0 * .80 - n * w0, u * (r1 - .03) - n * w1, u * r1 - n * (w1 - .028), u * r1 + n * (w1 - .028), u * (r1 - .03) + n * w1, u * r0 * .80 + n * w0]
    return np.array(L), y, m, fundo
def valvula(R, r, a, y): v = P(r * R, a, 0); lathe([(0, .002), (.0030, .002), (.0034, 0), (.0060, 0), (.0060, -.012)], v.x, y, v.z, 1, 'RimBlack', 'RimBlack', 14)

def nova():
    """19": cinco pares de raios em V; cada par nasce de uma dobra viva junto ao cubo e abre até ao aro, com painéis escuros entre eles"""
    ri = .2660; R = ri - .0012; tyre(ri); barrel(ri); travao(.063); Y = lambda r: HW - .0100 - .0270 * np.maximum(0, 1 - r / .96) ** 1.30
    turn([(ri + .001, HW - .022), (ri - .0005, HW - .010), (ri - .0032, HW - .0085), (ri - .0062, HW - .0102)], 'RimFace', 120); turn([(ri - .0060, HW - .0106), (ri - .0066, HW - .0150), (.2150, HW - .0195), (.2110, HW - .0230), (.2085, HW - .032), (.2080, HW - .062)], 'Rim', 100)
    cv = lambda q, r=.040: ate(MS.canto(q, r), .985)                               # troços direitos com os cantos arredondados, como no real
    ao, bo = cv([(0, -.198), (-.074, -.236), (-.138, -.345), (-.140, -.440), (-.366, -.918)]), cv([(0, -.198), (.044, -.214), (.100, -.320), (.462, -.872)], .030)
    ai, bi = cv([(0, -.262), (-.050, -.292), (-.086, -.355), (-.088, -.440), (-.202, -.955)], .030), cv([(0, -.262), (.022, -.290), (.232, -.945)], .020)
    g = lambda p: math.degrees(math.atan2(p[1], p[0])); ra = arcoc(.985, g(ao[-1]), g(ai[-1]), 5)[1:-1]; rb = arcoc(.985, g(bi[-1]), g(bo[-1]), 6)[1:-1]
    L = np.concatenate([ao, ra, ai[::-1][:-1], bi, rb, bo[::-1][:-1]])
    vale = np.array([(0, -.23), (.006, -.60), (.012, -.99)]); topo = lambda p: Y(np.hypot(*p.T)) - .0065 * step(.26, .60, np.hypot(*p.T)) * np.exp(-(dist(p, vale) / .15) ** 2) * step(1.02, .84, np.hypot(*p.T))
    placa(L, R, topo, 'RimFace', bordo=((0, .0022), (.0065, .0004), (.0120, 0)), parede=((.0008, .012), (.0016, .029)), mw='Rim', k=5, passo_=.060)
    E, y, m, f = estrela(-54, .20, .345, .060, .100, 0, 'Rim'); placa(E, R, lambda p: Y(np.full(len(p), .20)) - .0030 - .004 * step(.16, .33, np.hypot(*p.T)), 'Rim', bordo=((0, .0026), (.012, .0006), (.022, 0)), parede=((0, .024),), passo_=.075)
    cap(.0300, float(Y(.20)) + .0012, 'Rim', 'RimLine'); valvula(R, .845, 239, HW - .0195)

def warp():
    """20": cinco molduras em V, em metal escuro, com painéis fundos lá dentro; entre elas vê-se o travão"""
    ri = .2850; R = ri - .0010; tyre(ri); barrel(ri); travao(.063); Y = lambda r: HW - .0110 - .0240 * np.maximum(0, 1 - r / .97) ** 1.30
    turn([(ri + .001, HW - .020), (ri - .0005, HW - .010), (ri - .0035, HW - .0085), (.2745, HW - .0090), (.2728, HW - .0112), (.2722, HW - .0165)], 'RimLine', 132); turn([(.2724, HW - .0160), (.2330, HW - .0215), (.2280, HW - .0255), (.2255, HW - .034), (.2250, HW - .065)], 'RimCap', 100)
    A = spline([(-.006, .172), (-.066, .196), (-.118, .268), (-.137, .375), (-.092, .580), (-.032, .785)], 6); A = ate(A, .962); B = ate(spline([(-.006, .172), (.040, .188), (.092, .250), (.225, .412), (.560, .760)], 6), .962)
    g = lambda p: math.degrees(math.atan2(p[1], p[0])); L = np.concatenate([A[::-1], B[1:], arcoc(.962, g(B[-1]), g(A[-1]), 12)[1:-1]]); x, y = L.T; L = L if (x * np.roll(y, -1) - y * np.roll(x, -1)).sum() > 0 else L[::-1]
    L = MS.limpa(L, .012); D1, D2 = dentro(L, .034), dentro(L, .016)
    placa(L, R, lambda p: Y(np.hypot(*p.T)), 'RimLine', bordo=((0, .0016), (.006, .0003), (.011, 0)), parede=((.0008, .010), (.0016, .030)), mw='RimCap', furos=[D1], k=5, passo_=.060)
    fundo = lambda p: Y(np.hypot(*p.T)) - .0024 - .017 * step(.70, .34, np.hypot(*p.T)) * step(.004, .135, dist(p, D2, True)) - .0012 * step(.02, .05, dist(p, D2, True))
    placa(D2, R, fundo, 'RimCap', bordo=((0, 0), (.004, 0)), parede=((0, .008),), k=5, passo_=.020)
    E, *_ = estrela(93 + 36, .20, .360, .055, .092, 0, 'RimCap'); placa(E, R, lambda p: Y(np.full(len(p), .18)) - .0050 - .006 * step(.16, .34, np.hypot(*p.T)), 'RimCap', bordo=((0, .0028), (.012, .0006), (.022, 0)), parede=((0, .022),), passo_=.075)
    cap(.0300, float(Y(.18)) + .0010, 'RimCap', 'RimLine'); valvula(R, .850, 246, HW - .0205)

def photon():
    """o tampão de sempre, com o disco e a pinça a sério por trás das ranhuras"""
    antes = W.turn; W.turn = lambda prof, m, n=72: None if m == 'Disc' else antes(prof, m, n)
    try: W.photon()
    finally: W.turn = antes
    travao(.062)
def photonbare():
    antes = W.brake; W.brake = lambda red: travao(.062)
    try: W.photonbare()
    finally: W.brake = antes
SETS = (W.prismata, photon, photonbare, nova, warp)
