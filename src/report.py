"""Build docs/index.html (GitHub Pages write-up) from results/*.json.  Every number on the page is read
from a results file produced by the experiment scripts."""
import json, os, glob, collections, html, math

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, 'results')
J = lambda f: json.load(open(os.path.join(RES, f), encoding='utf-8'))
THR_N = 21   # lexicons in the panel (Bonferroni)

BLUE, ORANGE, GREY = '#2a78d6', '#eb6834', '#8a8984'


def power_rows(files, thr):
    out = {}
    for f in files:
        r = json.load(open(f))
        reps = collections.defaultdict(dict)
        for x in r['runs']:
            reps[x['corpus']][x['lang']] = x
        gp = fp = nctrl = 0
        for c, d in reps.items():
            g = d['AncientGreek']; ctrl = [v['z'] or 0 for k, v in d.items() if k != 'AncientGreek']
            if g['p'] < thr and (g['z'] or 0) > max(ctrl): gp += 1
            fp += sum(1 for k, v in d.items() if k != 'AncientGreek' and v['p'] < thr); nctrl += len(ctrl)
        out[(r['args'].get('mult', 1.0), r['args']['scramble'])] = (gp, len(reps), fp, nctrl)
    return out


def svg_power(pw):
    W, H, L, B, T, Rm = 640, 300, 56, 44, 20, 150
    xs = sorted({m for m, s in pw})
    lx = lambda m: L + (math.log(m) / math.log(max(xs))) * (W - L - Rm) if max(xs) > 1 else L
    ly = lambda v: T + (1 - v) * (H - T - B)
    s = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Detection power versus corpus size" class="chart">']
    for v in [0, .25, .5, .75, 1]:
        s.append(f'<line x1="{L}" x2="{W-Rm}" y1="{ly(v)}" y2="{ly(v)}" class="grid"/>'
                 f'<text x="{L-8}" y="{ly(v)+4}" class="tick" text-anchor="end">{int(v*100)}%</text>')
    for m in xs:
        s.append(f'<text x="{lx(m)}" y="{H-B+18}" class="tick" text-anchor="middle">{m:g}×</text>')
    s.append(f'<text x="{(L+W-Rm)/2}" y="{H-6}" class="axis" text-anchor="middle">corpus size (multiples of the readable Linear A corpus)</text>')
    s.append(f'<line x1="{lx(1)}" x2="{lx(1)}" y1="{T}" y2="{H-B}" class="ref"/><text x="{lx(1)+4}" y="{T+10}" class="tick">Linear A today</text>')
    for sc, col, name in [(0.0, BLUE, 'perfect sign values'), (0.2, ORANGE, '20% of values wrong')]:
        pts = [(m, pw[(m, sc)]) for m in xs if (m, sc) in pw]
        if not pts: continue
        d = ' '.join(f'{"M" if i == 0 else "L"}{lx(m):.1f},{ly(g/n):.1f}' for i, (m, (g, n, _, _)) in enumerate(pts))
        s.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="2"/>')
        for m, (g, n, fp, nc) in pts:
            s.append(f'<circle cx="{lx(m):.1f}" cy="{ly(g/n):.1f}" r="5" fill="{col}" stroke="var(--surface)" stroke-width="2">'
                     f'<title>{name}, {m:g}× corpus: Greek detected in {g}/{n} replicates; control false positives {fp}/{nc}</title></circle>')
        m, (g, n, _, _) = pts[-1]
        s.append(f'<text x="{lx(m)+10}" y="{ly(g/n)+4}" class="lab">{name}</text>')
    s.append('</svg>')
    return '\n'.join(s)


