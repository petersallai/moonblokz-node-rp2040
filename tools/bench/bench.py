#!/usr/bin/env python3
"""Story 12.3 RP2040 timing bench, unattended (DEC-414..418).

    bench.py <scheme> [--inputs DIR] [--variant evidence|creation|parity] [--tag NAME] [--port DEV]
             [--skip-gen] [--summary-only]
    bench.py <scheme> --emulated|--logging [--variant main|evidence|creation|parity]

`--variant evidence` runs the inputs in DIR/<scheme>/evidence/ (D9: the approval
evidence check at two signer counts); `--variant creation` runs Story 12.5's
creation and registry inputs in DIR/<scheme>/creation/, and the summary checks
every `next=` against the host self-check's `counts.tsv` (a mismatch fails); `--tag NAME` names the results
`<scheme>[-<variant>]-<NAME>` (D10: repeated runs); `--port` picks the console
when more than one board is attached.

Story 11.5: every answer has a digest. The expected ones come from the same
replay on this computer (`tools/parity`), and the summary compares them with the
board's in both directions: a digest that differs or is missing on one side fails
the run. `--variant parity` runs the sessions made for this comparison.
`--emulated` compares with a 32-bit processor emulated by QEMU instead of a
board: all variants side by side, or the one named. `--logging` compares with the
replay that writes the blockchain's log records, on this computer; a replay that
writes none fails.

What this script finds during a run is added to the log as `# host:` lines, so
`--summary-only` does not take a run that failed for a good one.

Steps with a board, for one scheme (schnorr | bls-min-sig | bls-min-pk):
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
import argparse, concurrent.futures, glob, os, re, select, statistics, struct, subprocess, sys, termios, time, tty

HERE = os.path.dirname(os.path.abspath(__file__))
NODE = os.path.abspath(os.path.join(HERE, '..', '..'))
CHAIN = os.path.abspath(os.path.join(NODE, '..', 'moonblokz-blockchain'))
RESULTS = os.path.join(HERE, 'results')
VOL = '/Volumes/RPI-RP2'
INACTIVITY_S = 3600
PARITY = os.path.join(NODE, 'tools', 'parity')
KINDS = {16: 'block', 17: 'tx', 18: 'support', 19: 'tick', 20: 'genesis', 21: 'local tx', 22: 'request',
         23: 'stored', 24: 'state', 25: 'balance', 26: 'utxos', 27: 'by hash', 28: 'by sequence',
         32: 'restart', 33: 'erase'}
VARIANTS = ['main', 'evidence', 'creation', 'parity']
EMULATED_S = 1800  # one BLS creation run takes about 12 minutes
# Story 12.5 adds `SIGN`, `I` (a later identity), `C` (a session clock offset)
# and the `next=` suffix of an `R` line inside a clock session.
LINE = re.compile(r'(PAINT \w+|RESET .*|WARN .*|BENCH .*|SEED \d+ us=\d+|SIGN \d+ us=\d+|M \d+ .*|I \d+ node=\d+|'
                  r'C \d+ \d+|R \d+ \d+ \d+ \d+ us=\d+(?: next=(?:-?\d+|idle))?(?: d=[0-9a-f]{8})?|DIGEST [0-9a-f]{8}|'
                  r'LINE \w+ us=\d+|FAIL .*|STACK core0 \d+)\s*$')
PORT = None
# The last line this script adds to the log of a good run.
PASSED = 'run passed'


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


def replay_program(scheme, d, target, logging=False):
    """Builds `tools/parity` against the inputs in `d`; the program."""
    out = os.path.join(NODE, 'target', 'parity', '-'.join(
        [scheme, os.path.basename(d), 'log' if logging else 'plain']))
    env = dict(os.environ, MOONBLOKZ_BENCH_INPUTS=d, CARGO_TARGET_DIR=out)
    features = scheme + (',logging' if logging else '')
    subprocess.run(['cargo', 'build', '--quiet', '--release', '--no-default-features', '--features',
                    features, '--target', target], cwd=PARITY, env=env, check=True)
    return os.path.join(out, target, 'release', 'parity')


def host_target():
    text = subprocess.run(['rustc', '-vV'], capture_output=True, text=True, check=True).stdout
    return re.search(r'^host: (\S+)$', text, re.M).group(1)


def answers(text):
    """The answers of a replay, `{record index: (kind, code, next, digest)}`, and
    under `None` the digest over all; a line without a digest is left out."""
    out = {}
    for line in text.splitlines():
        m = re.search(r'\bR (\d+) (\d+) \d+ (\d+) us=\d+(?: next=(\S+))? d=([0-9a-f]{8})\s*$', line)
        if m:
            out[int(m.group(1))] = m.groups()[1:]
        m = re.search(r'\bDIGEST ([0-9a-f]{8})\s*$', line)
        if m:
            out[None] = m.group(1)
    return out


def count(found):
    return sum(record is not None for record in found)


def differences(expected, seen):
    """The records whose answers differ or stand on one side only."""
    keys = sorted(set(expected) | set(seen), key=lambda k: (k is None, k or 0))
    found = [(k, expected.get(k), seen.get(k)) for k in keys if expected.get(k) != seen.get(k)]
    if None not in expected or count(expected) == 0:
        found.append(('expected answers', 'at least one and a digest over all', None))
    return found


def replay_here(scheme, d, logging=False):
    """The replay's output on this computer."""
    program = replay_program(scheme, d, host_target(), logging)
    run = subprocess.run([program], capture_output=True, text=True, timeout=EMULATED_S)
    if run.returncode:
        sys.exit(f'FAILED: the replay ended with {run.returncode}: {run.stderr[-300:]}')
    return run.stdout


