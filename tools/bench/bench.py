#!/usr/bin/env python3
"""Story 12.3 RP2040 timing bench, unattended (DEC-414..418).

    bench.py <scheme> [--inputs DIR] [--variant evidence|creation] [--tag NAME] [--port DEV]
             [--skip-gen] [--summary-only]

`--variant evidence` runs the inputs in DIR/<scheme>/evidence/ (D9: the approval
evidence check at two signer counts); `--variant creation` runs Story 12.5's
creation and registry inputs in DIR/<scheme>/creation/, and the summary checks
every `next=` against the host self-check's `counts.tsv` (a mismatch fails); `--tag NAME` names the results
`<scheme>[-<variant>]-<NAME>` (D10: repeated runs); `--port` picks the console
when more than one board is attached.

Steps, for one scheme (schnorr | bls-min-sig | bls-min-pk):
  1. generate the bench inputs with moonblokz-blockchain's ignored
     `bench_inputs` test into DIR/<scheme>/ (inputs.bin, node-zero.pk);
  2. build the `bench` binary against them and make one UF2 that also writes
     0xFF over the storage region (the bench erases it itself, too);
  3. /BS (BOOTSEL) over the console when the board runs, copy the UF2;
  4. collect the console until `BENCH done` or `FAIL`, with an inactivity
     deadline (a BLS record can take minutes), to results/<scheme>.log;
  5. write results/<scheme>.summary.md: per phase (MARK), the records' kinds,
     outcomes and times (count, min, median, max).

No key is printed: the bench logs node ids only. Close any `screen` on the
port first.
"""
import argparse, glob, os, re, select, statistics, struct, subprocess, sys, termios, time, tty

HERE = os.path.dirname(os.path.abspath(__file__))
NODE = os.path.abspath(os.path.join(HERE, '..', '..'))
CHAIN = os.path.abspath(os.path.join(NODE, '..', 'moonblokz-blockchain'))
RESULTS = os.path.join(HERE, 'results')
VOL = '/Volumes/RPI-RP2'
INACTIVITY_S = 3600
KINDS = {16: 'block', 17: 'tx', 18: 'support', 19: 'tick', 32: 'restart', 33: 'erase'}
# Story 12.5 adds `SIGN`, `I` (a later identity), `C` (a session clock offset)
# and the `next=` suffix of an `R` line inside a clock session.
LINE = re.compile(r'(PAINT \w+|WARN .*|BENCH .*|SEED \d+ us=\d+|SIGN \d+ us=\d+|M \d+ .*|I \d+ node=\d+|'
                  r'C \d+ \d+|R \d+ \d+ \d+ \d+ us=\d+(?: next=(?:-?\d+|idle))?|FAIL .*|STACK core0 \d+)\s*$')
PORT = None


def storage_region():
    """The storage region (start address, length) from memory.x, so the erase
    UF2 follows the linker script."""
    text = open(os.path.join(NODE, 'memory.x')).read()

    def size(expr):
        expr = expr.strip().replace('K', '*1024').replace('M', '*1024*1024')
        if not re.fullmatch(r'[0-9a-fA-Fx*+\- ]+', expr):
            sys.exit(f'memory.x: cannot read size {expr!r}')
        return eval(expr)  # digits, hex and + - * only (checked above)

    m = re.search(r'FLASH\s*:\s*ORIGIN\s*=\s*(0x[0-9a-fA-F]+)\s*,\s*LENGTH\s*=\s*([^\n]+)', text)
    st = re.search(r'STORAGE\s*:\s*ORIGIN\s*=\s*ORIGIN\(FLASH\)\s*\+\s*LENGTH\(FLASH\)\s*,\s*LENGTH\s*=\s*([^\n]+)', text)
    if not m or not st:
        sys.exit('memory.x: FLASH / STORAGE regions not found in the expected form')
    return int(m.group(1), 16) + size(m.group(2)), size(st.group(1))


def ev(scheme, msg):
    print(f'[{time.strftime("%H:%M:%S")}] {scheme}: {msg}', flush=True)


