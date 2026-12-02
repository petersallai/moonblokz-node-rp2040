#!/usr/bin/env python3
"""Story 12.3 AC5 / AC6: unit times by difference and full-size figures.

    analyze.py [LOG ...]     (default: results/<scheme>.log for each scheme present)

Reads the bench logs (`R <idx> <kind> <expect> <got> us=<t>` under `M <idx>
<label>` marks, labels as the bench_inputs generator writes them) and writes
results/summary.md: per scheme, the unit times derived by difference (DEC-415;
each states what it subtracts) and the count models at the default W = 500,
H = 50 (DEC-414, DEC-416). Times in ms.
"""
import os, re, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, 'results')
SCHEMES = ['schnorr', 'bls-min-sig', 'bls-min-pk']
W, H = 500, 50
EVIDENCE_BLOCKS = H // 2          # DEC-396: at most floor(H/2) in a restart's top H
R_EFF = 40                        # default required_support (subgroup majority)
MEMPOOL = 128


def parse(path):
    """label -> list of (kind, got, ms), in log order."""
    marks, cur = {}, None
    for line in open(path):
        m = re.search(r': M \d+ (.*)$', line)
        if m:
            cur = m.group(1).strip()
            marks.setdefault(cur, [])
            continue
        m = re.search(r': R \d+ (\d+) \d+ (\d+) us=(\d+)', line)
        if m and cur is not None:
            marks[cur].append((int(m.group(1)), int(m.group(2)), int(m.group(3)) / 1000.0))
    return marks


def med(marks, label):
    rows = marks.get(label)
    return statistics.median(r[2] for r in rows) if rows else None


def scan_points(marks, prefix):
    pts = []
    for label, rows in marks.items():
        m = re.match(prefix + r' #\d+ scan n=(\d+) d=\d+ r=(\d+)$', label)
        if m and rows:
            pts.append((int(m.group(1)), int(m.group(2)), rows[0][2]))
    return pts


def slope(points):
    """Least-squares slope and intercept of (x, y)."""
    n = len(points)
    if n < 2:
        return None, None
    mx = sum(p[0] for p in points) / n
    my = sum(p[1] for p in points) / n
    sxx = sum((p[0] - mx) ** 2 for p in points)
    if sxx == 0:
        return None, None
    b = sum((p[0] - mx) * (p[1] - my) for p in points) / sxx
    return b, my - b * mx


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


def analyze(scheme, marks):
    u = {'bls': scheme.startswith('bls')}
    acc = med(marks, 'M tx accept anchor h x80')
    cheap = med(marks, 'M tx reject anchor below window')
    u['sig'] = (acc - cheap) if acc is not None and cheap is not None else None
    u['tx_accept'] = acc
    u['tx_defer_unknown'] = med(marks, 'M tx defer unknown node x12')
    u['tx_duplicate'] = med(marks, 'M tx duplicate in mempool x2')

    s1 = [(r, t) for n, r, t in scan_points(marks, 'S') + scan_points(marks, 'T') if n == 1]
    u['read'], u['block_base'] = slope(s1)
    s8 = [(r, t) for n, r, t in scan_points(marks, 'S') if n == 1]
    t16 = [(r, t) for n, r, t in scan_points(marks, 'T') if n == 1]
    u['read_w8'], _ = slope(s8)
    u['read_w16'], _ = slope(t16 + [p for p in s8 if p[0] == 4])
    maxes = [(n, r, t) for n, r, t in scan_points(marks, 'S') + scan_points(marks, 'T') if n > 1]
    per_tx = []
    for n, r, t in maxes:
        base = [tt for rr, tt in s1 if rr == r]
        if base:
            per_tx.append((t - statistics.median(base)) / (n - 1))
    u['extra_tx'] = statistics.median(per_tx) if per_tx else None
    u['n_max'] = maxes[0][0] if maxes else None

    bal = med(marks, 'A #8 balance')
    u['balance_block'] = bal
    ev = med(marks, 'A #14 evidence')
    u['evidence_minus_balance'] = (ev - bal) if ev is not None and bal is not None else None
    u['support_member'] = med(marks, 'A support member x3')
    u['support_nonmember'] = med(marks, 'A support non-member')
    u['support_duplicate'] = med(marks, 'A support duplicate')
    u['pool_block_13'] = med(marks, 'M #35 pool block 13 tx')
    u['pool_block_fr13'] = med(marks, 'M #36 pool block FR13')
    u['restart_genesis_12'] = med(marks, 'A restart genesis-anchored 12')
    u['restart_m_w8'] = med(marks, 'M restart window-anchored W8')
    u['restart_b_w8'] = med(marks, 'B restart window-anchored W8')
    u['restart_c_w16'] = med(marks, 'C restart window-anchored W16')
    u['pass_b_w8'] = med(marks, 'B #16 balance')
    u['pass_c_w16'] = med(marks, 'C #33 config')
    u['collect_block'] = med(marks, 'B #5 tx')
    return u


