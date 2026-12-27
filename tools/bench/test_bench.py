#!/usr/bin/env python3
"""Tests of the comparison and the console report in bench.py (Story 11.5), on
made-up logs: `python3 tools/bench/test_bench.py`."""
import unittest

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


class Console(unittest.TestCase):
    def log(self, notice='[WARN] rp_usb_console: 58 lines lost', long='LONG xx...'):
        return '\n'.join([
            '[INFO] bench: LINE room us=700', '[INFO] bench: HEAD 100 head', '[INFO] bench: HEAD 101 head', notice,
            '[WARN] bench: BURST end sent=60', '[INFO] bench: LINE burst us=20',
            '[INFO] bench: ' + long, '[INFO] bench: AFTER long', ''])

    def test_a_right_log(self):
        self.assertTrue(bench.console_report(self.log())[1])

    def test_a_wrong_log(self):
        for text in [self.log(notice='[WARN] rp_usb_console: 57 lines lost'),
                     self.log(notice='[INFO] rp_usb_console: 58 lines lost'),
                     self.log(notice=''), self.log(long='LONG xxx'),
                     self.log().replace('[WARN] bench: BURST end sent=60\n', ''), LOG]:
            self.assertFalse(bench.console_report(text)[1], text)


if __name__ == '__main__':
    unittest.main()
