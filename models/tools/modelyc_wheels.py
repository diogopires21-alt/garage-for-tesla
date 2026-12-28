"""Rodas do Model Y (2020–2024), desenhadas de raiz: tampão Gemini 19" (prateado e escuro: a mesma forma), a jante que está por baixo dele,
Induction 20" e Überturbine 21" (Performance). Pneu, travões e aro com as medidas do Model Y (modely_wheels.py). Ângulos e raios lidos em
fotografias de frente, abertas em ângulo por raio (raio em frações do raio da jante, 0° à direita); as pás são desenhadas aqui."""
import modely_wheels as MY
from modely_wheels import *
from modely_wheels import W, P, turn, tyre, barrel, blade, tab, lip, travao, malha, peca, valvula
from modely_body import Grid
import model3c_wheels as M3
liga = lambda a, b, k: np.minimum(a, b) - np.maximum(k - np.abs(a - b), 0) ** 2 / (4 * k)
def polar(x, z): return np.hypot(x, z), np.arctan2(z, -x)
def gemini():
    """sete pás: uma aresta larga, tangente ao cubo, de onde a face desce em duas facetas até à abertura; do outro lado, uma régua escura rebaixada"""
    ri = .2690; tyre(ri); barrel(ri); travao(False); lip(ri, 'RimBlack'); R = ri - .0050; w = 360 / 7; Y = lambda r: HW - .0130 - .0105 * max(0, 1 - r / .92) ** 1.35; HU, RH = .0125, .303
    L = tab((1, 122), (.9, 121.4), (.8, 120.6), (.7, 119.5), (.6, 118), (.5, 116), (.4, 113), (.35, 110.2), (.3, 106.6), (.25, 101), (.2, 94.5), (.175, 91)); C = tab((1, 118.4), (.9, 117.9), (.8, 116.8), (.7, 115.1), (.6, 113.1), (.5, 110.4), (.4, 106.4), (.35, 103.2), (.3, 98.4), (.25, 91), (.2, 80.5), (.175, 74))
    M_ = tab((1, 95.2), (.9, 98.4), (.8, 101.8), (.7, 105.2), (.6, 107.6), (.5, 106.6), (.4, 102.2), (.35, 98.4), (.303, 93.2)); E = tab((1, 94.4), (.9, 94.4), (.8, 95.1), (.7, 96.5), (.6, 98.1), (.5, 99.2), (.44, 99.0), (.40, 97.9), (.36, 95.2), (.335, 91.5), (.318, 87.5), (.308, 83), (.303, 80)); S = tab((1, 81.9), (.9, 82.1), (.84, 82.6), (.6, 83.0), (.5, 82.4), (.4, 81.0), (.303, 80))
    hE = tab((1, -.0004), (.93, -.0040), (.8, -.0105), (.65, -.0165), (.5, -.0195), (.4, -.0185), (.34, -.0150), (.303, -HU)); hM = tab((1, -.0002), (.8, -.0016), (.6, -.0040), (.5, -.0068), (.4, -.0088), (.303, -.0080))
    fade = lambda r: float(sm(.175, .285, r)); pt = lambda r, a, h: P(r * R, a, Y(r) + h); g_ = lambda r, mm: math.degrees(mm * .001 / R) / r
    hub, face, regua, topo, fecho = [], [], [], [], []
    for r in (.175, .19, .205, .22, .235, .25, .265, .28, .292, RH):
        l, c, f = L(r), C(r), fade(r); n = l - w; d = c - n; e = min(g_(r, 1.2), .2 * (l - c)); hub.append([pt(r, a, h * f) for a, h in ((l, -.0012), (l - e, 0), (lerp(l, c, .5), .0003), (c + e, 0), (c, -.0008), (c - d * .10, -HU * .50), (c - d * .22, -HU * .80), (c - d * .40, -HU), (c - d * .62, -HU), (c - d * .80, -HU), (n + min(.10 * d, g_(r, 5)), -HU * .94), (n + min(.04 * d, g_(r, 1.6)), -HU * .72), (n, -.0012))])
    rs = [RH, .306, .310, .318, .330, .345, .365, .39, .42, .46, .50, .55, .60, .66, .72, .78, .84, .90, .95, .98, 1]
    for r in rs:
        l, c, m, b = L(r), C(r), M_(r), E(r); e = min(g_(r, 1.2), .2 * (l - c)); hm, hb = hM(r), hE(r); q = float(sm(1.0, .93, r))
        face.append([pt(r, l, -.0125 * q - .0012), pt(r, l, -.0012), pt(r, l - e, 0), pt(r, lerp(l, c, .5), .0003), pt(r, c + e, 0), pt(r, c, -.0008), *[pt(r, lerp(c, m, t), hm * t ** .85) for t in (.25, .5, .75, 1)], *[pt(r, lerp(m, b, t), lerp(hm, hb, t ** 1.25)) for t in (.25, .5, .75, .93)], pt(r, b, hb - .0012 * q), pt(r, b, hb - .0012 * q - .020 * q - .002)])
        n = l - w; s = S(r); u = -.0068 * float(sm(1.0, .965, r)) - .0012 - .0040 * float(sm(.36, RH, r)); regua.append([pt(r, s, -.030), pt(r, s, u - .0045), pt(r, s - g_(r, 3.0), u), pt(r, lerp(s, n, .5), u + .0008), pt(r, n + g_(r, 3.5), u), pt(r, n + g_(r, 1.0), u - .0012), pt(r, n - .3, u - .0040)])
    for r in (.838, .840, .855, .90, .95, .975, 1): b, s = E(r) + .4, S(r) - .3; h = -.0165 * float(sm(1.0, .86, r)) ** .8 - .0014; topo.append([pt(r, a, -.034 if r == .838 else h) for a in (b, lerp(b, s, .33), lerp(b, s, .67), s)])
    a0, a1 = E(RH) + 2, L(RH) - w; fecho = [[pt(RH, lerp(a0, a1, t), -h) for t in np.linspace(0, 1, 9)] for h in (HU, HU + .0010, .032)]
    for k in range(7):
        rot = lambda G: [[(lambda v: Matrix.Rotation(math.radians(w * k), 4, 'Y') @ v)(p) for p in q] for q in G]
        for G, m in ((hub, 'RimFace'), (face, 'RimFace'), (regua, 'RimBlack'), (topo, 'RimBlack'), (fecho, 'RimFace')): malha(rot(G), m)
    turn([(.176 * R, Y(.175) - .0002), (.168 * R, Y(.17) - .0002), (.160 * R, Y(.16) - .0028), (.128 * R, Y(.14) - .0052), (.124 * R, Y(.14) - .0052)], 'RimFace', 64); turn([(0, Y(.1) - .0022), (.112 * R, Y(.1) - .0022), (.119 * R, Y(.1) - .0036), (.120 * R, Y(.1) - .0085)], 'RimFace', 48); emblem(lambda u, v: (Vector((-u, Y(.1) - .0022, v)), Vector((0, 1, 0))), .034, 'RimEdge', .0011); valvula(.232, 27, HW - .030)

