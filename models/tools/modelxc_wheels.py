"""Rodas do Model X (2016–2020), desenhadas de raiz: Slipstream 20" (prateada ou carbono), Helix 20" e Turbine 22" (prateada ou preta). Pneu, travões
e símbolo vêm das nossas outras rodas. Ângulos e raios lidos nas imagens de estúdio, abertas em ângulo por raio (raio em frações do raio do aro,
0° à direita, a subir no sentido contrário ao dos ponteiros); as formas são desenhadas aqui."""
from modelx_wheels import *
from modelx_wheels import P, turn, tyre, barrel, travao, valvula, aro, simbolo, HW, tab, sm, malha, lathe, disco
import model3_wheels as W
def raios(rs, secs, R, k, step_, m, a0=0):
    """raio de pontas arredondadas repetido k vezes: secs(r) dá (ângulo, y) de uma parede à outra"""
    for i in range(k): malha([[P(r * R, a + a0 + step_ * i, y) for a, y in secs(r)] for r in rs], m)
def face(a, b, Q, n=12):
    """face lisa entre as beiras a e b: Q = (fração, altura), em curva suave"""
    from scipy.interpolate import PchipInterpolator as C
    u, v = zip(*Q); f = C(u, v); return [(lerp(a, b, t), float(f(t))) for t in np.linspace(u[0], u[-1], n)]
def porcas(R, r, k, a0, y, m='RimEdge'):
    for i in range(k):
        v = P(r * R, a0 + 360 / k * i, 0); lathe([(0, y + .0060), (.0060, y + .0058), (.0088, y + .0040), (.0092, y - .006)], v.x, 0, v.z, 1, m, m, 14); lathe([(.0092, y - .0065), (.0150, y - .0060), (.0166, y - .0008), (.0186, y + .0004)], v.x, 0, v.z, 1, 'RimDark', 'RimDark', 24)
def calha(ri, r1, d, m='RimFace'):
    """interior do aro: desce da beira até à garganta (raio r1) numa curva"""
    turn([(ri - .0100, HW - .0125), (ri - .0130, HW - .0150), (lerp(ri, r1, .45), HW - .0125 - d * .42), (lerp(ri, r1, .80), HW - .0125 - d * .80), (r1, HW - .0125 - d), (r1 - .003, HW - .0165 - d), (r1 - .004, HW - .090)], m, 144)

def slipstream():
    """20": dez pás largas e torcidas, com a beira viva de um lado; cinco delas abrem junto ao cubo à volta das porcas"""
    ri = R = .2835; tyre(ri); barrel(ri); travao(False); aro(ri); calha(ri, .820 * R, .024); Y = lambda r: HW - .0125 - .036 * max(0, .97 - r) ** 1.25
    AO = tab((1, 13.5), (.80, 14.0), (.60, 14.8), (.50, 15.6), (.42, 16.8), (.34, 18.0), (.255, 17.4), (.180, 14.0)); BO = tab((1, 31.2), (.80, 31.0), (.60, 30.4), (.50, 28.8), (.42, 26.8), (.34, 25.6), (.255, 26.2), (.180, 29.6))
    AL = tab((1, 13.5), (.80, 14.0), (.60, 14.6), (.50, 14.4), (.42, 12.0), (.36, 6.0), (.32, 1.0), (.29, -4.0), (.255, -9.0), (.180, -16.0)); BL = tab((1, 31.2), (.80, 31.0), (.60, 30.6), (.50, 30.0), (.42, 31.4), (.36, 36.0), (.32, 41.0), (.29, 46.0), (.255, 51.0), (.180, 58.0))
    rs = np.r_[np.linspace(.180, .345, 11), np.linspace(.37, .62, 9), np.linspace(.68, .955, 7), .978]
    def sec(A, B, porca):
        def f(r):
            a, b, y = A(r), B(r), Y(r) - .0040 * float(sm(.27, .19, r)) + .0014 * float(sm(.90, .978, r)); g = math.degrees(1 / R) / r; e = min(.0034 * g, .10 * (b - a)); q = float(sm(.985, .66, r)); tw = .0125 * q * float(sm(.28, .46, r)); h = .0036 * q * float(sm(.27, .40, r)); w = .034; u = e / (b - a)
            return [(a + .10 * e, y - w), (a + .15 * e, y - .0040)] + face(a, b, [(u, y - .0008), (.22, y + h), (.55, y + h * .3 - tw * .34), (.82, y - tw * .82), (1 - u, y - tw)]) + [(b - .15 * e, y - tw - .0032), (b - .10 * e, y - tw - w)]
        return f
    raios(rs, sec(AO, BO, 0), R, 5, 72, 'RimFace', 36); raios(rs, sec(AL, BL, 1), R, 5, 72, 'RimFace', 0)
    yc = Y(.27) - .0030; turn([(.262 * R, yc - .030), (.260 * R, yc - .0040), (.235 * R, yc - .0014), (.180 * R, yc + .0002), (.128 * R, yc + .0014), (.120 * R, yc - .0010)], 'RimFace', 72); turn([(.122 * R, yc - .0016), (.118 * R, yc + .0022), (.108 * R, yc + .0034), (0, yc + .0040)], 'RimFace', 48); simbolo(yc + .0040, .038, 'RimDark'); porcas(R, .240, 5, 22, yc + .0062)
    valvula(.236, 226, HW - .034)
