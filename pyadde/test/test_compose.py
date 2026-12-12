import unittest

from pyadde.client import AddeClient


class ComposeAdirTest(unittest.TestCase):

    def setUp(self):
        self.client = AddeClient(host='localhost')
        self.client.group_names = ('GRP',)
        self.client._extract_descriptors_ = lambda group_name=None, only_image=True: [('DESC',)]

    def compose(self, **kw):
        args = dict(group='GRP', descriptor='DESC', position=-1, band=1)
        args.update(kw)
        return self.client._compose_adir_req_text_(**args)

    def test_day_without_time(self):
        txt = self.compose(day='2017-05-01')
        self.assertIn('DAY=2017-05-01 ', txt)
        self.assertNotIn('TIME=', txt)

    def test_day_and_time(self):
        txt = self.compose(day='2017-05-01', stime='14:00', etime='15:00')
        self.assertIn('TIME=14:00 15:00 ', txt)

    def test_time_without_etime_repeats_stime(self):
        txt = self.compose(day='2017-05-01', stime='14:00')
        self.assertIn('TIME=14:00 14:00 ', txt)

    def test_position_forms(self):
        self.assertIn('GRP DESC -1 0 ', self.compose(position=-1))
        self.assertIn('GRP DESC 12 12 ', self.compose(position=12))
        self.assertIn('GRP DESC 0 0 ', self.compose(position=0))
        self.assertIn('GRP DESC 5 5 ', self.compose(position='5'))
        self.assertIn('GRP DESC X X ', self.compose(position='x'))
        self.assertIn('GRP DESC 1095519264 ', self.compose(position='ALL'))
        self.assertIn('GRP DESC 3 5 ', self.compose(position=(3, 5)))
        self.assertIn('GRP DESC 3 5 ', self.compose(position='(3, 5)'))

    def test_position_is_never_evaluated(self):
        # eval() would have run this and put the working directory in the request
        txt = self.compose(position="__import__('os').getcwd()")
        self.assertIn("getcwd", txt)


if __name__ == '__main__':
    unittest.main()
