#!/usr/bin/env python3
"""Story 12.5 (DEC-510, DEC-531): creation and deadline-registry figures by difference.

    creation.py [--results DIR]

Reads, per scheme, `results/<scheme>-creation.log` (bench.py --variant creation) and
prints the 12.5 section of `results/summary.md` (analyze.py appends it there): the signing series, the creation ticks
(K1 at trigger (a) from a full pool, K2 the same fill short of ID 20, K3 at
trigger (b)), the registry term increments over the cheap-refusal root (R0..R5
direct case, V run case), the evidence emission and the grace-expiry support
arm (G1 / G2, the `sibling_due` share subtracted). Every derived figure names
the two measurements it subtracts (DEC-415). Times in ms. A label the analysis
needs that a log lacks is an error, not a silent n/a.
"""
import argparse, glob, os, re, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMES = ['schnorr', 'bls-min-sig', 'bls-min-pk']
H = 50                 # the default verification horizon: the twin scan's window
W = 500                # the default active-chain length: `fact_unique`'s walk
SUBGROUP_FULL = 79     # 2r - 1 at the default required_support r = 40

# The console prefixes each line (`[INFO] bench: `); match the body anywhere.
ARMING = [
    'The direct-case arming order differs from AC3\'s list where the code ties terms together: '
    'replenishment is armed from the Ready entry while the fill is short, so it is in the base '
    '(R0); creation at trigger (b) and grace arm on the same first candidate (R2). Twin-scan '
    'candidates are held deviation siblings with no fact block due (R4, R5).', '']

R_LINE = re.compile(r'(?:^|\s)R (\d+) (\d+) (\d+) (\d+) us=(\d+)(?: next=(\S+))?(?: d=[0-9a-f]{8})?\s*$')
M_LINE = re.compile(r'(?:^|\s)M (\d+) (.*?)\s*$')
SIGN_LINE = re.compile(r'(?:^|\s)SIGN \d+ us=(\d+)\s*$')


def parse(path):
    """`{label: [µs, …]}` for the timed records under each MARK, and the SIGN series."""
    by_label, sign, label = {}, [], None
    for raw in open(path, errors='replace'):
        text = raw.rstrip()
        m = R_LINE.search(text)
        if m and label is not None:
            by_label.setdefault(label, []).append(int(m.group(5)))
            continue
        m = M_LINE.search(text)
        if m:
            label = m.group(2)
            continue
        m = SIGN_LINE.search(text)
        if m:
            sign.append(int(m.group(1)))
    return by_label, sign


class CreationError(Exception):
    """A creation log the analysis cannot use (missing label, incomplete run)."""


def fail(message):
    raise CreationError(message)


def find(by_label, prefix):
    hits = [k for k in by_label if k.startswith(prefix)]
    if len(hits) != 1:
        fail(f'label {prefix!r}: {len(hits)} matches ({hits})')
    return hits[0]


def ms(values):
    return statistics.median(values) / 1000


def spread(values):
    return f'{min(values) / 1000:.2f}–{max(values) / 1000:.2f}'


def n_of(label):
    m = re.search(r'n=(\d+)', label)
    return int(m.group(1)) if m else None


def complete(path):
    """A run analyze() may use: one `BENCH start`, a `BENCH done`, no `FAIL` line."""
    text = open(path, errors='replace').read()
    starts = len(re.findall(r'(?:^|\s)BENCH start', text))
    if starts != 1 or not re.search(r'(?:^|\s)BENCH done', text) or re.search(r'(?:^|\s)FAIL ', text):
        fail(f'{path}: not one complete run ({starts} BENCH start, done '
             f'{bool(re.search(r"BENCH done", text))}, FAIL {bool(re.search(r"(?:^|[ ])FAIL ", text))})')


