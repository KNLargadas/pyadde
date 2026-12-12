import unittest

import numpy as np

from pyadde import util


class UtilTest(unittest.TestCase):

    def test_isiter(self):
        self.assertTrue(util.isiter([1, 2]))
        self.assertTrue(util.isiter('ab'))
        self.assertFalse(util.isiter(3))

    def test_host2int(self):
        self.assertEqual(util.host2int('127.0.0.1'), (127, 0, 0, 1))

    def test_blowup_and_scale_replicate_pixels(self):
        a = np.arange(6, dtype=np.int32).reshape(2, 3)
        expected = np.repeat(np.repeat(a, 4, axis=0), 5, axis=1)
        for func in (util.blowup, util.scale):
            out = func(a, 4, 5)
            self.assertEqual(out.shape, (8, 15), func.__name__ if hasattr(func, '__name__') else '')
            self.assertEqual(out.dtype, a.dtype)
            np.testing.assert_array_equal(out, expected)

    def test_scale_with_unit_factors_is_a_copy(self):
        a = np.arange(6, dtype=np.uint8).reshape(2, 3)
        out = util.scale(a, 1, 1)
        np.testing.assert_array_equal(out, a)
        self.assertEqual(out.dtype, np.uint8)


if __name__ == '__main__':
    unittest.main()
