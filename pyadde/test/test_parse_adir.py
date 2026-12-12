import struct
import unittest

from pyadde.client import AddeClient


def dir_words(yyyddd=2017121, hhmmss=120000, comment_count=0):
    words = [0] * 64
    words[1] = 4  # AREA version
    words[3] = yyyddd
    words[4] = hhmmss
    words[63] = comment_count
    return struct.pack('!64i', *words)


def record(areanumber, hhmmss=120000, ncards=0):
    cards = b''.join(f'CARD{i}=VALUE{i}'.ljust(80).encode('ascii') for i in range(ncards))
    numbytes = 4 + 256 + len(cards)
    return struct.pack('!2i', numbytes, areanumber) + dir_words(hhmmss=hhmmss, comment_count=ncards) + cards


class ParseAdirTest(unittest.TestCase):

    def setUp(self):
        self.client = AddeClient(host='localhost')

    def parse(self, data):
        return self.client._parse_adir_response_(bin_response=data)

    def test_no_comment_cards(self):
        dirs = self.parse(record(1))
        self.assertEqual(len(dirs), 1)

    def test_last_directory_is_kept(self):
        for n in (1, 2, 3, 7):
            data = b''.join(record(i + 1, hhmmss=100000 + i * 100) for i in range(n))
            self.assertEqual(len(self.parse(data)), n, n)

    def test_mixed_comment_counts(self):
        data = record(1, 100000, ncards=0) + record(2, 110000, ncards=3) + record(3, 120000, ncards=1)
        dirs = self.parse(data)
        self.assertEqual([len(d.comment_cards or ()) for d in dirs], [0, 3, 1])

    def test_cards_are_sized_by_the_directory_not_by_numbytes(self):
        # VisAD reads comment_count cards whatever the record size word says
        bad = bytearray(record(1, ncards=2))
        bad[0:4] = struct.pack('!i', 999)
        dirs = self.parse(bytes(bad) + record(2, 130000))
        self.assertEqual(len(dirs), 2)

    def test_terminator_is_ignored(self):
        data = record(1) + record(2, 130000) + struct.pack('!i', 0)
        self.assertEqual(len(self.parse(data)), 2)

    def test_error_response(self):
        data = struct.pack('!3i', 0, 0, 0) + b'Invalid group name'.ljust(72)
        with self.assertRaises(Exception) as cm:
            self.parse(data)
        self.assertIn('Invalid group name', str(cm.exception))


if __name__ == '__main__':
    unittest.main()
