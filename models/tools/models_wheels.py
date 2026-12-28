"""Rodas do Model S (2021+), desenhadas de raiz: Magnetite 19" e Velarium 21" (desde junho de 2025), Tempest 19" e Arachnid 21" (2021–2025). Pneu,
travões e símbolo vêm de model3_wheels.py e modely_wheels.py, com as medidas do Model S. Ângulos e raios lidos em fotografias de frente, abertas
em ângulo por raio (raio em frações do raio da jante, 0° à direita); as formas são desenhadas aqui."""
from modely_wheels import *
from modely_wheels import P, turn, tyre, barrel, cap, tab, sm, lip, travao, malha, valvula, HW
import model3_wheels as W
W.TR, W.WB, W.Y0 = TR, WB, Y0 = .355, 1.480, .845
def linhas(rs, cols, R, k, passo_, mats, idx, furo=None):
    """superfície por raio (linhas) e por ângulo (cols(r): lista de (ângulo, y)), repetida k vezes; furo(j, r): quadrados que ficam abertos"""
    G = [[(r * R, a, y) for a, y in cols(r)] for r in rs]
    for i in range(k):
        bm = bmesh.new(); V = [[bm.verts.new(P(q[0], q[1] + passo_ * i, q[2])) for q in l] for l in G]
        for r, a, b in zip(rs, V, V[1:]):
            for j in range(len(a) - 1):
                if furo and furo(j, r): continue
                f = bm.faces.new((a[j], a[j + 1], b[j + 1], b[j])); f.material_index = idx(j)
        orient(bm, Vector((0, 1, 0))); finish(bm, mats[0], mats, merge=False)

# ---- peças de contorno: linhas lidas nas fotografias em (x, y), vistas de fora, em frações do raio do aro; faces lisas, beiras chanfradas e paredes
from mathutils.geometry import delaunay_2d_cdt
def lin(p, tol=.0016, n=6):
    """linha regular que passa a menos de tol dos pontos lidos (não os segue um a um: era isso que fazia as beiras ondularem)"""
    from scipy.interpolate import UnivariateSpline as U
    p = np.array(p, float)
    if len(p) < 4: return spline(p, n)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; w = np.ones(len(p)); w[[0, -1]] = 25; t = np.linspace(0, d[-1], n * (len(p) - 1) + 1); return np.stack([U(d, p[:, i], w=w, s=len(p) * tol ** 2)(t) for i in (0, 1)], 1)
def canto(P, r, n=7):
    """linha de troços direitos com os cantos arredondados (r: distância ao canto)"""
    P = np.array(P, float); L = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]): u, v = (a - b) / np.linalg.norm(a - b) * r + b, (c - b) / np.linalg.norm(c - b) * r + b; L += [(1 - q) ** 2 * u + 2 * q * (1 - q) * b + q * q * v for q in np.linspace(0, 1, n)]
    return np.array(L + [P[-1]])
def rod(L, g): c, s = math.cos(math.radians(g)), math.sin(math.radians(g)); return np.asarray(L, float) @ np.array([[c, s], [-s, c]])
def arcoc(r, a, b, n=16): t = np.radians(np.linspace(a, b, n)); return np.stack([r * np.cos(t), r * np.sin(t)], 1)
ang = lambda p: math.degrees(math.atan2(p[1], p[0]))
def ate(L, r):
    """linha cortada ou prolongada a direito até ao raio r, na ponta que está mais perto do aro"""
    L = np.asarray(L); inv = np.linalg.norm(L[0]) > np.linalg.norm(L[-1]); L = L[::-1] if inv else L; m = np.linalg.norm(L, axis=1); L = L[:len(L) - int(np.argmax(m[::-1] < r - .006))]; a, b = L[-4], L[-1]; u = (b - a) / np.linalg.norm(b - a); k = -b @ u + math.sqrt((b @ u) ** 2 - b @ b + r * r); L = np.concatenate([L, [b + u * k]]); return L[::-1] if inv else L
def limpa(L, e=.0035):
    q = [L[0]]
    for p in L[1:]:
        if np.linalg.norm(p - q[-1]) > e: q.append(p)
    return np.array(q[:-1] if np.linalg.norm(q[0] - q[-1]) < e else q)
