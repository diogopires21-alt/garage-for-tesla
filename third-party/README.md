# Third-party material

The MIT licence in [`LICENSE`](../LICENSE) covers the code of this project. The material below was made by other people, keeps its own licence and is NOT covered by the MIT licence.

The 3D models made for this card are not here: they are under CC BY-NC-ND 4.0, see [models/LICENSE.md](../models/LICENSE.md).

## 3D car models (`dist/*.glb`)

- `dist/garage-for-tesla-modely-classic.glb`: "Tesla Model Y 2021" by 763468712
  (https://sketchfab.com/3d-models/tesla-model-y-2021-c0a86cac582d4b33aba0fb1b1912d970),
  CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Also modified: holes in
  the paint filled, inward-facing panels flipped, glass made see-through, a centre
  screen added and the mesh simplified.
- `dist/garage-for-tesla-models-palladium.glb`: "Tesla Model S Plaid" by Lals
  (https://sketchfab.com/3d-models/tesla-model-s-plaid-9de8855fae324e6cbbb83c9b5288c961),
  CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Also modified: the parts (all
  in one colour in the original) sorted into paint, glass, lights, wheels, seats and trim,
  glass made see-through and the paint normals smoothed.
- `dist/garage-for-tesla-modelx-classic.glb`: "TESLA MODEL X (Part 1)" by Number1FanGuy98
  (https://sketchfab.com/3d-models/tesla-model-x-part-1-b69c8d8f607e4822b93eaf277bd36588),
  CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Also modified: new materials and
  colours (all in black in the original), hidden duplicate faces removed and the mesh simplified.

All were compressed (meshopt/WebP), rotated, and had materials renamed or split
(lights, seats); the paint and seat colours are changed at runtime.

The same files are kept, before the build, in `src/*.glb` and `models/src/` (and, encoded, in
`mock/car-model*.js`), under the same licences.

## Font

The font embedded in the card for the energy written on the floor (`src/floorfont.js`) is a
subset of Inter Light, Copyright 2016 The Inter Project Authors (https://github.com/rsms/inter),
licensed under the SIL Open Font License 1.1 - see [Inter-OFL.txt](Inter-OFL.txt). It is NOT covered
by the MIT licence.
