#!/usr/bin/env python3
"""Story 12.3 AC5 / AC6: unit times by difference and full-size figures.

    analyze.py [--results DIR]

Reads, per scheme, the bench logs in results/ — `<scheme>.log` and repeated runs
`<scheme>-<tag>.log` (D10), and the approval-evidence variant
`<scheme>-evidence.log` (D9) — with the main run's `counts.tsv` (the
verifications the generator's self-check counted per record: block signatures,
transaction signatures, aggregates, scan reads). Writes results/summary.md: per
scheme the unit times derived by difference (DEC-415; each states what it
subtracts), the spread over repeated runs, the linearity check against the
counted verifications, and the count models at the default W = 500, H = 50
(DEC-414, DEC-416). Times in ms. A label the analysis needs that a log lacks is
an error, not a silent n/a.
"""
import argparse, glob, os, re, statistics, sys

import creation

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMES = ['schnorr', 'bls-min-sig', 'bls-min-pk']
W, H = 500, 50
BLOCKS = W + H                    # a full-store restart (DEC-319)
EVIDENCE_BLOCKS = H // 2          # DEC-396: at most floor(H/2) in a restart's top H
R_EFF = 40                        # default required_support (subgroup majority)
MEMPOOL = 128

REQUIRED = ['M tx accept anchor h x80', 'M tx reject anchor below window', 'A #2 tx', 'A #8 balance',
            'A #14 evidence', 'A support member x3', 'A support non-member', 'A support duplicate',
            'M #35 pool block 13 tx', 'M #36 pool block FR13', 'B #5 tx', 'B #16 balance',
            'C #33 config', 'A restart genesis-anchored 12', 'B restart window-anchored W8',
            'C restart window-anchored W16']
NOT_ISOLATED = [
    'FR32 step (3) per pool entry, the verified-entry lookup per transaction, FR15 per Deferred '
    'entry, FR13 per candidate: the inputs give each only inside a pool block (`M #35`, `M #36`), '
    'whose time is one creator signature plus ~0.1 s; reported as those enclosing calls (DEC-415).',
    'The vote engine\'s per-node passes and the DEC-349 same-key comparisons: inside the '
    '"each further transfer" cost, which equals the signature within ~2 ms.',
    'SHA-256 alone: inside the node-seed derivation (one SHA-256 + 32 RoscRng bytes, ~0.33 ms).',
]


def parse(path):
    """label -> list of (idx, kind, got, ms), in log order; and the stack figure."""
    marks, cur, stack = {}, None, None
    for line in open(path):
        m = re.search(r'\bM \d+ (.*?)\s*$', line)
        if m:
            cur = m.group(1)
            marks.setdefault(cur, [])
            continue
        m = re.search(r'\bR (\d+) (\d+) \d+ (\d+) us=(\d+)', line)
        if m and cur is not None:
            marks[cur].append((int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4)) / 1000.0))
        m = re.search(r'\bSTACK core0 (\d+)', line)
        if m:
            stack = int(m.group(1))
    return marks, stack


def counts(path):
    """label -> summed (block_sigs, tx_sigs, aggregates, scan_reads), from counts.tsv."""
    out = {}
    if not os.path.exists(path):
        return out
    for line in open(path).read().splitlines()[1:]:
        f = line.split('\t')
        if len(f) < 7:
            continue
        v = tuple(int(x) for x in f[3:7])
        old = out.get(f[2], (0, 0, 0, 0))
        out[f[2]] = tuple(a + b for a, b in zip(old, v))
    return out


def runs_of(results, scheme):
    """The main runs of a scheme: `<scheme>.log` and the D10 repeats `<scheme>-r<N>.log`;
    not the variants (`-evidence`, `-creation`) nor other stories' runs (12.4's `-s124`)."""
    paths = [os.path.join(results, f'{scheme}.log')]
    paths += sorted(p for p in glob.glob(os.path.join(results, f'{scheme}-r*.log'))
                    if re.fullmatch(rf'{re.escape(scheme)}-r\d+\.log', os.path.basename(p)))
    return [p for p in paths if os.path.exists(p)]


def per_run(runs, label):
    """The median of `label`'s records in each run (one value per run)."""
    vals = []
    for marks in runs:
        rows = marks.get(label)
        if rows:
            vals.append(statistics.median(r[3] for r in rows))
    return vals


