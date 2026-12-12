import unittest

from pyadde import util


class UtilTest(unittest.TestCase):

    def test_isiter(self):
        self.assertTrue(util.isiter([1, 2]))
        self.assertTrue(util.isiter('ab'))
        self.assertFalse(util.isiter(3))

    def test_host2int(self):
        self.assertEqual(util.host2int('127.0.0.1'), (127, 0, 0, 1))


if __name__ == '__main__':
    unittest.main()