def dentro(L, d):
    """contorno fechado (sentido contrário aos ponteiros) metido d para dentro"""
    a = L - np.roll(L, 1, 0); b = np.roll(L, -1, 0) - L; a, b = [np.stack([-v[:, 1], v[:, 0]], 1) / np.linalg.norm(v, axis=1, keepdims=True) for v in (a, b)]; m = a + b; return L + m * (d / np.maximum((m * a).sum(1), .45))[:, None]
def placa(L, R, topo, mat_, bordo=((0, .0016), (.0062, .0003), (.0110, 0)), parede=((0, .010),), mw=None, furos=(), vincos=(), k=0, passo_=.055, face=None):
    """peça vista de frente: L contorno em frações do raio R; topo(x, y): altura (m); bordo: chanfro (metido para dentro, descido); parede: anéis para fora (fração, descido)"""
    L = limpa(np.asarray(L)); x, y = L.T; L = L if (x * np.roll(y, -1) - y * np.roll(x, -1)).sum() > 0 else L[::-1]; aneis = [dentro(L, d) for d, _ in bordo]; n = len(L); F, N, M = [], [], []
    def nt(P, c=None): Q = P if c is None else P * .97 + c * .03; e = 1e-3; g = np.stack([topo(Q + [e, 0]) - topo(Q - [e, 0]), topo(Q + [0, e]) - topo(Q - [0, e])], 1) / (2 * e * R); v = np.c_[-g, np.ones(len(Q))]; return v / np.linalg.norm(v, axis=1, keepdims=True)
    e_ = np.roll(L, -1, 0) - L; fo = np.stack([e_[:, 1], -e_[:, 0]], 1) / np.linalg.norm(e_, axis=1, keepdims=True); an = np.roll(fo, 1, 0); vm = fo + an; vm /= np.maximum(np.linalg.norm(vm, axis=1, keepdims=True), 1e-9); canto = (fo * an).sum(1) < .85
    def fora(i, j): return np.where(canto[i][:, None], fo[j], vm[i])                                    # normal para fora no ponto i, visto do lado j
    def anel(A, ha, na, B, hb, nb, m):
        i = np.arange(n); q = (i + 1) % n
        for a in i: F.append([(*A[a], ha[a]), (*A[q[a]], ha[q[a]]), (*B[q[a]], hb[q[a]]), (*B[a], hb[a])]); M.append(m)
        f0, f1 = fora(i, i), fora(q, i); u = lambda f, P, c: (lambda v: v / np.linalg.norm(v, axis=1, keepdims=True))(np.c_[f * c, np.zeros(n)] + nt(P) * (1 - c)); N.append(np.stack([u(f0, A[i], na), u(f1, A[q], na), u(f1, B[q], nb), u(f0, B[i], nb)], 1))
    H = [topo(A) - d for A, (_, d) in zip(aneis, bordo)]; c = np.linspace(.62, 0, len(bordo))
    for a in range(len(bordo) - 1): anel(aneis[a], H[a], c[a], aneis[a + 1], H[a + 1], c[a + 1], 0)
    A, ha = aneis[0], H[0]
    for d, h in parede: B = dentro(L, -d); hb = topo(L) - h; anel(B, hb, 1, A, ha, 1, 1 if mw else 0); A, ha = B, hb
    C = aneis[-1]; g = np.arange(-1.1, 1.1, passo_); X = np.stack(np.meshgrid(g + .0071, g + .0037), -1).reshape(-1, 2); X = X[inside(X, C)]; X = X[dist(X, C, True) > passo_ * .4]; V, E = [*C], [(a, (a + 1) % n) for a in range(n)]
    for h in furos: X = X[~inside(X, h)]; X = X[dist(X, h, True) > passo_ * .25]; o = len(V); V += [*h]; E += [(o + a, o + (a + 1) % len(h)) for a in range(len(h))]
    for v in vincos: v = np.asarray(v, float); v = v[0] + (v[1] - v[0]) * np.linspace(0, 1, 16)[:, None]; X = X[dist(X, v) > passo_ * .3]; v = v[inside(v, C)]; v = v[dist(v, C, True) > 1e-3]; o = len(V); V += [*v]; E += [(o + a, o + a + 1) for a in range(len(v) - 1)]
    V2, _, T, *_ = delaunay_2d_cdt([Vector(p) for p in [*V, *X]], E, [], 0, 1e-7); V2 = np.array(V2); T = np.array([t for t in T if len(t) == 3]); ct = V2[T].mean(1); ok = inside(ct, C)
    for h in furos: ok &= ~inside(ct, h)
    T, ct = T[ok], ct[ok]; hv = topo(V2); fc = face(ct) if face else np.zeros(len(T))          # cada face da dobra fica 0,1 mm desencontrada: assim a preparação do ficheiro não arredonda o vinco
    NT = np.stack([nt(V2[T[:, a]], ct) for a in range(3)], 1); Fs = [([(*V2[a], hv[a] - q * 1.2e-4) for a in t], w, 0) for t, w, q in zip(T, NT, fc)] + [(f, w, m) for f, w, m in zip(F, np.concatenate(N), M)]
    p3 = lambda q: (-q[0], q[2], q[1]); vs, fs, ns, ms = [], [], [], []
    for f, w, m in Fs:
        a = np.array([p3((q[0] * R, q[1] * R, q[2])) for q in f]); b = np.array([p3(q) for q in w]); g_ = np.cross(a[1] - a[0], a[2] - a[0])
        if g_ @ b.mean(0) < 0: a, b = a[::-1], b[::-1]
        o = len(vs); vs += [tuple(q) for q in a]; fs.append(list(range(o, o + len(a)))); ns += [tuple(q) for q in b]; ms.append(m)
    mats = [mat_, mw] if mw else [mat_]; me = bpy.data.meshes.new('placa'); me.from_pydata(vs, [], fs); [me.materials.append(MATS[q]) for q in mats]; me.polygons.foreach_set('material_index', ms); me.polygons.foreach_set('use_smooth', [True] * len(fs)); me.normals_split_custom_set([Vector(q) for q in ns]); o = bpy.data.objects.new('placa', me); kit.scn.collection.objects.link(o)
    for g in (range(1) if not k else range(k)):
        q = o if g == 0 else o.copy()
        if g: q.data = o.data.copy(); q.data.transform(Matrix.Rotation(-math.radians(360 / k * g), 4, 'Y')); kit.scn.collection.objects.link(q)
        PARTS.setdefault(mat_, []).append(q)
