"""Manual check of AddeClient against a live ADDE server.

pytest does not run this (its tests live in the top-level tests/ folder); run it by hand:

    python pyadde/test/test_client.py [host] [group] [descriptor] [band]

The defaults are the GOES-18 mesoscale sector on adde.ucar.edu.  It prints the groups and
descriptors of the server, lists the newest image directory with the calibration units the
server offers for the band, then fetches the image with three coordinate types.  The
upper-left and the centred requests of the whole image must be the same array.
"""
import asyncio
import sys

import numpy as np

from pyadde.client import AddeClient


async def run(host: str, group: str, descriptor: str, band: int):
    async with AddeClient(host=host, user='DAS', project=6999) as c:
        content = c.json_content()
        print(len(content), 'entries in PUBLIC.SRV, for example', content[:2])

        adirs = await c.adir(group=group, descriptor=descriptor, position=0, band=band, aux='YES')
        adir = adirs[-1]
        print('newest image', adir.nominal_time, 'size', adir.size)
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
            print(coord_type + coord_pos, img.data[0].shape, img.data[0].dtype)
        # asking for the whole image from its upper left corner or centred has to give the same pixels
        for key in ('AC', 'IU', 'IC'):
            same = np.array_equal(arrays['AU'], arrays[key])
            print(f'AU == {key}:', same)


if __name__ == '__main__':
    args = sys.argv[1:]
    host = args[0] if args else 'adde.ucar.edu'
    group = args[1] if len(args) > 1 else 'WEST'
    descriptor = args[2] if len(args) > 2 else 'M1C13'
    band = int(args[3]) if len(args) > 3 else 13
    asyncio.run(run(host, group, descriptor, band))
