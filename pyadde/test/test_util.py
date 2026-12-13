"""Manual check of pyadde.util, run it by hand: python pyadde/test/test_util.py

pytest does not run this; the unit tests of util are in tests/test_util.py.
"""
import numpy as np

from pyadde import util

try:
    import matplotlib.pyplot as pylab  # only needed to look at the arrays
except ImportError:
    pylab = None


def show(array):
    if pylab is not None:
        pylab.imshow(array, interpolation='nearest')
        pylab.title(array.shape)
        pylab.show()


if __name__ == '__main__':
    import logging
    logging.basicConfig()
    logging.getLogger().setLevel('INFO')

    try:
        print(util.get_local_ip())
        print(util.getNetworkIp())
    except OSError as e:  # no network, or no broadcast route
        print('could not get the local address:', e)

    n = 500
    m = 400
    k1 = 4
    k2 = 5
    sz = n * m

    a = np.arange(sz, dtype=np.int32).reshape(n, m)
    print(a.shape)
    show(a)

    c = util.scale(a, k1, k2)
    print(c.shape, c.dtype)
    assert c.shape == (n * k1, m * k2) and c.dtype == a.dtype
    assert (c[::k1, ::k2] == a).all()
    show(c)
