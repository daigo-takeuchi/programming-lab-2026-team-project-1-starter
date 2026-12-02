"""Route A（Dense Numerical Computing）：matmul_blocked・conv2d_direct・im2col・conv2d_im2col"""

import unittest

import numpy as np

import perfdata
from tests.common import E2TestCase, student

IMG = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
KER = [[1, 2], [3, 4]]


def np_conv(image, kernel):
    win = np.lib.stride_tricks.sliding_window_view(np.asarray(image, dtype=float), np.asarray(kernel).shape)
    return np.einsum("ijuv,uv->ij", win, np.asarray(kernel, dtype=float)).tolist()


class TestBlocked(E2TestCase):
    def test_hand(self):
        self.assertEqual(self.call_unchanged(student.matmul_blocked, [[1, 2], [3, 4]], [[5, 6], [7, 8]], 1), ([[19.0, 22.0], [43.0, 50.0]], 8))
        C, tiles = student.matmul_blocked([[1, 2, 3], [4, 5, 6], [7, 8, 9]], [[1, 0, 0], [0, 1, 0], [0, 0, 1]], 2)
        self.assertEqual((C, tiles), ([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0], [7.0, 8.0, 9.0]], 8))
        self.assertIsInstance(C[0][0], float)

    def test_tiles_and_values(self):
        for (m, k, n, blk, tiles) in ((5, 4, 3, 2, 12), (5, 4, 3, 1, 60), (5, 4, 3, 10, 1), (6, 6, 6, 3, 8), (1, 7, 2, 3, 3)):
            A, B = perfdata.dense_matrix(m, k, 1), perfdata.dense_matrix(k, n, 2)
            C, t = student.matmul_blocked(A, B, blk)
            self.assertEqual(t, tiles, (m, k, n, blk))
            self.assertClose(C, (np.array(A) @ np.array(B)).tolist())

    def test_errors(self):
        with self.assertRaises(ValueError):
            student.matmul_blocked([[1.0]], [[1.0]], 0)
        with self.assertRaises(ValueError):
            student.matmul_blocked([[1.0]], [[1.0]], -1)
        with self.assertRaises(ValueError):
            student.matmul_blocked([[1.0, 2.0]], [[1.0, 2.0]], 1)


class TestConv(E2TestCase):
    def test_direct_hand(self):
        self.assertEqual(self.call_unchanged(student.conv2d_direct, IMG, KER), [[37.0, 47.0], [67.0, 77.0]])
        self.assertEqual(student.conv2d_direct([[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]], [[1, 0, -1]]), [[-2.0] * 2] * 3)
        self.assertEqual(student.conv2d_direct([[2]], [[3]]), [[6.0]])
        for bad in ([[1.0]], [[1.0, 2.0]]):
            with self.assertRaises(ValueError):
                student.conv2d_direct(bad, KER)

    def test_direct_not_flipped(self):
        self.assertEqual(student.conv2d_direct([[1, 2], [3, 4]], [[1, 0], [0, 0]]), [[1.0]])
        self.assertEqual(student.conv2d_direct([[1, 2, 3]], [[0, 1]]), [[2.0, 3.0]])

    def test_direct_random(self):
        for h, w, kh, kw in ((6, 5, 3, 2), (4, 7, 1, 3), (5, 5, 5, 5)):
            img, ker = perfdata.small_image(h, w, h), perfdata.dense_matrix(kh, kw, kw)
            self.assertClose(student.conv2d_direct(img, ker), np_conv(img, ker))

    def test_im2col(self):
        self.assertEqual(self.call_unchanged(student.im2col, IMG, 2, 2), [[1, 2, 4, 5], [2, 3, 5, 6], [4, 5, 7, 8], [5, 6, 8, 9]])
        self.assertEqual(student.im2col([[1, 2, 3], [4, 5, 6]], 1, 2), [[1, 2], [2, 3], [4, 5], [5, 6]])
        self.assertEqual(student.im2col([[1, 2, 3], [4, 5, 6]], 2, 1), [[1, 4], [2, 5], [3, 6]])
        self.assertEqual(student.im2col(IMG, 3, 3), [[1, 2, 3, 4, 5, 6, 7, 8, 9]])
        for kh, kw in ((0, 2), (2, 0), (4, 1), (1, 4)):
            with self.assertRaises(ValueError):
                student.im2col(IMG, kh, kw)

    def test_im2col_conv(self):
        self.assertEqual(self.call_unchanged(student.conv2d_im2col, IMG, KER), [[37.0, 47.0], [67.0, 77.0]])
        for h, w, kh, kw in ((6, 5, 3, 2), (4, 7, 1, 3), (3, 8, 2, 4), (5, 5, 5, 5)):
            img, ker = perfdata.small_image(h, w, h + 1), perfdata.dense_matrix(kh, kw, kw + 1)
            got = student.conv2d_im2col(img, ker)
            self.assertEqual(got, student.conv2d_direct(img, ker), "同じ順序で足すので直接法と完全に一致する")
            self.assertEqual((len(got), len(got[0])), (h - kh + 1, w - kw + 1))


if __name__ == "__main__":
    unittest.main()