def helix():
    """20": doze raios lisos aos pares, a nascer de uma tampa redonda que tapa as porcas"""
    ri = R = .2835; tyre(ri); barrel(ri); travao(False); aro(ri); calha(ri, .845 * R, .030); Y = lambda r: HW - .0125 - .022 * max(0, .97 - r) ** 1.3
    A = tab((1, 2.8), (.80, 3.4), (.60, 5.2), (.45, 7.6), (.34, 10.0), (.26, 11.5)); B = tab((1, 16.2), (.80, 17.4), (.65, 19.6), (.55, 22.4), (.47, 26.0), (.41, 29.6), (.34, 31.0), (.26, 31.0)); rs = np.r_[np.linspace(.26, .47, 9), np.linspace(.51, .955, 11), .972]
    def f(r):
        a, b, y = A(r), B(r), Y(r) + .0012 * float(sm(.90, .978, r)); g = math.degrees(1 / R) / r; e = .0040 * g; q = float(sm(.985, .80, r)); j = float(sm(.36, .47, r)); h = .0026 * q * float(sm(.27, .36, r)); w = .032; dv = .0060 * (1 - j) * float(sm(.27, .33, r)); u = e / (b - a)          # junto ao cubo os dois raios do par tocam-se num rego
        return [(a + .1 * e, y - w), (a + .2 * e, y - .0060)] + face(a, b, [(u, y - .0014), (.16, y + h * .8), (.45, y + h), (.78, y + h * .3 - dv * .45), (1 - u * j, y - .0016 * j - dv)]) + [(b - .2 * e * j, y - .0070 * j - dv), (b - .1 * e * j, y - w * j - dv - .0001)]
    m = lambda r: [(62 - a, y) for a, y in f(r)][::-1]; raios(rs, f, R, 6, 60, 'RimFace', 0); raios(rs, m, R, 6, 60, 'RimFace', 0)
    yc = Y(.30); turn([(.300 * R, yc - .020), (.299 * R, yc - .0010), (.290 * R, yc + .0016), (.262 * R, yc + .0034), (.200 * R, yc + .0062), (.110 * R, yc + .0086), (.104 * R, yc + .0074), (.100 * R, yc + .0074), (.094 * R, yc + .0090), (0, yc + .0094)], 'RimFace', 96); simbolo(yc + .0094, .034, 'RimDark'); valvula(.240, 268, HW - .040)
def turbine_x():
    """22": dez pás compridas em lâmina, com a ponta cortada em bico junto ao aro; as porcas ficam à vista"""
    ri = R = .3105; tyre(ri); barrel(ri); travao(True); aro(ri); calha(ri, .855 * R, .038); Y = lambda r: HW - .0125 - .040 * max(0, .97 - r) ** 1.25
    AO = tab((1, 5.6), (.80, 6.0), (.60, 6.4), (.45, 7.4), (.36, 8.4), (.235, 7.0), (.165, 2.0)); BO = tab((1, 20.2), (.80, 20.6), (.60, 20.8), (.45, 21.0), (.36, 20.6), (.235, 21.6), (.165, 26.0))
    AL = tab((1, 5.6), (.80, 6.0), (.60, 6.2), (.48, 6.6), (.40, 4.6), (.34, -1.5), (.30, -7), (.27, -12), (.235, -16), (.165, -22)); BL = tab((1, 20.2), (.80, 20.6), (.60, 20.8), (.48, 21.0), (.40, 22.4), (.34, 27.6), (.30, 33), (.27, 38), (.235, 42), (.165, 48)); rs = np.r_[np.linspace(.165, .345, 11), np.linspace(.37, .60, 8), np.linspace(.66, .88, 5), .905, .930, .955, .972]
    def sec(A, B):
        def f(r):
            a, b, y = A(r), B(r), Y(r) - .0040 * float(sm(.25, .17, r)); a += max(0., (r - .880) / .092) * (b - a - .9) * .92; g = math.degrees(1 / R) / r; e = min(.0032 * g, .10 * (b - a)); q = float(sm(1.02, .72, r)); tw = .0150 * q * float(sm(.27, .46, r)); h = .0020 * float(sm(.26, .40, r)); w = .040; u = e / (b - a)          # beira viva em cima; a pá cai numa curva para a outra
            return [(a + .1 * e, y - tw - w), (a + .15 * e, y - tw - .0035)] + face(a, b, [(u, y - tw), (.30, y - tw * .66), (.60, y - tw * .22), (.86, y + h), (1 - u, y - .0004)]) + [(b - .15 * e, y - .0040), (b - .1 * e, y - w)]
        return f
    raios(rs, sec(AO, BO), R, 5, 72, 'RimFace', 0); raios(rs, sec(AL, BL), R, 5, 72, 'RimFace', 36)
    yc = Y(.26) - .0030; turn([(.240 * R, yc - .032), (.238 * R, yc - .0040), (.214 * R, yc - .0014), (.155 * R, yc + .0002), (.112 * R, yc + .0014), (.105 * R, yc - .0010)], 'RimFace', 72); turn([(.107 * R, yc - .0016), (.103 * R, yc + .0022), (.094 * R, yc + .0034), (0, yc + .0040)], 'RimFace', 48); simbolo(yc + .0040, .036, 'RimDark'); porcas(R, .214, 5, 49, yc + .0062); valvula(.262, 250, HW - .048)
turbine_x.id = 'turbinex'
def build():
    out = W.build((slipstream, helix, turbine_x))
    for o in out:
        if '_Caliper' not in o.name: continue
        o.data = o.data.copy(); fr = o.location.x > 0; a = 0 if fr else math.radians(6 if o.location.y > 0 else -6); k = 1 if fr else .86; m = Matrix.Rotation(a, 4, 'Y') @ Matrix.Diagonal((k, 1, k, 1)); o.data.transform(m)
    return out