def med(runs, label):
    vals = per_run(runs, label)
    return statistics.median(vals) if vals else None


def scan_points(runs, prefix):
    pts = []
    for marks in runs:
        for label, rows in marks.items():
            m = re.match(prefix + r' #\d+ scan n=(\d+) d=\d+ r=(\d+)$', label)
            if m and rows:
                pts.append((int(m.group(1)), int(m.group(2)), rows[0][3]))
    return pts


def fit(points):
    """Least-squares slope, intercept and the slope's standard error."""
    n = len(points)
    if n < 3:
        return None, None, None
    mx = sum(p[0] for p in points) / n
    my = sum(p[1] for p in points) / n
    sxx = sum((p[0] - mx) ** 2 for p in points)
    if sxx == 0:
        return None, None, None
    b = sum((p[0] - mx) * (p[1] - my) for p in points) / sxx
    a = my - b * mx
    resid = sum((p[1] - a - b * p[0]) ** 2 for p in points)
    se = (resid / (n - 2) / sxx) ** 0.5
    return b, a, se


def fmt(v, digits=1):
    if v is None:
        return 'n/a'
    if abs(v) >= 3_600_000:
        return f'{v / 3_600_000:.1f} h'
    if abs(v) >= 60_000:
        return f'{v / 60_000:.1f} min'
    if abs(v) >= 1000:
        return f'{v / 1000:.2f} s'
    return f'{v:.{digits}f} ms'


def analyze(results, scheme):
    paths = runs_of(results, scheme)
    parsed = [parse(p) for p in paths]
    runs = [p[0] for p in parsed]
    stacks = [p[1] for p in parsed if p[1]]
    missing = [l for l in REQUIRED if med(runs, l) is None]
    if missing:
        sys.exit(f'{scheme}: labels missing from the logs: {", ".join(missing)}')
    c = counts(os.path.join(results, f'{scheme}.counts.tsv'))
    u = {'bls': scheme.startswith('bls'), 'runs': len(runs), 'stack': max(stacks) if stacks else None}
    u['sig'] = med(runs, 'M tx accept anchor h x80') - med(runs, 'M tx reject anchor below window')
    u['tx_accept'] = med(runs, 'M tx accept anchor h x80')
    u['collect_block'] = med(runs, 'B #5 tx')
    u['balance_block'] = med(runs, 'A #8 balance')
    u['creator_sig'] = u['balance_block'] - u['collect_block']
    u['reg_sig'] = (med(runs, 'A #2 tx') - u['balance_block']) / 5

    t16 = [(r, t) for n, r, t in scan_points(runs, 'T') if n == 1]
    s8 = [(r, t) for n, r, t in scan_points(runs, 'S') if n == 1]
    u['read'], u['block_base'], u['read_se'] = fit(t16)
    u['read_w8'], _, u['read_w8_se'] = fit(s8)
    u['read_pooled'], _, _ = fit(t16 + s8)
    maxes = [(n, r, t) for n, r, t in scan_points(runs, 'S') + scan_points(runs, 'T') if n > 1]
    per_tx = []
    for n, r, t in maxes:
        base = [tt for rr, tt in s8 + t16 if rr == r]
        if base:
            per_tx.append((t - statistics.median(base)) / (n - 1))
    u['extra_tx'] = statistics.median(per_tx) if per_tx else None

    u['evidence_check_3'] = med(runs, 'A #14 evidence') - u['balance_block']
    evruns = [parse(p)[0] for p in glob.glob(os.path.join(results, f'{scheme}-evidence*.log'))]
    u['e3'] = med(evruns, 'E3 #14 evidence signers=3') if evruns else None
    u['e4'] = med(evruns, 'E4 #14 evidence signers=4') if evruns else None
    u['per_signer'] = (u['e4'] - u['e3']) if u['e3'] is not None and u['e4'] is not None else None

    u['support_member'] = med(runs, 'A support member x3')
    u['support_nonmember'] = med(runs, 'A support non-member')
    u['support_duplicate'] = med(runs, 'A support duplicate')
    u['pool_block_13'] = med(runs, 'M #35 pool block 13 tx')
    u['pool_block_fr13'] = med(runs, 'M #36 pool block FR13')
    u['restart_genesis_12'] = med(runs, 'A restart genesis-anchored 12')
    u['restart_b_w8'] = med(runs, 'B restart window-anchored W8')
    u['restart_c_w16'] = med(runs, 'C restart window-anchored W16')
    u['pass_b_w8'] = med(runs, 'B #16 balance')
    u['pass_c_w16'] = med(runs, 'C #33 config')

    # Per-block non-signature work in a restart: the restart minus its counted
    # verifications (the counters count a check also where it returns before
    # verifying, so this is a lower bound on the per-block work).
    for key, label, blocks, total in (('b', 'B restart window-anchored W8', 12, u['restart_b_w8']),
                                      ('c', 'C restart window-anchored W16', 24, u['restart_c_w16'])):
        b, t, a, _ = c.get(label, (0, 0, 0, 0))
        u[f'sigs_{key}'], u[f'aggs_{key}'] = b + t, a
        u[f'base_{key}'] = ((total - (b + t) * u['sig'] - a * u['evidence_check_3']) / blocks) if c else None
    bases = [x for x in (u['base_b'], u['base_c']) if x is not None]
    u['base'] = statistics.median(bases) if bases else None

    # Spread over repeated runs (D10).
    u['spread'] = {}
    if len(runs) > 1:
        for label in REQUIRED:
            vals = per_run(runs, label)
            if len(vals) > 1:
                u['spread'][label] = (statistics.median(vals), min(vals), max(vals), len(vals))
    return u


