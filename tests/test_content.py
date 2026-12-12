import json
import unittest

from pyadde.client import AddeClient


def entry(group, descr, kind, comment=''):
    return {'N1': group, 'N2': descr, 'TYPE': 'IMAGE', 'K': kind, 'C': comment}


class JsonContentTest(unittest.TestCase):

    def setUp(self):
        self.client = AddeClient(host='localhost')
        self.client.content = [
            entry('MIXED', 'VIS', 'AREA', 'visible'),
            entry('MIXED', 'RAD', 'NOWR', 'radar'),
            entry('MIXED', 'IR', 'AREA', 'infrared'),
            entry('ONLY', 'X', 'ABIN'),
        ]
        self.client.groups = self.client._extract_groups_(self.client.content)

    def test_descriptors_are_listed_under_their_own_format(self):
        d = json.loads(self.client.json_content())
        by = {(name, v['format']): v['descriptors'] for g in d['groups'] for name, v in g.items()}
        self.assertEqual(by[('MIXED', 'AREA')], {'VIS': 'visible', 'IR': 'infrared'})
        self.assertEqual(by[('MIXED', 'NOWR')], {'RAD': 'radar'})
        self.assertEqual(by[('ONLY', 'ABIN')], {'X': ''})

    def test_descriptors_without_a_format_filter(self):
        names = {e[0] for e in self.client._extract_descriptors_(group_name='MIXED')}
        self.assertEqual(names, {'VIS', 'RAD', 'IR'})


if __name__ == '__main__':
    unittest.main()
