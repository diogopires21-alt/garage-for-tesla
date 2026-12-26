// Imagens dos ecrãs do carro (centro, condutor e banco de trás), desenhadas aqui. Seguem a disposição dos ecrãs da Tesla (manual do
// proprietário), mas nada é copiado de lá: o mapa é inventado, os símbolos são nossos e o carro é o próprio modelo 3D, com a cor e as jantes escolhidas.
const TAU = Math.PI * 2;
const pal = dark => dark
  ? { bg: '#17181b', map: '#24272c', block: '#2a2d33', road: '#454a53', main: '#5a606b', water: '#1c2f42', park: '#24332b', ink: '#e8eaee', soft: '#7d828c', card: '#202226', line: '#34373d' }
  : { bg: '#f3f4f6', map: '#dcdfe5', block: '#d3d7de', road: '#ffffff', main: '#ffffff', water: '#b4c3dc', park: '#cfdccf', ink: '#1b1c1f', soft: '#8b9099', card: '#ffffff', line: '#d5d8dd' };
const rr = (c, x, y, w, h, r) => { c.beginPath(); c.roundRect(x, y, w, h, r); };
const seeded = s => () => (s = (s * 16807) % 2147483647) / 2147483647;

/** mapa inventado: bairros em quadrícula com inclinações diferentes, um rio, um parque e estradas principais */
function map(c, x, y, w, h, p, arrow = [.5, .5]) {
  const R = seeded(7 + Math.round(w)), u = Math.max(w, h);
  c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip(); c.fillStyle = p.map; c.fillRect(x, y, w, h); c.translate(x, y); c.lineCap = c.lineJoin = 'round';
  for (const [cx, cy, sw, sh, a, st] of [[.2, .22, .62, .5, -.42, .058], [.78, .2, .6, .46, .18, .05], [.24, .8, .6, .5, .30, .054], [.82, .78, .56, .54, -.55, .062]]) {
    c.save(); c.translate(cx * w, cy * h); c.rotate(a); c.beginPath(); c.rect(-sw * u / 2, -sh * u / 2, sw * u, sh * u); c.clip(); c.strokeStyle = p.road; c.lineWidth = u * .0042;
    for (let i = -8; i <= 8; i++) { const d = i * st * u + (R() - .5) * u * .012; if (R() > .16) { c.beginPath(); c.moveTo(d, -u); c.lineTo(d, u); c.stroke(); } if (R() > .22) { c.beginPath(); c.moveTo(-u, d * 1.25); c.lineTo(u, d * 1.25); c.stroke(); } }
    c.restore();
  }
  c.fillStyle = p.park; c.beginPath(); c.ellipse(.68 * w, .52 * h, .13 * u, .085 * u, .4, 0, TAU); c.fill(); c.fillStyle = p.block; c.beginPath(); c.ellipse(.36 * w, .44 * h, .09 * u, .06 * u, -.5, 0, TAU); c.fill();
  const path = (P, col, lw) => { c.beginPath(); c.moveTo(P[0] * w, P[1] * h); for (let i = 2; i < P.length; i += 4) c.quadraticCurveTo(P[i] * w, P[i + 1] * h, P[i + 2] * w, P[i + 3] * h); c.strokeStyle = col; c.lineWidth = lw * u; c.stroke(); };
  path([-.05, .30, .20, .22, .34, .34, .50, .50, .66, .30, .86, .10, 1.05, .24], p.water, .030);
  for (const q of [[-.05, .74, .3, .70, .52, .56, .76, .40, 1.05, .46], [.30, -.05, .36, .4, .52, .56, .66, .72, .62, 1.05], [-.05, .08, .4, .02, .62, .12, .9, .24, 1.05, .04]]) { path(q, p.map, .017); path(q, p.main, .0115); }
  path([.40, .635, .47, .60, .52, .56], '#e2574c', .0045); path([.66, .49, .72, .455, .78, .44], '#f0a13c', .0045);
  const ax = arrow[0] * w, ay = arrow[1] * h, s = u * .018; c.fillStyle = 'rgba(226,40,40,.16)'; c.beginPath(); c.arc(ax, ay, s * 2.3, 0, TAU); c.fill();
  c.fillStyle = '#e02828'; c.beginPath(); c.moveTo(ax, ay - s * 1.15); c.lineTo(ax + s * .82, ay + s); c.lineTo(ax, ay + s * .55); c.lineTo(ax - s * .82, ay + s); c.closePath(); c.fill(); c.restore();
}
const icon = {   // símbolos simples, com lado s, centrados em (x, y)
  car(c, x, y, s) { c.beginPath(); c.moveTo(x - s * .5, y + s * .22); c.lineTo(x - s * .5, y); c.lineTo(x - s * .34, y - s * .06); c.lineTo(x - s * .24, y - s * .3); c.lineTo(x + s * .24, y - s * .3); c.lineTo(x + s * .34, y - s * .06); c.lineTo(x + s * .5, y); c.lineTo(x + s * .5, y + s * .22); c.closePath(); c.fill(); },
  fan(c, x, y, s) { for (let i = 0; i < 4; i++) { c.beginPath(); c.ellipse(x + Math.cos(i * TAU / 4) * s * .24, y + Math.sin(i * TAU / 4) * s * .24, s * .25, s * .12, i * TAU / 4 + .5, 0, TAU); c.fill(); } },
  seat(c, x, y, s) { c.lineWidth = s * .16; c.beginPath(); c.moveTo(x - s * .22, y - s * .38); c.lineTo(x - s * .08, y + s * .24); c.lineTo(x + s * .32, y + s * .24); c.stroke(); },
  vol(c, x, y, s) { c.beginPath(); c.moveTo(x - s * .4, y - s * .13); c.lineTo(x - s * .2, y - s * .13); c.lineTo(x, y - s * .34); c.lineTo(x, y + s * .34); c.lineTo(x - s * .2, y + s * .13); c.lineTo(x - s * .4, y + s * .13); c.closePath(); c.fill(); c.lineWidth = s * .08; for (const r of [.2, .36]) { c.beginPath(); c.arc(x + s * .04, y, s * r, -.8, .8); c.stroke(); } },
  note(c, x, y, s) { c.lineWidth = s * .09; c.beginPath(); c.moveTo(x - s * .16, y + s * .26); c.lineTo(x - s * .16, y - s * .3); c.lineTo(x + s * .26, y - s * .36); c.lineTo(x + s * .26, y + s * .18); c.stroke(); for (const [a, b] of [[-.26, .27], [.16, .2]]) { c.beginPath(); c.ellipse(x + a * s, y + b * s, s * .13, s * .1, -.3, 0, TAU); c.fill(); } },
  find(c, x, y, s) { c.lineWidth = s * .1; c.beginPath(); c.arc(x - s * .06, y - s * .06, s * .24, 0, TAU); c.moveTo(x + s * .12, y + s * .12); c.lineTo(x + s * .32, y + s * .32); c.stroke(); },
  arrow(c, x, y, s, d) { c.lineWidth = s * .1; c.beginPath(); c.moveTo(x - d * s * .1, y - s * .2); c.lineTo(x + d * s * .1, y); c.lineTo(x - d * s * .1, y + s * .2); c.stroke(); },
  batt(c, x, y, s, col, ink) { c.fillStyle = col; rr(c, x - s * .42, y - s * .17, s * .58, s * .34, s * .05); c.fill(); c.strokeStyle = ink; c.lineWidth = s * .05; rr(c, x - s * .47, y - s * .22, s * .88, s * .44, s * .09); c.stroke(); c.fillStyle = ink; c.fillRect(x + s * .43, y - s * .09, s * .06, s * .18); },
};
/** barra preta de baixo: carro, clima, bancos, aplicações e volume */
function dock(c, x, y, w, h) {
  c.fillStyle = '#08090a'; c.fillRect(x, y, w, h); const cy = y + h / 2, s = h * .52, put = (k, f, col = '#c9ccd2', ...a) => { c.fillStyle = c.strokeStyle = col; icon[k](c, x + f * w, cy, s, ...a); };
  put('car', .045); put('arrow', .105, '#6d727b', -1); put('fan', .150); put('arrow', .195, '#6d727b', 1); put('seat', .250);
  ['#2fb45f', '#e9eaee', '#3c7df0', '#e8505b', '#f29b38', '#8b6cf0'].forEach((k, i) => { c.fillStyle = k; rr(c, x + (.345 + i * .062) * w - s * .42, cy - s * .42, s * .84, s * .84, s * .2); c.fill(); });
  put('seat', .745); put('arrow', .800, '#6d727b', -1); put('fan', .845); put('arrow', .890, '#6d727b', 1); put('vol', .955);
}
const fit = (c, im, cx, cy, w) => { if (im) { const h = w * im.height / im.width; c.drawImage(im, cx - w / 2, cy - h / 2, w, h); } };