def fita(A, ha, B, hb, R, m, k):
    """parede entre duas linhas (o mesmo número de pontos), cada uma com a sua altura"""
    for g in range(k): U, V = rod(A, 360 / k * g) * R, rod(B, 360 / k * g) * R; malha([[Vector((-u[0], a, u[1])), Vector((-v[0], b, v[1]))] for u, a, v, b in zip(U, ha, V, hb)], m)
def iguais(L, n): d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; t = np.linspace(0, d[-1], n); return np.stack([np.interp(t, d, L[:, i]) for i in (0, 1)], 1)
import kit

def magnetite():
    """19": tampa preta brilhante presa numa jante de cinco V. Só se vê a crista metálica de cada V, a parede de dentro e uma janela inclinada; o resto do V é tapado
    por outra placa preta com uma dobra (linhas lidas na fotografia de frente da jante sem tampa e na da tampa montada)"""
    ri = R = .2690; tyre(ri); travao(False); PARTS['CaliperDark'] = PARTS.pop('CaliperGrey')          # atrás da tampa a pinça está à sombra: em cinzento claro confundia-se com a jante
    for o in PARTS['CaliperDark']: o.data.materials[0] = MATS['DiscDark']
    turn([(.150, HW - .070), (.2300, HW - .070), (.2560, HW - .040), (ri, HW - .024)], 'RimBarrel', 64)
    turn([(ri + .001, HW - .024), (ri - .0004, HW - .0120), (ri - .0022, HW - .0098), (ri - .0050, HW - .0090), (ri - .0078, HW - .0100), (ri - .0100, HW - .0128), (ri - .0112, HW - .0190)], 'RimFace', 144)
    Y = lambda q: HW - .0142 - .0120 * np.maximum(0, 1 - np.linalg.norm(q, axis=1)) ** 1.6
    AE = lin([(-.386, .876), (-.339, .795), (-.263, .670), (-.140, .474), (-.046, .333), (.026, .238), (.088, .1665)]); AD = lin([(.088, .1665), (.1565, .235), (.214, .297), (.265, .369), (.283, .456), (.288, .586), (.285, .731), (.281, .839), (.277, .917)])          # beira de fora do V, à esquerda e à direita
    BE = lin([(-.343, .894), (-.2905, .808), (-.2124, .680), (-.0894, .481), (-.0063, .351), (.0878, .234)]); BD = lin([(.0878, .234), (.135, .282), (.185, .340), (.225, .4016), (.243, .470), (.2505, .586), (.249, .731), (.2455, .839), (.242, .926)])          # crista
    CE = lin([(-.216, .778), (-.100, .586), (-.010, .456), (.095, .324)]); CD = lin([(.095, .324), (.135, .358), (.171, .398), (.200, .456), (.214, .550), (.220, .731)])          # fundo da parede
    r0 = .9560; pa = lambda p, r: p * r / np.linalg.norm(p); g = .0045; AE, AD, BE, BD = [ate(L, .9720) for L in (AE, AD, BE, BD)]; AE0, AD0, BE0, BD0 = [ate(L, r0) for L in (AE, AD, BE, BD)]; a0, a1 = ang(AE0[0]), ang(AD0[-1])
    giro = [np.concatenate([arcoc(r0, a0 + 72 * k, a1 + 72 * k + 72, 14), rod(AD0, 72 * k + 72)[::-1][1:], rod(AE0, 72 * k + 72)[::-1][1:-1]]) for k in range(5)]; t = np.linspace(0, 2 * np.pi, 28, endpoint=False)
    slot = np.stack([-.062 + .036 * np.sign(np.cos(t)) * abs(np.cos(t)) ** .75, -.852 + .060 * np.sign(np.sin(t)) * abs(np.sin(t)) ** .75], 1); placa(np.concatenate(giro), R, Y, 'RimCap', ((0, .0016), (.0050, .0004), (.0090, 0)), ((0, .012),), furos=[slot]); q = slot; turn([(.215, HW - .034), (.246, HW - .034)], 'RimBlack', 48); valvula(.2300, 265.9, HW - .024)
    # crista: segue o V e entra no aro
    placa(np.concatenate([AE, AD[1:], BD[::-1], BE[::-1][1:]]), R, lambda q: Y(q) + .0026, 'RimFace', ((g, .0030), (.0100, .0009), (.0160, .0001)), ((-g, .012),), k=5)
    # parede de dentro: larga e clara à esquerda, estreita à direita
    V_ = np.concatenate([BE0, BD0[1:]]); W_ = dentro(V_ if (V_[:, 0] * np.roll(V_[:, 1], -1) - V_[:, 1] * np.roll(V_[:, 0], -1)).sum() > 0 else V_[::-1], -g * 1.05); W_ = W_ if np.linalg.norm(W_[0] - V_[0]) < .03 else W_[::-1]; W_[0], W_[-1] = V_[0], V_[-1]; n = len(BE0)          # nasce debaixo da crista, sem folga à vista
    BE_, CE_ = iguais(W_[:n], 26), iguais(np.concatenate([[(-.292, .905)], CE]), 26); BD_, CD_ = iguais(W_[n - 1:], 26), iguais(np.concatenate([CD, [(.216, .930)]]), 26)
    for b, c in ((BE_, CE_), (BD_, CD_)): fita(b, Y(b) - .0002, c, Y(c) - .026, R, 'RimCover', 5); fita(c, Y(c) - .026, c + [0, .004], Y(c) - .050, R, 'Under', 5)          # parede num tom mais escuro do que a crista: iguais, ao longe pareciam manchas soltas (Diogo, 28/12/2026)
    # placa de dentro do V, com a dobra e a beira inclinada sobre a janela
    d = np.array([(-.050, .742), (.226, .462)]); u = (d[1] - d[0]) / np.linalg.norm(d[1] - d[0]); dob = lambda q: np.maximum(0, (q - d[0]) @ np.array([u[1], -u[0]])); BE, BD = BE0, BD0; i = int(np.argmin(np.abs(BE[:, 1] - .735))); j = int(np.argmin(np.abs(BD[:, 1] - .400)))
    I = np.concatenate([BE[:i], canto([(-.2360, .7215), (-.0850, .7105), (.2120, .3800)], .030), BD[j:], arcoc(r0, ang(BD[-1]), ang(BE[0]), 14)[1:-1]])
    placa(dentro(limpa(I), .0045), R, lambda q: Y(q) - .0004 - .34 * R * dob(q), 'RimCap', ((0, .0005), (.0035, 0)), ((0, .014),), 'Under', vincos=[d + np.array([-u, u]) * .10], k=5, face=lambda q: (dob(q) > 0) * 1.)
    y0 = float(Y(np.array([[0., 0.]]))[0]); emblem(lambda u, v: (Vector((-u, y0 + .0002, v)), Vector((0, 1, 0))), .028, 'RimDark', .0009)

