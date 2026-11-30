# Third-party code

This project's own code is licensed for **noncommercial use only** under the PolyForm Noncommercial License 1.0.0
(`LICENSE`), its design data, drawings and models under CC BY-NC-SA 4.0 (`LICENSE-ASSETS`); for commercial use, contact
Hyperspawn ([hyperspawn.co](https://hyperspawn.co), priyanshu@hyperspawn.co).
It builds on the following; their own licenses apply to those parts.

| component | where | license | notes |
|---|---|---|---|
| three.js 0.160.0 | `viewer/vendor/three/` | MIT (`LICENSE` there) | the viewer's 3D view; unmodified files from the npm package |
| Satoshi (Indian Type Foundry, Fontshare) | `viewer/fonts/` | ITF Free Font License (`FFL.txt` there) | the viewer's typeface |

The robot models in `viewer/models/` are Dropbear's, built by `tools/build_look.py` in
[dropbear_teleop](https://github.com/Hyperspawn/dropbear_teleop). The section properties in `crane/design.py` are taken from the
suppliers' datasheets named there.

The crane was inspired by Menlo Research's [OpenCrane](https://github.com/menloresearch/opencrane) (GPL-3.0). No files,
drawings or text from it are used here.