def geminibare():
    """a jante de 19" por baixo do tampão: sete raios que se abrem em dois junto ao aro, com um rasgo ao meio; uma peça só"""
    ri = .2690; tyre(ri); barrel(ri); travao(False); R = ri; Y = lambda r: HW - .0125 - .030 * np.maximum(0, 1 - r / (.95 * R)) ** 1.25; w = 2 * np.pi / 7; e0 = math.radians(95)
    turn([(ri + .001, HW - .022), (ri - .0005, HW - .010), (ri - .004, HW - .0085), (ri - .0080, HW - .0110), (ri - .0092, HW - .0190)], 'RimFace', 112)
    from scipy.interpolate import PchipInterpolator as C; RA = C([0, .50, .56, .60, .65, .72, .8, .9, 1.1], [-.03, -.018, -.007, .0008, .0058, .0092, .0122, .0158, .0220]); GR = C([0, .36, .46, .55, .64, 1.1], [0, 0, .0045, .0110, .0160, .0160]); HF = C([0, .25, .35, .42, .5, .6, .7, .8, .9, 1.1], [.0195, .0195, .0192, .0192, .0206, .0246, .0288, .0322, .0355, .0420])
    def D(Q):
        x, y, z = Q.T; r, a = polar(x, z); f = (a - e0) - w * np.round((a - e0) / w); t, s = r * np.cos(f), np.abs(r * np.sin(f)); q = r / R; h = Y(r) - y
        hw = HF(q); k = s - hw - .13 * np.maximum(h, 0) + .0015
        ra = RA(q); k = -liga(-k, s - ra + .10 * np.maximum(h, 0), .0040)                                       # rasgo entre os dois ramos
        gr = GR(q) * np.clip(1 - (s / np.interp(q, [.38, .5, .62, .8, 1], [.006, .0095, .0130, .0165, .0225])) ** 2, 0, 1) ** 2                                                # sulco que o anuncia
        k = -liga(-k, np.interp(q, [.3, .95], [.036, .046]) - h, .0080); cubo = -liga(.298 * R - r, .046 - h, .0080); k = liga(k, cubo, .016)
        dentro = np.interp(HW - y, [.012, .020, .058, .080], [.2520, .2475, .2260, .2245]); aro = -liga(-np.maximum(dentro - r, r - .2625), y - (HW - .078), .0040); k = np.maximum(liga(k, aro, .012), r - .2625); k = -liga(-k, h - gr, .0038)
        for m in range(5): b = math.radians(76 + 72 * m); c_ = np.hypot(x + .0560 * math.cos(b), z - .0560 * math.sin(b)); k = np.maximum(k, -np.maximum(c_ - .0132 - .25 * np.maximum(.012 - h, 0), h - .020))
        return np.maximum(k, -np.maximum(np.maximum(r - .0270, h - .030), -.05 - y))
    peca(D, .2665, HW - .084, HW - .004, 'RimFace', .0021, 27000)
    for m in range(5): c = P(.0560, 76 + 72 * m, 0); yb = float(Y(.056)); lathe([(0, yb - .0075), (.0080, yb - .0075), (.0100, yb - .0095), (.0100, yb - .022)], c.x, 0, c.z, 1, 'RimEdge', 'RimEdge', 6)
    y0 = float(Y(0)); turn([(0, y0 - .0035), (.0240, y0 - .0035), (.0262, y0 - .0055), (.0268, y0 - .014)], 'RimFace', 40); emblem(lambda u, v: (Vector((-u, y0 - .0035, v)), Vector((0, 1, 0))), .030, 'RimEdge', .0011)

