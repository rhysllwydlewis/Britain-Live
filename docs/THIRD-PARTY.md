# Third-party code and techniques

## Earth (cambecc/earth)

Source: https://github.com/cambecc/earth/blob/master/public/libs/earth/1.0.0/products.js

The bilinearInterpolateVector routine in public/assets/atmosphere.js is derived from this project. The remainder of the module is original adaptation to our input data and broadcast renderer.

The MIT License (MIT)

Copyright (c) 2014 Cameron Beccario

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.

## Inspiration only

- Wind.js (gijs/wind-js, Apache-2.0): Canvas particle field approach, no code copied from this repository.
- UK Grid Atlas (jacobwright32/uk-grid-atlas, MIT licence file): offline dark basemap and scale-dependent marker hierarchy, no code or data copied from this repository.

## Meteocons (Bas Milius, MIT)

Twelve animated filled SVGs from upstream commit `0ccc40fcff96ac10e325b53d138fed27c4d18afa`, `production/fill/svg/`, are vendored under `public/assets/meteocons/`. The upstream MIT licence is included at `public/assets/meteocons/LICENSE.txt`. The icon selection and sizing are Britain Live code. https://github.com/basmilius/meteocons/tree/0ccc40fcff96ac10e325b53d138fed27c4d18afa/production/fill/svg

OpenRadar (https://github.com/runopsrun/OpenRadar): studied its newest/adjacent-frame cache warming and graceful refresh approach; no OpenRadar code copied. Our bounded, fresh-frame selection is original code.

## V1.6 provider data attribution

Eight Stream company datasets use CC BY 4.0. Their exact official catalogue item links and data/coverage qualifications are listed in [RELEASE-V16.md](RELEASE-V16.md). RainViewer remains separate and subject to its API terms; no new paid API services added.