def replay_emulated(scheme, d):
    """The replay's output on QEMU's `mps2-an385`; semihosting writes to stderr."""
    program = replay_program(scheme, d, 'thumbv6m-none-eabi')
    run = subprocess.run(['qemu-system-arm', '-M', 'mps2-an385', '-nographic', '-semihosting-config',
                          'enable=on,target=native', '-kernel', program],
                         stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         text=True, timeout=EMULATED_S)
    if run.returncode:
        sys.exit(f'FAILED: QEMU ended with {run.returncode}: {run.stdout[-300:]}')
    return run.stdout


def logged(text):
    """How many log records the replay on this computer made."""
    return int(re.search(r'^LOGGED (\d+)$', text, re.M).group(1))


def compare_without_board(scheme, inputs, variants, logging):
    """Every answer of the variants, here and on the emulated processor (or here
    with log records); True when all are equal."""
    def one(variant):
        start = time.time()
        d = variant_dir(inputs, scheme, variant)
        plain = replay_here(scheme, d)
        other = replay_here(scheme, d, True) if logging else replay_emulated(scheme, d)
        expected = answers(plain)
        found = differences(expected, answers(other))
        if logging and logged(other) <= logged(plain):
            found.append(('log records', logged(plain), logged(other)))
        return variant, count(expected), found, time.time() - start

    ok = True
    with concurrent.futures.ThreadPoolExecutor() as pool:
        for variant, many, found, seconds in pool.map(one, variants):
            against = 'with log records' if logging else 'emulated'
            ev(scheme, f'{variant}: {many} answers, {against}, {len(found)} differ, {seconds:.0f} s')
            for record, here, there in found[:10]:
                ev(scheme, f'  {variant} {record}: here {here}, there {there}')
            ok = ok and not found
    return ok


def variant_dir(inputs, scheme, variant):
    return os.path.join(inputs, scheme, *([] if variant in (None, 'main') else [variant]))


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

    def lost(why):
        """The console is gone: the bench says why it starts again."""
        failed(why)
        try:
            again, text, end = open_port(30), b'', time.time() + 15
            while time.time() < end and b'BENCH start' not in text:
                if select.select([again], [], [], 0.5)[0]:
                    text += os.read(again, 4096)
            os.close(again)
        except (OSError, SystemExit) as gone:
            text = str(gone).encode()
        reason = re.search(r'RESET .*', text.decode(errors='replace'))
        reason = reason.group(0).strip() if reason else 'it did not say why it started again'
        ev(scheme, reason)
        log.write(f'\n# host: {why}: {reason}\n')
        return False

    with open(log_path, 'w') as log:
        while time.time() - last < INACTIVITY_S:
            try:
                r, _, _ = select.select([fd], [], [], 0.5)
                chunk = os.read(fd, 4096) if r else b''
            except OSError:
                chunk = None
            if chunk is None or (r and chunk == b''):
                return lost('the console closed (the board reset or dropped off USB)')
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
                if body.startswith(('M ', 'I ', 'FAIL', 'BENCH', 'STACK', 'PAINT', 'WARN', 'RESET')):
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
                    try:
                        return check_commands(scheme, fd, log)
                    except (OSError, SystemExit) as gone:
                        return failed(f'the console was lost during the commands: {gone}')
                last_line = body
    return failed(f'no bench line for {INACTIVITY_S} s')


