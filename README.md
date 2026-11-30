# Dropbear crane

[Dropbear](https://github.com/Hyperspawn/Dropbear) › [Media and lab](https://github.com/Hyperspawn/dropbear_media) › **dropbear_crane**

[![code: PolyForm Noncommercial](https://img.shields.io/badge/code-PolyForm%20Noncommercial%201.0-1f6feb)](LICENSE) [![assets: CC BY-NC-SA 4.0](https://img.shields.io/badge/assets-CC%20BY--NC--SA%204.0-8250df)](LICENSE-ASSETS)

A rolling gantry crane for humanoid robots. It lifts a robot, hangs it, and keeps a safety line on it while it learns to stand
and walk. It is sized for Dropbear, and it fits any humanoid made today. The idea comes from Menlo Research's
[OpenCrane](https://github.com/menloresearch/opencrane); this is a new design, and no files or drawings from it are used.

![The crane at 9 ft with Dropbear on the hook](docs/images/crane_9ft.jpg)

**Status:** a design, checked on paper (`docs/CHECKS.md`). Nothing has been built or proof-loaded yet.

## At a glance

| | |
|---|---|
| Rated load | 200 kg. Every part is checked at 3.09 kN on the hook (200 kg, the hoist and rigging, times 1.5), with half the yield strength allowed |
| Height under the beam | 5, 6, 7, 8 or 9 ft (1.52 to 2.74 m), set with two pins at chest height |
| Overall height | 1.78 m at 5 ft, 2.88 m at 9 ft |
| Footprint | 2.09 x 1.82 m, with a 1.92 m wide walk-through |
| Frame | 72 kg on four 125 mm total-lock casters. It comes apart into two rolling sides and a beam |
| Trolley | runs 1.03 m along the beam on four skateboard wheels |
| Robots it lifts 20 cm clear | up to 0.89 m tall at 5 ft, 1.20 m at 6 ft, 1.50 m at 7 ft, 1.81 m at 8 ft, 2.11 m at 9 ft. Dropbear (1.86 m) needs 9 ft |

## How it is built

- **Metal carries the robot.** The load goes from the hook to the floor through metal resting on metal, or through a steel pin.
  The beam sits on the masts, a pin carries each mast on its post, the posts stand on the feet, and the feet sit on the casters.
  T-nuts only keep things square. The sideways load on each one is checked against 1 kN, the low end of what they hold.
- **One kind of profile.** Eight pieces of 40x80 T-slot in two lengths and one 80x80 beam, all cut square. The holes are drilled
  through printed jigs, so a hand drill is enough.
- **Height without a ladder.** Each side is a post on the feet with a mast sliding beside it. A 12 mm ball-lock pin through both
  holds it. The pin is at 1.36 m at every setting, and you pull it from outside the frame. The number beside the pin is the setting.
- **A base that does not tip easily.** Each post stands on two stacked 40x80 feet, braced by one tapered aluminium fin. The casters
  hang off the foot ends on steel angle, which lengthens the wheelbase.
- **A trolley that cannot jump off.** Two steel cheeks around the beam carry four skateboard wheels on top and an M16 hook bar
  underneath. The knee plates are its end stops.
- **A plain hoist.** The default is a 500 kg manual chain hoist: no power, no electronics, and it holds the load by itself.

| 5 ft | The height pin, at chest height at every setting |
|---|---|
| ![5 ft](docs/images/crane_5ft.jpg) | ![The pin](docs/images/crane_pin.jpg) |

## Changing the height

1. Take the load off the hook.
2. Loosen the four guide bolts on each side a quarter turn. Friction keeps the masts where they are.
3. One person on each side: pull the pin, lift or lower the beam to the number you want, and push the pin back in.
4. Tighten the guide bolts.

For 5 ft, take the two top guide bolts out first (the mast drops below them), and put them back for any higher setting. The
moving part weighs 25 kg, plus 7 kg for the hoist, so each person lifts 12 to 16 kg.

## Using it with a robot

- **Lifting and hanging:** lock the casters, roll the trolley over the robot, and lift.
- **A safety line for standing and walking:** never let a fall be caught by a chain or a wire rope. A 75 kg robot dropping 5 cm
  onto steel pulls about 13 kN, four times the design load. Put 0.5 m of dynamic climbing rope between the hook and the robot,
  and keep the slack under 5 cm: the same fall then pulls 2.8 kN. The full table is in `docs/CHECKS.md`.
- **Walking:** unlock the casters. With the brakes on, a caught fall at 9 ft tips the frame once the rope leans 21 degrees. With
  the casters free, the frame rolls instead, up to 37 degrees. Someone walks the frame along and keeps the hook over the robot.
- **Before anyone works under it:** hang 250 kg (1.25 times the rating) at mid-span at 9 ft for ten minutes. Check that nothing
  has moved or bent, and that the beam sags about 5 mm and comes back.

## Printed parts

They never carry the robot. Their job is to make the crane easy to build and good to use:

- **Drill jigs:** they clamp onto a 40x80 and guide the 12.2 mm pin holes and the 8.5 mm bolt holes, square and centred.
- **Glide strips** between each post and mast, so they slide without galling.
- **Height numbers 5 to 9:** slot inserts on each mast.
- **Pin grips** and lanyard keepers.
- **Trolley glide pads and end bumpers** (TPU).
- **End caps** on every open profile end, and **cable clips** for the hoist and, later, the robot's tether.

The STLs are not drawn yet.

## What is next

1. **A lift yoke for Dropbear.** The halo in the viewer is a placeholder. The real one is metal, bolts to the shoulder frame and
   comes out through the carapace with its eye above the head.
2. **Files to make it:** DXFs for the plates, and STLs for the printed parts and jigs.
3. **A sensor kit:** a load cell in the line, so the teleop page can show how much of the robot's weight the crane is carrying, and a
   rope-angle sensor on the trolley.
4. **A smart tether:** one of Dropbear's own motors on a drum at the base, keeping the line just slack and locking it on a fall.
   This is what turns the crane into a walking safety system, like the body-weight support rigs used in gait rehabilitation.

## Files

| Path | What it is |
|---|---|
| `crane/design.py` | Every dimension, part and mass. Change a number here and everything else follows |
| `crane/checks.py` | The load checks, tipping and caught falls (`python -m crane.checks`) |
| `tools/build.py` | Writes `viewer/crane.json`, `docs/CHECKS.md` and `docs/PARTS.md` from the design |
| `viewer/` | The 3D viewer: the crane at each height, with Dropbear |
| `docs/CHECKS.md`, `docs/PARTS.md` | The checks, the cut list and the parts list |
| `tests/` | The design's rules: every check passes, and the parts fit together at every height |

## Run it

Python 3.10 or newer; the design and checks need nothing else (the tests need pytest).

```bash
python tools/build.py          # rebuild the checks, the parts list and the viewer's model
python -m pytest tests -q
python tools/serve.py          # the viewer at http://localhost:8014
```

With a Quest 3 on USB, `python tools/serve.py --quest` forwards the port. Open `http://localhost:8014` in the headset and press
**See it in your room** to stand the crane on your floor at full size before you buy anything.

## How it fits

Part of **Media and lab** (3D models, renders, films and lab equipment). Hub: [dropbear_media](https://github.com/Hyperspawn/dropbear_media). Neighbours: [dropbear_media](https://github.com/Hyperspawn/dropbear_media), [dropbear_blender](https://github.com/Hyperspawn/dropbear_blender).
The whole ecosystem: [Dropbear](https://github.com/Hyperspawn/Dropbear) (start there) · docs: [dropbear_docs](https://github.com/Hyperspawn/dropbear_docs).

## Licence

Code: [PolyForm Noncommercial 1.0.0](LICENSE). Everything else (CAD, models, docs, images, video, data, weights): [CC BY-NC-SA 4.0](LICENSE-ASSETS). Noncommercial use, sharing and remixing are welcome; commercial use needs a license from [Hyperspawn](https://hyperspawn.co) (priyanshu@hyperspawn.co). "Dropbear" and "Hyperspawn" are trademarks: see [TRADEMARKS.md](TRADEMARKS.md). Third-party parts keep their own licences ([THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)).