def aggregate_cost(u):
    """One approval-evidence check at r_eff signers (DEC-396, DEC-417): the
    3-signer check plus (r_eff − 3) × the measured per-signer step (E4 − E3,
    which also carries the larger subgroup's ranking: an upper bound); without
    the evidence variant, Schnorr falls back to r_eff signatures."""
    if u['per_signer'] is not None:
        return u['evidence_check_3'] + (R_EFF - 3) * max(u['per_signer'], 0.0)
    return None if u['bls'] else R_EFF * u['sig']


def restart(u, k):
    agg = aggregate_cost(u)
    if agg is None or u['read'] is None:
        return None
    base = u['base'] if u['base'] is not None and u['base'] > 0 else 0.0
    walk = EVIDENCE_BLOCKS * W * u['read']   # DEC-396: each evidence block's A' walk over W headers
    return BLOCKS * (k * u['sig'] + u['read'] + base) + EVIDENCE_BLOCKS * agg + walk


def calibrate_base(results):
    """The restart's non-signature work per block. The self-check's counters
    count a check also where it returns before verifying (pre-seed zone), so
    the counted verifications over-count. A BLS restart is signature-bound, so
    its real verification count is (restart − its aggregate check) / sig; the
    same inputs then give each scheme's per-block base. Without a BLS run the
    counted figures are used."""
    ref = results.get('bls-min-sig') or results.get('bls-min-pk')
    for u in results.values():
        for key, blocks in (('b', 12), ('c', 24)):
            total = u[f'restart_{key}_w{8 if key == "b" else 16}']
            if ref:
                real = (ref[f'restart_{key}_w{8 if key == "b" else 16}'] - ref['evidence_check_3']) / ref['sig']
                u[f'real_{key}'] = real
            else:
                real = u[f'sigs_{key}']
            u[f'base_{key}'] = (total - real * u['sig'] - u['evidence_check_3']) / blocks
        u['base'] = statistics.median([u['base_b'], u['base_c']])


