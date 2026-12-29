"""Rodas do Model X (2021+), desenhadas de raiz: Cyberstream 20" e Turbine 22" (2021–2025), Perihelix 20" (com e sem tampas) e Machina 22" (desde
junho de 2025). Pneu, travões e símbolo vêm de model3_wheels.py e modely_wheels.py; as peças de contorno (placa, fita) de models_wheels.py. Linhas
lidas em fotografias de frente, em frações do raio do aro (x para a direita, y para cima); as formas são desenhadas aqui."""
from models_wheels import *
from models_wheels import P, turn, tyre, barrel, travao, valvula, HW, rod
import model3_wheels as W
W.TR, W.WB, W.Y0 = TR, WB, Y0 = .3725, 1.4825, .853
def par(L, n=5, cantos=(), r=.055, rc=.012):
    """contorno fechado de troços direitos com os cantos arredondados; n pontos em cada vértice, para casar com outro contorno de vértices iguais. cantos: vértices vivos"""
    L = np.array(L, float); N = len(L); t = np.linspace(0, 1, n)[:, None]; out = []
    for i in range(N):
        a, b, c = L[i - 1], L[i], L[(i + 1) % N]; q = rc if i in cantos else r; u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); p0, p1 = b + u / lu * min(q, .47 * lu), b + v / lv * min(q, .47 * lv); out.append((1 - t) ** 2 * p0 + 2 * t * (1 - t) * b + t * t * p1)
    return np.concatenate(out)
def dobra(k, a0, inc, r0=.30, r1=.93, meio=False):
    """relevo das pás: k pás com o eixo em a0 (graus); cada uma desce inc por metro para um lado (alternado) ou, com meio, para os dois lados do vinco"""
    def f(q):
        r = np.linalg.norm(q, axis=1); w = 360 / k; g = (np.degrees(np.arctan2(q[:, 1], q[:, 0])) - a0) / w; i = np.round(g); d = r * np.sin(np.radians((g - i) * w)); fa = sm(r0 - .06, r0 + .10, r) * sm(r1 + .03, r1 - .22, r)
        return inc * fa * (np.abs(d) if meio else np.maximum(0, .11 + d * np.where(i % 2 == 0, 1, -1)))
    return f
def aro(ri, m='RimFace', d=.0125): turn([(ri + .001, HW - .024), (ri - .0004, HW - .0112), (ri - .0022, HW - .0094), (ri - .0050, HW - .0086), (ri - .0080, HW - .0096), (ri - .0100, HW - d)], m, 144)
def cova(O, I, Y, R, k, h, m='RimFace', fundo=.052, mf='Under', c=.010):
    """parede de uma abertura: do contorno O, na face, desce até ao contorno I (h de fundo) e daí a direito; c: beira arredondada"""
    O, I = np.concatenate([O, O[:1]]), np.concatenate([I, I[:1]]); u = I - O; l = np.maximum(np.linalg.norm(u, axis=1, keepdims=True), 1e-9); M = O + u * np.minimum(.25, .0065 / l); y = Y(O)
    h_ = np.broadcast_to(h, len(O)); fita(O, y - .0001, M, y - .0010, R, 'RimEdge2' if m == 'RimFace' else m, k); fita(M, y - .0010, I, y - h_, R, m, k); fita(I, y - h_, I, y - h_ - fundo, R, mf, k)
def disco(R, r1, Y, furos, m='RimFace', n=144, passo_=.050, **k): placa(arcoc(r1, 0, 360 - 360 / n, n), R, Y, m, ((0, .0004), (.004, 0)), ((0, .006),), furos=furos, passo_=passo_, **k)
def simbolo(y0, r, m='RimDark'): emblem(lambda u, v: (Vector((-u, y0 + .0002, v)), Vector((0, 1, 0))), r, m, .0010)

