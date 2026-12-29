#!/usr/bin/env python3
"""Tests of the comparison and the console report in bench.py (Story 11.5), on
made-up logs: `python3 tools/bench/test_bench.py`."""
import io, os, tempfile, unittest
from contextlib import redirect_stdout

import bench

LOG = '''[INFO] bench: R 3 16 2 2 us=812 d=0123abcd
[INFO] bench: R 5 19 0 1 us=90 next=-15 d=89abcdef
[INFO] bench: DIGEST 00c0ffee
'''


class Comparison(unittest.TestCase):
    def setUp(self):
        self.expected = bench.answers(LOG)

    def test_equal_answers(self):
        self.assertEqual(self.expected, {3: ('16', '2', None, '0123abcd'),
                                         5: ('19', '1', '-15', '89abcdef'), None: '00c0ffee'})
        slower = LOG.replace('us=812', 'us=9')
        self.assertEqual(bench.differences(self.expected, bench.answers(slower)), [])

    def test_every_difference_is_found(self):
        for old, new in [('0123abcd', '0123abce'), ('next=-15', 'next=15'), ('R 3 16 2 2', 'R 3 16 2 3'),
                         ('R 5 19', 'R 5 18'), ('00c0ffee', '00c0ffef'), ('R 3 ', 'R 4 ')]:
            seen = bench.answers(LOG.replace(old, new))
            self.assertTrue(bench.differences(self.expected, seen), old)

    def test_a_missing_digest_fails_on_either_side(self):
        for gone in [' d=0123abcd', '[INFO] bench: DIGEST 00c0ffee\n', LOG]:
            less = bench.answers(LOG.replace(gone, ''))
            self.assertTrue(bench.differences(self.expected, less), gone)
            self.assertTrue(bench.differences(less, self.expected), gone)
        self.assertTrue(bench.differences({}, {}))

    def test_nothing_compared_is_no_success(self):
        empty = bench.answers('DIGEST 00000000')
        self.assertTrue(bench.differences(empty, empty))
        self.assertEqual(bench.count(empty), 0)


class Console(unittest.TestCase):
    def log(self, notice='[WARN] rp_usb_console: 58 lines lost', long='LONG xx...'):
        return '\n'.join([
            *['[INFO] bench: LINE room us=700'] * 8, '[INFO] bench: HEAD 100 head', '[INFO] bench: HEAD 101 head', notice,
            '[WARN] bench: BURST end sent=60', *['[INFO] bench: LINE burst us=20'] * 60,
            '[INFO] bench: ' + long, '[INFO] bench: AFTER long', ''])

    def test_a_right_log(self):
        self.assertTrue(bench.console_report(self.log())[1])

    def test_the_times_of_lost_lines(self):
        one = self.log(notice='[WARN] rp_usb_console: 1 lines lost').replace('sent=60', 'sent=3')
        self.assertIn('full queue: not measured, 1 of 3', bench.console_report(one)[0][0])
        log = self.log() + '[INFO] bench: LINE lost us=9\n' * 8
        report, good = bench.console_report(log)
        self.assertTrue(good)
        self.assertIn('full queue: median 9', report[0])
        self.assertFalse(bench.console_report(log + '[INFO] bench: LINE lost us=9\n')[1])

    def test_an_early_notice_has_the_level_of_its_line_too(self):
        log = self.log(notice='[WARN] rp_usb_console: 53 lines lost')
        for level, right in [('INFO', True), ('WARN', False)]:
            early = log.replace('[INFO] bench: HEAD 101', f'[{level}] rp_usb_console: 5 lines lost\n[INFO] bench: HEAD 101')
            self.assertEqual(bench.console_report(early)[1], right, level)

    def test_a_wrong_log(self):
        for text in [self.log(notice='[WARN] rp_usb_console: 57 lines lost'),
                     self.log(notice='[INFO] rp_usb_console: 58 lines lost'),
                     self.log(notice=''), self.log(long='LONG xxx'),
                     self.log().replace('[WARN] bench: BURST end sent=60\n', ''), LOG, self.log().replace('LINE room', 'LINE', 1),
                     self.log().replace('LINE burst', 'LINE', 1)]:
            self.assertFalse(bench.console_report(text)[1], text)


class Summary(unittest.TestCase):
    GOOD = LOG + Console().log() + '[INFO] bench: BENCH done\n# host: run passed\n'

    def good(self, log, expected=LOG):
        with tempfile.TemporaryDirectory() as folder, redirect_stdout(io.StringIO()):
            for end, text in [('log', log), ('expected', expected)]:
                if text is not None:
                    open(os.path.join(folder, 'x.' + end), 'w').write(text)
            return bench.summarize('x', os.path.join(folder, 'x.log'))

    def test_a_good_run(self):
        self.assertTrue(self.good(self.GOOD))
        self.assertTrue(self.good('[INFO] bench: BENCH done\n', None))  # before 11.5

    def test_a_run_that_failed_stays_failed(self):
        self.assertFalse(self.good(self.GOOD.replace('# host: run passed\n', '')))
        self.assertFalse(self.good(self.GOOD.replace('0123abcd', '0123abce', 1)))
        for expected in (None, '', LOG):
            self.assertFalse(self.good('', expected))


if __name__ == '__main__':
    unittest.main()
