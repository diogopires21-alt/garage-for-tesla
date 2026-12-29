"""Superfície da carroçaria do Model X (2016–2020), desenhada de raiz. É a do nosso Model X (2021+), modelx_body.py: portas, vidros, tejadilho,
capô, faróis, farolins e tampa são os mesmos no carro real (as linhas medidas num caem em cima do outro, com 1 píxel de diferença, em três vistas de
estúdio). Mudam os para-choques: tabela própria (modelxc_tab.json), a entrada de ar e o rebaixo dos faróis de nevoeiro.
Medidas da Tesla: 5037 × 1999 (2271 com espelhos) × 1684 mm, 2965 entre eixos. Importar este módulo antes de modelx_skin."""
import numpy as np, json, os
import modelx_body as B
from surf import *
_f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'modelxc_tab.json')
B.load(json.load(open(_f if os.path.exists(_f) else _f.replace('modelxc', 'modelx'))))
S = B.S; WB, TR, ARC, crest, step, arco, cava, placa = B.WB, B.TR, B.ARC, B.crest, B.step, B.arco, B.cava, B.placa
# entrada de ar: beira da chapa que mergulha para a grelha (z -> y), e altura do topo
GRY = Line([(.285, .600), (.300, .575), (.330, .543), (.360, .512), (.385, .482), (.405, .450), (.420, .405)], mono=True)
def grelha(ay, z):
    """distância para dentro da moldura da entrada de ar (negativa fora)"""
    a, b = (GRY(z) - ay) * .78, .418 - z; return -fair(-a, -b, .022)
# rebaixo dos nevoeiros: contorno em (y, z): beira de cima viva, a direito até à ponta de fora; a ponta de dentro nasce à face
RT = Line([(.50, .4865), (.58, .4985), (.66, .5100), (.766, .5232), (.87, .5370)])                    # beira de cima (y -> z)
RB = Line([(.62, .425), (.655, .400), (.68, .380), (.71, .361), (.74, .3515), (.80, .3500), (.87, .352)], mono=True)          # beira de baixo
FUNDO_R = .030
YE = Line([(.340, .752), (.355, .7565), (.41, .7615), (.46, .7650), (.525, .7670)], mono=True)        # beira de dentro do farol (z -> y); substituída pela medida
def rebaixo(ay, z):
    """quanto o painel pintado ao lado do farol de nevoeiro recolhe: nada na ponta de dentro, FUNDO_R junto ao farol. Em cima acaba numa aresta viva (o
    recorte é feito em modelxc_skin); em baixo sobe numa curva"""
    return FUNDO_R * passo(0, .118, (ay - .560) * .742 + (z - .500) * .670) * passo(.000, .026, z - RB(ay))
# o vinco por cima da entrada de ar corre para os lados até à aresta do rebaixo (a mesma linha no carro); ao meio é mais redondo
VF = B._vinco([(0, .469), (.2, .470), (.38, .4745), (.50, .4865), (.58, .4985), (.66, .5100), (.766, .5232), (.87, .5370)], .12); _VF0 = B.VF
_relief = B.relief; _grelha0 = B.grelha
B.grelha = lambda ay, z: np.full(np.shape(z), -1.)          # a do 2021+ fica desligada
def relief(x, ay, z):
    D = _relief(x, ay, z); m = (x > 1.75) & (z < .72)
    if m.any(): Y, Z = ay[m], z[m]; D[m] += S.T['AMP'][2] * (step(.92, .60, Y) * crest(Z - VF(np.minimum(Y, .87)), .115, .13, .006 + .008 * step(.60, .25, Y)) - step(.80, .50, Y) * crest(Z - _VF0(np.minimum(Y, .85)), .16, .10, .006))
    m = (x > 2.10) & (z > .27) & (z < .46) & (ay < .66)
    if m.any(): Y, Z = ay[m], z[m]; D[m] -= .034 * step(0, .050, grelha(Y, Z)) * step(.300, .350, Z)
    return D
B.relief = relief
from modelx_body import F, Ys, YG, Zr, Zt, Zb, edge, OM, OMB, VT, LF, HC