# ---- Velarium: a mesma jante com e sem as tampas
VD = [(-.194, .952), (-.1935, .858), (-.186, .729), (-.168, .606), (-.1505, .503), (-.128, .406), (-.107, .342)]; VR = [(-.107, .342), (-.098, .320), (-.084, .303), (-.0595, .2925), (-.019, .2965), (.032, .319), (.084, .356)]; VE = [(.084, .356), (.146, .412), (.2165, .478), (.313, .572), (.435, .679), (.556, .782)]
def _vel():
    ri = R = .2980; tyre(ri); barrel(ri); travao(True); Y = lambda q: (lambda r: HW - .0112 - .0300 * np.maximum(0, .97 - r) * (r > .56) - (r <= .56) * (.0123 + .0100 * (.56 - r)))(np.linalg.norm(q, axis=1)); W7 = 360 / 7
    turn([(ri + .001, HW - .022), (ri - .0004, HW - .0110), (ri - .0020, HW - .0092), (ri - .0045, HW - .0086), (ri - .0070, HW - .0096), (ri - .0095, HW - .0125), (.920 * R, HW - .0215), (.845 * R, HW - .0400), (.826 * R, HW - .0470), (.820 * R, HW - .0760)], 'RimFace', 144)
    r0 = .962; D, C, E = ate(lin(VD), r0), lin(VR, .0008), ate(lin(VE), r0); O = np.concatenate([D, C[1:], E[1:]]); G = []
    for k in range(7): o = rod(O, -W7 * k); a, b = o[-1], rod(O, -W7 * (k + 1))[0]; G += [o, arcoc(r0, ang(a), ang(a) - (ang(a) - ang(b)) % 360, 6)[1:-1]]
    placa(np.concatenate(G), R, Y, 'RimFace', ((0, .0022), (.0055, .0006), (.0110, 0)), ((.006, .012), (.020, .034)))
    y0 = float(Y(np.array([[.285, 0.]]))[0]); turn([(.283 * R, y0 - .0006), (.279 * R, y0 - .0022), (.273 * R, y0 - .0022), (.268 * R, y0 + .0008), (.200 * R, y0 + .0026), (.160 * R, y0 + .0030), (.152 * R, y0 + .0018), (.148 * R, y0 - .0010), (.112 * R, y0 - .0006), (.106 * R, y0 - .0022), (.102 * R, y0 - .0008), (0, y0 - .0002)], 'RimFace', 96)
    emblem(lambda u, v: (Vector((-u, y0 - .0004, v)), Vector((0, 1, 0))), .034, 'RimEdge', .0010); return R, Y, W7, D, C, E