def check_commands(scheme, fd, log):
    """Story 11.5 AC5: the console's level commands on the `LEVEL` lines the
    bench writes after its end, then a closed port. False if a command does not
    do what it says; the closed port is only reported."""
    LEVELS = ['error', 'warn', 'info', 'debug', 'trace']

    def heard(seconds):
        text, end = b'', time.time() + seconds
        while time.time() < end:
            if select.select([fd], [], [], 0.1)[0]:
                text += os.read(fd, 4096)
        text = text.decode(errors='replace')
        log.write(text)
        return text

    ok = True
    for command, expected in [('/LT', 5), ('/LD', 4), ('/LI', 3), ('/LW', 2), ('/LE', 1), ('/LO', 0),
                              ('/LI', 3), ('/LM bench,W', 2), ('/LM bench,-', 3)]:
        os.write(fd, command.encode() + b'\r')
        heard(1)
        seen = {w for w in LEVELS if f'LEVEL {w}' in heard(1)}
        good = seen == set(LEVELS[:expected])
        verdict = 'as it says' if good else f'FAILED, seen {sorted(seen)}'
        ev(scheme, f'console {command}: {verdict}')
        log.write(f'\n# host: {command}: {verdict}\n')
        ok = ok and good
    os.close(fd)
    time.sleep(10)
    fd = open_port()
    lost = re.findall(r'(\d+) lines lost', heard(3))
    closed = 'lost lines counted: ' + ', '.join(lost) if lost else 'no notice (reported only)'
    ev(scheme, f'console closed for 10 s: {closed}')
    log.write(f'\n# host: closed for 10 s: {closed}\n')
    os.close(fd)
    return ok