def cyberstream():
    """20": dez raios largos aos pares; cada par nasce do mesmo bico, com arestas vivas e aberturas de paredes inclinadas"""
    ri = R = .2835; tyre(ri); barrel(ri); travao(False); aro(ri); Y = lambda q: HW - .0125 - .034 * np.maximum(0, .96 - np.linalg.norm(q, axis=1)) ** 1.35
    A = [(.018, -.322), (.062, -.385), (.108, -.455), (.128, -.560), (.160, -.720), (.196, -.925), (.090, -.938), (-.040, -.934), (-.160, -.905), (-.143, -.800), (-.100, -.640), (-.050, -.470)]
    a = [(.015, -.382), (.045, -.412), (.078, -.468), (.093, -.560), (.112, -.690), (.126, -.782), (.080, -.800), (-.020, -.800), (-.116, -.790), (-.118, -.745), (-.078, -.620), (-.030, -.480)]
    L = [(-.022, -.250), (-.090, -.360), (-.155, -.470), (-.250, -.620), (-.330, -.770), (-.405, -.862)]; V = [tuple(p) for p in rod(L[::-1], 72)]          # beira do raio seguinte
    B = [(.030, -.272), (.080, -.330), (.200, -.460), (.290, -.600), (.336, -.700), (.398, -.860)] + [(.560, -.755), (.680, -.640)] + V[:-1] + [(.205, -.150), (.120, -.215)]
    b = [(.140, -.262), (.160, -.300), (.225, -.425), (.290, -.565), (.330, -.650), (.358, -.700), (.470, -.645), (.575, -.560), (.588, -.530), (.520, -.440), (.462, -.368), (.400, -.292), (.352, -.246), (.262, -.206), (.200, -.206)]
    O1, I1, O2, I2 = par(A, 5, (0, 5, 8)), par(a, 5, (0, 5, 8), rc=.022), par(B, 5, (5, 8)), par(b, 5, (5, 8), rc=.030); disco(R, .967, Y, [rod(o, 72 * k) for k in range(5) for o in (O1, O2)]); cova(O1, I1, Y, R, 5, .016); cova(O2, I2, Y, R, 5, .019)
    y0 = float(Y(np.array([[.12, 0.]]))[0]); E = par([(r * math.cos(t), r * math.sin(t)) for i in range(5) for t, r in ((math.radians(90 + 72 * i - 13), .262), (math.radians(90 + 72 * i + 13), .262), (math.radians(126 + 72 * i), .150))], 6, r=.020); placa(E, R, lambda q: y0 + .0085 - .050 * np.linalg.norm(q, axis=1) ** 2, 'RimCover', ((0, .0020), (.010, .0004), (.020, 0)), ((0, .016),)); simbolo(y0 + .0083, .032, 'RimEdge'); valvula(.236, 305, HW - .030)

def turbine():
    """22": dez pás largas com uma aresta viva; junto ao aro, uma placa encaixada em cada abertura"""
    ri = R = .3105; tyre(ri); barrel(ri); travao(True); aro(ri); Y = lambda q: HW - .0125 - .036 * np.maximum(0, .96 - np.linalg.norm(q, axis=1)) ** 1.25
    def ab(f, r0):
        X = [(-.100, .539), (-.056, .335), (-.024, .268), (.024, .268), (.058, .335), (.112, .560)] if f == 0 else [(-.088, .539), (-.066, .335), (-.062, .205), (.062, .205), (.072, .335), (.104, .560)]; E = [(-.172, .930), (-.140, .754)] + X + [(.172, .776), (.218, .930), (.090, .950), (-.040, .952)]
        Z = [(-.078, .545), (-.034, .372), (-.010, .318), (.012, .318), (.036, .372), (.084, .560)] if f == 0 else [(-.066, .545), (-.046, .340), (-.042, .205), (.042, .205), (.050, .340), (.080, .560)]; I = [(-.140, .900), (-.114, .748)] + Z + [(.140, .768), (.180, .900), (.080, .918), (-.030, .920)]; return par(E, 5, (0, 9, 4, 5), r=.035), par(I, 5, (0, 9), rc=.016, r=.035)
    Y0_ = Y; D_ = dobra(10, 72, .085); Y = lambda q: Y0_(q) - R * D_(q)
    T = [ab(0, .300), ab(1, .262)]; disco(R, .967, Y, [rod(T[k % 2][0], 36 * k) for k in range(10)])
    for i in (0, 1): O, I = [rod(q, 36 * i) for q in T[i]]; cova(O, I, Y, R, 5, .020)
    PL = np.concatenate([[(-.158, .930), (-.135, .795)], arcoc(.8065, 99.6, 77.4, 9), [(.178, .795), (.205, .930)], arcoc(.9525, 77.6, 99.6, 11)[1:-1]]); PL = canto(np.concatenate([PL, PL[:1]]), .006, 3)[:-1]
    placa(PL, R, lambda q: Y0_(q) - .0016, 'RimCover', ((0, .0014), (.0050, .0002), (.0080, 0)), ((0, .030),), 'Under', k=10)
    y0 = float(Y0_(np.array([[.20, 0.]]))[0]); E = par([(r * math.cos(t), r * math.sin(t)) for i in range(5) for t, r in ((math.radians(90 + 72 * i - 8), .226), (math.radians(90 + 72 * i + 8), .226), (math.radians(126 + 72 * i - 19), .268), (math.radians(126 + 72 * i + 19), .268))], 6, r=.026)
    placa(E, R, lambda q: y0 + .0060 - .020 * np.linalg.norm(q, axis=1) ** 2, 'RimFace', ((0, .0028), (.012, .0006), (.024, 0)), ((0, .022),)); turn([(.092 * R, y0 + .0050), (.090 * R, y0 + .0062), (.086 * R, y0 + .0064), (0, y0 + .0066)], 'RimFace', 48); simbolo(y0 + .0066, .036, 'RimBlack'); valvula(.262, 270, HW - .026)