def velarium():
    """21" como vem de fábrica: sete raios largos e, entre eles, placas escuras dobradas em três faces; só fica aberto um triângulo junto ao aro"""
    R, Y, W7, D, C, E = _vel(); g = .0050; P0 = np.array((.3595, .876)); Q = np.array((.312, .801)); i = int(np.argmin(np.abs(np.linalg.norm(E, axis=1) - .686))); S_ = E[i]; r0 = .947
    pa = lambda p, r: p * r / np.linalg.norm(p); D0 = ate(D, r0); P0 = pa(P0, r0); I = limpa(np.concatenate([D0, C[1:], E[1:i + 1], [Q], arcoc(r0, ang(P0), ang(D0[0]), 16)[:-1]]))
    P1 = pa(P0, .985); c1, c2 = np.array((-.190, .606)), np.array((.035, .300)); lado = lambda q, a, b: ((q - a) @ np.array([-(b - a)[1], (b - a)[0]])) / np.linalg.norm(b - a); s1, s2 = [np.sign(lado(np.array([S_]), P1, c)[0]) for c in (c1, c2)]
    topo = lambda q: Y(q) - .0024 - R * (.085 * np.maximum(0, s1 * lado(q, P1, c1)) + .17 * np.maximum(0, s2 * lado(q, P1, c2)))
    placa(dentro(I, g), R, topo, 'RimCover', ((0, .0012), (.0040, .0002), (.0070, 0)), ((0, .010),), vincos=[(P1, c1), (P1, c2)], k=7, face=lambda q: (s1 * lado(q, P1, c1) > 0) * 1. + (s2 * lado(q, P1, c2) > 0)); valvula(.250, 292, HW - .026)
