"""Manual check of AddeClient against a live ADDE server.

pytest does not run this (its tests live in the top-level tests/ folder); run it by hand:

    python pyadde/test/test_client.py [host] [group] [descriptor] [band]

The defaults are the GOES-18 mesoscale sector on adde.ucar.edu.  It prints the groups and
descriptors of the server, lists the newest image directory with the calibration units the
server offers for the band, then fetches the image with three coordinate types.  The
upper-left and the centred requests of the whole image must be the same array.
"""
import asyncio
import json
import sys

import numpy as np

from pyadde.client import AddeClient


def best_shift(ref, other, reach=4):
    """The (lines, elements) shift of other against ref with the most equal pixels in the overlap."""
    best = None
    for dl in range(-reach, reach + 1):
        for de in range(-reach, reach + 1):
            a = ref[max(dl, 0):ref.shape[0] + min(dl, 0), max(de, 0):ref.shape[1] + min(de, 0)]
            b = other[max(-dl, 0):other.shape[0] + min(-dl, 0), max(-de, 0):other.shape[1] + min(-de, 0)]
            score = float(np.mean(a == b))
            if best is None or score > best[0]:
                best = (score, (dl, de))
    return best[1], f'{best[0]:.1%} of the pixels equal'


async def run(host: str, group: str, descriptor: str, band: int):
    async with AddeClient(host=host, user='DAS', project=6999) as c:
        content = json.loads(c.json_content())
        print(len(content['groups']), 'groups in PUBLIC.SRV of', content['server'])

        adirs = await c.adir(group=group, descriptor=descriptor, position=0, band=band, aux='YES')
        adir = adirs[-1]
        print('newest image', adir.nominal_time, 'size', adir.size, 'box', adir.imgbox,
              'upper left', (adir.line_ul, adir.element_ul), 'res', (adir.line_res, adir.element_res))
        # the units to ask aget for are the 'unit' cards of the directory (aux='YES' is needed to get them)
        for card in adir.comment_cards or []:
            if 'unit' in card.lower():
                print('   ', card)

        day, time = str(adir.nominal_time).split(' ')
        arrays = {}
        for coord_type, coord_pos in (('A', 'U'), ('A', 'C'), ('I', 'U'), ('I', 'C')):
            img = await c.aget(group=group, descriptor=descriptor, position=0, band=band,
                               day=day, stime=time, etime=time,
                               coord_type=coord_type, coord_pos=coord_pos)
            arrays[coord_type + coord_pos] = img.data[0]
            d = img.directory
            print(coord_type + coord_pos, img.data[0].shape, img.data[0].dtype,
                  'upper left', (d.line_ul, d.element_ul), 'res', (d.line_res, d.element_res))
        # asking for the whole image from its upper left corner or centred has to give the same pixels
        for key in ('AC', 'IU', 'IC'):
            same = np.array_equal(arrays['AU'], arrays[key])
            print(f'AU == {key}:', same)
            if not same:
                print('   best shift of', key, 'against AU (lines, elements):', best_shift(arrays['AU'], arrays[key]))


if __name__ == '__main__':
    args = sys.argv[1:]
    host = args[0] if args else 'adde.ucar.edu'
    group = args[1] if len(args) > 1 else 'WEST'
    descriptor = args[2] if len(args) > 2 else 'M1C13'
    band = int(args[3]) if len(args) > 3 else 13
    asyncio.run(run(host, group, descriptor, band))