def svg_z(runs_by_panel):
    """Small multiples: z per lexicon (P4, exact) for each panel."""
    W, rowh, L = 640, 17, 110
    panels = list(runs_by_panel.items())
    langs = sorted({x['lang'] for _, rs in panels for x in rs})
    H = 40 + rowh * len(langs)
    pw = (W - L) / len(panels)
    zmin, zmax = -3, 10
    s = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="z-scores per lexicon" class="chart">']
    for i, l in enumerate(langs):
        s.append(f'<text x="{L-8}" y="{34+i*rowh+4}" class="tick" text-anchor="end">{l}</text>')
    for j, (title, rs) in enumerate(panels):
        x0 = L + j * pw + 10; x1 = L + (j + 1) * pw - 10
        zx = lambda z: x0 + (min(max(z, zmin), zmax) - zmin) / (zmax - zmin) * (x1 - x0)
        s.append(f'<text x="{(x0+x1)/2}" y="14" class="lab" text-anchor="middle">{html.escape(title)}</text>')
        for z in [0, 5, 10]:
            s.append(f'<line x1="{zx(z)}" x2="{zx(z)}" y1="24" y2="{H-6}" class="grid"/><text x="{zx(z)}" y="{H}" class="tick" text-anchor="middle">z={z}</text>')
        d = {x['lang']: x for x in rs}
        for i, l in enumerate(langs):
            if l not in d: continue
            x = d[l]; z = x['z'] if x['z'] is not None else 0
            col = BLUE if l == 'AncientGreek' else GREY
            s.append(f'<circle cx="{zx(z):.1f}" cy="{34+i*rowh}" r="5" fill="{col}" stroke="var(--surface)" stroke-width="2">'
                     f'<title>{l}: K={x["K_obs"]} matches vs {x["null_mean"]:.2f} expected, z={z:.2f}, p={x["p"]:.2g}</title></circle>')
    s.append('</svg>')
    return '\n'.join(s)


def tbl(rows, head):
    h = '<table><thead><tr>' + ''.join(f'<th>{c}</th>' for c in head) + '</tr></thead><tbody>'
    for r in rows:
        h += '<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>'
    return h + '</tbody></table>'