def velarium_bare():
    """21" sem as tampas: aos sete raios largos juntam-se sete mais finos, que nascem do lado deles; ao todo contam-se 14"""
    R, Y, W7, D, C, E = _vel(); T = lin([(-.170, .598), (.0775, .787), (.200, .889)], .001); F = lin([(.268, .889), (.215, .838), (.1615, .787), (.0646, .697), (-.019, .6116), (-.068, .5535), (-.0905, .506), (-.099, .451), (-.0985, .400), (-.092, .352), (-.082, .316)], .0012); i = [int(np.argmin(np.linalg.norm(D - p, axis=1))) for p in ((-.168, .606), (-.110, .350))]
    T, F = ate(T, .945), ate(F, .945); m = D[i[0]:i[1] + 1] - [.012, 0]; placa(np.concatenate([T[::-1], m, [(-.105, .322)], F[::-1]]), R, lambda q: Y(q) - .0034, 'RimFace', ((0, .0022), (.0055, .0006), (.0110, 0)), ((.006, .012), (.020, .032)), k=7); valvula(.250, 292, HW - .026)
velarium_bare.id = 'velariumbare'

def tempest():
    """19": tampão com sete pás largas em curva; ao lado de cada uma, uma placa preta brilhante e uma abertura"""
    ri = .2690; tyre(ri); turn([(0, HW - .066), (.2640, HW - .066), (ri, HW - .024)], 'RimBarrel', 48); lip(ri, 'RimFace'); R = ri - .0050; w7 = 360 / 7; Y = lambda r: HW - .0130 - .0110 * max(0, 1 - r) ** 1.4
    CR = tab((1, 74.6), (.85, 74.3), (.62, 74.0), (.50, 73.2), (.43, 71.8), (.36, 69), (.305, 63.5), (.265, 55), (.240, 45), (.225, 39)); HL = tab((1, 62.5), (.76, 61.9), (.64, 61.8), (.51, 60.6), (.41, 58.0), (.337, 54.4), (.29, 50), (.225, 38.6)); BL = tab((1, 50.6), (.80, 51.6), (.56, 53.3), (.42, 53.9), (.337, 53.4), (.30, 48.5), (.268, 41.5), (.225, 38.3)); BR = tab((1, 38.9), (.80, 38.4), (.56, 37.2), (.43, 36.3), (.33, 36.0), (.28, 36.9), (.225, 38))
    rs = np.r_[np.linspace(.225, .345, 12), np.linspace(.37, .78, 14), np.linspace(.80, .86, 4), np.linspace(.90, .985, 4), 1.]
    def cols(r):
        g = math.degrees(1 / R) / r; w = .0016 * g; y = Y(r); v = float(sm(.225, .32, r)); q = v * float(sm(1.0, .84, r)); ab = v * float(sm(.835, .800, r)); c, h, bl, br = CR(r), HL(r), BL(r), BR(r); bl = min(bl, h - .1); D = .024 * q
        return [(br + w7 - w, y - .0022 * v), (br + w7 - w * 1.8, y + .0008 * v), (lerp(br + w7, c, .5), y + .0016 * v), (c, y), (lerp(c, h, .25), y - .10 * D), (lerp(c, h, .5), y - .34 * D), (lerp(c, h, .75), y - .68 * D), (h, y - D), (h - .02, y - D - .020 * ab), (bl + .02, y - D - .020 * ab), (bl, y - .0050 * v), (bl - w * .6, y - .0016 * v), (lerp(bl, br, .5), y - .0008 * v), (br, y - .0022 * v)]
    linhas(rs, cols, R, 7, w7, ['RimFace', 'Gloss', 'RimBlack'], lambda j: 2 if j in (7, 8, 9) else 1 if j in (10, 11, 12) else 0, lambda j, r: j == 8 and .345 < r < .80)
    turn([(0, Y(.05) + .0016), (.105 * R, Y(.1) + .0014), (.112 * R, Y(.1) - .0006), (.228 * R, Y(.225))], 'RimFace', 60); emblem(lambda u, v: (Vector((-u, Y(.05) + .0016, v)), Vector((0, 1, 0))), .034, 'RimEdge', .0011); valvula(.232, 268, HW - .030)

