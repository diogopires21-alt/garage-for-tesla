// Prepara o Model 3 desenhado de raiz para o cartão: alivia a malha (as normais certas ficam, por isso os reflexos não mudam),
// junta vértices repetidos e comprime (meshopt). uso: node models/tools/m3-prep.mjs <entrada.glb> src/model3.glb "Título"
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, weld, meshopt } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptDecoder, MeshoptSimplifier } from 'meshoptimizer';

const [inFile, outFile, title, extra] = process.argv.slice(2);   // extra: desvios próprios de um modelo, ex.: '{"Cladding":0.0005}'
await MeshoptEncoder.ready; await MeshoptDecoder.ready; await MeshoptSimplifier.ready; MeshoptSimplifier.useExperimentalFeatures = true;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
const doc = await io.read(inFile);
doc.getRoot().getAsset().extras = { title, author: 'Garage for Tesla (https://github.com/diogopires21-alt/garage-for-tesla)', license: 'CC BY-NC-ND 4.0 (https://creativecommons.org/licenses/by-nc-nd/4.0/)', copyright: '2026 Diogo Pires' };
await doc.transform(dedup(), weld());
// juntas e fundos: quase pretos e foscos, não precisam de uma normal por face. Com uma normal média por ponto, os pontos soldam-se e a
// malha alivia (só nisto o ficheiro perde quase 1 MB, sem se notar)
for (const mesh of doc.getRoot().listMeshes()) for (const p of mesh.listPrimitives()) {
  if (!/^(Gap|Under|RimBarrel)$/.test(p.getMaterial().getName())) continue;
  const P = p.getAttribute('POSITION').getArray(), N = p.getAttribute('NORMAL'), A = new Float32Array(N.getArray()), M = new Map(), key = i => [P[i], P[i + 1], P[i + 2]].map(v => v.toFixed(4)).join();
  for (let i = 0; i < P.length; i += 3) { const k = key(i), m = M.get(k) || M.set(k, [0, 0, 0]).get(k); for (let j = 0; j < 3; j++) m[j] += A[i + j]; }
  for (let i = 0; i < P.length; i += 3) { const m = M.get(key(i)), l = Math.hypot(...m) || 1; for (let j = 0; j < 3; j++) A[i + j] = m[j] / l; }
  N.setArray(A);
}
await doc.transform(weld());
// nas outras peças do carro, pontos no mesmo sítio com normais quase iguais (abas feitas quadrado a quadrado) passam a ser um só: a forma e
// as arestas ficam, e o simplificador deixa de as ver como bordos soltos
for (const mesh of doc.getRoot().listMeshes()) for (const p of mesh.listPrimitives()) {
  if (/^(Gap|Under|RimBarrel)$/.test(p.getMaterial().getName())) continue;
  const P = p.getAttribute('POSITION').getArray(), N = p.getAttribute('NORMAL'), S = N.getArray(), A = new Float32Array(S), M = new Map(), of = new Array(P.length / 3);
  for (let v = 0, i = 0; i < P.length; i += 3, v++) {
    const k = Math.round(P[i] * 2e4) + ',' + Math.round(P[i + 1] * 2e4) + ',' + Math.round(P[i + 2] * 2e4), L = M.get(k) || M.set(k, []).get(k); let g = null;
    for (const c of L) { const l = Math.hypot(...c.n) || 1; if ((c.n[0] * S[i] + c.n[1] * S[i + 1] + c.n[2] * S[i + 2]) / l > .97) { g = c; break; } }
    if (!g) L.push(g = { n: [0, 0, 0] }); for (let j = 0; j < 3; j++) g.n[j] += S[i + j]; of[v] = g;
  }
  for (let v = 0; v < of.length; v++) { const g = of[v].n, l = Math.hypot(...g) || 1; for (let j = 0; j < 3; j++) A[v * 3 + j] = g[j] / l; }
  N.setArray(A);
}
await doc.transform(weld());
const ERR = { Under: .002, Gap: .0010, Plastic: .0002, RimBarrel: .002, interior: .0006, Gloss: .0010, Glass: .0007, GlassRoof: .0007, Lens: .0005, Lamp: .0010, Cladding: .0012, Seats: .0012, Friso: .0008, Ceu: .0010, SeatsInsert: .0012, Tyre: .0006, Paint: .0002, default: .00035, ...JSON.parse(extra || '{}') };   // desvio máximo, em metros
let a = 0, b = 0; const T = {};
for (const mesh of doc.getRoot().listMeshes()) for (const p of mesh.listPrimitives()) {
  const ix = p.getIndices(), pos = new Float32Array(p.getAttribute('POSITION').getArray()), nor = new Float32Array(p.getAttribute('NORMAL').getArray()), I = new Uint32Array(ix.getArray()), n = p.getMaterial().getName(), e = ERR[n] || ERR.default, w = (/^(Under|RimBarrel|Gap)$/.test(n) ? 0 : /^(interior|Ceu)$/.test(n) ? .001 : /Seats|Tyre/.test(n) ? (extra && JSON.parse(extra).wSeats) || .003 : /Paint/.test(n) ? (extra && JSON.parse(extra).wPaint) || .05 : /Plastic|Clear|TailLight/.test(n) ? .05 : /Gloss|Cladding|Gap|Rim|Lamp|Lens|Friso/.test(n) ? .0015 : .006) / MeshoptSimplifier.getScale(pos, 3);   // w: quanto pesa uma normal torta
  // na chapa só se aliviam as zonas finas junto aos recortes: os triângulos grandes ficam como estão, senão os reflexos saem riscados
  let lock = null;
  if (n === 'Paint') {
    const k = pos.length / 3, m = new Float32Array(k); lock = new Uint8Array(k);
    for (let i = 0; i < I.length; i += 3) for (let j = 0; j < 3; j++) { const u = I[i + j], v = I[i + (j + 1) % 3], d = Math.hypot(pos[u * 3] - pos[v * 3], pos[u * 3 + 1] - pos[v * 3 + 1], pos[u * 3 + 2] - pos[v * 3 + 2]); m[u] = Math.max(m[u], d); m[v] = Math.max(m[v], d); }
    // e onde a chapa curva (vincos, arestas): qualquer ponto a menos parte o reflexo
    const cv = new Float32Array(k);
    for (let i = 0; i < I.length; i += 3) for (let j = 0; j < 3; j++) { const u = I[i + j], v = I[i + (j + 1) % 3], d = Math.hypot(nor[u * 3] - nor[v * 3], nor[u * 3 + 1] - nor[v * 3 + 1], nor[u * 3 + 2] - nor[v * 3 + 2]); cv[u] = Math.max(cv[u], d); cv[v] = Math.max(cv[v], d); }
    for (let i = 0; i < k; i++) lock[i] = m[i] > .013 || cv[i] > ((extra && JSON.parse(extra).cv) || .02) ? 1 : 0;
  }
  const [R] = /^(Rim|RimBlack|RimFace|RimEdge|Emblem|Reflector|Ambient|Fenda|Prata|Decor|Strip|Cam[A-Z][a-z]+)$/.test(n) ? [I] : MeshoptSimplifier.simplifyWithAttributes(I, pos, 3, nor, 3, [w, w, w], lock, 0, e, /Seats/.test(n) ? ['ErrorAbsolute', 'LockBorder'] : ['ErrorAbsolute']);
  (T[n] ||= [0, 0])[0] += I.length / 3; T[n][1] += R.length / 3; a += I.length / 3; b += R.length / 3; ix.setArray(new Uint32Array(R));
}
// level 'high' dava 2,7 MB, mas guarda as normais em 8 bits e os reflexos do capô saem manchados (25/12/2026)
await doc.transform(weld(), dedup({ propertyTypes: ['Accessor', 'Mesh'] }), meshopt({ encoder: MeshoptEncoder, level: 'medium' }));
await io.write(outFile, doc);
console.log('triângulos', a, '->', b, Object.entries(T).map(([k, v]) => k + ' ' + v[1]).join(', '));
