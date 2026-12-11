window.RW = (function () {
  const F = {
    int: d3.format(','),
    avg: (v) => d3.format('.3f')(+v).replace(/^0/, '').replace(/^-0/, '-'),
    pct: (v) => d3.format('.1f')(+v) + '%',
    frac: (v) => d3.format('.1f')(+v * 100) + '%',
    d1: d3.format('.1f'),
    d2: d3.format('.2f'),
    signed: (v) => (+v > 0 ? '+' : '') + d3.format(',')(+v),
    s1: (v) => (+v > 0 ? '+' : '') + d3.format('.1f')(+v),
    signedavg: (v) => (+v > 0 ? '+' : (+v < 0 ? '−' : '')) + d3.format('.3f')(Math.abs(+v)).replace(/^0/, ''),
    txt: (v) => String(v)
  };
  function status(el, id) {
    const r = dash.data(id);
    el.replaceChildren();
    if (r.status === 'ok') { el.classList.remove('dash-skeleton'); return r; }
    if (r.status === 'error') { const p = document.createElement('p'); p.className = 'rw-err'; p.textContent = 'This chart didn’t load.'; el.appendChild(p); }
    return null;
  }
  function tip(el) {
    const t = document.createElement('div'); t.className = 'rw-tip'; t.hidden = true; el.appendChild(t);
    return {
      show(ev, lines) {
        t.replaceChildren(...lines.map((s, i) => { const d = document.createElement('div'); d.textContent = s; if (i === 0) d.style.fontWeight = '600'; return d; }));
        t.hidden = false;
        const r = el.getBoundingClientRect();
        let x = ev.clientX - r.left + 12, y = ev.clientY - r.top + 12;
        if (x + t.offsetWidth > el.clientWidth) x = Math.max(0, ev.clientX - r.left - t.offsetWidth - 12);
        t.style.left = x + 'px'; t.style.top = y + 'px';
      },
      hide() { t.hidden = true; }
    };
  }
  // character head icons (assets/img/chars); combined colors use the game's default color
  const ICON_DEFAULT = { 'Bro': 'Bro(H)', 'Dry Bones': 'Dry Bones(Gy)', 'Koopa': 'Koopa(G)', 'Magikoopa': 'Magikoopa(B)', 'Noki': 'Noki(B)', 'Paratroopa': 'Paratroopa(R)', 'Pianta': 'Pianta(B)', 'Shy Guy': 'Shy Guy(R)', 'Toad': 'Toad(R)' };
  function charIcon(td, name) {
    const base = String(name).replace(/-\d$/, ''); const key = ICON_DEFAULT[base] || base; const img = document.createElement('img');
    img.src = 'assets/img/chars/' + key.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') + '.png';
    img.alt = ''; img.className = 'rw-ci'; img.width = 21; img.height = 24; img.loading = 'lazy'; img.onerror = () => img.remove();
    td.prepend(img); td.classList.add('rw-cn');
  }
  function table(el, id, cols, filter, sort) {
    const r = dash.data(id);
    if (r.status !== 'ok') {
      el.replaceChildren();
      if (r.status === 'error') { const tr = document.createElement('tr'); const td = document.createElement('td'); td.colSpan = cols.length; td.className = 'rw-err'; td.textContent = 'This table didn’t load.'; tr.appendChild(td); el.appendChild(tr); }
      return;
    }
    let rows = filter ? r.data.filter(filter) : r.data;
    if (sort) rows = rows.slice().sort(sort);
    el.replaceChildren(...rows.map((d) => {
      const tr = document.createElement('tr');
      cols.forEach((c) => { const td = document.createElement('td'); const v = c.get ? c.get(d) : d[c.k]; td.textContent = v == null ? '—' : (c.f ? c.f(v) : v); if (c.icon && v != null) charIcon(td, v); if (c.trophy && d.award) { const t = document.createElement('span'); t.className = 'rw-tro'; t.textContent = ' 🏆'; t.title = d.award; td.appendChild(t); } if (c.cls) td.className = c.cls(d) || ''; tr.appendChild(td); });
      return tr;
    }));
  }
  function leagueRow(el, cols) {
    const L = dash.data('league'); if (L.status !== 'ok' || !el.children.length) return;
    const lg = Object.assign({}, L.data[0], { name: 'League' });
    const tr = document.createElement('tr'); tr.style.fontWeight = '600';
    cols.forEach((c) => { const td = document.createElement('td'); const v = c.get ? c.get(lg) : lg[c.k]; td.textContent = v == null ? '—' : (c.f ? c.f(v) : v); tr.appendChild(td); });
    el.appendChild(tr);
  }
  function diverge(el, id, o) {
    const r = status(el, id); if (!r) return;
    const rows = r.data.slice().sort((a, b) => o.value(b) - o.value(a));
    const W = el.clientWidth || 600, rowH = 24, lw = 104, pad = 46, H = rows.length * rowH;
    const vals = rows.map(o.value);
    const x = d3.scaleLinear().domain([Math.min(o.base, d3.min(vals)), Math.max(o.base, d3.max(vals))]).range([lw + pad, Math.max(lw + pad + 40, W - pad)]);
    const svg = d3.select(el).append('svg').attr('viewBox', `0 0 ${W} ${H}`).attr('height', H).attr('role', 'img').attr('aria-label', o.aria);
    const t = tip(el);
    const g = svg.selectAll('g').data(rows).join('g').attr('transform', (d, i) => `translate(0,${i * rowH})`);
    g.append('text').attr('class', 'rw-lab').attr('x', lw - 6).attr('y', rowH / 2 + 4).attr('text-anchor', 'end').text((d) => d.name);
    g.append('rect').attr('x', (d) => Math.min(x(o.value(d)), x(o.base))).attr('y', 4).attr('height', rowH - 8).attr('rx', 2).attr('width', (d) => Math.max(1, Math.abs(x(o.value(d)) - x(o.base)))).style('fill', (d) => (o.value(d) >= o.base ? dash.colors[0] : dash.colors[1]));
    g.append('text').attr('x', (d) => (o.value(d) >= o.base ? x(o.value(d)) + 5 : x(o.value(d)) - 5)).attr('text-anchor', (d) => (o.value(d) >= o.base ? 'start' : 'end')).attr('y', rowH / 2 + 4).text((d) => o.text(d));
    svg.append('line').attr('x1', x(o.base)).attr('x2', x(o.base)).attr('y1', 0).attr('y2', H).style('stroke', 'var(--cds-chart-axis)');
    g.append('rect').attr('width', W).attr('height', rowH).style('fill', 'transparent').on('pointermove', (ev, d) => t.show(ev, o.tip(d))).on('pointerleave', () => t.hide());
  }
  function legend(el, items) {
    el.replaceChildren(...items.map(([label, i]) => { const s = document.createElement('span'); const sw = document.createElement('i'); sw.className = 'rw-sw'; sw.style.background = dash.colors[i]; s.append(sw, label); return s; }));
  }
  function lines(el, id, o) {
    const r = status(el, id); if (!r) return;
    const W = el.clientWidth || 600, H = 250, m = { t: 14, r: 12, b: 32, l: 40 };
    const x = d3.scaleLinear().domain(d3.extent(r.data, o.x)).range([m.l, W - m.r]);
    const y = d3.scaleLinear().domain([0, d3.max(r.data, o.y)]).nice().range([H - m.b, m.t]);
    const svg = d3.select(el).append('svg').attr('viewBox', `0 0 ${W} ${H}`).attr('height', H).attr('role', 'img').attr('aria-label', o.aria);
    if (o.band) svg.append('rect').attr('x', x(o.band[0])).attr('width', Math.max(0, x(o.band[1]) - x(o.band[0]))).attr('y', m.t).attr('height', H - m.b - m.t).style('fill', 'var(--cds-chart-reference)').style('opacity', 0.25);
    y.ticks(4).forEach((v) => { svg.append('line').attr('x1', m.l).attr('x2', W - m.r).attr('y1', y(v)).attr('y2', y(v)).style('stroke', 'var(--cds-chart-grid)'); svg.append('text').attr('x', m.l - 6).attr('y', y(v) + 4).attr('text-anchor', 'end').text(v + '%'); });
    x.ticks(o.xt || 8).forEach((v) => svg.append('text').attr('x', x(v)).attr('y', H - 14).attr('text-anchor', 'middle').text(o.xf ? o.xf(v) : v));
    svg.append('text').attr('x', (m.l + W - m.r) / 2).attr('y', H).attr('text-anchor', 'middle').text(o.xlab);
    const t = tip(el);
    o.series.forEach((s, i) => {
      const pts = r.data.filter((d) => d.swing === s).sort((a, b) => o.x(a) - o.x(b));
      svg.append('path').datum(pts).attr('d', d3.line().x((d) => x(o.x(d))).y((d) => y(o.y(d)))).style('fill', 'none').style('stroke', dash.colors[i]).style('stroke-width', 2);
      svg.selectAll(null).data(pts).join('circle').attr('cx', (d) => x(o.x(d))).attr('cy', (d) => y(o.y(d))).attr('r', 4).style('fill', dash.colors[i])
        .on('pointermove', (ev, d) => t.show(ev, o.tip(s, d))).on('pointerleave', () => t.hide());
    });
  }
  return { F, status, tip, table, diverge, legend, lines, leagueRow };
})();