def console_report(text):
    """Story 11.5 AC5: the lines the bench writes for the console's sake; the
    report and whether they are right. A line that is missing fails."""
    lines = [line.rstrip('\r') for line in text.splitlines()]

    def at(needle):
        return next((i for i, line in enumerate(lines) if needle in line), None)

    first, end, long = at('HEAD 100 '), at('BURST end sent='), at(' LONG x')
    room = [int(t) for t in re.findall(r'LINE room us=(\d+)', text)]
    burst = [int(t) for t in re.findall(r'LINE burst us=(\d+)', text)]
    # Absent in the logs of the first runs, whose cheaper line filled the queue at once.
    gone = [int(t) for t in re.findall(r'LINE lost us=(\d+)', text)]
    if None in (first, end, long) or (len(room), len(burst)) != (8, 60) or len(gone) not in (0, 8):
        return ['Console lines: FAILED, some are missing.', ''], False
    part = lines[first:end + 1]
    arrived = sum('HEAD ' in line for line in part)
    notices = [(i, int(m.group(2)), m.group(1)) for i, line in enumerate(part)
               for m in [re.search(r'\[(\w+)\].* (\d+) lines lost$', line)] if m]
    sent = int(lines[end].split('sent=')[1])
    lost = sum(n for _, n, _ in notices)
    checks = [('lost lines are counted', bool(notices) and arrived + lost == sent),
              ('a notice stands before a line and has its level',
               part[-2:-1] != [] and '[WARN]' in part[-2] and part[-2].endswith('lines lost')
               and all(f'[{level}]' in part[i + 1] for i, _, level in notices)),
              ('a long line is cut and ended',
               lines[long].endswith('x...') and lines[long + 1:long + 2] == ['[INFO] bench: AFTER long'])]
    # The last lost line is not among the times of the burst.
    fast = gone or sorted(burst)[:lost - 1]
    full = f'median {statistics.median(fast)} µs' if fast else 'not measured'
    out = [f'Head line on the console, room in the queue: median {statistics.median(room)} µs '
           f'(max {max(room)}); full queue: {full}, '
           f'{lost} of {sent} lines lost.', '']
    out += [f'- {name}: {"yes" if good else "FAILED"}' for name, good in checks] + ['']
    return out, all(good for _, good in checks)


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
    the host's (Story 12.5), an answer from the expected one, or a console
    check fails (Story 11.5). A log from before 11.5 has no digests."""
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
                if f[6].startswith('next='):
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
    digests = answers(open(log_path).read())
    if host is None and ((board_next and not digests) or '-creation' in os.path.basename(log_path)):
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
    ok = True
    expected_path = os.path.splitext(log_path)[0] + '.expected'
    expected = answers(open(expected_path).read()) if os.path.exists(expected_path) else {}
    if expected or digests:
        found = differences(expected, digests)
        ok = not found
        out += [f'Answers against the replay on the computer: {count(digests)} on the board, '
                f'{len(found)} differ or are missing.', '']
        out += [f'- record {i}: board `{b}`, computer `{h}`' for i, h, b in found[:20]] + ['']
        ev(scheme, f'{count(digests)} answers, {len(found)} differ from the computer\'s')
    host_lines = re.findall(r'^# host: (.*)$', open(log_path).read(), re.M)
    if expected or digests:  # a log of 11.5
        good = PASSED in host_lines
        out += ['What the script saw:', ''] + [f'- {text}' for text in host_lines]
        out += [] if good else ['- FAILED: the log does not say that the run passed']
        out.append('')
        if not good:
            ev(scheme, 'FAILED: the log does not say that the run passed')
        ok = ok and good
    elif 'BENCH done' not in open(log_path).read():
        out += ['FAILED: the run did not end.', '']
        ev(scheme, 'FAILED: the run did not end')
        ok = False
    if digests:
        console = console_report(open(log_path).read())
        out += console[0]
        ok = ok and console[1]
        ev(scheme, 'console lines: ' + ('as expected' if console[1] else 'FAILED, see the summary'))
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
    return ok and not mismatches


def main():
    global PORT
    ap = argparse.ArgumentParser()
    ap.add_argument('scheme', choices=['schnorr', 'bls-min-sig', 'bls-min-pk'])
    ap.add_argument('--inputs', default=os.path.join(NODE, 'target', 'bench-inputs'))
    ap.add_argument('--variant', choices=VARIANTS)
    without_board = ap.add_mutually_exclusive_group()
    without_board.add_argument('--emulated', action='store_true')
    without_board.add_argument('--logging', action='store_true')
    ap.add_argument('--tag')
    ap.add_argument('--port')
    ap.add_argument('--skip-gen', action='store_true')
    ap.add_argument('--summary-only', action='store_true')
    a = ap.parse_args()
    PORT = a.port
    if a.emulated or a.logging:
        if not a.skip_gen:
            generate(a.scheme, os.path.abspath(a.inputs))
        variants = [a.variant] if a.variant else VARIANTS
        ok = compare_without_board(a.scheme, os.path.abspath(a.inputs), variants, a.logging)
        sys.exit(0 if ok else 1)
    os.makedirs(RESULTS, exist_ok=True)
    name = '-'.join(x for x in (a.scheme, a.variant if a.variant != 'main' else None, a.tag) if x)
    log_path = os.path.join(RESULTS, f'{name}.log')
    inputs = variant_dir(os.path.abspath(a.inputs), a.scheme, a.variant)
    if not a.summary_only:
        # Nothing of an earlier run of this name may stand beside the new one.
        for end in ('log', 'expected', 'counts.tsv', 'summary.md'):
            if os.path.exists(old := os.path.join(RESULTS, f'{name}.{end}')):
                os.remove(old)
        if not a.skip_gen:
            generate(a.scheme, os.path.abspath(a.inputs))
        open(os.path.join(RESULTS, f'{name}.expected'), 'w').write(replay_here(a.scheme, inputs))
        uf2 = build(a.scheme, inputs, name)
        counts = os.path.join(inputs, 'counts.tsv')
        if os.path.exists(counts):
            open(os.path.join(RESULTS, f'{name}.counts.tsv'), 'w').write(open(counts).read())
        flash(name, uf2)
        ok = collect(name, log_path)
        if ok:
            open(log_path, 'a').write(f'\n# host: {PASSED}\n')
        ok = summarize(name, log_path) and ok
        sys.exit(0 if ok else 1)
    sys.exit(0 if summarize(name, log_path) else 1)


if __name__ == '__main__':
    main()
