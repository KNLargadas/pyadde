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

    def test_timeit_forms(self):
        calls = []

        @util.timeit
        def plain(a):
            calls.append(a)
            return a * 2

        @util.timeit(loops=3)
        def looped(a):
            calls.append(a)
            return a + 1

        self.assertEqual(plain(2), 4)
        self.assertEqual(looped(1), 2)
        self.assertEqual(calls, [2, 1, 1, 1])
        self.assertEqual(plain.__name__, 'plain')

    def test_no_local_address_helpers(self):
        # they connected a socket to gmail.com to find the address, and nothing used them
        self.assertFalse(hasattr(util, 'get_local_ip'))
        self.assertFalse(hasattr(util, 'getNetworkIp'))

    def test_no_sudo_helpers(self):
        self.assertFalse(hasattr(util, 'flush_cache'))
        with self.assertRaises(TypeError):
            util.timeit(lambda: None, clear_cache=True)


if __name__ == '__main__':
    unittest.main()