(function () {
// Short marks: <b data-s="source" data-w="col=value" data-r="0" data-f="field" data-t="fmt">
document.querySelectorAll('[data-s]').forEach((el) => {
  el.dataset.draw = 'v'; el.dataset.source = el.dataset.s; el.dataset.field = el.dataset.f;
  if (el.dataset.w) el.dataset.where = el.dataset.w; else el.dataset.row = el.dataset.r || '0';
  if (el.dataset.t) el.dataset.fmt = el.dataset.t;
  el.classList.add('dash-skeleton'); if (!el.textContent) el.textContent = '—';
});
const { F, status, tip, table, diverge, legend, lines, leagueRow } = window.RW;
const MODES = [['g_s1', 'S1'], ['g_s2', 'S2'], ['g_spring', 'GPB Spring Training'], ['g_base', 'Base Game + QoL']];
dash.draw('lgmode', (el) => legend(el, MODES.map((m, i) => [m[1], i])));
dash.draw('lgre', (el) => legend(el, [['Batting', 0], ['Pitching', 1]]));
dash.draw('lgxr', (el) => legend(el, [['Batting', 0], ['Pitching', 1]]));
dash.draw('lgxc', (el) => legend(el, [['Actual runs saved', 0], ['Expected from contact', 1]]));
dash.draw('lgtm', (el) => legend(el, [['Slap swing', 0], ['Charge swing', 1]]));
dash.draw('lgcw', (el) => legend(el, [['Slap swing', 0], ['Charge swing', 1]]));
const rel = (d, lg, k, higherBetter, cut = 2) => { if (!lg || lg[k] == null || d[k] == null) return ''; const diff = d[k] - lg[k]; if (Math.abs(diff) < cut) return ''; return (diff > 0) === higherBetter ? 'rw-good' : 'rw-bad'; };

dash.draw('v', (el) => {
  const r = dash.data(el.dataset.source);
  if (r.status !== 'ok') { if (r.status !== 'loading') el.classList.remove('dash-skeleton'); el.textContent = '—'; return; }
  el.classList.remove('dash-skeleton');
  let row;
  if (el.dataset.where) {
    const conds = el.dataset.where.split('&').map((p) => p.split('=').map(decodeURIComponent));
    row = r.data.find((d) => conds.every(([c, v]) => String(d[c]) === v));
  } else row = r.data[+(el.dataset.row || 0)];
  // a field like "perfect+nice" adds the named fields together
  const v = row ? (el.dataset.field.includes('+') ? el.dataset.field.split('+').reduce((s, k) => s + row[k], 0) : row[el.dataset.field]) : null;
  el.textContent = v == null ? '—' : (F[el.dataset.fmt || 'int'] || F.txt)(v);
});

const CHAMP = { 'Season 1': 'star0chris', 'Season 2': 'GrandPooBear' };
// Color against the table's own league average (games-weighted over its rows); win % against .500.
// cuts: how far from average a value must be before it gets green (better) or orange (worse)
const CUTS = { Wpct: [0.05, 1], rpg: [0.5, 1], rapg: [0.5, -1], OPS: [0.04, 1], RA9: [0.75, -1], AVG: [0.015, 1], OBP: [0.015, 1], SLG: [0.03, 1], Kpct: [1.5, -1], WHIP: [0.15, -1], pKpct: [1.5, 1] };
function avgCols(cols, id, filter) {
  const r = dash.data(id); if (r.status !== 'ok') return cols;
  const rows = filter ? r.data.filter(filter) : r.data; const G = rows.reduce((s, d) => s + d.G, 0);
  return cols.map((c) => {
    if (!c.k || !CUTS[c.k] || c.cls) return c;
    const [cut, dir] = CUTS[c.k]; const mid = c.k === 'Wpct' ? 0.5 : rows.reduce((s, d) => s + d[c.k] * d.G, 0) / G;
    return Object.assign({}, c, { cls: (d) => (d[c.k] == null ? '' : (d[c.k] - mid) * dir >= cut ? 'rw-good' : (d[c.k] - mid) * dir <= -cut ? 'rw-bad' : '') });
  });
}
const stCols = [{ get: (d) => (CHAMP[d.era] === d.name ? d.name + ' 🏆' : d.name) }, { k: 'G' }, { k: 'W' }, { k: 'L' }, { k: 'Wpct', f: F.avg }, { k: 'rpg', f: F.d2 }, { k: 'rapg', f: F.d2 },
  { k: 'prep_G' }, { get: (d) => `${d.off_W}–${d.off_L}` }, { k: 'OPS', f: F.avg }, { k: 'RA9', f: F.d2 }];
const s1 = (d) => d.era === 'Season 1', s2 = (d) => d.era === 'Season 2';
dash.draw('s1table', (el) => table(el, 'eras', avgCols(stCols, 'eras', s1), s1));
dash.draw('s2table', (el) => table(el, 'eras', avgCols(stCols, 'eras', s2), s2));

dash.draw('coretable', (el) => table(el, 'players', avgCols([
  { k: 'name' }, { k: 'G' }, { k: 'W' }, { k: 'L' }, { k: 'Wpct', f: F.avg }, { k: 'rpg', f: F.d2 }, { k: 'rapg', f: F.d2 },
  { k: 'AVG', f: F.avg }, { k: 'OBP', f: F.avg }, { k: 'SLG', f: F.avg }, { k: 'OPS', f: F.avg },
  { k: 'OPSp', cls: (d) => (d.OPSp >= 105 ? 'rw-good' : d.OPSp <= 95 ? 'rw-bad' : '') }, { k: 'HR' }, { k: 'Kpct', f: F.pct },
  { k: 'RA9', f: F.d2 }, { k: 'WHIP', f: F.d2 }, { k: 'pKpct', f: F.pct }
], 'players')));

dash.draw('games', (el) => {
  const r = status(el, 'players'); if (!r) return;
  const rows = r.data.slice().sort((a, b) => b.G - a.G);
  const W = el.clientWidth || 600, rowH = 24, lw = 104, tw = 74, H = rows.length * rowH;
  const x = d3.scaleLinear().domain([0, d3.max(rows, (d) => d.G)]).range([0, Math.max(40, W - lw - tw)]);
  const svg = d3.select(el).append('svg').attr('viewBox', `0 0 ${W} ${H}`).attr('height', H).attr('role', 'img').attr('aria-label', 'League games played by each player, split by game mode');
  const t = tip(el);
  const g = svg.selectAll('g').data(rows).join('g').attr('transform', (d, i) => `translate(0,${i * rowH})`);
  g.append('text').attr('class', 'rw-lab').attr('x', lw - 6).attr('y', rowH / 2 + 4).attr('text-anchor', 'end').text((d) => d.name);
  MODES.forEach(([k], i) => {
    g.append('rect').attr('y', 4).attr('height', rowH - 8).attr('x', (d) => lw + x(MODES.slice(0, i).reduce((s, m) => s + d[m[0]], 0))).attr('width', (d) => x(d[k])).style('fill', dash.colors[i]);
  });
  g.append('text').attr('x', (d) => lw + x(d.G) + 6).attr('y', rowH / 2 + 4).text((d) => `${d.G} · ${d.W}–${d.L}`);
  g.append('rect').attr('width', W).attr('height', rowH).style('fill', 'transparent')
    .on('pointermove', (ev, d) => t.show(ev, [d.name, `${d.G} games, ${d.W}–${d.L}`, ...MODES.map(([k, l]) => `${l}: ${d[k]}`)])).on('pointerleave', () => t.hide());
});

dash.draw('wrc', (el) => diverge(el, 'players', { base: 100, value: (d) => d.wRCp, text: (d) => d.wRCp, aria: 'wRC+ by player, centered on the league average of 100', tip: (d) => [d.name, `wRC+ ${d.wRCp}`, `wOBA ${F.avg(d.wOBA)}`, `OPS+ ${d.OPSp}`] }));
dash.draw('wpa', (el) => diverge(el, 'players', { base: 0, value: (d) => d.WPA, text: (d) => F.s1(d.WPA), aria: 'Total win probability added by player', tip: (d) => [d.name, `Total ${F.s1(d.WPA)} wins`, `Batting ${F.s1(d.WPA_bat)}`, `Pitching ${F.s1(d.WPA_pit)}`] }));

// batting and pitching run bars (two per player); used for RE24 and for xRuns
function runBars(el, id, kb, kp, aria, label, sortKey) {
  const r = status(el, id); if (!r) return;
  const rows = r.data.slice().sort(sortKey ? (a, b) => b[sortKey] - a[sortKey] : (a, b) => (b[kb] + b[kp]) - (a[kb] + a[kp]));
  const W = el.clientWidth || 600, rowH = 26, lw = 104, pad = 40, H = rows.length * rowH;
  const all = rows.flatMap((d) => [d[kb], d[kp], 0]);
  const x = d3.scaleLinear().domain(d3.extent(all)).range([lw + pad, Math.max(lw + pad + 40, W - pad)]);
  const svg = d3.select(el).append('svg').attr('viewBox', `0 0 ${W} ${H}`).attr('height', H).attr('role', 'img').attr('aria-label', aria);
  const t = tip(el);
  const g = svg.selectAll('g').data(rows).join('g').attr('transform', (d, i) => `translate(0,${i * rowH})`);
  g.append('text').attr('class', 'rw-lab').attr('x', lw - 6).attr('y', rowH / 2 + 4).attr('text-anchor', 'end').text((d) => d.name);
  [[kb, 0, 3], [kp, 1, 13]].forEach(([k, c, y]) => {
    g.append('rect').attr('y', y).attr('height', 9).attr('x', (d) => Math.min(x(d[k]), x(0))).attr('width', (d) => Math.max(1, Math.abs(x(d[k]) - x(0)))).style('fill', dash.colors[c]);
  });
  svg.append('line').attr('x1', x(0)).attr('x2', x(0)).attr('y1', 0).attr('y2', H).style('stroke', 'var(--cds-chart-axis)');
  g.append('rect').attr('width', W).attr('height', rowH).style('fill', 'transparent')
    .on('pointermove', (ev, d) => t.show(ev, label(d))).on('pointerleave', () => t.hide());
}
dash.draw('re24', (el) => runBars(el, 'players', 'RE24', 'RE24_pit', 'Runs added by each player as a batter and as a pitcher (RE24)', (d) => [d.name, `Batting ${F.signed(d.RE24)} runs`, `Pitching ${F.signed(d.RE24_pit)} runs saved`]));
dash.draw('xruns', (el) => runBars(el, 'players', 'xr_bat', 'xr_pit', 'Linear-weight runs above average by each player as a batter and as a pitcher (xRuns)', (d) => [d.name, `Batting ${F.s1(d.xr_bat)} runs`, `Pitching ${F.s1(d.xr_pit)} runs saved`]));

dash.draw('xcpit', (el) => runBars(el, 'players', 'xr_pit', 'xc_pit', 'Pitching runs saved, actual and expected from contact, by player', (d) => [d.name, `Actual ${F.s1(d.xr_pit)} runs saved`, `Expected from contact ${F.s1(d.xc_pit)}`, `Defense and luck ${F.s1(d.def_pit)}`], 'xc_pit'));
dash.draw('xctable', (el) => table(el, 'players', [{ k: 'name' }, { k: 'xr_pit', f: F.s1 }, { k: 'xc_pit', f: F.s1 }, { k: 'def_pit', f: F.s1, cls: (d) => (d.def_pit >= 20 ? 'rw-good' : d.def_pit <= -20 ? 'rw-bad' : '') }], null, (a, b) => b.xc_pit - a.xc_pit));
dash.draw('playstable', (el) => table(el, 'top_plays', [{ k: 'batter' }, { k: 'play' }, { k: 'pitcher' }, { k: 'situation' }, { k: 'wpa_pct', f: (v) => '+' + v + ' pts' }]));
dash.draw('cbtable', (el) => table(el, 'comebacks', [{ k: 'winner' }, { k: 'loser' }, { k: 'deficit' }, { get: (d) => (d.walkoff ? `${d.score}, walk-off` : d.score) }, { k: 'tag_set' }]));
dash.draw('rvtable', (el) => table(el, 'players', [
  { k: 'name' }, { k: 'wOBA', f: F.avg }, { k: 'wRCp', cls: (d) => (d.wRCp >= 105 ? 'rw-good' : d.wRCp <= 95 ? 'rw-bad' : '') }, { k: 'RE24', f: F.signed }, { k: 'sit_bat', f: F.s1, cls: (d) => (d.sit_bat >= 20 ? 'rw-good' : d.sit_bat <= -20 ? 'rw-bad' : '') }, { k: 'RE24_pit', f: F.signed }, { k: 'sit_pit', f: F.s1, cls: (d) => (d.sit_pit >= 20 ? 'rw-good' : d.sit_pit <= -20 ? 'rw-bad' : '') },
  { k: 'WPA_bat', f: F.s1 }, { k: 'WPA_pit', f: F.s1 }, { k: 'LC_PA' }, { k: 'LC_OPS', f: F.avg, cls: (d) => (d.LC_OPS - d.OPS >= 0.05 ? 'rw-good' : d.LC_OPS - d.OPS <= -0.1 ? 'rw-bad' : '') }, { k: 'walkoffs' }
]));

dash.draw('aptable', (el) => {
  const L = dash.data('league'); const lg = L.status === 'ok' ? L.data[0] : null;
  const cols = [
    { k: 'name' }, { k: 'chase', f: F.pct, cls: (d) => rel(d, lg, 'chase', false) }, { k: 'watch', f: F.pct, cls: (d) => rel(d, lg, 'watch', false) }, { k: 'whiff', f: F.pct, cls: (d) => rel(d, lg, 'whiff', false) }, { k: 'first_take', f: F.pct, cls: (d) => rel(d, lg, 'first_take', true) }
  ];
  table(el, 'players', cols, null, (a, b) => a.chase - b.chase); leagueRow(el, cols);   // sorted by chase rate, lowest first
});

dash.draw('pitchtable', (el) => {
  const L = dash.data('league'); const lg = L.status === 'ok' ? L.data[0] : null;
  const cols = [
    { k: 'name' }, { k: 'csw', f: F.pct, cls: (d) => rel(d, lg, 'csw', true) }, { k: 'called_p', f: F.pct, cls: (d) => (!lg ? '' : d.called_p - lg.called_p >= 1 ? 'rw-good' : d.called_p - lg.called_p <= -1 ? 'rw-bad' : '') }, { k: 'chase_ind', f: F.pct, cls: (d) => rel(d, lg, 'chase_ind', true) }, { k: 'whiff_ind', f: F.pct, cls: (d) => (lg ? rel(d, { whiff_ind: lg.whiff }, 'whiff_ind', true) : '') }, { k: 'jam', f: F.pct, cls: (d) => rel(d, lg, 'jam', true) }, { k: 'hit_allowed', f: F.avg, cls: (d) => (d.hit_allowed <= 0.355 ? 'rw-good' : d.hit_allowed >= 0.40 ? 'rw-bad' : '') }, { k: 'first_strike', f: F.pct, cls: (d) => rel(d, lg, 'first_strike', true) }
  ];
  table(el, 'players', cols, null, (a, b) => b.csw - a.csw); leagueRow(el, cols);   // sorted by CSW, highest first
});

dash.draw('cttable', (el) => {
  // league value for each column = contact-weighted average over all players
  const P = dash.data('players'); let lg = null;
  if (P.status === 'ok') { const n = P.data.reduce((s, d) => s + d.contacts, 0); lg = {}; ['perfect', 'nice', 'sour', 'power', 'hit_rate'].forEach((k) => { lg[k] = P.data.reduce((s, d) => s + d[k] * d.contacts, 0) / n; }); lg.good = lg.perfect + lg.nice; }
  table(el, 'players', [{ k: 'name' }, { get: (d) => d.perfect + d.nice, f: F.pct, cls: (d) => rel({ good: d.perfect + d.nice }, lg, 'good', true) }, { k: 'perfect', f: F.pct, cls: (d) => rel(d, lg, 'perfect', true, 0.5) }, { k: 'nice', f: F.pct, cls: (d) => rel(d, lg, 'nice', true) },
    { k: 'sour', f: F.pct, cls: (d) => rel(d, lg, 'sour', false) }, { k: 'power', f: F.d1, cls: (d) => rel(d, lg, 'power', true, 1.5) }, { k: 'hit_rate', f: F.avg, cls: (d) => rel(d, lg, 'hit_rate', true, 0.015) }], null, (a, b) => (b.perfect + b.nice) - (a.perfect + a.nice));   // sorted by nice + perfect
});

dash.draw('timing', (el) => lines(el, 'timing', {
  x: (d) => d.frame, y: (d) => d.hit, series: ['Slap', 'Charge'], xt: 9, xlab: 'Frame of swing at contact',
  aria: 'Hit rate on contact by swing frame for slap and charge swings',
  tip: (s, d) => [`${s} swing, frame ${d.frame}`, `Hit rate ${F.pct(d.hit)}`, `Home runs ${F.pct(d.hr)}`, `Fouls ${F.pct(d.foul)}`, `${F.int(d.n)} contacts`]
}));

dash.draw('window', (el) => lines(el, 'contact_window', {
  x: (d) => d.bin, y: (d) => d.hit, series: ['Slap', 'Charge'], xt: 6, xf: (v) => d3.format('.1f')(v), band: [-0.3, 0.3], xlab: 'Ball X minus batter X at contact (shaded: lined up)',
  aria: 'Hit rate on contact by how far the ball was from the batter side to side, for slap and charge swings',
  tip: (s, d) => [`${s} swing, offset ${d3.format('+.2f')(d.bin)}`, `Hit rate ${F.pct(d.hit)}`, `Perfect ${F.pct(d.perfect)} · Nice ${F.pct(d.nice)} · Sour ${F.pct(d.sour)}`, `${F.int(d.n)} contacts`]
}));

dash.draw('lined', (el) => {
  const r = status(el, 'positioning'); if (!r) return;
  const W = el.clientWidth || 600, H = 300, m = { t: 14, r: 20, b: 34, l: 40 };
  const x = d3.scaleLinear().domain(d3.extent(r.data, (d) => d.lined_up)).nice().range([m.l, W - m.r - (W >= 420 ? 80 : 0)]);
  const y = d3.scaleLinear().domain(d3.extent(r.data, (d) => d.wRCp)).nice().range([H - m.b, m.t]);
  const svg = d3.select(el).append('svg').attr('viewBox', `0 0 ${W} ${H}`).attr('height', H).attr('role', 'img').attr('aria-label', 'Each player’s share of lined-up contact against their wRC+');
  y.ticks(5).forEach((v) => { svg.append('line').attr('x1', m.l).attr('x2', W - m.r).attr('y1', y(v)).attr('y2', y(v)).style('stroke', v === 100 ? 'var(--cds-chart-axis)' : 'var(--cds-chart-grid)'); svg.append('text').attr('x', m.l - 6).attr('y', y(v) + 4).attr('text-anchor', 'end').text(v); });
  x.ticks(5).forEach((v) => svg.append('text').attr('x', x(v)).attr('y', H - 16).attr('text-anchor', 'middle').text(v + '%'));
  svg.append('text').attr('x', (m.l + W - m.r) / 2).attr('y', H - 1).attr('text-anchor', 'middle').text('Share of contact lined up');
  const t = tip(el);
  const g = svg.selectAll('g.p').data(r.data).join('g').attr('class', 'p');
  g.append('circle').attr('cx', (d) => x(d.lined_up)).attr('cy', (d) => y(d.wRCp)).attr('r', 5).style('fill', dash.colors[0]);
  if (W >= 420) {
    const L = r.data.map((d) => ({ d, x: x(d.lined_up) + 7, y: y(d.wRCp) + 4, w: d.name.length * 6.6 })).sort((a, b) => a.y - b.y);
    for (let pass = 0; pass < 40; pass++) {
      let moved = false;
      for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++) {
        const a = L[i], b = L[j];
        if (a.x < b.x + b.w && b.x < a.x + a.w && Math.abs(a.y - b.y) < 13) { const s = (13 - Math.abs(a.y - b.y)) / 2 + 0.5; if (a.y <= b.y) { a.y -= s; b.y += s; } else { a.y += s; b.y -= s; } moved = true; }
      }
      if (!moved) break;
    }
    L.forEach((l) => {
      g.filter((d) => d === l.d).append('text').attr('class', 'rw-lab').attr('x', l.x).attr('y', l.y).text(l.d.name);
      if (Math.abs(l.y - (y(l.d.wRCp) + 4)) > 6) g.filter((d) => d === l.d).append('line').attr('x1', x(l.d.lined_up) + 4).attr('y1', y(l.d.wRCp)).attr('x2', l.x - 1).attr('y2', l.y - 4).style('stroke', 'var(--cds-chart-axis)');
    });
  }
  g.append('circle').attr('cx', (d) => x(d.lined_up)).attr('cy', (d) => y(d.wRCp)).attr('r', 12).style('fill', 'transparent')
    .on('pointermove', (ev, d) => t.show(ev, [d.name, `Lined up ${F.pct(d.lined_up)}`, `wRC+ ${d.wRCp}`])).on('pointerleave', () => t.hide());
});

// Section 08: color each column against the players' own average; dir 1 = higher is better, -1 = lower is better
const POSC = { slap_lined: [3, 1], charge_lined: [3.5, 1], x: [0.02, -1], x_sd: [0.02, 1], z: [0.13, 1], z_sd: [0.05, 1], track: [0.05, -1], z_vs_charge: [0.06, -1] };
function posCols(cols) {
  const r = dash.data('positioning'); if (r.status !== 'ok') return cols;
  return cols.map((c) => {
    if (!POSC[c.k]) return c;
    const [cut, dir] = POSC[c.k]; const mid = d3.mean(r.data, (d) => d[c.k]);
    return Object.assign({}, c, { cls: (d) => (d[c.k] == null ? '' : (d[c.k] - mid) * dir >= cut ? 'rw-good' : (d[c.k] - mid) * dir <= -cut ? 'rw-bad' : '') });
  });
}
dash.draw('postable', (el) => table(el, 'positioning', posCols([
  { k: 'name' }, { k: 'lined_up', f: F.pct, cls: (d) => (d.lined_up >= 63 ? 'rw-good' : d.lined_up < 57 ? 'rw-bad' : '') }, { k: 'slap_lined', f: F.pct }, { k: 'charge_lined', f: F.pct },
  { k: 'x', f: F.d2 }, { k: 'x_sd', f: F.d2 }, { k: 'z', f: F.d2 }, { k: 'z_sd', f: F.d2 }, { k: 'track', f: F.d2 }, { k: 'z_vs_charge', f: (v) => d3.format('+.2f')(v) }
])));

const PT = ['Curve', 'Perfect charge', 'Slider', 'Changeup'];
dash.draw('ptplayer', (el) => {
  const r = dash.data('pitch_mix'); el.replaceChildren(); if (r.status !== 'ok') return;
  const get = (n, p) => r.data.find((d) => d.name === n && d.pitch === p);
  const names = [...new Set(r.data.map((d) => d.name))].filter((n) => n !== 'League');
  const curve = (n) => (get(n, 'Curve') || { share: 0 }).share;
  names.sort((a, b) => curve(a) - curve(b)).push('League');   // sorted by curve share, lowest first
  names.forEach((n) => {
    const tr = document.createElement('tr'); if (n === 'League') tr.style.fontWeight = '600';
    const nm = document.createElement('td'); nm.textContent = n; tr.appendChild(nm);
    PT.forEach((p) => {
      const d = get(n, p), lg = get('League', p), small = n !== 'League' && (!d || d.n < 30);
      [['share', F.pct], ['zone', F.pct], ['chase', F.pct], ['whiff', F.pct]].forEach(([k, f], i) => {
        const td = document.createElement('td'); const v = d ? d[k] : (k === 'share' ? 0 : null);
        td.textContent = v == null ? '—' : f(v); if (i === 0) td.classList.add('rw-cg'); td.title = `${n} · ${p}: ${d ? F.int(d.n) : 0} pitches`;
        if (small && k !== 'share') td.style.color = 'var(--color-fg-muted)';
        else if ((k === 'chase' || k === 'whiff') && n !== 'League' && lg && v != null) { const diff = v - lg[k]; if (diff >= 3) td.classList.add('rw-good'); else if (diff <= -3) td.classList.add('rw-bad'); }
        tr.appendChild(td);
      });
    });
    el.appendChild(tr);
  });
});
dash.draw('pttable', (el) => table(el, 'pitch_types', [{ k: 'pitch' }, { k: 'n', f: F.int }, { k: 'share', f: F.pct }, { k: 'zone', f: F.pct }, { k: 'chase', f: F.pct }, { k: 'whiff', f: F.pct }]));


const wcls = (v) => (v == null ? '' : v >= 0.55 ? 'rw-good' : v <= 0.45 ? 'rw-bad' : '');
dash.draw('charusage', (el) => table(el, 'char_usage', [{ k: 'char', icon: true }, { k: 'appearances', f: F.int }, { k: 'win_pct', f: F.avg, cls: (d) => wcls(d.win_pct) },
  { k: 'captain', f: F.int }, { get: (d) => (d.captain ? d.captain_wins / d.captain : null), f: F.avg, cls: (d) => (d.captain >= 20 ? wcls(d.captain_wins / d.captain) : '') },
  { k: 'superstar', f: F.int }, { k: 'superstar_pct', f: F.frac, cls: (d) => (d.superstar_pct - 0.034 >= 0.02 ? 'rw-good' : d.superstar_pct - 0.034 <= -0.02 ? 'rw-bad' : '') }],
  null, (a, b) => b.appearances - a.appearances));

function heat(td, p) {
  const c = d3.color(p >= 0.5 ? dash.colors[0] : dash.colors[1]);
  if (!c) return;
  c.opacity = Math.min(0.85, Math.abs(p - 0.5) * 1.7 + 0.08);
  td.style.background = c.formatRgb();
}

dash.draw('extable', (el) => {
  const r = dash.data('experience'); el.replaceChildren(); if (r.status !== 'ok') return;
  const B = ['1-25', '26-75', '76-150', '151+'];
  const names = [...new Set(r.data.map((d) => d.name))].sort((a, b) => a.localeCompare(b));
  const hr = document.createElement('tr'); ['Player', 'Games 1–25', '26–75', '76–150', '151+'].forEach((s) => { const th = document.createElement('th'); th.textContent = s; hr.appendChild(th); }); el.appendChild(hr);
  names.forEach((n) => {
    const tr = document.createElement('tr'); const th = document.createElement('td'); th.textContent = n; tr.appendChild(th);
    B.forEach((b) => { const td = document.createElement('td'); const d = r.data.find((x) => x.name === n && x.bucket === b); if (d) { td.textContent = F.avg(d.Wpct); heat(td, d.Wpct); } tr.appendChild(td); });
    el.appendChild(tr);
  });
});

dash.draw('h2htable', (el) => {
  const r = dash.data('h2h'), P = dash.data('players'); el.replaceChildren(); if (r.status !== 'ok' || P.status !== 'ok') return;
  const names = P.data.map((d) => d.name);
  const hr = document.createElement('tr'); hr.appendChild(document.createElement('th'));
  names.forEach((n) => { const th = document.createElement('th'); th.textContent = n; hr.appendChild(th); }); el.appendChild(hr);
  names.forEach((a) => {
    const tr = document.createElement('tr'); const th = document.createElement('td'); th.textContent = a; tr.appendChild(th);
    names.forEach((b) => {
      const td = document.createElement('td');
      if (a === b) { td.className = 'rw-self'; td.textContent = '·'; }
      else { const d = r.data.find((x) => x.name === a && x.opp_name === b); if (d && d.G) { td.textContent = `${d.W}–${d.L}`; td.title = `${a} vs ${b}: ${d.W}–${d.L}`; heat(td, d.W / d.G); } }
      tr.appendChild(td);
    });
    el.appendChild(tr);
  });
});

dash.draw('fdtable', (el) => {
  // league values: attempts per game and success pooled over all players; double plays from league.json
  const P = dash.data('players'), L = dash.data('league'); let lg = null;
  if (P.status === 'ok' && L.status === 'ok') {
    const sum = (k) => P.data.reduce((s, d) => s + (d[k] || 0), 0);
    lg = { steals_pg: sum('steals') / sum('G'), steal_pct: sum('stolen') / (sum('stolen') + sum('caught')), dp_pg: L.data[0].dp_pg, dp_air_pg: L.data[0].dp_air_pg };
  }
  table(el, 'players', [{ k: 'name' }, { k: 'steals_pg', f: F.d2, cls: (d) => rel(d, lg, 'steals_pg', true, 0.3) }, { k: 'steal_pct', f: F.avg, cls: (d) => (d.steals < 10 ? '' : rel(d, lg, 'steal_pct', true, 0.05)) }, { k: 'steals' },
    { k: 'stolen' }, { k: 'caught' }, { k: 'perfect_steals' }, { k: 'back_to_base' }, { k: 'steal_inning_ended' }, { k: 'scramble' },
    { k: 'dp_pg', f: F.d2, cls: (d) => rel(d, lg, 'dp_pg', false, 0.1) }, { k: 'dp_air_pg', f: F.d2, cls: (d) => rel(d, lg, 'dp_air_pg', false, 0.1) }], null, (a, b) => b.steals_pg - a.steals_pg);   // sorted by attempts per game
});

dash.draw('twoktable', (el) => { const L = dash.data('league'); const lg = L.status === 'ok' ? L.data[0] : null; const cols = [{ k: 'name' }, { k: 'fp_ball_take', f: F.pct, cls: (d) => rel(d, lg, 'fp_ball_take', true) }, { k: 'early_ball_take', f: F.pct, cls: (d) => rel(d, lg, 'early_ball_take', true) }, { k: 'two_k_ball_take', f: F.pct, cls: (d) => rel(d, lg, 'two_k_ball_take', true) }, { k: 'two_k_adjust', f: F.s1, cls: (d) => (d.two_k_adjust >= 6 ? 'rw-good' : d.two_k_adjust < 0 ? 'rw-bad' : '') }, { k: 'zone_contact', f: F.pct, cls: (d) => rel(d, lg, 'zone_contact', true) }, { k: 'early_sour', f: F.pct, cls: (d) => rel(d, lg, 'early_sour', false) }, { k: 'two_k_sour', f: F.pct, cls: (d) => rel(d, lg, 'two_k_sour', false) }]; table(el, 'players', cols, null, (a, b) => b.two_k_adjust - a.two_k_adjust); leagueRow(el, cols); });

// manual fielding ranges from what the top-10 Superstars Off players (S11–S15) do: [green from, green to, orange below, orange above]
const FRANGE = { y_bunt: [30, null, 10, null], x_bunt: [3, 10, 1, 15], mfs: [10, 20, 5, 25] };
dash.draw('fieldtable', (el) => {
  const r = dash.data('fielding'); const lg = r.status === 'ok' ? r.data.find((d) => d.name === 'League') : null;
  const c = (k, hi, cut) => (d) => (d.name === 'League' ? '' : rel(d, lg, k, hi, cut));
  const band = (k) => (d) => { if (d.name === 'League' || d[k] == null) return ''; const [g0, g1, o0, o1] = FRANGE[k], v = d[k];
    return v >= g0 && (g1 == null || v <= g1) ? 'rw-good' : v < o0 || (o1 != null && v > o1) ? 'rw-bad' : ''; };
  table(el, 'fielding', [{ k: 'name' }, { k: 'oae', f: F.signed }, { k: 'oae100', f: F.s1, cls: (d) => (d.name === 'League' ? '' : d.oae100 >= 1 ? 'rw-good' : d.oae100 <= -1 ? 'rw-bad' : '') }, { k: 'wall_jump_outs', f: F.int }, { k: 'dp_rate', f: F.pct, cls: c('dp_rate', true, 3) }, { k: 'fc_pg', f: F.d2, cls: c('fc_pg', false, 0.05) }, { k: 'bunt_hit_rate', f: F.pct, cls: c('bunt_hit_rate', false, 4) }, { k: 'y_bunt', f: F.pct, cls: band('y_bunt') },
    { k: 'x_bunt', f: F.pct, cls: band('x_bunt') }, { k: 'mfs', f: F.pct, cls: band('mfs') }], null, (a, b) => (a.name === 'League') - (b.name === 'League') || b.oae100 - a.oae100);   // sorted by outs above expected per 100, league last
  const last = el.lastElementChild; if (last) last.style.fontWeight = '600';
});

dash.draw('excitetable', (el) => {
  const r = dash.data('exciting'); el.replaceChildren(); if (r.status !== 'ok') return;
  r.data.rows.forEach((d) => {
    const tr = document.createElement('tr');
    [d.winner, d.loser, d.walkoff ? `${d.score}, walk-off` : d.score, d.innings, d.lead_changes, d.ties, F.d1(d.excite), d.mode, d.date].forEach((v) => { const td = document.createElement('td'); td.textContent = v; tr.appendChild(td); });
    el.appendChild(tr);
  });
});

dash.draw('counttable', (el) => {
  const r = dash.data('counts'); el.replaceChildren(); if (r.status !== 'ok') return;
  const keys = ['c00', 'c10', 'c20', 'c30', 'c01', 'c11', 'c21', 'c31', 'c02', 'c12', 'c22', 'c32'];
  const lg = r.data.find((d) => d.name === 'League');
  const rows = r.data.filter((d) => d !== lg).sort((a, b) => b.all - a.all).concat(lg ? [lg] : []);   // sorted by overall average
  rows.forEach((d) => {
    const tr = document.createElement('tr'); if (d === lg) tr.style.fontWeight = '600';
    const th = document.createElement('td'); th.textContent = d.name; tr.appendChild(th);
    const ov = document.createElement('td'); ov.textContent = F.avg(d.all);
    if (d !== lg && lg) { if (d.all - lg.all >= 0.015) ov.className = 'rw-good'; else if (d.all - lg.all <= -0.015) ov.className = 'rw-bad'; }
    tr.appendChild(ov);
    keys.forEach((k) => {
      const td = document.createElement('td'); const v = d[k], n = d['n' + k];
      td.textContent = v == null ? '—' : F.avg(v); td.title = `${F.int(n)} at-bats`; if (k[1] === '0') td.classList.add('rw-cg');
      if (d !== lg && v != null) {
        if (n < 20) td.style.color = 'var(--color-fg-muted)';
        else if (v - lg[k] >= 0.03) td.classList.add('rw-good');
        else if (v - lg[k] <= -0.03) td.classList.add('rw-bad');
      }
      tr.appendChild(td);
    });
    el.appendChild(tr);
  });
});

dash.draw('startable', (el) => {
  const L = dash.data('league'), P = dash.data('players'); let lg = null;
  if (L.status === 'ok' && P.status === 'ok') lg = Object.assign({}, L.data[0], { star_pg: P.data.reduce((s, d) => s + d.star_pg, 0) / P.data.length });
  table(el, 'players', [{ k: 'name' }, { k: 'star_rps', f: F.d2, cls: (d) => rel(d, lg, 'star_rps', true, 0.04) }, { k: 'star_pg', f: F.d1, cls: (d) => rel(d, lg, 'star_pg', true, 0.5) }, { k: 'star_hit', f: F.pct, cls: (d) => rel(d, lg, 'star_hit', true, 3) },
    { k: 'star_miss', f: F.pct, cls: (d) => rel(d, lg, 'star_miss', false, 3) }, { k: 'star_nohit', f: F.pct, cls: (d) => rel(d, lg, 'star_nohit', false, 3) }, { k: 'star_good', f: F.pct, cls: (d) => rel(d, lg, 'star_good', true, 3) },
    { k: 'star_hr' }], null, (a, b) => b.star_rps - a.star_rps);   // sorted by runs per star swing
});

dash.draw('slggap', (el) => diverge(el, 'char_compare', { base: 0, value: (d) => d.d_SLG, text: (d) => F.signedavg(d.d_SLG), aria: 'Slugging gap between league play and competitive Superstars Off for each character', tip: (d) => [d.name, `League SLG ${F.avg(d.lg_SLG)} · Comp ${F.avg(d.so_SLG)}`, `League AVG ${F.avg(d.lg_AVG)} · Comp ${F.avg(d.so_AVG)}`, `HR per AB ${F.pct(d.lg_HR)} vs ${F.pct(d.so_HR)}`, `${F.int(d.lg_AB)} league at-bats`] }));
dash.draw('cctable', (el) => { const pools = dash.data('char_pools'); const lgp = pools.status === 'ok' ? pools.data.find((p) => p.pool === 'League') : null; table(el, 'char_compare', [
  { k: 'name', icon: true }, { k: 'lg_AVG', f: F.avg, cls: (d) => (!lgp ? '' : d.lg_AVG - lgp.AVG >= 0.03 ? 'rw-good' : d.lg_AVG - lgp.AVG <= -0.03 ? 'rw-bad' : '') }, { k: 'lg_SLG', f: F.avg }, { k: 'lg_HR', f: F.pct },
  { k: 'so_AVG', f: F.avg }, { k: 'so_SLG', f: F.avg }, { k: 'so_HR', f: F.pct },
  { k: 'd_AVG', f: F.signedavg, cls: (d) => (d.d_AVG <= -0.02 ? 'rw-bad' : d.d_AVG >= 0.02 ? 'rw-good' : '') }, { k: 'd_SLG', f: F.signedavg, cls: (d) => (d.d_SLG <= -0.03 ? 'rw-bad' : d.d_SLG >= 0.03 ? 'rw-good' : '') }
]); });

// 16 greatest seasons (official S1/S2 games; ranked per game the player played)
dash.draw('awtable', (el) => {
  const r = dash.data('awards'); el.replaceChildren(); if (r.status !== 'ok') return;
  r.data.forEach((d) => {
    const tr = document.createElement('tr'); const s = document.createElement('td'); s.textContent = d.season; tr.appendChild(s);
    ['MVP', 'Cy Young', 'Bootani'].forEach((a) => {
      const td = document.createElement('td'); td.className = 'rw-awc'; const b = document.createElement('b'); b.textContent = d[a] + ' 🏆';
      const sm = document.createElement('small'); sm.textContent = d[a + '_line']; td.append(b, document.createElement('br'), sm); tr.appendChild(td);
    });
    el.appendChild(tr);
  });
});
const who = [{ k: 'rk' }, { k: 'player', trophy: true }, { k: 'label', icon: true }, { k: 'season' }];
dash.draw('greathit', (el) => table(el, 'great_hit', who.concat([{ k: 'pG' }, { k: 'PA' }, { k: 'AVG', f: F.avg }, { k: 'OBP', f: F.avg }, { k: 'SLG', f: F.avg }, { k: 'OPS', f: F.avg }, { k: 'OPSp', f: (v) => Math.round(v) }, { k: 'hr' }, { k: 'rbi' }, { k: 'wRAA', f: F.s1 }, { k: 'wRAA_g', f: (v) => d3.format('+.2f')(v) }])));
dash.draw('greatpit', (el) => table(el, 'great_pit', who.concat([{ k: 'pG' }, { k: 'IP', f: (v) => d3.format('.1f')(v) }, { k: 'ERA', f: F.d2 }, { k: 'ERAp', f: (v) => Math.round(v) }, { k: 'WHIP', f: F.d2 }, { k: 'pK', f: (v) => d3.format('.1%')(v) }, { k: 'kp' }, { k: 'hra' }, { k: 'RS', f: F.s1 }, { k: 'RS_g', f: (v) => d3.format('+.2f')(v) }])));
dash.draw('greattwo', (el) => table(el, 'great_two', who.concat([{ k: 'pG' }, { k: 'PA' }, { k: 'OPS', f: F.avg }, { k: 'OPSp', f: (v) => Math.round(v) }, { k: 'hr' }, { k: 'IP', f: (v) => d3.format('.1f')(v) }, { k: 'ERA', f: F.d2 }, { k: 'ERAp', f: (v) => Math.round(v) }, { k: 'wRAA', f: F.s1 }, { k: 'RS', f: F.s1 }, { k: 'TW', f: F.s1 }, { k: 'TW_g', f: (v) => d3.format('+.2f')(v) }])));
})();