def generate(scheme, inputs):
    env = dict(os.environ, MOONBLOKZ_BENCH_INPUTS=inputs)
    subprocess.run(['cargo', 'test', '--release', '--lib', '--no-default-features', '--features',
                    f'{scheme},block-size-2015', 'bench_inputs', '--', '--ignored'],
                   cwd=CHAIN, env=env, check=True)


def build(scheme, d, name):
    env = dict(os.environ, MOONBLOKZ_BENCH_INPUTS=d,
               MOONBLOKZ_NODE_ZERO_PUBLIC_KEY=os.path.join(d, 'node-zero.pk'))
    subprocess.run(['cargo', 'build', '--release', '--no-default-features', '--features',
                    f'{scheme},bench', '--bin', 'bench'], cwd=NODE, env=env, check=True)
    target = os.environ.get('CARGO_TARGET_DIR', os.path.join(NODE, 'target'))
    elf = os.path.join(target, 'thumbv6m-none-eabi', 'release', 'bench')
    os.makedirs(RESULTS, exist_ok=True)
    uf2 = os.path.join(RESULTS, f'{name}.uf2')
    subprocess.run(['elf2uf2-rs', elf, uf2], check=True)
    erase = os.path.join(RESULTS, f'{name}.erase.uf2')
    append_erase(uf2, erase)
    return erase


def append_erase(src, dst):
    """The firmware UF2 plus 0xFF blocks over the storage region (one copy)."""
    m0_, m1_, mend, = 0x0A324655, 0x9E5D5157, 0x0AB16F30
    STORAGE, LENGTH = storage_region()
    data = open(src, 'rb').read()
    blocks = []
    for i in range(0, len(data), 512):
        b = data[i:i + 512]
        m0, m1, flags, addr, size, _, _, fam = struct.unpack('<8I', b[:32])
        assert (m0, m1) == (m0_, m1_) and struct.unpack('<I', b[508:])[0] == mend
        assert not (STORAGE <= addr < STORAGE + LENGTH), 'firmware overlaps storage'
        blocks.append((flags, addr, size, fam, b[32:32 + 476]))
    fam = blocks[0][3]
    for addr in range(STORAGE, STORAGE + LENGTH, 256):
        blocks.append((0x2000, addr, 256, fam, b'\xff' * 256 + b'\x00' * 220))
    out = bytearray()
    for no, (flags, addr, size, fam, payload) in enumerate(blocks):
        out += struct.pack('<8I', m0_, m1_, flags, addr, size, no, len(blocks), fam)
        out += payload + struct.pack('<I', mend)
    open(dst, 'wb').write(out)


def port():
    if PORT:
        return PORT if os.path.exists(PORT) else None
    p = glob.glob('/dev/cu.usbmodem*')
    if len(p) > 1:
        sys.exit(f'FAILED: more than one board attached ({", ".join(p)}); name one with --port')
    return p[0] if p else None


def wait_for(cond, timeout):
    end = time.time() + timeout
    while time.time() < end:
        if cond():
            return True
        time.sleep(0.2)
    return False


