This library is a python 3 implementation of UniWISC's ADDE client binary protocol.

The ADDE is little documented and is quite capable (it can resample images on the fly for example).
This lib can free you from McIDAS-V and McIDAS-X but it is not as stable/tested/advanced as this software packages are.
It uses python 3 (3.6 and onwards is best) and works in an asynchronous manner.

SSEC has quite many ADDE servers and UCAR has some as well.

The lib depends on the ``pyarea`` library because ADDE actually transfers McIDAS AREA files.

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