def induction():
    """jante de 20": dez pás; de cada aresta a face desce em curva até ao fundo da abertura, e do outro lado cai a pique; uma peça só"""
    ri = .2840; tyre(ri); barrel(ri); travao(False); R = ri; Y = lambda r: HW - .0125 - .0215 * np.maximum(0, 1 - r / (.97 * R)) ** 1.3; w = 2 * np.pi / 10
    turn([(ri + .001, HW - .022), (ri - .0005, HW - .010), (ri - .0035, HW - .0086), (ri - .0058, HW - .0100), (ri - .0066, HW - .0150)], 'RimFace', 128)
    pt = lambda L: [(r * math.cos(math.radians(a - 118)), r * math.sin(math.radians(a - 118))) for r, a in L]
    dir_ = [(.984, 93.6), (.9, 94.1), (.8, 95.0), (.7, 96.1), (.6, 97.9), (.5, 101.0), (.43, 104.8), (.36, 111.5), (.322, 119.5), (.306, 128.5)]; esq = [(.313, 135.5), (.335, 138.6), (.40, 138.4), (.47, 136.8), (.55, 134.9), (.7, 132.3), (.8, 131.2), (.9, 130.2), (.984, 129.7)]
    LP = np.concatenate([spline(pt(dir_ + esq), 6), pt([(.984, a) for a in (125, 120, 115, 110, 105, 99)])]); cova = [(.80, 129.9), (.70, 130.9), (.55, 133.1), (.45, 133.9), (.40, 133.6), (.378, 130.3), (.382, 124.5), (.40, 119.6), (.46, 116.2), (.55, 114.3), (.69, 113.0), (.80, 111.9)]
    HP = np.concatenate([pt([(.984, 128.6), (.90, 129.0)]), spline(pt(cova), 6), pt([(.90, 111.1), (.95, 110.7), (.984, 110.5)]), pt([(.984, a) for a in (114, 118, 122, 125.5)])]); sd = lambda L, b: Grid(lambda q: np.where(inside(q, L), -1, 1) * dist(q, L, True), (.20, -.50), (1.08, .50), .005, blur=b); sl, sh = sd(LP, 1.2), sd(HP, 1.0); DI = spline(pt(dir_), 6); sdi = Grid(lambda q: dist(q, DI), (.20, -.50), (1.08, .50), .005, blur=.6)          # sdi: distância à aresta de onde a face desce
    from scipy.interpolate import PchipInterpolator as C; dh = C([0, .35, .5, .6, .7, .8, .9, .95, .985, 1.1], [.031, .031, .030, .0265, .0225, .0165, .0085, .0040, .0008, .0008]); PI = C([0, .78, .80, .90, .96, .985, 1.1], [.0240, .0240, .0235, .0170, .0110, .0060, .0060])
    def D(Q):
        x, y, z = Q.T; r, a = polar(x, z); q = r / R; h = Y(r) - y; a = a - math.radians(118); f = a - w * np.round(a / w); fd = dh(q); pi_ = np.maximum(PI(q) - fd, 0); declive = np.hypot(1, np.interp(q, [.3, .6, 1], [1.2, .9, .35])); cava = furo = np.full(len(r), 9.)
        for o in (-w, 0, w):                                                                 # tira-se à jante o volume de cada abertura; as arestas são o encontro de duas superfícies contínuas, por isso saem limpas
            p = np.stack([q * np.cos(f + o), q * np.sin(f + o)], 1); L, H, I = sl(p) * R, sh(p) * R, sdi(p) * R; t = I / np.maximum(I + np.maximum(H, 0), 1e-6); face = fd * t ** 1.25 + pi_ * sm(-.002, .0085, -H); c = np.maximum(L, (h - face) / declive); cava = np.minimum(cava, c); furo = np.minimum(furo, H + .0010)
        k = -liga(h, cava, .0060); furo = np.maximum(furo, r - (.80 * R + .10 * np.maximum(h - .02, 0))); return np.maximum(-liga(-k, liga(furo, np.interp(q, [.3, .98], [.050, .056]) - h, .0080), .0025), r - .981 * R)
    peca(D, .2830, HW - .075, HW + .001, 'RimFace', .0017, 38000)
    yb = float(Y(.276 * R)) - .0004; turn([(0, yb + .0014), (.108 * R, yb + .0014), (.114 * R, yb + .0004), (.118 * R, yb + .0010), (.262 * R, yb + .0010), (.268 * R, yb - .0006), (.270 * R, yb - .010)], 'RimFace', 72); turn([(.264 * R, yb - .0008), (.277 * R, yb + .0002)], 'RimBlack', 72); emblem(lambda u, v: (Vector((-u, yb + .0014, v)), Vector((0, 1, 0))), .036, 'RimEdge', .0011); valvula(.246, 270, HW - .030)