def report(results):
    out = ['# Story 12.3 — RP2040 unit times and full-size figures', '',
           'Derived by `tools/bench/analyze.py` from the bench logs (DEC-414..416). Times are medians;',
           '"by difference" names the two measurements it subtracts. Full-size figures are count models at',
           f'the default `W = {W}`, `H = {H}` on the production profile.', '']
    names = [s for s in SCHEMES if s in results]
    out += ['## Unit times', '', '| Unit | How | ' + ' | '.join(names) + ' |',
            '|---|---|' + '---:|' * len(names)]
    rows = [
        ('Signature verification', 'tx accepted (anchor h) − tx refused before any signature (anchor below window)', 'sig'),
        ('Transaction intake, accepted', 'median of 80', 'tx_accept'),
        ('Block read + parse (DEC-349 scan)', 'slope of n = 1 head extensions vs scan reads, W8 and W16 points', 'read'),
        ('— W8 points only', 'slope, S series', 'read_w8'),
        ('— W16 points', 'slope, T series (+ the W8 r = 4 point)', 'read_w16'),
        ('Head extension, 1 transfer, 0 reads', 'intercept of the same fit', 'block_base'),
        ('Each further transfer in a block', '(max-transfer block − 1-transfer block at the same reads) / (n − 1)', 'extra_tx'),
        ('Balance block (creator signature only)', 'A #8', 'balance_block'),
        ('Approval evidence check (3 of m = 4 signers)', 'A #14 evidence − A #8 balance block', 'evidence_minus_balance'),
        ('Support, subgroup member', 'below-head walk + ranking + signature', 'support_member'),
        ('Support, non-member', 'walk + ranking, no signature', 'support_nonmember'),
        ('Support, duplicate', 'dedupe hit', 'support_duplicate'),
        ('Pool block, 13 verified transfers', 'FR32 removal + expiry, FR15 over 36 Deferred, verified-bit skip', 'pool_block_13'),
        ('Pool block with an FR13 addendum', 'FR13 selection over the pool', 'pool_block_fr13'),
        ('Collecting-phase block (stored)', 'B #5', 'collect_block'),
        ('FR3 pass, W8 segment (12 blocks)', 'B #16, the block that completes acquisition', 'pass_b_w8'),
        ('FR3 pass, W16 segment (24 blocks)', 'C #33', 'pass_c_w16'),
        ('Restart, genesis-anchored, 12 blocks', 'A', 'restart_genesis_12'),
        ('Restart, window-anchored W8, 12 blocks', 'B (one evidence aggregate)', 'restart_b_w8'),
        ('Restart, window-anchored W16, 24 blocks', 'C (one evidence aggregate)', 'restart_c_w16'),
    ]
    for title, how, key in rows:
        out.append(f'| {title} | {how} | ' + ' | '.join(fmt(results[s].get(key)) for s in names) + ' |')
    out += ['', '## Linearity (AC6)', '']
    for s in names:
        u = results[s]
        if u['restart_b_w8'] and u['restart_c_w16']:
            out.append(f'- {s}: W16 / W8 restart = {u["restart_c_w16"] / u["restart_b_w8"]:.2f} '
                       f'(blocks 24 / 12 = 2.00); FR3 pass W16 / W8 = '
                       f'{(u["pass_c_w16"] or 0) / (u["pass_b_w8"] or 1):.2f}.')
        if u['read_w8'] is not None and u['read_w16'] is not None:
            out.append(f'- {s}: per-read slope W8 {fmt(u["read_w8"], 2)}, W16 {fmt(u["read_w16"], 2)}.')
    out += ['', '## Full-size figures (W = 500, H = 50)', '',
            '| Item | Count model | ' + ' | '.join(names) + ' |', '|---|---|' + '---:|' * len(names)]

    def model(f):
        return ' | '.join(fmt(f(results[s])) for s in names)

    def aggregates(u):
        """DEC-396's 25 evidence aggregates: Schnorr verifies each of r_eff
        signatures; a BLS aggregate is one pairing check, taken as the measured
        approval-evidence check (A #14 over A #8's single verification)."""
        if u['bls']:
            e = u['evidence_minus_balance']
            return EVIDENCE_BLOCKS * e if e else None
        return EVIDENCE_BLOCKS * R_EFF * u['sig'] if u['sig'] else None

    def restart(u, k):
        if not (u['sig'] and u['read']) or aggregates(u) is None:
            return None
        return 550 * (k * u['sig'] + u['read']) + aggregates(u)

    def per_block_restart(u):
        if not u['restart_b_w8']:
            return None
        return u['restart_b_w8'] / 12
    out.append('| DEC-349 scan, worst case per transaction block | `(W − 1)` reads × read | '
               + model(lambda u: (W - 1) * u['read'] if u['read'] else None) + ' |')
    for k in (1, 3, 19):
        out.append(f'| DEC-319 restart, {k} signature{"s" if k > 1 else ""} per block | '
                   f'550 × ({k} sig + read) + 25 aggregates | ' + model(lambda u: restart(u, k)) + ' |')
    out.append('| Restart, measured per-block rate × 550 | W8 restart / 12 × 550 (this fixture mix) | '
               + model(lambda u: per_block_restart(u) * 550 if per_block_restart(u) else None) + ' |')
    out.append('| Below-head walk at depth H | `2H` reads × read | '
               + model(lambda u: 2 * H * u['read'] if u['read'] else None) + ' |')
    out.append('| Ready-entry recount over W headers | `W` reads × read (upper bound; the walk reuses the active-set reads) | '
               + model(lambda u: W * u['read'] if u['read'] else None) + ' |')
    out.append('| Transaction intake (one signature) | measured | ' + model(lambda u: u['tx_accept']) + ' |')
    out.append('| Full pool re-verification after a switch (DEC-375) | 128 × sig | '
               + model(lambda u: MEMPOOL * u['sig'] if u['sig'] else None) + ' |')
    out += ['', 'The 25 aggregates (DEC-396: at most `floor(H/2)` evidence blocks in a restart\'s top `H`) cost',
            '`r_eff = 40` verifications each under Schnorr, and one pairing check each under BLS, taken as the',
            'measured approval-evidence check (A #14 − A #8, 3 signers); a BLS aggregate\'s per-signer cost is',
            'a point addition, small next to the pairing.', '']
    return '\n'.join(out)


def main():
    logs = sys.argv[1:] or [os.path.join(RESULTS, f'{s}.log') for s in SCHEMES
                            if os.path.exists(os.path.join(RESULTS, f'{s}.log'))]
    results = {}
    for path in logs:
        scheme = next((s for s in SCHEMES if os.path.basename(path).startswith(s)), None)
        if scheme:
            results[scheme] = analyze(scheme, parse(path))
    text = report(results)
    path = os.path.join(RESULTS, 'summary.md')
    open(path, 'w').write(text)
    print(text)


if __name__ == '__main__':
    main()
