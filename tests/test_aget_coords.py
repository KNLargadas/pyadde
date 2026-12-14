import struct
import unittest

from pyadde.client import AddeClient


def adir_record(line_ul, element_ul, lines, elements, line_res, element_res, cards=()):
    words = [0] * 64
    words[1] = 4
    words[3], words[4] = 2017121, 120000
    words[5], words[6] = line_ul, element_ul
    words[8], words[9] = lines, elements
    words[11], words[12] = line_res, element_res
    words[13] = 1  # one band
    words[18] = 1  # band 1
    words[63] = len(cards)
    text = b''.join(c.ljust(80).encode() for c in cards)
    return struct.pack('!2i', 260 + len(text), 1) + struct.pack('!64i', *words) + text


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
        # the server starts the window (n-1)//2 samples before the centre: 24 lines of 2 and 14
        # elements of 4 from the upper left give the centre that returns the whole image
        self.assertIn('IC 148 96 X 50 30 ', txt)

    async def test_image_coord_center_of_an_odd_sized_image(self):
        client = self.make_client(adir_record(100, 40, 51, 31, 2, 4))
        txt = await self.aget(client, coord_type='I', coord_pos='C')
        self.assertIn('IC 150 100 X 51 31 ', txt)

    async def test_image_coord_upper_left(self):
        client = self.make_client(adir_record(100, 40, 50, 30, 2, 4))
        txt = await self.aget(client, coord_type='I', coord_pos='U')
        self.assertIn('IU 100 40 X 50 30 ', txt)

    async def test_area_coord_center(self):
        client = self.make_client(adir_record(100, 40, 50, 30, 2, 4))
        txt = await self.aget(client, coord_type='A', coord_pos='C')
        self.assertIn('AC 25 15 X 50 30 ', txt)

    async def test_earth_center_longitude_is_east_positive_for_the_caller(self):
        # like latlon= in the VisAD Java client: 90 W is given as -90, the server gets 90
        client = self.make_client(adir_record(100, 40, 50, 30, 2, 4))
        txt = await self.aget(client, coord_type='E', coord_pos='C',
                              coord_start_dim1=43.5, coord_start_dim2=-90.0)
        self.assertIn('EC 43.5 90.0 X 50 30 ', txt)
        txt = await self.aget(client, coord_type='E', coord_pos='C',
                              coord_start_dim1=43.5, coord_start_dim2=15.25)
        self.assertIn('EC 43.5 -15.25 X 50 30 ', txt)

    async def test_earth_upper_left_longitude_is_east_positive_for_the_caller(self):
        client = self.make_client(adir_record(100, 40, 50, 30, 2, 4))
        txt = await self.aget(client, coord_type='E', coord_pos='U',
                              coord_start_dim1=40.0, coord_start_dim2=100.5)
        self.assertIn('EU 40.0 -100.5 X 50 30 ', txt)

    async def test_earth_center_from_the_header_is_sent_as_the_card_says(self):
        # the 'Center longitude' card is already west positive, like the wire
        client = self.make_client(adir_record(100, 40, 50, 30, 2, 4,
                                              cards=['Center latitude = 12.5', 'Center longitude = 137.2']))
        txt = await self.aget(client, coord_type='E', coord_pos='C')
        self.assertIn('EC 12.5 137.2 X 50 30 ', txt)

    async def test_nav_is_sent_when_asked_for(self):
        client = self.make_client(adir_record(100, 40, 50, 30, 2, 4))
        txt = await self.aget(client, coord_type='A', coord_pos='U')
        self.assertNotIn('NAV=', txt)
        txt = await self.aget(client, coord_type='A', coord_pos='U', nav='LALO')
        self.assertIn(' NAV=LALO ', txt)

    def test_negate_longitude(self):
        from pyadde.client import _negate_longitude
        self.assertEqual(_negate_longitude(90.0), -90.0)
        self.assertEqual(_negate_longitude(-75), 75)
        self.assertEqual(_negate_longitude('90.0'), '-90.0')
        self.assertEqual(_negate_longitude('-75.5'), '75.5')


if __name__ == '__main__':
    unittest.main()
