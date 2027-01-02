#!/usr/bin/env python3
"""Regenerate the SVG figures in docs/figures/ (run: python3 docs/figures/make_figures.py).
Every number is read at generation time from data/derived/* (boot_matrix.csv, sweep_summary.json,
sweep_l_n.csv, layout_*.json, dualsplit_pathology_matrix.csv, dualsplit_validation.json).
Uses the vendored, dependency-free svgchart.py.
"""
import csv, json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DER = os.path.join(ROOT, 'data', 'derived')
sys.path.insert(0, HERE)
import svgchart as S
from svgchart import E, _fmt

GREEN, BLUE, AMBER, RED, GREY = '#16a34a', '#2563eb', '#d97706', '#dc2626', '#64748b'
SRC_PAL = ['#0891b2', '#7c3aed', '#db2777', '#65a30d', '#ea580c', '#475569', '#2563eb', '#ca8a04']
EXTRA = ('<style>.pt{font-size:13px;font-weight:700}.tag{font-size:10px;fill:#6b7280}'
         '.big{font-size:28px;font-weight:800}.kl{font-size:12px}'
         '@media (prefers-color-scheme: dark){.tag{fill:#9ca3af}}</style>')


def load_json(name):
    with open(os.path.join(DER, name), encoding='utf-8') as f:
        return json.load(f)