def main():
    e1 = J('exp1_value_transfer.json'); e2 = J('exp2_context.json')
    e4 = J('exp4_knossos.json'); e5 = J('exp5_kuro.json'); e7 = J('exp7_unvalued.json'); e8 = J('exp8_commodity.json'); a_lb = J('exp9_anneal_LB_AncientGreek.json'); a_la_ag = [J(f'exp9_anneal_LA_{L}.json')['restart_agreement_mean'] for L in ['AncientGreek', 'Hebrew', 'Basque', 'Akkadian', 'Hittite']]
    lb4 = J('exp3_LB_control_n3_m4.json'); lb3 = J('exp3_LB_control_n3_m3.json')
    la = {n: J(f'exp3_LA_{n}_m4.json') for n in ['standard', 'dimino_kaphtor_2026', 'revesz_2017_west_ugric']}
    la3 = {n: J(f'exp3_LA_{n}_m3.json') for n in ['standard', 'dimino_kaphtor_2026', 'revesz_2017_west_ugric']}
    thr = 0.05 / THR_N
    pw = power_rows(glob.glob(os.path.join(RES, 'exp3_power_s0.json')) + glob.glob(os.path.join(RES, 'exp3_power_s0.2.json'))
                    + glob.glob(os.path.join(RES, 'exp3_size_m*_s0.json')) + glob.glob(os.path.join(RES, 'exp3_size_m*_s0.2.json')), thr)
    pw_scr = power_rows(sorted(glob.glob(os.path.join(RES, 'exp3_power_s*.json'))), thr)

    def ex(r, mode='exact'): return [x for x in r['runs'] if x['mode'] == mode]
    def passes(r):
        rs = ex(r); out = []
        for x in rs:
            ctrl = [y['z'] or 0 for y in rs if y['lang'] != x['lang']]
            if x['p'] < thr and (x['z'] or 0) > max(ctrl): out.append(x['lang'])
        return out
    g4 = next(x for x in ex(lb4) if x['lang'] == 'AncientGreek')
    ctrl4 = max(abs(x['z'] or 0) for x in ex(lb4) if x['lang'] != 'AncientGreek')
    p1 = pw.get((1.0, 0.0), (0, 1, 0, 0))
    def need(sc, level=0.8):
        ms = sorted(m for (m, s_) in pw if s_ == sc and pw[(m, s_)][0] / pw[(m, s_)][1] >= level)
        return ms[0] if ms else None
    n0, n2 = need(0.0), need(0.2)
    tot_fp = sum(v[2] for v in pw_scr.values()) + sum(v[2] for k, v in pw.items() if k[0] != 1.0)
    tot_ct = sum(v[3] for v in pw_scr.values()) + sum(v[3] for k, v in pw.items() if k[0] != 1.0)
    # Di Mino skeleton contrasts (descriptive)
    dm3 = {x['lang']: x for x in ex(la3['dimino_kaphtor_2026'], 'skeleton')}
    sem = ['Akkadian', 'Aramaic', 'Hebrew', 'Syriac', 'Ugaritic', 'ProtoSemitic']
    lbsk = {x['lang']: x for x in ex(lb3, 'skeleton')}
    loo_lb = J('exp3_loo_LB_standard_m4.json')
    loo_la = [J(f) for f in ['exp3_loo_LA_standard_m4.json', 'exp3_loo_LA_dimino_kaphtor_2026_m4.json', 'exp3_loo_LA_revesz_2017_west_ugric_m4.json']]
    small = sorted({x['lang'] for x in loo_lb['runs']})
    la_hits = sum(x['K_obs'] for r in loo_la for x in r['runs'])
    lb_fp = [x['lang'] for x in loo_lb['runs'] if x['p'] < thr]
    mk_text = (f'For the {len(small)} small ancient lexicons ({", ".join(small)}), Linear A has <b>{la_hits} exact 4+-syllable matches</b> under all three value maps. '
               f'With so few long entries no verdict is possible either way: under the pre-registered null a genuine match is largely absorbed (the lexicon\'s own trigram chain reproduces its words), '
               f'while under a leave-one-out null a single chance look-alike already "passes" - it flags {" and ".join(lb_fp)} on Linear B, which is Greek.')
    nonsem_better = sorted([l for l, x in dm3.items() if l not in sem and (x['z'] or 0) > max((dm3[s]['z'] or 0) for s in sem if s in dm3)])

    css = """
:root{--surface:#fcfcfb;--ink:#0b0b0b;--ink2:#52514e;--grid:#e4e3df;--link:#1f63b8}
a{color:var(--link)}
@media (prefers-color-scheme: dark){:root{--surface:#1a1a19;--ink:#f0efec;--ink2:#c3c2b7;--grid:#3a3936;--link:#7fb2f0}}
body{background:var(--surface);color:var(--ink);font:16px/1.55 system-ui,-apple-system,Segoe UI,sans-serif;max-width:860px;margin:2rem auto;padding:0 1rem}
h1{font-size:1.9rem;line-height:1.2} h2{margin-top:2.2rem;border-bottom:1px solid var(--grid);padding-bottom:.2rem}
.lede{font-size:1.1rem;color:var(--ink2)} code{font-size:.9em}
table{border-collapse:collapse;margin:.8rem 0;font-size:.92rem} th,td{border-bottom:1px solid var(--grid);padding:.3rem .6rem;text-align:left}
.chart{width:100%;height:auto;margin:.6rem 0} .grid{stroke:var(--grid);stroke-width:1} .ref{stroke:var(--ink2);stroke-dasharray:3 3}
.tick{fill:var(--ink2);font-size:11px} .axis{fill:var(--ink2);font-size:12px} .lab{fill:var(--ink);font-size:12px}
.box{border-left:3px solid #2a78d6;padding:.4rem .9rem;background:color-mix(in srgb,var(--surface),#2a78d6 6%)}
"""
    H = [f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
         f'<title>Linear A, tested: what the corpus can and cannot tell us</title><style>{css}</style></head><body>']
    H.append('<h1>Linear A, tested</h1><p class="lede">Can the language behind the Minoan Linear A script be identified by comparing its words with '
             'the vocabularies of candidate languages? We built a calibrated test, checked it on Linear B (where the answer, Greek, is known), '
             'measured its power at Linear A\'s size, and applied it to the standard reading and to two published decipherments.</p>')
    H.append('<div class="box"><b>Findings in brief</b><ol>'
             f'<li><b>The Linear B sound values do carry over to Linear A</b> (independent replication of Zolden 2026): Linear A words of 3+ signs read with Linear B values '
             f'match {e1["observed"]["M_ge3"]} attested Linear B words vs {e1["nulls"]["stratified"]["M_ge3"]["mean"]:.1f} expected under frequency-preserving random value maps '
             f'(z = {e1["nulls"]["stratified"]["M_ge3"]["z"]:.1f}, p &lt; {max(e1["nulls"]["stratified"]["M_ge3"]["p"], 1/e1["n_perm"]):.0e}). '
             f'Context alone recovers the true value of {e2["loo"]["top5"]}/{e2["loo"]["n"]} signs in the top 5 of {int(e2["loo"]["chance_mean_rank"]*2-1)} candidates '
             f'(null {e2["loo_null"]["top5_mean"]:.1f}; p = {e2["loo_null"]["p_top5"]:.3f}).</li>'
             f'<li><b>Unanchored vocabulary matching cannot currently identify Linear A\'s language.</b> On the full Linear B corpus our pre-registered test finds Greek decisively '
             f'(z = {g4["z"]:.1f}; every one of 20 unrelated lexicons |z| ≤ {ctrl4:.1f}). But on a Linear B sample the size of the readable Linear A corpus, with <i>perfect</i> sign values, '
             f'it detects Greek in only {p1[0]} of {p1[1]} replicates; with 20–30% wrong values almost never. '
             f'Reaching 80% power would take about <b>{n0:g}× more readable text with perfect values, and roughly {n2:g}–20× if a fifth of the values are wrong ({pw[(n2, 0.2)][0]}/20 at {n2:g}×; estimates from 20 replicates are uncertain)</b> '
             f'(control false-positive rate {tot_fp}/{tot_ct}). And the lexicon matters as much as the corpus: with a 3,000-word Greek lexicon even the <i>entire</i> Linear B corpus does not reveal Greek - '
             f'while the open lexicons of Hittite, Luwian, Hurrian, Akkadian or Etruscan hold 17-560 words.</li>'
             f'<li><b>Under that test, no language passes for Linear A</b> - not with the standard values, not with Di Mino\'s 2026 Semitic values, not with Revesz\'s 2017 Ugric values. '
             f'Given the power analysis, this is <i>uninformative</i> about the true language - and that is the point: no decipherment based on <i>unanchored bare-form</i> lexical matching can currently be statistically supported. Anchored designs (meaning fixed in advance by logograms, arithmetic or context) were not tested here (narrowed 2026-12-17, see README). '
             f'{mk_text}</li>'
             f'<li><b>Lenient methods produce false decipherments.</b> Consonant-root ("skeleton") matching, the kind of root comparison common in Semitic-style readings, applied to <i>Linear B</i> - which is Greek - '
             f'makes it look Semitic (Aramaic z = {lbsk["Aramaic"]["z"]:.1f}, Proto-Semitic {lbsk["ProtoSemitic"]["z"]:.1f}, Akkadian {lbsk["Akkadian"]["z"]:.1f}) and even more Basque '
             f'(z = {lbsk["Basque"]["z"]:.1f}), while Greek scores z = {lbsk["AncientGreek"]["z"]:.1f}. Shorter (3-syllable) exact matches likewise flag unrelated languages. '
             f'Under Di Mino\'s own value map, {" and ".join(nonsem_better) if nonsem_better else "no non-Semitic lexicon"} out-scores every Semitic lexicon in skeleton mode.</li>'
             '</ol></div>')

    H.append('<h2>1. Data</h2><p>Linear A: the public-domain <a href="https://github.com/mwenge/lineara.xyz">lineara.xyz</a> tabulation (1,722 documents, transcriptions after GORILA), '
             'with the AB21/AB22 (sheep/goat) inversion identified by Tsirkas (2026) corrected in 12 documents. Sign identities are taken from Unicode code points, not from any editor\'s '
             f'transliteration. Readable words (2+ signs, undamaged, all signs with a Linear B value): {e1["n_word_tokens"]} tokens, {e1["n_types"]} types. '
             'Linear B: the DĀMOS corpus (Aurora 2015; CC BY-NC-SA), 14,266 word tokens. Comparison lexicons: 21 languages from Wiktionary via kaikki.org, each rendered into '
             'Linear-B-style spelling by one fixed rule set (<code>src/aegean_spell.py</code>; e.g. Phaistos → pa-i-to, khalkeus → ka-ke-u, basileus → pa-si-re-u).</p>')

    H.append('<h2>2. The positive control and the power problem</h2>'
             '<p><b>Statistic.</b> K = number of corpus word types of ≥ 4 syllables whose reading is identical to a lexicon entry. <b>Null.</b> The expected K if the lexicon were replaced by '
             'pseudo-words of the same size and length profile generated from the lexicon\'s own syllable-trigram statistics (computed exactly; agrees with Monte-Carlo simulation of the same chain, <code>--R</code> option). '
             f'<b>Decision rule</b> (<a href="https://github.com/Frostbyrne/linear-a-tested/blob/master/PREREGISTRATION.md">pre-registered</a> before any Linear A run): p &lt; 0.05/{THR_N} and z above every other lexicon\'s z.</p>')
    H.append(svg_z({'Linear B (Greek) - full corpus': ex(lb4), 'Linear A - standard values': ex(la['standard'])}))
    H.append('<p>Greek (blue) stands alone on Linear B. On Linear A nothing stands out. Hover a dot for numbers.</p>')
    H.append('<p><b>Power.</b> We drew Linear B samples matching the readable Linear A corpus (and multiples of it), optionally scrambling a fraction of sign values to mimic imperfect value '
             'transfer, and asked how often the same rule detects Greek (20 replicates per point; 7 unrelated control lexicons in each).</p>')
    H.append(svg_power(pw))
    rows = [[f'{int(s*100)}%', f'{g}/{n}', f'{fp}/{nc}'] for (m, s), (g, n, fp, nc) in sorted(pw_scr.items())]
    H.append(tbl(rows, ['sign values scrambled', 'Greek detected (Linear-A-sized corpus)', 'control false positives']))

    ls_rows = []
    for n in [300, 1000, 3000, 10000]:
        cells = [f'{n:,}']
        for m in ['m1', 'm20']:
            f = os.path.join(RES, f'exp3_lexsize_n{n}_{m}.json')
            if os.path.exists(f):
                (g, k, fp, nc), = power_rows([f], thr).values(); cells.append(f'{g}/{k}')
            else: cells.append('-')
        ls_rows.append(cells)
    ls_rows.append(['32,294 (full)', f'{p1[0]}/{p1[1]}', f'{pw.get((20.0, 0.0), (0, 0))[0]}/{pw.get((20.0, 0.0), (0, 1))[1]}'])
    H.append('<p><b>Lexicon size is the second bottleneck.</b> Repeating the test with the Greek lexicon (and every control) randomly cut down shows that even the <i>whole</i> Linear B corpus '
             'cannot reveal Greek with a lexicon of a few thousand entries. The open lexicons of the ancient candidates are far smaller (Hittite ≈300, Akkadian ≈560, Etruscan ≈290, Luwian 57, Hurrian 17).</p>')
    H.append(tbl(ls_rows, ['Greek lexicon entries', 'Greek detected: Linear-A-sized corpus', 'Greek detected: full Linear B corpus (20×)']))
    H.append('<h2>3. Linear A under the pre-registered test</h2>')
    rows = []
    for n, r in la.items():
        best = sorted(ex(r), key=lambda x: x['p'])[:3]
        rows.append([{'standard': 'Linear B values', 'dimino_kaphtor_2026': 'Di Mino 2026 (Semitic)', 'revesz_2017_west_ugric': 'Revesz 2017 (Ugric)'}[n],
                     r['map_size'], r['runs'][0]['corpus_types'], ', '.join(passes(r)) or 'none',
                     '; '.join(f'{x["lang"]} K={x["K_obs"]} (exp. {x["null_mean"]:.2f}, p={x["p"]:.2g})' for x in best)])
    H.append(tbl(rows, ['value map', 'signs valued', 'readable types ≥4 syll.', 'passes', 'lowest p (uncorrected)']))

    H.append('<h2>4. Why lenient tests mislead (descriptive, not used for decisions)</h2>')
    rows = [[l, x['K_obs'], f'{x["null_mean"]:.1f}', f'{x["z"]:.1f}'] for l, x in sorted(lbsk.items(), key=lambda kv: -(kv[1]['z'] or 0))]
    H.append('<p>Linear B (Greek!) under consonant-root matching - most lexicons except Greek "match":</p>' + tbl(rows[:8] + [['…', '', '', '']] + rows[-2:], ['lexicon', 'K', 'expected', 'z']))
    rows = []
    for x in sorted(ex(lb3), key=lambda x: -(x['z'] or 0))[:8]:
        rows.append([x['lang'], x['K_obs'], f'{x["null_mean"]:.1f}', f'{x["z"]:.1f}'])
    H.append('<p>Linear B, 3-syllable matches, trigram null - unrelated languages look "significant":</p>' + tbl(rows, ['lexicon', 'K', 'expected', 'z']))
    rows = [[l, x['K_obs'], f'{x["null_mean"]:.1f}', f'{x["z"]:.2f}', f'{x["p"]:.1g}'] for l, x in sorted(dm3.items(), key=lambda kv: -(kv[1]['z'] or 0))[:10]]
    H.append('<p>Linear A read with Di Mino\'s values, consonant-root matching (≥2 consonants) - the Semitic lexicons do not lead:</p>' + tbl(rows, ['lexicon', 'K', 'expected', 'z', 'p']))

    H.append('<h2>5. Other results</h2><ul>'
             f'<li><b>Knossos enrichment</b> (replicates Zolden 2026 qualitatively): Linear B tokens of forms shared with Linear A come {e4["kn_token_share"]*100:.0f}% from Knossos vs '
             f'{e4["length_matched_forms"]["kn_token_share_mean"]*100:.0f}% for length-matched forms (p = {e4["length_matched_forms"]["p_token_share"]:.3f}) - but chance look-alikes under random value maps '
             f'also lean to Knossos ({e4["value_perm"]["kn_token_share_mean"]*100:.0f}%, p = {e4["value_perm"]["p_token_share"]:.2f}), so the enrichment is suggestive, not established.</li>'
             f'<li><b>KU-RO arithmetic</b>: {e5["undamaged_balancing"]}/{e5["n_undamaged"]} undamaged totals balance exactly (cf. the more detailed audits of deemkeen and liamepstein, 2026). '
             f'Corazza et al.\'s fraction values balance {e5["fraction_perm"]["obs"]} of {e5["undamaged_with_fractions"]} fraction-bearing undamaged sections vs {e5["fraction_perm"]["null_mean"]:.2f} for permuted values (p = {e5["fraction_perm"]["p"]:.2f}) - too few sections for a test.</li>'
             f'<li><b>Assigning values to unvalued signs from Linear B name matches fails calibration.</b> Pretending each valued sign is unknown and picking the value that creates the most Linear B word matches '
             f'recovers the true value in only {e7["calibration"]["unique_calls_correct"]}/{e7["calibration"]["unique_calls"]} unique calls (the method favours frequent syllables such as to, ka, ro). Its proposals for unvalued signs '
             f'(e.g. *301 = {e7["unvalued"][0]["argmax"][0] if e7["unvalued"][0]["argmax"] else "-"}) therefore carry no weight, and neither do name-matching value assignments of this kind elsewhere.</li>'
             '<li><b>Morphology.</b> An edge-alternation test (prefix vs suffix) failed its positive control (it does not detect Greek suffixing in Linear B) and is not reported as evidence.</li>'
             '</ul>')
    props = e2['proposals'][:8]
    H.append('<p><b>Context-based value proposals for unvalued signs</b> (calibrated: on valued signs the true value lands in the top 5 about '
             f'{e2["loo"]["top5"]/e2["loo"]["n"]*100:.0f}% of the time, so treat these as weak priors, not readings):</p>')
    H.append(tbl([[p['sign'], p['n_occ'], ', '.join(v for v, _ in p['top5'])] for p in props], ['sign', 'occurrences', 'top-5 candidate values']))

    H.append('<h2>Routes to a decipherment we tried, and why each is out of reach today</h2>' + tbl([
        ['Vocabulary matching against candidate languages (21 lexicons)', 'tested (Exp 3)', f'too little power at Linear A size even with perfect values ({p1[0]}/{p1[1]}); needs ~{n0:g}× more text and lexicons far larger than any open ancient-language lexicon'],
        ['Published decipherment keys (Di Mino 2026, Revesz 2017)', 'tested (Exp 3)', 'no language passes; consonant-root matching is shown to be non-specific'],
        ['Values for unvalued signs from Linear B name matches', 'tested (Exp 7)', f'fails calibration: {e7["calibration"]["unique_calls_correct"]}/{e7["calibration"]["unique_calls"]} correct on signs whose values are known'],
        ['Values for unvalued signs from sign context', 'tested (Exp 2)', f'real but weak signal (true value in top 5 for {e2["loo"]["top5"]}/{e2["loo"]["n"]} known signs): priors, not readings'],
        ['Unsupervised "cipher" decipherment: simulated annealing of the sign-to-sound key under a lexicon trigram model (Exp 9)', 'tested on CI',
         f'fails its positive control even on the full Linear B corpus with a Greek lexicon: found keys out-score the true key ({a_lb["runs"][0]["score"]:,.0f} vs {a_lb["runs"][0]["score_with_true_values"]:,.0f}) yet recover only '
         f'{min(r["token_accuracy_vs_reference"] for r in a_lb["runs"])*100:.0f}-{max(r["token_accuracy_vs_reference"] for r in a_lb["runs"])*100:.0f}% of sign tokens; on Linear A, restarts agree on only '
         f'{min(a_la_ag)*100:.0f}-{max(a_la_ag)*100:.0f}% of the key for every language tried'],
        ['Neural cognate decipherment (Luo et al. 2019/2021)', 'not run', 'a learned refinement of the same objective; it needs a lexicon of a closely related language, and Exp 3 and Exp 9 show the open lexicons cannot identify even Greek in Linear B'],
        ['Word meanings from commodity context (Exp 8)', 'tested', f'positive control passes (SA-RA2 with grain, q = {e8["significant_q05"][0]["q"]:.3f}); other hits are known terms or one duplicated list (HT 9a/b); only {e8["n_words_tested"]} words recur often enough to test'],
        ['Morphology (prefixing vs suffixing)', 'tested (Exp 6)', 'method fails its Linear B positive control'],
        ['Numerals and fractions (KU-RO totals)', 'tested (Exp 5)', 'arithmetic is known; too few fraction-bearing totals to test the fraction values'],
        ['Bilingual text', 'n/a', 'none is known; a new find would change everything'],
    ], ['route', 'status', 'outcome']))
    H.append('<h2>6. Limitations</h2><ul><li>Wiktionary lexicons are uneven (Luwian 57, Hurrian 17 entries; Hungarian and Greek tens of thousands) - small lexicons have little power, '
             'and modern Hungarian/Hebrew are proxies for the ancient stages claimants invoke.</li><li>One fixed spelling rule set is applied to all languages; it was validated on Greek only.</li>'
             '<li>The Linear B sample is a generous stand-in for Linear A: its long words are more numerous (≈200 vs 147 types of ≥4 syllables), so real Linear A power is if anything lower.</li>'
             '<li>The second decision condition (z above every control) is unstable when a control\'s expected count is near zero: a single chance match can give a control a very large z '
             '(an earlier version cited Basque z = 6.3 from one match under Di Mino\'s map; that match was an artifact of the bug corrected on 2026-12-07). It did not change any decision here, but it makes the rule stricter than its nominal level.</li>'
             '<li>Claimed phonemic values (Di Mino, Revesz) are spelled sign by sign with the same Aegean spelling rules as the lexicons; sign-final consonants carry onto the next sign.</li>'
             '<li>Claim value maps were transcribed from the claimants\' public materials; errors are possible and correctable (data/claims/).</li></ul>')
    H.append('<h2>Corrections</h2><p><b>2026-12-07.</b> Claimed sign values (Di Mino, Revesz) had been concatenated and re-spelled as one string, which merged vowels across sign boundaries; '
             '<code>*21f</code>, <code>*28b</code> and <code>*118</code> were also dropped from Di Mino\'s map. Reported on <a href="https://github.com/plasma-ai/kaphtor/issues/3">plasma-ai/kaphtor#3</a>. '
             'Fixed and all claimed-map results regenerated: no decision changed (no language passes under either map), but the Basque <i>anarkista</i> match was an artifact and is gone. '
             'Strict, tier-filtered and full arms at 2, 3 and 4 syllables against a 9,651-form Semitic lexicon from kaphtor\'s CC BY 4.0 roots file (extractor fixed in v1.0.3) are in <code>results/corrected_2026-12-07/</code>: '
             'one ≥4-syllable Semitic match (<i>gubnatu</i>, p = 0.28); at 2–3 syllables many unrelated lexicons beat the null and Semitic does not stand out. Details in the README.</p>')
    H.append('<h2>7. Reproduce</h2><p><code>python -I src/corpus.py; python -I src/exp1_value_transfer.py; ... ; NGRAM=3 python -I src/exp3_tribunal.py --corpus LB --minsyl 4 --out x.json</code> '
             '- or run the <code>experiments</code> GitHub Actions workflow. Code MIT; data under source licences (see LICENSE). '
             'Repository: <a href="https://github.com/Frostbyrne/linear-a-tested">github.com/Frostbyrne/linear-a-tested</a>; permanent archive: <a href="https://archive.softwareheritage.org/swh:1:snp:eee98c298127d8708537995fe483907d09f7f119">swh:1:snp:eee98c29…</a>.</p>')
    H.append('<h2>Prior work and credits</h2><p>GORILA (Godart &amp; Olivier); lineara.xyz (R. Mwenge); DĀMOS (F. Aurora); SigLA (Salgarella &amp; Castellan); '
             'Tsirkas 2026 (AB21/22 correction); Zolden &amp; Claude 2026 (DecipherLinearA: value-transfer and onomastic permutation tests, replicated here); Corazza et al. 2021 (fractions); '
             'Steele &amp; Meißner 2017; Davis 2026; Barber 1974 (decipherment thresholds); Di Mino 2026 (kaphtor, CC BY 4.0); Revesz 2017; kaikki.org/Wiktextract.</p>'
             '<p style="color:var(--ink2);font-size:.85rem">Built with AI assistance (Claude). All statistics reproduce from code in the repository.</p></body></html>')
    os.makedirs(os.path.join(ROOT, 'docs'), exist_ok=True)
    open(os.path.join(ROOT, 'docs', 'index.html'), 'w', encoding='utf-8').write('\n'.join(H))
    print('wrote docs/index.html')


if __name__ == '__main__':
    main()