export const SCREENS = {
  /** ecrã deitado: o carro do lado do condutor, o mapa do outro */
  main(c, w, h, { dark, rhd, car }) {
    const p = pal(dark), b = Math.round(h * .105), H = h - b, pw = Math.round(w * .39), px = rhd ? w - pw : 0, mx = rhd ? 0 : pw;
    map(c, mx, 0, w - pw, H, p, [.52, .56]); c.fillStyle = p.bg; c.fillRect(px, 0, pw, H);
    fit(c, car, px + pw * .54, H * .50, pw * .98);
    const gx = px + (rhd ? pw - pw * .065 : pw * .065); c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = `600 ${h * .034}px sans-serif`; ['P', 'R', 'N', 'D'].forEach((g, i) => { c.fillStyle = i ? p.soft : p.ink; c.fillText(g, gx, H * (.10 + i * .062)); });
    icon.batt(c, px + pw * (rhd ? .12 : .88), H * .055, h * .05, '#35b862', p.soft);
    c.fillStyle = p.card; rr(c, px + pw * .13, H * .85, pw * .74, H * .09, h * .018); c.fill(); c.fillStyle = c.strokeStyle = p.soft; icon.note(c, px + pw * .20, H * .895, h * .045); rr(c, px + pw * .27, H * .885, pw * .36, H * .02, 4); c.fill();
    c.fillStyle = p.card; rr(c, mx + w * .015, H * .075, w * .25, H * .085, h * .018); c.fill(); c.fillStyle = c.strokeStyle = p.soft; icon.find(c, mx + w * .038, H * .1175, h * .05); rr(c, mx + w * .062, H * .108, w * .09, H * .02, 4); c.fill();
    c.globalAlpha = .85; c.fillStyle = p.card; c.fillRect(mx, 0, w - pw, H * .052); c.globalAlpha = 1; c.fillStyle = p.soft; [.05, .12, .30, .88, .94].forEach((f, i) => { rr(c, mx + f * (w - pw), H * .018, i === 2 ? h * .10 : h * .028, H * .018, 3); c.fill(); });
    c.fillStyle = p.card; rr(c, mx + (w - pw) - h * .085, H * .22, h * .065, H * .36, h * .018); c.fill(); c.strokeStyle = p.soft; c.lineWidth = h * .005; [.28, .36, .44, .52].forEach(f => { c.beginPath(); c.arc(mx + (w - pw) - h * .0525, H * f, h * .016, 0, TAU); c.stroke(); });
    c.fillStyle = p.line; c.fillRect(rhd ? px : pw - 1, 0, 2, H); dock(c, 0, H, w, b);
  },
  /** ecrã ao alto (Model S e X até 2020): mapa em cima, música em baixo */
  portrait(c, w, h, { dark }) {
    const p = pal(dark), b = Math.round(h * .085), m = Math.round(h * .56), H = h - b;
    map(c, 0, 0, w, m, p, [.52, .56]); c.fillStyle = p.bg; c.fillRect(0, m, w, H - m);
    c.globalAlpha = .85; c.fillStyle = p.card; c.fillRect(0, 0, w, h * .032); c.globalAlpha = 1; c.fillStyle = p.soft; [.04, .11, .18, .47, .82, .90].forEach(f => { rr(c, f * w, h * .011, w * .035, h * .010, 3); c.fill(); });
    c.fillStyle = p.card; rr(c, w * .03, h * .048, w * .34, h * .042, 8); c.fill(); c.fillStyle = c.strokeStyle = p.soft; icon.find(c, w * .07, h * .069, h * .026);
    const g = c.createLinearGradient(w * .05, m + h * .03, w * .30, m + h * .19); g.addColorStop(0, '#5a7bd8'); g.addColorStop(1, '#c46a8d'); c.fillStyle = g; rr(c, w * .05, m + h * .025, w * .25, w * .25, 6); c.fill();
    c.fillStyle = p.ink; rr(c, w * .35, m + h * .035, w * .34, h * .012, 4); c.fill(); c.fillStyle = p.soft; rr(c, w * .35, m + h * .058, w * .22, h * .010, 4); c.fill(); rr(c, w * .35, m + h * .092, w * .58, h * .005, 3); c.fill(); c.fillStyle = p.ink; rr(c, w * .35, m + h * .092, w * .17, h * .005, 3); c.fill();
    c.fillStyle = p.ink; for (const q of [-1, 1]) { c.fillRect(w * .52 + q * w * .011 - w * .005, m + h * .115, w * .010, h * .030); c.beginPath(); c.moveTo(w * .52 + q * w * .17, m + h * .130); c.lineTo(w * .52 + q * w * .13, m + h * .116); c.lineTo(w * .52 + q * w * .13, m + h * .144); c.closePath(); c.fill(); }
    for (let i = 0; i < 4; i++) { c.fillStyle = ['#7d9b76', '#b98a56', '#6f87b5', '#a06a9c'][i]; rr(c, w * (.05 + i * .235), m + h * .21, w * .195, w * .15, 6); c.fill(); }
    c.fillStyle = '#08090a'; c.fillRect(0, H, w, b); const cy = H + b / 2, s = b * .42, put = (k, f, ...a) => { c.fillStyle = c.strokeStyle = '#c9ccd2'; icon[k](c, f * w, cy, s, ...a); };
    put('vol', .08); put('seat', .24); put('arrow', .40, -1); put('fan', .50); put('arrow', .60, 1); put('seat', .76); put('car', .92);
  },
  /** ecrã do condutor: o carro parado ao meio */
  cluster(c, w, h, { car }) {
    const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#15171b'); g.addColorStop(1, '#0b0c0e'); c.fillStyle = g; c.fillRect(0, 0, w, h); const f = c.createRadialGradient(w / 2, h * .62, 0, w / 2, h * .62, w * .32); f.addColorStop(0, 'rgba(120,130,150,.34)'); f.addColorStop(1, 'rgba(120,130,150,0)'); c.fillStyle = f; c.fillRect(0, 0, w, h);
    fit(c, car, w * .5, h * .50, Math.min(w * .50, h * 1.35)); icon.batt(c, w * .13, h * .88, h * .11, '#35b862', '#8d929b'); c.fillStyle = '#e8eaee'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = `600 ${h * .10}px sans-serif`; c.fillText('P', w * .87, h * .88);
    c.strokeStyle = '#4a4f58'; c.lineWidth = h * .012; c.beginPath(); c.arc(w * .87, h * .42, h * .19, 2.4, 7.0); c.stroke(); c.strokeStyle = '#f29b38'; c.beginPath(); c.arc(w * .87, h * .42, h * .19, 2.4, 3.6); c.stroke();
    c.fillStyle = '#4a4f58'; for (let i = 0; i < 4; i++) { rr(c, w * .07, h * (.24 + i * .10), w * (.13 - (i % 2) * .03), h * .035, 3); c.fill(); }
  },
  /** ecrã do banco de trás: ar condicionado, com os dois bancos e o ar a sair da consola */
  rear(c, w, h, { dark }) {
    const p = pal(dark), b = Math.round(h * .15), H = h - b, S = dark ? ['#1c1e22', '#2b2e34', '#3a3e46'] : ['#d9dce1', '#eceef1', '#f8f9fa']; c.fillStyle = S[0]; c.fillRect(0, 0, w, H);
    for (const q of [-1, 1]) {   // costas dos bancos da frente
      const x = w / 2 + q * w * .335; c.fillStyle = S[1]; c.beginPath(); c.moveTo(x - w * .15, H); c.bezierCurveTo(x - w * .19, H * .5, x - w * .15, H * .22, x - w * .08, H * .19); c.lineTo(x + w * .08, H * .19); c.bezierCurveTo(x + w * .15, H * .22, x + w * .19, H * .5, x + w * .15, H); c.closePath(); c.fill();
      c.fillStyle = S[2]; rr(c, x - w * .075, H * .03, w * .15, H * .19, h * .05); c.fill();
    }
    c.fillStyle = S[2]; rr(c, w * .37, H * .30, w * .26, H * .80, h * .05); c.fill(); c.fillStyle = S[0]; rr(c, w * .39, H * .62, w * .22, H * .10, h * .02); c.fill();
    for (const q of [-1, 1]) for (let i = 0; i < 5; i++) { const g = c.createLinearGradient(w / 2 + q * w * .05, 0, w / 2 + q * w * .40, 0); g.addColorStop(0, dark ? 'rgba(120,170,255,.55)' : 'rgba(90,140,240,.55)'); g.addColorStop(1, 'rgba(120,170,255,0)'); c.strokeStyle = g; c.lineWidth = h * .022; c.beginPath(); c.moveTo(w / 2 + q * w * .06, H * .67); c.quadraticCurveTo(w / 2 + q * w * .22, H * (.67 - i * .02), w / 2 + q * w * .42, H * (.88 - i * .16)); c.stroke(); }
    c.fillStyle = '#3c6ff0'; rr(c, w * .435, H * .42, w * .13, H * .11, h * .025); c.fill(); c.fillStyle = c.strokeStyle = '#fff'; icon.fan(c, w * .5, H * .475, h * .075);
    c.fillStyle = '#08090a'; c.fillRect(0, H, w, b); const cy = H + b / 2, s = b * .46; ['arrow', 'fan', 'arrow', 'seat', 'note', 'car', 'vol'].forEach((k, i) => { c.fillStyle = c.strokeStyle = i === 1 ? '#6d9bff' : '#c9ccd2'; icon[k](c, w * (.08 + i * .14), cy, s, i ? 1 : -1); });
  },
};