def analyze(path):
    complete(path)
    by, sign = parse(path)
    get = lambda prefix: by[find(by, prefix)]
    one = lambda prefix: ms(get(prefix))
    k1, k2 = find(by, 'K1 tick create'), find(by, 'K2 tick fillshort')
    if n_of(k1) is None or n_of(k1) != n_of(k2) or n_of(k1) <= 2:
        fail(f'K1 / K2 included counts must be equal and above 2: {k1} / {k2}')
    rows, notes = [], []
    if not sign:
        fail(f'{path}: no SIGN series')
    rows.append(('Signing, one `CryptoTrait::sign` (n = %d, spread %s)' % (len(sign), spread(sign)),
                 ms(sign), 'direct'))
    intake = get('K1 tx accept')
    rows.append(('One accepted transfer at intake (K1, n = %d, spread %s)' % (len(intake), spread(intake)),
                 ms(intake), 'direct'))
    n = n_of(k1)
    t1, t2 = one('K1 tick create'), one('K2 tick fillshort')
    rows += [
        (f'Creation tick at trigger (a), full pool, {n} included (K1)', t1, 'direct'),
        (f'Same fill short of ID 20, nothing built (K2)', t2, 'direct'),
        ('Build, sign and admit the own block', t1 - t2, 'K1 − K2'),
        (f'Fill per included candidate (upper bound: K2 / {n}; also carries the inversion and '
         f'the size-check skips of the other {len(intake) - n} pool entries)', t2 / n, 'K2 / n'),
    ]
    k2b = find(by, 'K2b tick fillshort')
    pool = lambda label: int(re.search(r'pool=(\d+)', label).group(1))
    if n_of(k2b) != n or pool(k2) <= pool(k2b):
        fail(f'K2b must include K1\'s count from a smaller pool: {k2} / {k2b}')
    skipped = pool(k2) - pool(k2b)
    rows.append((f'Walk per skipped candidate ({pool(k2)} against {pool(k2b)} pool entries, {n} included '
                 f'in both; each visit also runs `top_after`\'s ranked scan)', (t2 - one('K2b tick fillshort')) / skipped,
                 f'(K2 − K2b) / {skipped}'))
    k3i, k3c = one('K3 tick idle'), one('K3 tick create n=2')
    rows += [
        ('Tick with nothing due, gate open, empty pool (K3 idle)', k3i, 'direct'),
        ('Creation tick at trigger (b), 2 included (K3)', k3c, 'direct'),
        ('Creation over an idle tick, 2 included', k3c - k3i, 'K3 create − K3 idle'),
        (f'Per further included candidate, fill + own-block admission ({n} against 2 included; '
         f'K1 also walks a full pool)', (t1 - k3c) / (n - 2), f'(K1 − K3 create) / ({n} − 2)'),
    ]
    steps = [('R0', 'replenishment (the base)'), ('R1', 'parent recovery'),
             ('R2', 'creation + grace (one candidate)'), ('R3', 'pacing release'),
             ('R4', 'twin scan, first candidate'), ('R5', 'twin scan, second candidate')]
    q = {s: get(find_q(by, s)) for s, _ in steps}
    base = ms(q['R0'])
    rows.append((f'Cheap-refusal root, replenishment armed (R0, spread {spread(q["R0"])})', base, 'direct'))
    prev = 'R0'
    for s, what in steps[1:]:
        rows.append((f'+ {what} (spread {spread(q[s])})', ms(q[s]) - ms(q[prev]), f'{s} − {prev}'))
        prev = s
    rows.append(('Direct case, every co-armable term (R3) over the base', ms(q['R3']) - base, 'R3 − R0'))
    rows.append(('… with two deviation-sibling candidates (R5) over the base', ms(q['R5']) - base, 'R5 − R0'))
    vq = get(find_q(by, 'V'))
    rows.append((f'Run case: replenishment + recovery + grace + evidence (V Q, spread {spread(vq)}; '
                 f'release cannot co-exist: inside the own run a child of the run block is invalid, DEC-484)',
                 ms(vq), 'direct'))
    rows.append(('Run case over the direct base', ms(vq) - base, 'V Q − R0'))
    rows += [
        ('Deviation creation tick at the grace expiry (V)', one('V tick deviation'), 'direct'),
        (f'Support for the own run, accepted (V, median of {len(get("V support"))})', one('V support'), 'direct'),
        ('Approval-evidence emission tick (V)', one('V tick evidence'), 'direct'),
    ]
    support = {}
    for g in ('G1', 'G2'):
        lab = find(by, f'{g} tick support m=')
        m = int(lab.rsplit('=', 1)[1])
        arm = one(lab) - one(f'{g} tick sibling_due idle')
        support[m] = arm
        rows.append((f'Grace-expiry support arm, m = {m} ({g}; `sibling_due` subtracted)', arm,
                     f'{g} support − {g} sibling_due idle'))
        rows.append((f'`sibling_due` tick at the same instant ({g})', one(f'{g} tick sibling_due idle'), 'direct'))
    if len(support) != 2:
        fail(f'G1 and G2 must name two subgroup sizes, got {sorted(support)}')
    (m_lo, a_lo), (m_hi, a_hi) = sorted(support.items())
    # Each arm is a difference of two single ticks whose work is one signature, so
    # the signing series' spread is the noise a per-member difference must exceed.
    noise = (max(sign) - min(sign)) / 1000
    if abs(a_hi - a_lo) > noise:
        slope = (a_hi - a_lo) / (m_hi - m_lo)
        rows.append(('Support arm per subgroup member', slope, f'slope over m = {m_lo}, {m_hi}'))
        rows.append((f'Support arm at a full subgroup (m = {SUBGROUP_FULL}, count model)',
                     a_lo + (SUBGROUP_FULL - m_lo) * slope, f'm = {m_lo} arm + ({SUBGROUP_FULL} − {m_lo}) × slope'))
    else:
        bound = noise / (m_hi - m_lo)
        rows.append(('Support arm per subgroup member: not measurable, upper bound', bound,
                     f'arm(m = {m_hi}) − arm(m = {m_lo}) = {a_hi - a_lo:+.2f} ms, within the signing '
                     f'spread {noise:.2f} ms; spread / ({m_hi} − {m_lo})'))
        rows.append((f'Support arm at a full subgroup (m = {SUBGROUP_FULL}), upper bound',
                     a_hi + (SUBGROUP_FULL - m_hi) * bound, f'm = {m_hi} arm + ({SUBGROUP_FULL} − {m_hi}) × bound'))
    twin = (ms(q['R5']) - ms(q['R3'])) / 2
    rows.append((f'Twin scan per deviation-sibling candidate (another creator; mean of two)', twin, '(R5 − R3) / 2'))
    notes.append(f'Twin scan count model: if every active position in `[f − H, f − 1]` held one '
                 f'deviation-sibling candidate (a full `H` window), {H} candidates ≈ {H * twin:.1f} ms per '
                 f'scan while the creation gate is open; each further held sibling of a position adds one more.')
    # Real twins (same creator as the active block): `fact_unique` walks to the fact block.
    rt = {s: get(find_q(by, s)) for s in ('R6', 'R7', 'R8')}
    d = {s: int(re.search(r'd=(\d+)', find_q(by, s)).group(1)) for s in ('R7', 'R8')}
    first, second = ms(rt['R7']) - ms(rt['R6']), ms(rt['R8']) - ms(rt['R7'])
    rows.append((f'Twin-world base: replenishment, creation, grace (R6, spread {spread(rt["R6"])})', ms(rt['R6']), 'direct'))
    rows.append((f'+ one real twin, fact block at d = {d["R7"]} (spread {spread(rt["R7"])})', first, 'R7 − R6'))
    rows.append((f'+ a second real twin, fact block at d = {d["R8"]} (spread {spread(rt["R8"])})', second, 'R8 − R7'))
    steps = d['R8'] - d['R7']
    per_step = (second - first) / steps
    noise = max(max(v) - min(v) for v in rt.values()) / 1000
    if second - first > noise:
        rows.append(('Real-twin walk per entry (one `ancestor_at` and one `fact_unique` step)', per_step,
                     f'((R8 − R7) − (R7 − R6)) / {steps}'))
        walk = per_step
    else:
        # Not above the noise, or negative: the two twins differ in more than the
        # walk (their reads), so only a bound holds; take the larger of the two.
        walk = max(noise, abs(second - first)) / steps
        rows.append(('Real-twin walk per entry: not measurable, upper bound', walk,
                     f'difference {second - first:+.2f} ms, Q spread {noise:.2f} ms; the larger / {steps}'))
    full = first + walk * ((H + W) / 2 - d['R7'])
    rows.append((f'One real twin at full size (`ancestor_at` ≤ H = {H}, `fact_unique` ≤ W = {W} entries)',
                 full, f'(R7 − R6) + per-entry × ((H + W) / 2 − {d["R7"]})'))
    notes.append(f'Real-twin count model: one scan pays per real twin its two header reads, one fact-block read '
                 f'and a walk of up to H + W entries ({full:.1f} ms at full size); {H} real twins ≈ '
                 f'{H * full:.0f} ms per scan. The scan runs once per settled root (`creation_instant`), twice '
                 f'when grace is unarmed and the fill is empty (`fact_due_direct`), and once more in a tick '
                 f'(`create_own_block`).')
    return rows, notes