def report(results):
    calibrate_base(results)
    names = [s for s in SCHEMES if s in results]
    out = ['# Story 12.3 — RP2040 unit times and full-size figures', '',
           'Derived by `tools/bench/analyze.py` from the bench logs (DEC-414..417). Times are medians over',
           'the runs; "by difference" names the two measurements it subtracts. Full-size figures are count',
           f'models at the default `W = {W}`, `H = {H}` on the production profile.', '',
           'Runs: ' + ', '.join(f'{s} {results[s]["runs"]}' for s in names) + ' main run(s); the evidence variant (D9)',
           'once per scheme.', '',
           '## Unit times', '', '| Unit | How | ' + ' | '.join(names) + ' |', '|---|---|' + '---:|' * len(names)]
    rows = [
        ('Signature verification', 'tx accepted (anchor h, n = 80) − tx refused before any signature (anchor below window)', 'sig'),
        ('Creator signature', 'A #8 balance block (Ready) − B #5 block stored in Collecting', 'creator_sig'),
        ('Registration signature', '(A #2, 5 registrations − A #8) / 5', 'reg_sig'),
        ('Block read + parse (DEC-349 scan)', 'slope of n = 1 head extensions vs scan reads, W16 series (T)', 'read'),
        ('— its standard error', 'least squares over the T points of all runs', 'read_se'),
        ('— W8 series (S), for comparison', 'slope over 0–5 reads', 'read_w8'),
        ('— S and T pooled', 'slope', 'read_pooled'),
        ('Head extension, 1 transfer, 0 reads', 'intercept of the W16 fit', 'block_base'),
        ('Each further transfer in a block', '(max-transfer block − 1-transfer block at the same reads) / (n − 1)', 'extra_tx'),
        ('Balance block (creator signature only)', 'A #8', 'balance_block'),
        ('Approval evidence check, 3 signers (m = 4)', 'A #14 evidence − A #8 balance block', 'evidence_check_3'),
        ('Evidence block, 3 signers (E3)', 'evidence variant, E3 #14', 'e3'),
        ('Evidence block, 4 signers, m = 6 (E4)', 'evidence variant, E4 #14', 'e4'),
        ('Per signer (upper bound)', 'E4 − E3 (also carries m 4 → 6 in the subgroup ranking)', 'per_signer'),
        ('Support, subgroup member', 'below-head walk + ranking + signature', 'support_member'),
        ('Support, non-member', 'walk + ranking, no signature', 'support_nonmember'),
        ('Support, duplicate', 'dedupe hit', 'support_duplicate'),
        ('Pool block, 13 verified transfers', 'FR32 removal + expiry, FR15 over 36 Deferred, verified-bit skip', 'pool_block_13'),
        ('Pool block with an FR13 addendum', 'FR13 selection over the pool', 'pool_block_fr13'),
        ('Collecting-phase block (stored)', 'B #5', 'collect_block'),
        ('Restart, non-signature work per block', 'restart − real verifications × sig − aggregate, per block (median of B, C; real count from the BLS run)', 'base'),
        ('FR3 pass, W8 segment (12 blocks)', 'B #16, the block that completes acquisition', 'pass_b_w8'),
        ('FR3 pass, W16 segment (24 blocks)', 'C #33', 'pass_c_w16'),
        ('Restart, genesis-anchored, 12 blocks', 'A', 'restart_genesis_12'),
        ('Restart, window-anchored W8, 12 blocks', 'B (one evidence aggregate)', 'restart_b_w8'),
        ('Restart, window-anchored W16, 24 blocks', 'C (one evidence aggregate)', 'restart_c_w16'),
    ]
    for title, how, key in rows:
        out.append(f'| {title} | {how} | ' + ' | '.join(fmt(results[s].get(key), 2 if 'read' in key else 1) for s in names) + ' |')

    out += ['', '## Spread over repeated runs (D10)', '']
    for s in names:
        sp = results[s]['spread']
        if not sp:
            out.append(f'- {s}: one main run (BLS: the signature dominates every call; the transaction series give n = 80 / 12 per class).')
            continue
        out.append(f'- {s} ({results[s]["runs"]} runs), median [min – max]:')
        for label, (m, lo, hi, n) in sp.items():
            out.append(f'  - {label}: {fmt(m)} [{fmt(lo)} – {fmt(hi)}]')

    out += ['', '## Linearity against the counted verifications (AC6)', '',
            'The model of a restart is `blocks × base + signatures × sig + aggregates × evidence check`. The counted',
            'verifications (`counts.tsv`) over-count: the counters fire before a key lookup that may return early in the',
            'pre-seed zone; the real count comes from the signature-bound BLS restart. The W16 / W8 ratio of the model is',
            'compared with the measured ones; the restart is linear in verifications, not in blocks.', '']
    for s in names:
        u = results[s]
        if u['base'] is None:
            out.append(f'- {s}: no counts.tsv — linearity not checked.')
            continue
        nb, nc = (u['real_b'], u['real_c']) if 'real_b' in u else (u['sigs_b'], u['sigs_c'])
        model_b = 12 * u['base'] + nb * u['sig'] + u['aggs_b'] * u['evidence_check_3']
        model_c = 24 * u['base'] + nc * u['sig'] + u['aggs_c'] * u['evidence_check_3']
        measured = u['restart_c_w16'] / u['restart_b_w8']
        pass_ratio = u['pass_c_w16'] / u['pass_b_w8']
        real = (f'; real (from the BLS run) W8 {u["real_b"]:.1f}, W16 {u["real_c"]:.1f}' if 'real_b' in u else '')
        out.append(f'- {s}: counted verifications W8 {u["sigs_b"]} + {u["aggs_b"]} aggregate, W16 {u["sigs_c"]} + '
                   f'{u["aggs_c"]} aggregate{real}; model ratio {model_c / model_b:.2f}, measured restart '
                   f'{measured:.2f}, FR3 pass {pass_ratio:.2f}; per-block base W8 {fmt(u["base_b"])}, W16 {fmt(u["base_c"])}.')

    out += ['', '## Full-size figures (W = 500, H = 50)', '',
            '| Item | Count model | ' + ' | '.join(names) + ' |', '|---|---|' + '---:|' * len(names)]

    def model(f):
        return ' | '.join(fmt(f(results[s])) for s in names)
    out.append('| DEC-349 scan, worst case per transaction block | `(W − 1)` reads × read (± 2 SE) | '
               + ' | '.join(f'{fmt((W - 1) * results[s]["read"])} ± {fmt(2 * (W - 1) * results[s]["read_se"])}'
                            if results[s]['read'] and results[s]['read_se'] is not None else 'n/a' for s in names) + ' |')
    out.append('| One approval-evidence check at r_eff = 40 | 3-signer check + 37 × per signer | '
               + model(aggregate_cost) + ' |')
    for k in (1, 3, 19):
        out.append(f'| DEC-319 restart, {k} signature{"s" if k > 1 else ""} per block | '
                   f'{BLOCKS} × ({k} sig + read + base) + 25 aggregates + 25 × W reads | ' + model(lambda u: restart(u, k)) + ' |')
    out.append('| Worst-case DEC-349 scans on top of a restart | 550 × (W − 1) reads | '
               + model(lambda u: BLOCKS * (W - 1) * u['read'] if u['read'] else None) + ' |')
    out.append('| Below-head walk at depth H | `2H` reads × read | '
               + model(lambda u: 2 * H * u['read'] if u['read'] else None) + ' |')
    out.append('| Ready-entry recount over W headers | `W` reads × read (upper bound) | '
               + model(lambda u: W * u['read'] if u['read'] else None) + ' |')
    out.append('| Transaction intake (one signature) | measured | ' + model(lambda u: u['tx_accept']) + ' |')
    out.append('| Full pool re-verification after a switch (DEC-375) | 128 × sig | '
               + model(lambda u: MEMPOOL * u['sig']) + ' |')
    out += ['', 'The 25 aggregates: DEC-396, at most `floor(H/2)` evidence blocks in a restart\'s top `H`, each checked at',
            '`r_eff = 40` signers: the measured 3-signer check plus 37 × the measured per-signer step (E4 − E3, an upper',
            'bound: it also carries the subgroup ranking of `m = 6` against `m = 4`). Each also walks `A\'` over `W` headers.',
            '`base` is the restart\'s non-signature work per block: the restart minus its real verifications (counted from',
            'the signature-bound BLS restart) and its aggregate check.', '', '## Not isolated by the inputs (reported as enclosing calls)', '']
    out += [f'- {x}' for x in NOT_ISOLATED]
    out += ['', '## Core 0 painted high-water', '',
            ', '.join(f'{s}: {results[s]["stack"]} B' for s in names), '']
    return '\n'.join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--results', default=os.path.join(HERE, 'results'))
    a = ap.parse_args()
    os.makedirs(a.results, exist_ok=True)
    results = {s: analyze(a.results, s) for s in SCHEMES if runs_of(a.results, s)}
    if not results:
        sys.exit(f'no bench logs in {a.results}')
    text = report(results)
    try:  # Story 12.5, beside 12.3's figures; its failure must not lose them
        twelve_five = creation.report(a.results, top='##')
    except creation.CreationError as e:
        twelve_five = f'## Story 12.5 — creation and deadline-registry figures (RP2040)\n\nNOT WRITTEN: {e}\n'
        print(f'creation figures not written: {e}', file=sys.stderr)
    if twelve_five:
        text += '\n\n' + twelve_five
    open(os.path.join(a.results, 'summary.md'), 'w').write(text)
    print(text)


if __name__ == '__main__':
    main()
