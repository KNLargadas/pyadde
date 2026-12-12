This library is a python 3 implementation of UniWISC's ADDE client binary protocol.

The ADDE is little documented and is quite capable (it can resample images on the fly for example).
This lib can free you from McIDAS-V and McIDAS-X but it is not as stable/tested/advanced as this software packages are.
It uses python 3 (3.6 and onwards is best) and works in an asynchronous manner.

SSEC has quite many ADDE servers and UCAR has some as well.

The lib depends on the ``pyarea`` library because ADDE actually transfers McIDAS AREA files.

## License

Copyright (C) 2017 Ioan Ferencik, Solargis s.r.0

This file is a python port and a bit more of McIDAS Area java reader/writer
part of the ``edu.wisc.ssec.mcidas`` package. Copyright (C) 1998 - 2011 by 
Tom Whittaker, Tommy Jasmin, Tom Rink, Don Murray, James Kelly, Bill Hibbard, 
Dave Glowacki, Curtis Rueden and others.

This library is free software; you can redistribute it and/or modify it under 
the terms of the GNU Library General Public License as published by the Free 
Software Foundation; either version 2 of the License, or (at your option) 
any later version. You may obtain a copy of the License at:

    https://www.gnu.org/licenses/old-licenses/lgpl-2.0.en.html

This library is distributed in the hope that it will be useful, but WITHOUT ANY 
WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A 
PARTICULAR PURPOSE.  See the GNU Library General Public License for more details.