# ---- Perihelix: cinco pás em espiral; com as tampas, placas escuras nas pás e no fundo das cavidades
_CL = [(-.110, .185), (-.210, .275), (-.330, .415), (-.410, .545), (-.455, .690), (-.462, .805)]; _CR = [(.190, .905), (.168, .775), (.100, .620), (.020, .460), (-.055, .305)]
_IL = [(-.110, .335), (-.200, .425), (-.305, .548), (-.375, .628), (-.418, .720), (-.430, .792)]; _IR = [(.160, .880), (.124, .755), (.030, .625), (-.025, .500), (-.075, .400)]; _TO = [(-.260, .892), (-.030, .930)]; _TI = [(-.240, .868), (-.030, .905)]
def _per():
    ri = R = .2835; tyre(ri); barrel(ri); travao(True); aro(ri); Y = lambda q: HW - .0125 - .026 * np.maximum(0, .96 - np.linalg.norm(q, axis=1)) ** 1.35; return ri, R, Y, par(_CL + _TO + _CR, 5, (0, 5, 8), r=.110), par(_IL + _TI + _IR, 5, (0, 5, 8), rc=.022, r=.110)
def perihelix():
    """20" como vem de fábrica: pás em espiral com placas escuras e uma janela pequena em cada cavidade"""
    ri, R, Y, O, I = _per(); disco(R, .967, Y, [rod(O, 72 * k) for k in range(5)]); cova(O, I, Y, R, 5, .015, fundo=.004, mf='RimCap')
    J = par([(-.112, .352), (-.200, .440), (-.296, .548), (-.190, .592), (-.090, .612), (.008, .614), (-.040, .505), (-.078, .420)], 4, (0, 2, 5)); y1 = lambda q: Y(q) - .0165 + .010 * np.maximum(0, np.linalg.norm(q, axis=1) - .60); placa(dentro(limpa(I), .001), R, y1, 'RimCap', ((0, .0002), (.003, 0)), ((0, .010),), furos=[J], k=5, passo_=.045); J2 = np.concatenate([J, J[:1]]); fita(J2, y1(J2), J2, y1(J2) - .040, R, 'Under', 5)
    L2 = rod(_CL, -72); D = [np.array(p) for p in [(.272, .885), (.235, .765), (.160, .610), (.075, .450), (.010, .310), (-.030, .200)]]; Q = [(-.022, .155), (.060, .118), (.112, .132)] + [tuple(p + q) for p, q in zip(L2, [(-.026, .030), (-.032, .032), (-.034, .034), (-.036, .036), (-.036, .036), (-.030, .034)])]; Q = [q for q in Q]
    top = [(q[0], q[1]) for q in arcoc(.918, math.degrees(math.atan2(Q[-1][1], Q[-1][0])) + 2.2, math.degrees(math.atan2(.885, .272)) - 1.5, 6)]; placa(par(np.concatenate([Q, [top[0], top[3], top[5]], [tuple(p) for p in D]]), 4, (), r=.030), R, lambda q: Y(q) + .0006, 'RimCap', ((0, .0022), (.0060, .0004), (.0100, 0)), ((0, .006),), 'Under', k=5)
    y0 = float(Y(np.array([[.1, 0.]]))[0]); turn([(.122 * R, y0 - .0004), (.112 * R, y0 + .0008), (0, y0 + .0012)], 'RimCap', 48); simbolo(y0 + .0012, .028, 'RimFace'); valvula(.232, 308, HW - .030)
def perihelix_bare():
    """20" sem as tampas: cinco pares de raios em espiral e porcas à vista"""
    ri, R, Y, O, I = _per(); L2 = rod(_CL, -72)
    G = par([(.060, .300), (.105, .440), (.160, .560), (.225, .700), (.262, .800), (.285, .872), (.400, .826), (.500, .765), (.462, .690), (.372, .590), (.280, .480), (.190, .350), (.120, .270)], 5, (5, 7), r=.080); g = par([(.082, .330), (.128, .455), (.186, .572), (.250, .700), (.284, .785), (.300, .838), (.395, .796), (.470, .745), (.432, .676), (.345, .575), (.258, .465), (.172, .355), (.118, .305)], 5, r=.080)          # fenda entre os dois raios do par
    I = par([(-.100, .360), (-.180, .440), (-.280, .560), (-.350, .645), (-.392, .730), (-.402, .782), (-.230, .845), (-.030, .880), (.140, .850), (.104, .742), (.016, .620), (-.035, .510), (-.075, .430)], 5, r=.100)
    disco(R, .967, Y, [rod(o, 72 * k) for k in range(5) for o in (O, G)]); cova(O, I, Y, R, 5, .018); cova(G, g, Y, R, 5, .014)
    y0 = float(Y(np.array([[.1, 0.]]))[0])
    for k in range(5): v = P(.200 * R, 90 + 24 + 72 * k, 0); lathe([(0, 0), (.0085, 0), (.0105, .0012), (.0118, .0032)], v.x, y0 - .0010, v.z, 1, 'RimBlack', 'RimBlack', 14)
    turn([(.100 * R, y0 - .0010), (.096 * R, y0 + .0012), (0, y0 + .0014)], 'RimFace', 40); simbolo(y0 + .0014, .028, 'RimEdge'); valvula(.232, 308, HW - .030)
