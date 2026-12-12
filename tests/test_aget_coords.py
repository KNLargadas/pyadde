import struct
import unittest

from pyadde.client import AddeClient


def adir_record(line_ul, element_ul, lines, elements, line_res, element_res):
    words = [0] * 64
    words[1] = 4
    words[3], words[4] = 2017121, 120000
    words[5], words[6] = line_ul, element_ul
    words[8], words[9] = lines, elements
    words[11], words[12] = line_res, element_res
    words[13] = 1  # one band
    words[18] = 1  # band 1
    return struct.pack('!2i', 260, 1) + struct.pack('!64i', *words)


class AgetCoordsTest(unittest.IsolatedAsyncioTestCase):

    def make_client(self, adir_bytes):
        client = AddeClient(host='localhost')
        client.group_names = ('GRP',)
        client._extract_descriptors_ = lambda group_name=None, only_image=True: [('DESC',)]
        client.requests = []

        async def fake_query(req_type=None, req_text=None, **kw):
            client.requests.append((req_type, req_text))
            return adir_bytes if req_type == 'adir' else b'area'

        client._query_server_ = fake_query
        client._parse_aget_response_ = lambda bin_response=None: bin_response
        return client

    async def aget(self, client, **kw):
        args = dict(group='GRP', descriptor='DESC', position=1, band=1,
                    day='2017-05-01', stime='12:00', etime='12:30')
        args.update(kw)
        await client.aget(**args)
        return client.requests[-1][1]

    async def test_image_coord_center_includes_the_start_offset(self):
        # image coordinates of the box: lines 100..200, elements 40..160
        client = self.make_client(adir_record(100, 40, 50, 30, 2, 4))
        txt = await self.aget(client, coord_type='I', coord_pos='C')
        self.assertIn('IC 150 100 X 50 30 ', txt)

    async def test_image_coord_upper_left(self):
        client = self.make_client(adir_record(100, 40, 50, 30, 2, 4))
        txt = await self.aget(client, coord_type='I', coord_pos='U')
        self.assertIn('IU 100 40 X 50 30 ', txt)

    async def test_area_coord_center(self):
        client = self.make_client(adir_record(100, 40, 50, 30, 2, 4))
        txt = await self.aget(client, coord_type='A', coord_pos='C')
        self.assertIn('AC 25 15 X 50 30 ', txt)


if __name__ == '__main__':
    unittest.main()
