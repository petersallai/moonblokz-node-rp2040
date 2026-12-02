#!/usr/bin/env python3
"""Story 12.3 RP2040 timing bench, unattended (DEC-414..418).

    bench.py <scheme> [--inputs DIR] [--skip-gen] [--summary-only]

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
# memory.x: the storage region from 800 KiB to the end of the 2 MiB flash.
STORAGE, LENGTH = 0x10000000 + 800 * 1024, 1248 * 1024
INACTIVITY_S = 3600
KINDS = {16: 'block', 17: 'tx', 18: 'support', 32: 'restart', 33: 'erase'}
LINE = re.compile(r'(PAINT \w+|BENCH .*|SEED \d+ us=\d+|M \d+ .*|R \d+ \d+ \d+ \d+ us=\d+|FAIL .*|STACK core0 \d+)\s*$')


def ev(scheme, msg):
    print(f'[{time.strftime("%H:%M:%S")}] {scheme}: {msg}', flush=True)


def generate(scheme, inputs):
    env = dict(os.environ, MOONBLOKZ_BENCH_INPUTS=inputs)
    subprocess.run(['cargo', 'test', '--lib', '--no-default-features', '--features',
                    f'{scheme},block-size-2016', 'bench_inputs', '--', '--ignored'],
                   cwd=CHAIN, env=env, check=True)


def build(scheme, inputs):
    d = os.path.join(inputs, scheme)
    env = dict(os.environ, MOONBLOKZ_BENCH_INPUTS=d,
               MOONBLOKZ_NODE_ZERO_PUBLIC_KEY=os.path.join(d, 'node-zero.pk'))
    subprocess.run(['cargo', 'build', '--release', '--no-default-features', '--features',
                    f'{scheme},bench', '--bin', 'bench'], cwd=NODE, env=env, check=True)
    elf = os.path.join(NODE, 'target', 'thumbv6m-none-eabi', 'release', 'bench')
    os.makedirs(RESULTS, exist_ok=True)
    uf2 = os.path.join(RESULTS, f'{scheme}.uf2')
    subprocess.run(['elf2uf2-rs', elf, uf2], check=True)
    erase = os.path.join(RESULTS, f'{scheme}.erase.uf2')
    append_erase(uf2, erase)
    return erase


def append_erase(src, dst):
    """The firmware UF2 plus 0xFF blocks over the storage region (one copy)."""
    m0_, m1_, mend, = 0x0A324655, 0x9E5D5157, 0x0AB16F30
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
    p = glob.glob('/dev/cu.usbmodem*')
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
    if not os.path.isdir(VOL):
        fd = open_port(10)
        os.write(fd, b'/BS\r')
        os.close(fd)
        if not wait_for(lambda: os.path.isdir(VOL), 30):
            sys.exit('FAILED: RPI-RP2 did not appear after /BS')
    for attempt in range(3):
        time.sleep(2)  # a freshly mounted drive may not take writes yet
        subprocess.run(['cp', '-X', uf2, VOL + '/'], stderr=subprocess.DEVNULL)
        if wait_for(lambda: not os.path.isdir(VOL), 60):
            ev(scheme, 'flashed')
            return
        ev(scheme, f'copy attempt {attempt + 1} did not take; retrying')
    sys.exit('FAILED: the UF2 copy never took')


def collect(scheme, log_path):
    fd = open_port()
    ev(scheme, 'console open')
    buf, last = b'', time.time()
    with open(log_path, 'w') as log:
        while time.time() - last < INACTIVITY_S:
            try:
                r, _, _ = select.select([fd], [], [], 0.5)
                chunk = os.read(fd, 4096) if r else b''
            except OSError:
                chunk = None
            if chunk is None or (r and chunk == b''):
                os.close(fd)  # re-enumeration (a reset): reopen
                fd = open_port()
                ev(scheme, 'port reopened (the board reset?)')
                continue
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
                if body.startswith(('M ', 'FAIL', 'BENCH', 'STACK', 'PAINT')):
                    ev(scheme, body)
                if body.startswith('FAIL'):
                    return False
                if body == 'BENCH done':
                    return True
    ev(scheme, f'FAILED: no bench line for {INACTIVITY_S} s')
    return False


def summarize(scheme, log_path):
    phases, current, seed, stack = [], None, [], None
    for text in open(log_path):
        m = LINE.search(text)
        if not m:
            continue
        f = m.group(1).split()
        if f[0] == 'SEED':
            seed.append(int(f[2][3:]))
        elif f[0] == 'M':
            current = {'label': ' '.join(f[2:]), 'rows': []}
            phases.append(current)
        elif f[0] == 'R':
            if current is None:
                current = {'label': '(before the first mark)', 'rows': []}
                phases.append(current)
            current['rows'].append((int(f[1]), int(f[2]), int(f[3]), int(f[4]), int(f[5][3:])))
        elif f[0] == 'STACK':
            stack = int(f[2])
    out = [f'# Story 12.3 bench — {scheme}', '',
           f'Source log: `{os.path.basename(log_path)}`. Times in µs (1 µs embassy timer).', '']
    if seed:
        out += [f'Node-seed derivation ({len(seed)} runs): min {min(seed)}, median '
                f'{statistics.median(seed)}, max {max(seed)}', '']
    if stack is not None:
        out += [f'Core 0 painted high-water: {stack} B', '']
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
    path = os.path.join(RESULTS, f'{scheme}.summary.md')
    open(path, 'w').write('\n'.join(out))
    ev(scheme, f'summary: {path}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('scheme', choices=['schnorr', 'bls-min-sig', 'bls-min-pk'])
    ap.add_argument('--inputs', default=os.path.join(NODE, 'target', 'bench-inputs'))
    ap.add_argument('--skip-gen', action='store_true')
    ap.add_argument('--summary-only', action='store_true')
    a = ap.parse_args()
    os.makedirs(RESULTS, exist_ok=True)
    log_path = os.path.join(RESULTS, f'{a.scheme}.log')
    if not a.summary_only:
        if not a.skip_gen:
            generate(a.scheme, os.path.abspath(a.inputs))
        uf2 = build(a.scheme, os.path.abspath(a.inputs))
        flash(a.scheme, uf2)
        ok = collect(a.scheme, log_path)
        summarize(a.scheme, log_path)
        sys.exit(0 if ok else 1)
    summarize(a.scheme, log_path)


if __name__ == '__main__':
    main()
