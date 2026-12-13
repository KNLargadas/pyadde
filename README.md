This library is a python 3 implementation of UniWISC's ADDE client binary protocol.

The ADDE is little documented and is quite capable (it can resample images on the fly for example).
This lib can free you from McIDAS-V and McIDAS-X but it is not as stable/tested/advanced as this software packages are.
It needs Python 3.11 or later and works in an asynchronous manner (``asyncio``).

SSEC has quite many ADDE servers and UCAR has some as well.

The lib depends on the ``pyarea`` library because ADDE actually transfers McIDAS AREA files.

## Install

```
pip install .
```

``pyarea`` and ``numpy`` are installed with it. To run the tests: ``pip install ".[test]"`` and ``pytest``.

## Usage

The client follows the VisAD Java client (``edu.wisc.ssec.mcidas.adde``), so the keywords and their rules are the
ones of the ADDE server documentation. The examples use the public GOES-18 mesoscale sector on ``adde.ucar.edu``
(group ``WEST``, descriptor ``M1C13``, band 13).

```python
import asyncio
from pyadde.client import AddeClient

async def main():
    async with AddeClient(host='adde.ucar.edu', user='DAS', project=6999) as c:
        print(c.json_content())          # the groups and descriptors of the server (PUBLIC.SRV), as JSON

asyncio.run(main())
```

``AddeClient(host, port=112, user='XXXX', project=0, ...)``: port 112 is the one that sends gzip compressed
answers, the other ports are returned as they come. ``user`` is 4 characters and ``project`` a number, both go
into every request. The ``password`` argument is accepted and not sent, like in the Java client.

### Directories: ``adir``

``adir`` returns one directory object (a ``pyarea`` area directory) per image found, oldest first:

```python
adirs = await c.adir(group='WEST', descriptor='M1C13', position=0, band='ALL',
                     day='2026-12-13', stime='02:00:00', etime='03:00:00')
for d in adirs:
    print(d.nominal_time, d.bands, d.size)
```

* ``position`` is the image number, as in the Java client: ``0`` the newest, ``-1`` the one before it, ``'ALL'`` all of
  them. A single number ``N`` means ``N N``, a number that is not positive ``-N`` means ``-N 0``, so ``position=-9``
  gives the newest 10 images. A tuple, ``(3, 5)``, is a range.
* ``day`` is **one day** (``yyyy-mm-dd``, ``yyyyddd`` or ``yyddd``). ADDE image requests do not take a range of
  days. For several days, ask day by day (a day without images is an error of the server, catch it) and join the
  directories.
* ``stime`` and ``etime`` (``hh:mm:ss``) are the time window of that day.
* ``aux='YES'`` adds the calibration cards to the directories (see the units below).

### Images: ``aget``

``aget`` returns a ``pyarea`` ``AreaFile``. ``day``, ``stime`` and ``etime`` are required.

```python
img = await c.aget(group='WEST', descriptor='M1C13', position=0, band=13, unit='TEMP',
                   day='2026-12-13', stime='02:00:00', etime='03:00:00')
print(img.directory.nominal_time, img.data[0].shape)   # img.data is a list with one array per band
img.save(folder='.')                                    # GOES18_B13_202612130227.pyarea
```

Without ``nlines``/``nelems`` the size of the image is asked from the server first (an ``adir``) and the whole
image is returned. Last 10 images: ``adir`` with ``position=-9`` to see them, then ``aget`` with position ``0``,
``-1`` ... ``-9``. Give each of them enough ``aget_timeout`` (default 600 s); a busy server can be slow.

**Units.** ``unit`` is the calibration the data is returned in. The ones a band offers are the comment cards of
its directory, ask for them with ``aux='YES'``:

```python
adir = (await c.adir(group='WEST', descriptor='M1C13', position=0, band=13, aux='YES',
                     day='2026-12-13', stime='02:00:00', etime='03:00:00'))[-1]
print([card for card in adir.comment_cards if 'unit' in card.lower()])
# Valid calibration unit for band 13 = RAW  "SCALED COUNTS"
# Valid calibration unit for band 13 = RAD  "RADIANCE"
# Valid calibration unit for band 13 = TEMP "TEMPERATURE"
# Valid calibration unit for band 13 = BRIT "BRIGHTNESS"
```

Without ``unit`` the first one listed is used. The units depend on the band and on the server.

**Which part of the image.** ``coord_type`` is ``A`` (area, the lines and elements of the file), ``I`` (image, the
coordinates of the satellite image, ``line_res`` apart) or ``E`` (Earth, latitude and longitude); ``coord_pos`` is
``U`` (the coordinates are the upper left corner) or ``C`` (they are the centre), with ``coord_start_dim1`` and
``coord_start_dim2`` as line and element, or latitude and longitude. ``nlines`` and ``nelems`` are the size.
Longitudes are **east positive**, as in the Java client: 90 W is ``-90.0``. ``lmag`` and ``emag`` are the
magnification (negative: blow down).

```python
# 200 x 200 samples around 15.0 N, 170.0 W
img = await c.aget(group='WEST', descriptor='M1C13', position=0, band=13, unit='TEMP',
                   day='2026-12-13', stime='02:00:00', etime='03:00:00',
                   coord_type='E', coord_pos='C', coord_start_dim1=15.0, coord_start_dim2=-170.0,
                   nlines=200, nelems=200)
```

### The saved files

``save`` writes a McIDAS AREA file (``.pyarea``) with the navigation, so it can be read with ``pyarea``,
which also has ``scripts/area_to_geotiff.py``.

### Checking a server by hand

The tests of ``tests/`` run offline (a fake ADDE server). ``pyadde/test/test_client.py`` is a script to run
against a real one:

```
python pyadde/test/test_client.py adde.ucar.edu WEST M1C13 13
```

It prints the groups, the units of the newest image and fetches it with the four coordinate types.

## Not in the Java client, not here

* Only the gzip compressed port 112 and uncompressed ports (500) are handled, not 503 (Unix compress).
* No range of days for images.

## License

Copyright 2017 Ioan Ferencik, Solargis s.r.o

This file is a Python port of ``edu.wisc.ssec.mcidas.adde``. Copyright 
1998 - 2023 by Tom Whittaker, Tommy Jasmin, Tom Rink, Don Murray, James 
Kelly, Bill Hibbard, Dave Glowacki, Curtis Rueden and others.

The original work is licensed under the GNU Library General Public License,
version 2.0 or later. As permitted in the "or later" clause of the license,
this port and all its derived modifications are distributed under the terms of
the GNU Lesser General Public License, version 3.0 or later.

This library is free software; you can redistribute it and/or modify it under 
the terms of the GNU Lesser General Public License as published by the Free 
Software Foundation; either version 3.0 of the License, or (at your option) 
any later version.

This library is distributed in the hope that it will be useful, but WITHOUT ANY 
WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A 
PARTICULAR PURPOSE.  See the GNU Lesser General Public License for more details.

You should have received a copy of the GNU Lesser General Public License along 
with this library; if not, see <https://www.gnu.org/licenses/lgpl-3.0.html>.