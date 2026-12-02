"""Route C（Sequential Dependency and Parallel Algorithms）：Scan 3 種・LCS 2 種"""

import itertools
import random
import unittest

from tests.common import E2TestCase, student


def lcs_brute(a, b):
    """とても小さな文字列だけに使う総当たり（独立した確認）"""
    for k in range(min(len(a), len(b)), 0, -1):
        subs = {"".join(c) for c in itertools.combinations(a, k)}
        if any("".join(c) in subs for c in itertools.combinations(b, k)):
            return k
    return 0


class TestScan(E2TestCase):
    def test_sequential(self):
        self.assertEqual(self.call_unchanged(student.prefix_sum_sequential, [3, 1, 4, 1, 5]), ([3, 4, 8, 9, 14], 4))
        self.assertEqual(student.prefix_sum_sequential([]), ([], 0))
        self.assertEqual(student.prefix_sum_sequential([7]), ([7], 0))

    def test_hillis_steele(self):
        self.assertEqual(self.call_unchanged(student.scan_hillis_steele, [3, 1, 4, 1, 5]), ([3, 4, 8, 9, 14], 8, 3))
        self.assertEqual(student.scan_hillis_steele(list(range(1, 10))), ([1, 3, 6, 10, 15, 21, 28, 36, 45], 21, 4))
        self.assertEqual(student.scan_hillis_steele([]), ([], 0, 0))
        self.assertEqual(student.scan_hillis_steele([7]), ([7], 0, 0))
        self.assertEqual(student.scan_hillis_steele([1, 2]), ([1, 3], 1, 1))

    def test_blelloch(self):
        self.assertEqual(self.call_unchanged(student.scan_blelloch, [3, 1, 4, 1, 5]), ([0, 3, 4, 8, 9], 14, 6))
        self.assertEqual(student.scan_blelloch(list(range(1, 10))), ([0, 1, 3, 6, 10, 15, 21, 28, 36], 30, 8))
        self.assertEqual(student.scan_blelloch([]), ([], 0, 0))
        self.assertEqual(student.scan_blelloch([7]), ([0], 0, 0))
        self.assertEqual(student.scan_blelloch([1, 2]), ([0, 1], 2, 2))
        self.assertEqual(student.scan_blelloch([1, 2, 3, 4]), ([0, 1, 3, 6], 6, 4))

    def test_random_agree(self):
        rng = random.Random(9)
        for n in range(0, 70):
            xs = [rng.randrange(-9, 10) for _ in range(n)]
            inc = list(itertools.accumulate(xs))
            exc = [0] + inc[:-1] if n else []
            m = 1 << max(n - 1, 0).bit_length() if n else 0
            log_m = m.bit_length() - 1 if m else 0
            self.assertEqual(student.prefix_sum_sequential(xs), (inc, max(n - 1, 0)))
            self.assertEqual(student.scan_hillis_steele(xs), (inc, sum(n - d for d in (1 << s for s in range(max(n - 1, 0).bit_length()))),
                                                              max(n - 1, 0).bit_length()))
            self.assertEqual(student.scan_blelloch(xs), (exc, 2 * (m - 1) if m else 0, 2 * log_m))


class TestLCS(E2TestCase):
    def test_hand(self):
        self.assertEqual(self.call_unchanged(student.lcs_full_table, "ABCBDAB", "BDCABA"), (4, 42, 56))
        self.assertEqual(self.call_unchanged(student.lcs_rolling, "ABCBDAB", "BDCABA"), (4, 42, 14))
        self.assertEqual(student.lcs_full_table("AGGTAB", "GXTXAYB"), (4, 42, 56))
        self.assertEqual(student.lcs_rolling("AGGTAB", "GXTXAYB"), (4, 42, 16))
        self.assertEqual(student.lcs_full_table("", "AB"), (0, 0, 3))
        self.assertEqual(student.lcs_rolling("AB", ""), (0, 0, 2))
        self.assertEqual(student.lcs_rolling("ABC", "ABC"), (3, 9, 8))

    def test_random_vs_brute(self):
        rng = random.Random(10)
        for _ in range(40):
            a = "".join(rng.choice("AB C") for _ in range(rng.randrange(0, 7)))
            b = "".join(rng.choice("ABC") for _ in range(rng.randrange(0, 7)))
            k = lcs_brute(a, b)
            self.assertEqual(student.lcs_full_table(a, b), (k, len(a) * len(b), (len(a) + 1) * (len(b) + 1)), (a, b))
            self.assertEqual(student.lcs_rolling(a, b), (k, len(a) * len(b), 2 * (len(b) + 1)), (a, b))


if __name__ == "__main__":
    unittest.main()