def open_port(timeout=120):
    if not wait_for(lambda: port() is not None, timeout):
        sys.exit('FAILED: no serial port')
    time.sleep(0.3)
    fd = os.open(port(), os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
    tty.setraw(fd)
    attrs = termios.tcgetattr(fd)
    attrs[4] = attrs[5] = termios.B115200
    termios.tcsetattr(fd, termios.TCSANOW, attrs)
    return fd


def flash(scheme, uf2):
    # `/BS` can take tens of seconds while Core 0 is inside a BLS verification
    # (2026-12-02): wait 60 s, sending it once more half way.
    for attempt in range(2):
        if os.path.isdir(VOL):
            break
        try:
            fd = open_port(10)
            os.write(fd, b'/BS\r')
            os.close(fd)
        except OSError:
            pass  # the board is already re-enumerating
        if wait_for(lambda: os.path.isdir(VOL), 30):
            break
    if not os.path.isdir(VOL):
        sys.exit('FAILED: RPI-RP2 did not appear after /BS (replug holding BOOTSEL)')
    for attempt in range(3):
        time.sleep(2)  # a freshly mounted drive may not take writes yet
        subprocess.run(['cp', '-X', uf2, VOL + '/'], stderr=subprocess.DEVNULL)
        if wait_for(lambda: not os.path.isdir(VOL), 60):
            ev(scheme, 'flashed')
            return
        ev(scheme, f'copy attempt {attempt + 1} did not take; retrying')
    sys.exit('FAILED: the UF2 copy never took')


def collect(scheme, log_path):
    """Collects one run. A reset (re-enumeration, a second `BENCH start`, or a
    record index that does not advance by one) fails the run: the bench would
    replay from the start and the log would mix two runs. At `BENCH done` every
    record index 1..records−1 must have been seen (a dropped console line
    fails it). Every failure prints the last bench line."""
    fd = open_port()
    ev(scheme, 'console open')
    buf, last, last_line = b'', time.time(), '(none)'
    records, expect_idx = None, 1

    def failed(why):
        ev(scheme, f'FAILED: {why}; last line: {last_line}')
        return False

    with open(log_path, 'w') as log:
        while time.time() - last < INACTIVITY_S:
            try:
                r, _, _ = select.select([fd], [], [], 0.5)
                chunk = os.read(fd, 4096) if r else b''
            except OSError:
                chunk = None
            if chunk is None or (r and chunk == b''):
                return failed('the console closed (the board reset or dropped off USB)')
            buf += chunk
            while b'\n' in buf:
                raw, buf = buf.split(b'\n', 1)
                text = raw.decode(errors='replace').rstrip('\r')
                log.write(text + '\n')
                log.flush()
                m = LINE.search(text)
                if not m:
                    continue
                last = time.time()
                body = m.group(1)
                if body.startswith(('M ', 'I ', 'FAIL', 'BENCH', 'STACK', 'PAINT', 'WARN')):
                    ev(scheme, body)
                if body.startswith('BENCH start'):
                    if records is not None:
                        return failed('a second BENCH start (the board reset)')
                    records = int(body.split('records=')[1])
                elif body.startswith(('M ', 'R ', 'I ', 'C ')):
                    idx = int(body.split()[1])
                    if idx != expect_idx:
                        return failed(f'record {expect_idx} expected, {idx} seen (a lost line or a reset)')
                    expect_idx += 1
                if body.startswith('FAIL'):
                    return failed('the bench reported a failure')
                if body == 'BENCH done':
                    if records is None or expect_idx != records:
                        return failed(f'BENCH done after {expect_idx - 1} of {records} records')
                    return True
                last_line = body
    return failed(f'no bench line for {INACTIVITY_S} s')


def host_next(counts_path):
    """Story 12.5: the host self-check's `next` per record index from
    `counts.tsv` (its last column; `-` outside clock sessions); None when the
    file or its `next` column is missing."""
    if not os.path.exists(counts_path):
        return None
    rows = [line.rstrip('\n').split('\t') for line in open(counts_path)]
    if not rows or rows[0][-1] != 'next':
        return None
    return {int(r[0]): r[-1] for r in rows[1:] if r[-1] != '-'}


def summarize(scheme, log_path):
    """Writes the summary; returns False when a board `next=` differs from
    the host's (Story 12.5)."""
    phases, current, seed, sign, stack = [], None, [], [], None
    board_next = {}
    for text in open(log_path):
        m = LINE.search(text)
        if not m:
            continue
        f = m.group(1).split()
        if f[0] == 'SEED':
            seed.append(int(f[2][3:]))
        elif f[0] == 'SIGN':
            sign.append(int(f[2][3:]))
        elif f[0] == 'M':
            current = {'label': ' '.join(f[2:]), 'rows': []}
            phases.append(current)
        elif f[0] == 'R':
            if current is None:
                current = {'label': '(before the first mark)', 'rows': []}
                phases.append(current)
            current['rows'].append((int(f[1]), int(f[2]), int(f[3]), int(f[4]), int(f[5][3:])))
            if len(f) > 6:
                board_next[int(f[1])] = f[6][len('next='):]
        elif f[0] == 'STACK':
            stack = int(f[2])
    out = [f'# RP2040 timing bench — {scheme}', '',
           f'Source log: `{os.path.basename(log_path)}`. Times in µs (1 µs embassy timer).', '']
    if seed:
        out += [f'Node-seed derivation ({len(seed)} runs): min {min(seed)}, median '
                f'{statistics.median(seed)}, max {max(seed)}', '']
    if sign:
        out += [f'Signing, one `CryptoTrait::sign` ({len(sign)} runs): min {min(sign)}, median '
                f'{statistics.median(sign)}, max {max(sign)}', '']
    if stack is not None:
        out += [f'Core 0 painted high-water: {stack} B', '']
    host = host_next(os.path.splitext(log_path)[0] + '.counts.tsv')
    mismatches = []
    if host is None and (board_next or '-creation' in os.path.basename(log_path)):
        # A run that prints `next=` (or the variant that must) needs the host's column.
        mismatches = [(None, 'next= printed', 'no counts.tsv next column')]
        out += ['NextCall check: FAILED, the host `counts.tsv` or its `next` column is missing.', '']
    elif host is not None:
        # Both directions: a host value the board did not print, and a board
        # `next=` where the host wrote `-`.
        keys = sorted(set(host) | set(board_next))
        mismatches = [(i, board_next.get(i), host.get(i)) for i in keys if board_next.get(i) != host.get(i)]
        out += [f'NextCall check against the host self-check: {len(keys) - len(mismatches)} of '
                f'{len(keys)} records match.', '']
        out += [f'- record {i}: board `{b}`, host `{h}`' for i, b, h in mismatches[:20]]
        if mismatches:
            out.append('')
    out += ['| Phase | Kind | n | outcomes | min | median | max | records |',
            '|---|---|---:|---|---:|---:|---:|---|']
    for p in phases:
        by_kind = {}
        for idx, kind, _, got, us in p['rows']:
            by_kind.setdefault(kind, []).append((idx, got, us))
        for kind, rows in sorted(by_kind.items()):
            t = [r[2] for r in rows]
            outcomes = ','.join(sorted({str(r[1]) for r in rows}))
            idxs = f'{rows[0][0]}..{rows[-1][0]}'
            out.append(f"| {p['label']} | {KINDS.get(kind, kind)} | {len(t)} | {outcomes} | "
                       f'{min(t)} | {statistics.median(t)} | {max(t)} | {idxs} |')
    out += ['', 'Per-record times are in the log (`R <idx> <kind> <expect> <got> us=<t>`).', '']
    path = os.path.splitext(log_path)[0] + '.summary.md'
    open(path, 'w').write('\n'.join(out))
    ev(scheme, f'summary: {path}')
    if mismatches:
        ev(scheme, f'FAILED: {len(mismatches)} NextCall mismatches against the host')
    return not mismatches


def main():
    global PORT
    ap = argparse.ArgumentParser()
    ap.add_argument('scheme', choices=['schnorr', 'bls-min-sig', 'bls-min-pk'])
    ap.add_argument('--inputs', default=os.path.join(NODE, 'target', 'bench-inputs'))
    ap.add_argument('--variant', choices=['evidence', 'creation'])
    ap.add_argument('--tag')
    ap.add_argument('--port')
    ap.add_argument('--skip-gen', action='store_true')
    ap.add_argument('--summary-only', action='store_true')
    a = ap.parse_args()
    PORT = a.port
    os.makedirs(RESULTS, exist_ok=True)
    name = '-'.join(x for x in (a.scheme, a.variant, a.tag) if x)
    log_path = os.path.join(RESULTS, f'{name}.log')
    inputs = os.path.join(os.path.abspath(a.inputs), a.scheme, *( [a.variant] if a.variant else []))
    if not a.summary_only:
        if not a.skip_gen:
            generate(a.scheme, os.path.abspath(a.inputs))
        uf2 = build(a.scheme, inputs, name)
        counts = os.path.join(inputs, 'counts.tsv')
        if os.path.exists(counts):
            open(os.path.join(RESULTS, f'{name}.counts.tsv'), 'w').write(open(counts).read())
        flash(name, uf2)
        ok = collect(name, log_path)
        ok = summarize(name, log_path) and ok
        sys.exit(0 if ok else 1)
    sys.exit(0 if summarize(name, log_path) else 1)


if __name__ == '__main__':
    main()