def arachnid_s():
    """21": dez raios aos pares, de arestas vivas; a abertura estreita de cada par desce quase até ao cubo"""
    ri = .2980; tyre(ri); barrel(ri); travao(True); R = ri; Y = lambda r: HW - .0125 - .034 * max(0, 1 - r / .97) ** 1.30
    turn([(ri + .001, HW - .022), (ri - .0005, HW - .010), (ri - .0035, HW - .0085), (ri - .0055, HW - .0100), (ri - .0110, HW - .0210), (ri - .0560, HW - .0420), (ri - .0600, HW - .0760)], 'RimFace', 128)
    AI = tab((1, 5.4), (.88, 6.5), (.77, 7.2), (.69, 7.7), (.50, 11.1), (.38, 13.3), (.30, 14.2), (.26, 13.6), (.243, 10), (.235, 1)); AO = tab((1, 19.4), (.944, 19.8), (.784, 21.7), (.69, 23.5), (.56, 27.0), (.45, 31.5), (.39, 34.6), (.355, 36), (.235, 36))
    rs = np.r_[np.linspace(.235, .30, 9), np.linspace(.32, .39, 6), np.linspace(.42, .90, 14), .94, .965]
    for k in range(5):
        for s in (1, -1):
            G = []
            for r in rs:
                g = math.degrees(1 / R) / r; w = .0030 * g; y = Y(r); i, o = AI(r), AO(r); jt = float(sm(.36, .42, r)); f = float(sm(.985, .72, r)); c = lerp(i, o, float(np.interp(r, [.24, .5, .9], [.30, .34, .22]))); dv = .040 * float(sm(.236, .262, r)); h = .0085 * f * float(sm(.24, .40, r))
                L = [(i + w * .2, y - dv), (i + w * .3, y - .0050 * float(sm(.236, .262, r))), (i + w, y - .0022), (c, y + h), (lerp(c, o, .5), y + h * .42 - .0030 * jt), (o - w * jt, y - .0040 * jt), (o - w * .3 * jt, y - .0070 * jt), (o - w * .2 * jt, y - .040 * jt)]
                G.append([P(r * R, 88 + 72 * k + s * a, q) for a, q in L])
            malha(G, 'RimFace')
    y0 = Y(.235); turn([(.237 * R, y0 - .0005), (.150 * R, y0 - .0025), (.118 * R, y0 - .0040), (.112 * R, y0 - .0010), (0, y0 - .0004)], 'RimFace', 60); emblem(lambda u, v: (Vector((-u, y0 - .0006, v)), Vector((0, 1, 0))), .036, 'RimEdge', .0011)
    for k in range(5): v = P(.178 * R, 88 + 36 + 72 * k, 0); lathe([(0, 0), (.0085, 0), (.0105, .0012), (.0115, .0032)], v.x, y0 - .0030, v.z, 1, 'RimBlack', 'RimBlack', 14)
    valvula(.246, 270, HW - .022)

arachnid_s.id = 'arachnids'                        # o cartão lê o conjunto até ao segundo traço: sem traços no nome
def build():
    """as pinças de trás são mais pequenas e um pouco mais acima"""
    out = W.build((magnetite, velarium, velarium_bare, tempest, arachnid_s))
    for o in out:
        if '_Caliper' not in o.name: continue
        o.data = o.data.copy(); fr = o.location.x > 0; a = 0 if fr else math.radians(6 if o.location.y > 0 else -6); k = 1 if fr else .86; m = Matrix.Rotation(a, 4, 'Y') @ Matrix.Diagonal((k, 1, k, 1)); o.data.transform(m)
    return out