def uberturbine():
    """Überturbine 21" (Performance): onze pás curvas e cubo de roda dentada; a mesma forma da do Model 3 nosso, à escala da jante de 21\""""
    ri = .2980; tyre(ri); barrel(ri); travao(True); n = 11; st = 360 / n; c = (471, 473); K = ri / .2765; y = lambda r: HW - .0105 - .023 * max(0, 1 - r / (.26 * K)) ** 1.5; edge = lambda *p: M3.edge(*p, c=c, k=K)
    turn([(ri + .001, HW - .022), (ri - .0005, HW - .010), (ri - .0035, HW - .0082), (.2610 * K, HW - .0098), (.2590 * K, HW - .0104)], 'RimFace', 132); turn([(.2615 * K, HW - .0100), (.236 * K, HW - .0190), (.214 * K, HW - .0300), (.2125 * K, HW - .060)], 'RimDark', 110)
    R0 = edge((400, 85), (408, 130), (420, 180), (440, 260), (458, 330), (466, 345)); L0 = edge((345, 97), (326, 112), (320, 130), (328, 210), (360, 285), (405, 350), (414, 356))
    for i in range(n):
        a = lambda r: L0(min(r, .2545 * K)) - (max(0, r / K - .2475) / .0140) ** 2 * 11 + (max(0, .086 - r / K) / .0095) ** 2 * -9; b = lambda r: R0(min(r, .267 * K)) + st + (max(0, .086 - r / K) / .0095) ** 2 * 9
        blade([v * K for v in (.0765, .083, .092, .108, .130, .155, .180, .205, .228, .246, .2560, .2640)], b, a, lambda r, u: y(r) - .0105 * max(0, (u - .45) / .55) ** 1.5 * math.sin(math.pi * min(1, max(0, (r / K - .07) / .19))) ** .7, .026, 'RimFace', .0022, .0016, cols=(.18, .4, .6, .78, .9), k0=st * i, wm='RimDark')
    z = y(.075 * K); T = lambda L: [(r * K, h) for r, h in L]; turn(T([(.0660, z - .010), (.0690, z + .0008), (.0785, z + .0008), (.0820, z - .006), (.0820, z - .030)]), 'RimFace', 66); turn(T([(0, z + .0035), (.0270, z + .0035), (.0290, z + .0015), (.0410, z + .0015), (.0425, z), (.0640, z - .001), (.0655, z - .003), (.0655, z - .012)]), 'RimFace', 66)
    for i in range(14): blade([.0480 * K, .0530 * K, .0615 * K], lambda r: 5 + .22 / r, lambda r: 5 - .22 / r, lambda r, u: z + .0004, .003, 'RimBlack', .0004, .0002, cols=(.5,), k0=360 / 14 * i)
    emblem(lambda u, v: (Vector((-u, z + .0035, v)), Vector((0, 1, 0))), .038, 'RimEdge', .0011)

def build():
    out = W.build((gemini, geminibare, induction, uberturbine))
    for o in out:
        if '_Caliper' not in o.name: continue
        o.data = o.data.copy(); fr = o.location.x > 0; a = 0 if fr else math.radians(6 if o.location.y > 0 else -6); k = 1 if fr else .86; o.data.transform(Matrix.Rotation(a, 4, 'Y') @ Matrix.Diagonal((k, 1, k, 1)))
    return out