def find_q(by, step):
    hits = [k for k in by if k.startswith(f'{step} ') and ' Q x8' in k]
    if len(hits) != 1:
        fail(f'step {step}: {len(hits)} Q labels ({hits})')
    return hits[0]


def report(results, top='#'):
    """The 12.5 section, or None when no scheme has a creation run."""
    out = [f'{top} Story 12.5 — creation and deadline-registry figures (RP2040)', '',
           'Medians in ms; spreads are min–max over the repetitions. Source: '
           '`<scheme>-creation.log` (`bench.py --variant creation`). The registry rows '
           'are term increments over the cheap-refusal root (DEC-531): each names the two '
           'states it subtracts; the `MAX_BLOCKS` passes run at the production profile.', '']
    out += ARMING
    found = False
    for scheme in SCHEMES:
        path = os.path.join(results, f'{scheme}-creation.log')
        if not os.path.exists(path):
            out += [f'{top}# {scheme}', '', '(no run)', '']
            continue
        found = True
        others = sorted(set(glob.glob(os.path.join(results, f'{scheme}-creation-*.log'))))
        if others:
            out += [f'(Not read: {", ".join(os.path.basename(o) for o in others)}; tagged creation runs '
                    'are kept beside the canonical one.)', '']
        rows, notes = analyze(path)
        out += [f'{top}# {scheme}', '', '| Figure | ms | How |', '|---|---:|---|']
        out += [f'| {what} | {v:.2f} | {how} |' for what, v, how in rows]
        out += [''] + [f'- {n}' for n in notes] + ['']
        stack = re.findall(r'STACK core0 (\d+)', open(path, errors='replace').read())
        if stack:
            out += [f'Core 0 painted high-water: {stack[-1]} B', '']
    return '\n'.join(out) if found else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--results', default=os.path.join(HERE, 'results'))
    try:
        text = report(ap.parse_args().results)
    except CreationError as e:
        sys.exit(f'creation figures: {e}')
    if text is None:
        sys.exit('no <scheme>-creation.log')
    print(text)


if __name__ == '__main__':
    main()