perihelix_bare.id = 'perihelixbare'

def machina():
    """22": sete raios que se abrem em dois junto ao aro, com uma placa escura no meio e uma tampa redonda no centro"""
    ri = R = .3105; tyre(ri); barrel(ri); travao(True); aro(ri); w = 360 / 7; Y = lambda q: HW - .0125 - .024 * np.maximum(0, .96 - np.linalg.norm(q, axis=1)) ** 1.30
    Y0_ = Y; D_ = dobra(7, -90, .20, .30, .80, True); Y = lambda q: Y0_(q) - R * D_(q)
    O = [(.030, -.225), (.052, -.330), (.100, -.470), (.158, -.612), (.196, -.700), (.232, -.728), (.330, -.738), (.425, -.736), (.450, -.708), (.418, -.612), (.350, -.440), (.292, -.318), (.215, -.205), (.110, -.180)]
    I = [(.090, -.240), (.108, -.340), (.134, -.470), (.180, -.592), (.212, -.668), (.244, -.698), (.320, -.704), (.394, -.701), (.411, -.672), (.380, -.568), (.322, -.420), (.270, -.316), (.205, -.222), (.140, -.205)]
    PL = par([(-.018, -.655), (.110, -.738), (.156, -.812), (.200, -.945), (.080, -.957), (-.060, -.957), (-.236, -.930), (-.196, -.832), (-.104, -.732)], 6, (), r=.022)
    O_, I_ = par(O, 5, (4, 7, 0, 13), r=.040), par(I, 5, (4, 7), rc=.022, r=.040); fs = [q for k in range(7) for q in (rod(O_, w * k), rod(dentro(limpa(PL[::-1] if (PL[:, 0] * np.roll(PL[:, 1], -1) - PL[:, 1] * np.roll(PL[:, 0], -1)).sum() < 0 else PL), -.0085), w * k))]
    disco(R, .985, Y, fs, vincos=[rod([(0, -.29), (0, -.63)], w * k) for k in range(7)], face=lambda q: np.floor((np.degrees(np.arctan2(q[:, 1], q[:, 0])) + 90) / w * 2) % 2, passo_=.030); cova(O_, I_, Y, R, 7, .020)
    placa(PL, R, lambda q: Y0_(q) - .0004, 'RimCap', ((0, .0026), (.0060, .0005), (.0110, 0)), ((0, .010),), 'Under', k=7)
    placa(dentro(limpa(PL if (PL[:, 0] * np.roll(PL[:, 1], -1) - PL[:, 1] * np.roll(PL[:, 0], -1)).sum() > 0 else PL[::-1]), -.016), R, lambda q: Y0_(q) - .0085, 'Under', ((0, 0), (.004, 0)), ((0, .002),), k=7)          # fundo escuro da ranhura à volta da placa
    y0 = float(Y0_(np.array([[.28, 0.]]))[0]); t = np.linspace(0, 2 * np.pi, 140, endpoint=False); r = .283 - .010 * np.maximum(0, np.cos(7 * (t + np.pi / 2 + np.pi / 7))) ** 3; placa(np.stack([r * np.cos(t), r * np.sin(t)], 1), R, lambda q: y0 + .0125 - .10 * np.linalg.norm(q, axis=1) ** 2, 'RimFace', ((0, .0036), (.010, .0010), (.022, .0001)), ((0, .016),)); yc = y0 + .0125
    turn([(.112 * R, yc - .0012), (.109 * R, yc - .0004), (.104 * R, yc - .0004), (.101 * R, yc - .0014)], 'RimCover', 56); simbolo(yc + .0002, .036, 'RimCover'); valvula(.262, 270, HW - .022)

def build():
    """as pinças de trás são mais pequenas e um pouco mais acima"""
    out = W.build((cyberstream, turbine, perihelix, perihelix_bare, machina))
    for o in out:
        if '_Caliper' not in o.name: continue
        o.data = o.data.copy(); fr = o.location.x > 0; a = 0 if fr else math.radians(6 if o.location.y > 0 else -6); k = 1 if fr else .86; m = Matrix.Rotation(a, 4, 'Y') @ Matrix.Diagonal((k, 1, k, 1)); o.data.transform(m)
    return out