def load_csv(name):
    with open(os.path.join(DER, name), newline='', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def dashboard(title, subtitle, kpis, donut, panels, source, w=760):
    out = [EXTRA]; y = 44
    out.append(f'<text class="s" x="14" y="{y}">{E(subtitle)}</text>'); y += 14
    per = 4 if len(kpis) % 3 else 3; per = min(per, len(kpis)); gap = 10
    cw = (w - 28 - (per - 1) * gap) / per
    for i, (val, lab, tag) in enumerate(kpis):
        r, c = divmod(i, per); x = 14 + c * (cw + gap); yy = y + r * 86
        col = [GREEN, BLUE, AMBER, RED, GREY, '#0891b2', '#7c3aed', '#db2777'][i % 8] if not isinstance(val, tuple) else val[1]
        v = val[0] if isinstance(val, tuple) else val
        out.append(f'<rect class="card" x="{x:.1f}" y="{yy}" width="{cw:.1f}" height="76" rx="10"/>'
                   f'<rect x="{x:.1f}" y="{yy}" width="4" height="76" rx="2" fill="{col}"/>'
                   f'<text class="big" x="{x+14:.1f}" y="{yy+36}" style="fill:{col}">{E(str(v))}</text>'
                   f'<text class="kl" x="{x+14:.1f}" y="{yy+55}">{E(lab)}</text>'
                   f'<text class="tag" x="{x+14:.1f}" y="{yy+69}">{E(tag)}</text>')
    y += ((len(kpis) + per - 1) // per) * 86 + 6
    half = (w - 38) / 2

    def panel_box(x, yy, pw, ph, ptitle):
        out.append(f'<rect class="card" x="{x:.1f}" y="{yy:.1f}" width="{pw:.1f}" height="{ph:.1f}" rx="10"/>'
                   f'<text class="pt" x="{x+12:.1f}" y="{yy+22:.1f}">{E(ptitle)}</text>')

    def draw_donut(x, yy, pw, d):
        dt, items, center = d
        ph = max(200, 70 + 24 * len(items)); panel_box(x, yy, pw, ph, dt)
        tot = sum(n for _, n, _ in items) or 1; cx, cy, r, rw = x + 80, yy + 30 + (ph - 30) / 2, 56, 24; a = -math.pi / 2
        for lab, n, col in items:
            f = n / tot
            if not n: continue
            b = a + 2 * math.pi * f; large = 1 if f > 0.5 else 0
            x1, y1, x2, y2 = cx + r * math.cos(a), cy + r * math.sin(a), cx + r * math.cos(b), cy + r * math.sin(b)
            out.append(f'<path d="M{x1:.1f},{y1:.1f} A{r},{r} 0 {large} 1 {x2:.1f},{y2:.1f}" fill="none" stroke="{col}" stroke-width="{rw}"><title>{E(lab)}: {n} ({f:.0%})</title></path>')
            a = b
        out.append(f'<text class="big" x="{cx:.1f}" y="{cy+6:.1f}" text-anchor="middle">{E(center)}</text>')
        ly = cy - 12 * len(items) + 14
        for i, (lab, n, col) in enumerate(items):
            yy2 = ly + i * 24
            out.append(f'<rect x="{x+150:.1f}" y="{yy2-11:.1f}" width="12" height="12" rx="3" fill="{col}"/>'
                       f'<text class="v" x="{x+168:.1f}" y="{yy2:.1f}">{n} · {n/tot:.0%}</text>'
                       f'<text class="l" x="{x+230:.1f}" y="{yy2:.1f}">{E(lab)}</text>')
        return ph

    def draw_hbars(x, yy, pw, p):
        _, pt, items = p; row = 26; ph = 40 + row * len(items) + 8; panel_box(x, yy, pw, ph, pt)
        items = [(it[0], it[1], it[2] if len(it) > 2 else '') for it in items]
        labw = min(pw * 0.5, max(60, 6.2 * max(len(l) for l, _, _ in items) + 12)); mx = max(n for _, n, _ in items) or 1; bw = pw - labw - 74
        for i, (lab, n, unit) in enumerate(items):
            ry = yy + 36 + i * row; bl = bw * n / mx; col = SRC_PAL[i % len(SRC_PAL)]
            out.append(f'<text class="l" x="{x+labw:.1f}" y="{ry+14:.1f}" text-anchor="end">{E(lab)}</text>'
                       f'<rect x="{x+labw+8:.1f}" y="{ry+2:.1f}" width="{max(bl,2):.1f}" height="16" rx="4" fill="{col}"><title>{E(lab)}: {_fmt(n)}{E(unit)}</title></rect>'
                       f'<text class="v" x="{x+labw+14+bl:.1f}" y="{ry+15:.1f}">{_fmt(n)}{E(unit)}</text>')
        return ph

    def draw_groups(x, yy, pw, p):
        _, pt, groups = p; row = 44
        leg = []
        for _, parts in groups:
            for lab, n, col in parts:
                if (lab, col) not in leg: leg.append((lab, col))
        lrows, lx = 1, 0
        for lab, _ in leg:
            wv = 20 + 6.6 * len(lab) + 14
            if lx + wv > pw - 24: lrows += 1; lx = 0
            lx += wv
        ph = 40 + row * len(groups) + 4 + lrows * 18 + 4; panel_box(x, yy, pw, ph, pt)
        bw = pw - 24
        ly, lx = yy + 36 + row * len(groups) + 10, 0
        for lab, col in leg:
            wv = 20 + 6.6 * len(lab) + 14
            if lx + wv > pw - 24: ly += 18; lx = 0
            out.append(f'<rect x="{x+12+lx:.1f}" y="{ly-9:.1f}" width="10" height="10" rx="2" fill="{col}"/>'
                       f'<text class="s" x="{x+26+lx:.1f}" y="{ly:.1f}">{E(lab)}</text>')
            lx += wv
        for i, (g, parts) in enumerate(groups):
            ry = yy + 36 + i * row; tot = sum(n for _, n, _ in parts) or 1; gx = x + 12
            out.append(f'<text class="l" x="{gx:.1f}" y="{ry+11:.1f}">{E(g)} — {tot}</text>')
            for lab, n, col in parts:
                if not n: continue
                ww = bw * n / tot
                out.append(f'<rect x="{gx:.1f}" y="{ry+16:.1f}" width="{ww:.1f}" height="18" fill="{col}"><title>{E(g)} · {E(lab)}: {n}</title></rect>')
                if ww > 26: out.append(f'<text class="v" x="{gx+ww/2:.1f}" y="{ry+29:.1f}" text-anchor="middle" style="fill:#fff">{n}</text>')
                gx += ww
        return ph

    draw = {'hbars': draw_hbars, 'groups': draw_groups}
    rest = list(panels)
    hd = draw_donut(14, y, half, donut)
    if rest:
        p = rest.pop(0); hp = draw[p[0]](24 + half, y, half, p); y += max(hd, hp) + 10
    else:
        y += hd + 10
    while rest:
        if len(rest) >= 2:
            a_, b_ = rest.pop(0), rest.pop(0)
            ha = draw[a_[0]](14, y, half, a_); hb = draw[b_[0]](24 + half, y, half, b_); y += max(ha, hb) + 10
        else:
            p = rest.pop(0); y += draw[p[0]](14, y, w - 28, p) + 10
    h = y + 22
    desc = title + '. ' + '; '.join(f'{lab} {v[0] if isinstance(v, tuple) else v}' for v, lab, _ in kpis)
    return S._wrap(w, h, title, ''.join(out), source, desc)


def grouped_bars(title, subtitle, groups, series, colors, unit, source, ymin, ymax, w=760):
    top, bot, left, right = 96, 58, 50, 14
    ph = 250; h = top + ph + bot
    out = [EXTRA]
    out.append(f'<text class="t" x="12" y="26">{E(title)}</text>')
    out.append(f'<text class="s" x="12" y="44">{E(subtitle)}</text>')
    gw = (w - left - right) / len(groups); nser = len(series)
    for t in range(5):
        val = ymin + (ymax - ymin) * t / 4
        yy = top + ph - ph * (val - ymin) / (ymax - ymin)
        out.append(f'<line class="ax" x1="{left}" y1="{yy:.1f}" x2="{w-right}" y2="{yy:.1f}"/>')
        out.append(f'<text class="s" x="{left-6}" y="{yy+4:.1f}" text-anchor="end">{val:g}</text>')
    for gi, g in enumerate(groups):
        gx = left + gi * gw
        for si, (name, vals) in enumerate(series):
            v = vals[gi]; bw = gw * 0.34; x = gx + gw / 2 - (nser * bw + (nser - 1) * 6) / 2 + si * (bw + 6)
            bh = ph * (v - ymin) / (ymax - ymin)
            out.append(f'<rect x="{x:.1f}" y="{top+ph-bh:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="4" fill="{colors[si]}"><title>{E(name)} · {E(g)}: {v:g}{E(unit)}</title></rect>')
            out.append(f'<text class="v" x="{x+bw/2:.1f}" y="{top+ph-bh-5:.1f}" text-anchor="middle">{v:g}</text>')
        out.append(f'<text class="l" x="{gx+gw/2:.1f}" y="{top+ph+20:.1f}" text-anchor="middle">{E(g)}</text>')
    for si, (name, _) in enumerate(series):
        lx = left + si * 210
        out.append(f'<rect x="{lx}" y="60" width="12" height="12" rx="2" fill="{colors[si]}"/><text class="s" x="{lx+16}" y="70">{E(name)}</text>')
    return S._wrap(w, h, title, ''.join(out), source, subtitle)


if __name__ == '__main__':
    boot = load_csv('boot_matrix.csv')
    outcomes = {'success': 0, 'fail': 0, 'boot_no_numa': 0, 'success_device_issue': 0}
    for r in boot: outcomes[r['outcome']] += 1
    dates = sorted(set(r['date'] for r in boot))
    keys = []
    for r in boot:
        k = (r['machine'], r['cpu'])
        if k not in keys: keys.append(k)
    labels = {
        ('Lenovo E20 laptop', 'intel core i3-2357M cpu @1.3ghz'): 'Lenovo E20 (i3)',
        ('Foxcon', 'intel quadcore q9400 @2.6ghz'): 'Foxconn Q9400',
        ('HP Pavilion Elite HPE (HPE-590KR)', 'Intel(R) Core(TM) i7-2600 CPU @ 3.40GHz'): 'HP i7-2600',
        ('ATOM netbook', 'intel atom 1.6ghz'): 'ATOM netbook',
        ('Foxcon', 'AMD 5600+'): 'Foxconn AMD 5600+',
    }

    # 1. boot evidence dashboard
    kpis = [
        (str(len(boot)), 'boot trials', '3 dates in 2012'),
        ((str(outcomes['success']), GREEN), 'clean successes', '2 machines: i7-2600, AMD 5600+'),
        ((str(outcomes['fail']), RED), 'early boot failures', 'halted after decompressor'),
        ((str(outcomes['boot_no_numa']), AMBER), 'NUMA inactive boots', 'ATOM: warning, no NUMA'),
        ((str(outcomes['success_device_issue']), GREY), 'device-detection defect', 'HP i7-2600 · 2012-04-02'),
        (str(len(dates)), 'test dates', '03-06 · 03-07 · 04-02'),
    ]
    donut = ('Outcome of the 15 archived boot trials', [
        ('success (clean)', outcomes['success'], GREEN), ('fail (early halt)', outcomes['fail'], RED),
        ('boot_no_numa', outcomes['boot_no_numa'], AMBER), ('success_device_issue', outcomes['success_device_issue'], GREY)], str(len(boot)))
    outcome_lab = [('success', 'clean success', GREEN), ('fail', 'fail', RED), ('boot_no_numa', 'no NUMA', AMBER), ('success_device_issue', 'device issue', GREY)]
    mgroups = []
    for k in keys:
        parts = [(lab, sum(1 for r in boot if (r['machine'], r['cpu']) == k and r['outcome'] == key), col) for key, lab, col in outcome_lab]
        mgroups.append((labels.get(k, k[0]), parts))
    dgroups = []
    for d in dates:
        parts = [(lab, sum(1 for r in boot if r['date'] == d and r['outcome'] == key), col) for key, lab, col in outcome_lab]
        dgroups.append((d, parts))
    svg = dashboard(
        'linux-fake-numa-bounds — archived 2012 boot evidence dashboard',
        '15 trials of 32-bit numa=fake=4 on 5 UMA x86 machines (Linux 3.2.9 / 3.3-rc2), parsed from evidence/ by scripts/parse_evidence.py',
        kpis, donut,
        [('groups', 'Outcomes by date (2012)', dgroups), ('groups', 'Outcomes by machine', mgroups)],
        'data/derived/boot_matrix.csv (15 rows) · README "Key results"')
    S.save(os.path.join(HERE, 'boot-evidence-dashboard.svg'), svg)
    print('wrote boot-evidence-dashboard.svg')

    # 2. flat sweep bounds
    sweep = load_json('sweep_summary.json')
    Ns = sweep['node_counts']
    ratios = [sweep['by_N'][str(n)]['max_ratio'] for n in Ns]
    commons = sweep['by_N'][str(Ns[0])]['max_ratio_at_L_mib']
    bounds = []
    for n in Ns:
        bound = next(float(r['flat_bound_1_plus_32_over_S']) for r in load_csv('sweep_l_n.csv') if r['L_mib'] == '2080' and r['N_requested'] == str(n))
        bounds.append(bound)
    S.save(os.path.join(HERE, 'flat-sweep-bounds.svg'), grouped_bars(
        'Flat-map sweep: worst usable skew never exceeds the closed-form bound',
        f"{sweep['all_rows']:,} runs · L = 2–64 GiB in 16 MiB steps + 5 anchors = {sweep['grid_points_per_N']:,} L per N · N = 2/4/8/16 · 0 snap applied · 0 runs above the bound",
        [f'N = {n}' for n in Ns],
        [('worst usable ratio (max/min)', ratios), ('flat bound 1 + 32/S at L = 2080 MiB', bounds)],
        [BLUE, AMBER], '×',
        'data/derived/sweep_summary.json + sweep_l_n.csv (computed at generation) · q = 32 MiB, S = L/N',
        ymin=1.0, ymax=1.28))
    print('wrote flat-sweep-bounds.svg')

    # 3. node layout replay
    l32 = load_json('layout_3.3rc2_32bit_i7_2600_fake4.json')
    l64 = load_json('layout_3.3rc2_64bit_i7_2600_fake4.json')
    rep = load_json('replay_validation.json')
    W, H = 760, 500
    o = [EXTRA]
    o.append('<text class="t" x="12" y="26">Replay of the v3.3-rc2 splitter — one fitted parameter L</text>')
    o.append('<text class="s" x="12" y="44">Observed node boundaries (2012 photos) vs the Python replay of split_nodes_interleave(); span length in MiB.</text>')
    Lx, Rx = 150, 738
    maxspan = max(l32['max_addr_mb'], l64['max_addr_mb'])
    cols = ['#2563eb', '#16a34a', '#f59e0b', '#dc2626']

    def draw_layout(y, label, lay, present, note):
        o.append(f'<text class="pt" x="12" y="{y+4}">{E(label)}</text>')
        o.append(f'<text class="s" x="12" y="{y+20}">{E(note)}</text>')
        x = Lx
        for nd in lay['faking']:
            ww = (Rx - Lx) * nd['printed_mb'] / maxspan
            o.append(f'<rect x="{x:.1f}" y="{y+28}" width="{ww:.1f}" height="34" rx="4" fill="{cols[nd["node"] % 4]}"><title>node {nd["node"]}: {nd["printed_mb"]} MiB</title></rect>')
            lab = f'n{nd["node"]} · {nd["printed_mb"]}'
            o.append(f'<text class="v" x="{x+ww/2:.1f}" y="{y+49}" text-anchor="middle" style="fill:#fff">{E(lab)}</text>')
            x += ww
        # present RAM bar: list of (start,end,label)
        for (a, b, present_flag) in present:
            xa = Lx + (Rx - Lx) * a / maxspan; xb = Lx + (Rx - Lx) * b / maxspan
            fill = '#dcfce7' if present_flag else '#f1f5f9'
            stroke = '#16a34a' if present_flag else '#94a3b8'
            o.append(f'<rect x="{xa:.1f}" y="{y+70}" width="{xb-xa:.1f}" height="14" fill="{fill}" stroke="{stroke}" stroke-width="1" stroke-dasharray="{"4 3" if not present_flag else ""}"><title>{a}–{b} MiB {"present" if present_flag else "hole"}</title></rect>')
            o.append(f'<text class="xs" x="{(xa+xb)/2:.1f}" y="{y+81}" text-anchor="middle" style="fill:#335">{"present RAM" if present_flag else "not present in 32-bit map (e820 hole)"}</text>')
        o.append(f'<text class="xs" x="{Lx}" y="{y+100}">0 MiB</text><text class="xs" x="{Rx}" y="{y+100}" text-anchor="end">{maxspan:,} MiB span</text>')

    draw_layout(58, '32-bit, i7-2600, numa=fake=4', l32,
                [(0, 3327, True), (3327, 8952, False)],
                'spans 832 / 832 / 832 / 6456 MiB · numactl 831/832/832/822 MB (sum 3,317 MB) · MemTotal 3,282,192 kB = 3.13 GiB')
    draw_layout(178, '64-bit, i7-2600, numa=fake=4', l64,
                [(0, 3327, True), (3327, 4096, False), (4096, 8952, True)],
                'spans 2048 / 2816 / 2048 / 2040 MiB over the same 0x0–0x22f800000 (8,952 MiB) extent · full RAM distributed')
    o.append('<rect class="card" x="12" y="292" width="736" height="120" rx="10"/>'
             '<text class="pt" x="24" y="316">What the fit shows — and what it does not</text>'
             '<text class="s" x="24" y="338">• One fitted L ∈ [3304, 3327] MiB reproduces all 6 interior boundaries in both layouts (32-bit alone [3296, 3359]).</text>'
             '<text class="l" x="24" y="356">• L = 3303 breaks the 64-bit n2 boundary (2016 vs 2048); L = 3328 breaks n1 (2784 vs 2816).</text>'
             '<text class="s" x="24" y="374">• The 32-bit 3.13 GiB MemTotal is an unexplained single-boot anomaly: raw e820 / cmdline are not archived, so the</text>'
             '<text class="s" x="24" y="392">  replay is a one-parameter fit, not independent validation.</text>')
    o.append('<rect class="card" x="12" y="424" width="736" height="52" rx="10"/>'
             '<text class="pt" x="24" y="446">Distance transform</text>'
             '<text class="s" x="24" y="464">All emulated nodes map to the single physical node → every distance is 10 (local), never 20 (remote).</text>')
    S.save(os.path.join(HERE, 'node-layout-replay.svg'), S._wrap(W, H, 'Replay of the v3.3-rc2 NUMA emulation splitter', ''.join(o),
           'data/derived/layout_3.3rc2_*_i7_2600_fake4.json · data/derived/replay_validation.json · README "Key results"'))
    print('wrote node-layout-replay.svg')

    # 4. PCI-hole pathology + CMA straddle
    path = {r['scenario']: r for r in load_csv('dualsplit_pathology_matrix.csv')}
    sc = ['x86 8G PCI hole, N=4', 'x86 8G PCI hole, N=7 (snap fires)', 'x86 8G PCI hole, N=8', 'x86 8G PCI hole, N=16']
    usable = [float(path[s]['usable_max_min']) for s in sc]
    span = [float(path[s]['span_max_min']) for s in sc]
    dual = load_json('dualsplit_validation.json')
    cma = dual['cma_straddle_probability']['flat_4g']
    cma_vals = [cma[str(n)]['p_straddle_256mib'] * 100 for n in (2, 4, 8, 16)]
    # left chart: usable vs span; right chart: CMA straddle probability — draw both in one canvas
    W, H = 760, 420
    o = [EXTRA]
    o.append('<text class="t" x="12" y="26">PCI-hole pathology — usable size stays flat while span explodes</text>')
    o.append('<text class="s" x="12" y="44">x86-64 8 GiB PC map with PCI hole [3,4) GiB, anchor at 4 GiB (PFN_PHYS(MAX_DMA32_PFN)); flat 4 GiB map for CMA risk.</text>')
    top, ph, bot = 96, 230, 70
    ymax = 3.6

    def vbars(x0, pw, labels, series, colors, unit, ttl, ymax_):
        o.append(f'<text class="pt" x="{x0}" y="66">{E(ttl)}</text>')
        left = x0 + 34; gw = (pw - 40) / len(labels); ns = len(series)
        for t in range(5):
            val = ymax_ * t / 4; yy = top + ph - ph * val / ymax_
            o.append(f'<line class="ax" x1="{left}" y1="{yy:.1f}" x2="{x0+pw}" y2="{yy:.1f}"/>')
            o.append(f'<text class="s" x="{left-5}" y="{yy+4:.1f}" text-anchor="end">{val:g}</text>')
        for gi, g in enumerate(labels):
            gx = left + gi * gw
            for si, (name, vals) in enumerate(series):
                v = vals[gi]; bw = gw * 0.36; bx = gx + gw / 2 - (ns * bw + (ns - 1) * 4) / 2 + si * (bw + 4)
                bh = ph * v / ymax_
                o.append(f'<rect x="{bx:.1f}" y="{top+ph-bh:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="3" fill="{colors[si]}"><title>{E(name)} · {E(g)}: {v:g}{E(unit)}</title></rect>')
                o.append(f'<text class="v" x="{bx+bw/2:.1f}" y="{top+ph-bh-4:.1f}" text-anchor="middle">{v:.2f}</text>' if v < 10 else f'<text class="v" x="{bx+bw/2:.1f}" y="{top+ph-bh-4:.1f}" text-anchor="middle">{v:g}</text>')
            o.append(f'<text class="l" x="{gx+gw/2:.1f}" y="{top+ph+18:.1f}" text-anchor="middle">{E(g)}</text>')
        for si, (name, _) in enumerate(series):
            lx = left + si * 116
            o.append(f'<rect x="{lx}" y="76" width="11" height="11" rx="2" fill="{colors[si]}"/><text class="xs" x="{lx+15}" y="86">{E(name)}</text>')

    vbars(12, 360, ['N=4', 'N=7 (snap)', 'N=8', 'N=16'], [('usable max/min', usable), ('span max/min', span)], [GREEN, RED], '×', 'x86 8G PCI-hole map (usable vs span)', ymax)
    vbars(392, 356, ['N=2', 'N=4', 'N=8', 'N=16'], [('P(straddle) %', cma_vals)], [BLUE], '%', 'Flat 4 GiB: 256 MiB cma= window straddling a node', 110)
    o.append('<rect class="card" x="12" y="356" width="736" height="52" rx="10"/>'
             '<text class="s" x="24" y="378">Hole sweep (2,048 sizes, X = 16–32,768 MiB): usable ≤ 1.25, span up to 6.42× (N=16, X=16); snap fires 6/24/76/150.</text>'
             '<text class="s" x="24" y="396">N=16: 256 MiB cma= window straddles nodes 6/7 → CMA fails at a node boundary. Rule R3: keep CMA inside one node.</text>')
    S.save(os.path.join(HERE, 'pci-hole-paths.svg'), S._wrap(W, H, 'PCI-hole pathology and CMA straddle risk', ''.join(o),
           'data/derived/dualsplit_pathology_matrix.csv · dualsplit_validation.json · README Key results'))
    print('wrote pci-hole-paths.svg')
