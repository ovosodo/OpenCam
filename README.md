# OpenCam

**Turn an ordinary webcam into an absolute pointing device: a white border on the screen + a homography = the point the camera aims at.**

![The idea: white border, webcam view, homography](docs/img/idea.svg)

Hold a webcam (or fix it to a toy gun, a remote, a helmet, a robot) and point it at a screen. The screen shows a white border whose
position is known. The webcam sees that border distorted by perspective; from the distortion OpenCam computes, every frame, **which screen
pixel the centre of the camera is looking at**. No infrared LEDs, no special sensors, no calibration: any USB webcam and a few lines of
Python.

This repository is the **reusable module and the documentation of the method**, so that anyone can take the idea and build on it. It
comes from [OpenCam Border Lightgun](https://github.com/ovosodo/OpenCam-Border-Lightgun), a light gun for retro-game emulators, from
which this code was extracted.

## How it works

For every webcam frame:

1. **Find the border.** A white band surrounded by black is easy to isolate: an adaptive threshold (Otsu with extra fixed levels), plus a
   morphological *top-hat* step when a bright wall or monitor bezel sticks to the border.
2. **Find the corners with sub-pixel accuracy.** Each side is fitted with a robust line through hundreds of contour points, and the corners
   are the intersections of adjacent sides. With the inner edge of the border there are **eight** corners; RANSAC drops inconsistent ones.
3. **Compute the homography** `H` that maps the corners as seen by the camera to their known screen positions.
4. **Apply `H` to the centre of the frame**: that is the aim point, in screen pixels.

Distance, angle and roll of the camera are all contained in the shape the camera sees, so nothing drifts and nothing needs recalibrating:
each frame is solved from scratch. The full explanation, with the maths, is in [docs/PRINCIPLE.md](docs/PRINCIPLE.md).

**Why a border and not the screen content?** Content changes and can be dark or full of white. The border is always the same, high
contrast, and can sit where it covers nothing (for example in the black bars of a 4:3 picture on a 16:9 screen).

## Accuracy

| Test | Result |
|---|---|
| Synthetic, 40 random poses (blur, noise, perspective, ±20° roll) | mean error **0.7 px**, max 0.8 px on a 1024x768 screen |
| Synthetic, bright wall around an overexposed screen | 40/40 found, mean error 0.8 px |
| Synthetic, coloured corners, roll 0-360° | 40/40 found, mean error 0.7 px |
| Real play, 30 fps laptop-class webcam, 1920x1080 monitor | about **99% valid frames**, 6-19 ms processing per frame |

Run the synthetic tests yourself: `python tests/test_synthetic.py`.

## Quick start

Requirements: Python 3.10 or newer, a USB webcam (30 fps is enough, 60 is better), any screen.

```bash
git clone https://github.com/ovosodo/OpenCam.git
cd OpenCam
python -m venv .venv
.venv\Scripts\activate            # Windows   (Linux/macOS: source .venv/bin/activate)
pip install -e .
```

Or install it straight into your own project: `pip install git+https://github.com/ovosodo/OpenCam.git`

Then try the examples:

| Example | What it shows | Needs |
|---|---|---|
| `python examples/01_synthetic_demo.py` | a fake camera looks at the border from random poses; prints the error | nothing |
| `python examples/02_webcam_aim.py` | full-screen border, a red crosshair follows where the webcam points | a webcam |
| `python examples/03_webcam_mouse_windows.py` | transparent border over the desktop, the webcam moves the mouse | Windows, a webcam |

## Use it in your project

```python
import time
import cv2
from opencam import AimPipeline, border_image, default_config

W, H = 1920, 1080                                  # the screen that shows the border
cfg = default_config(border={"thickness": 30})     # border thickness in screen pixels
screen = border_image(W, H, 30)                    # show this full screen (or draw the frame in your own UI)
pipe = AimPipeline(cfg, W, H)

cap = cv2.VideoCapture(0)
while True:
    ok, frame = cap.read()
    if not ok:
        break
    det, st = pipe.process(frame, time.perf_counter())
    if st.ok:
        x, y = st.aim                              # screen pixels the camera centre points at
        print(f"{x:.0f}, {y:.0f}", "on screen" if st.on_screen else "off screen")
```

- `opencam.Camera` reads the webcam in a background thread and keeps only the newest frame (lowest latency), reconnecting by itself.
- `opencam.exposure.exposure_sweep` finds a short exposure that keeps the border crisp (less motion blur, more fps).
- Lower-level pieces (`BorderDetector`, `screen_homography`, `Tracker`, `OneEuroFilter`) can be used on their own.

The API is described in [docs/API.md](docs/API.md); practical advice (border size, exposure, distance, lighting, full-screen games) in
[docs/TUNING.md](docs/TUNING.md).

## Ideas for what to build

- light guns for emulators or your own games (see the [derived project](https://github.com/ovosodo/OpenCam-Border-Lightgun));
- a presentation pointer or a "point and click" remote for a TV or projector;
- head or hat pointing for accessibility (camera on a cap, border on the screen);
- aiming for robots, turrets or camera rigs toward a display;
- interactive installations where visitors point objects at a wall projection.

## Optional extras

- **Coloured corners** (`corners.py`): coloured "L" marks in the four corners tell them apart, so the camera can be rolled a full 360°.
- **Sensor bar** (`sensor_bar.py`): a Wii-style infrared bar above the screen, calibrated automatically from the border, keeps a rough aim
  when the border leaves the frame (if your webcam sees infrared).
- **One Euro filter** (`filtering.py`): reduces jitter when still, without adding lag to fast movements.

## Limitations

- The whole border (or at least most of it) must be in the frame: very close to the screen, use a wider-angle camera or a thinner margin.
- Bright content touching the border makes its inner edge harder to see; keep a dark gap between the border and the content.
- At 30 fps, very fast movements are followed with a small delay.
- Exclusive full-screen games draw over any window: draw the border inside the game instead (an emulator artwork layout or a ReShade
  shader; see [docs/TUNING.md](docs/TUNING.md)).
- There is a systematic offset of about half a pixel (pixel-centre convention); see [ROADMAP.md](ROADMAP.md).

## Related work

The white-border principle is not new; this is an open, documented implementation of it, written from scratch.

- [Sinden Light Gun](https://en.wikipedia.org/wiki/Sinden_Light_Gun): commercial light gun with a camera and a white screen border.
- [cygun](https://github.com/Cynobs-repo/cygun): Python light gun for Windows with a USB webcam and a white frame (GPL-3.0).
- [sindenrs](https://github.com/schlarpc/sindenrs): clean-room driver in Rust for the Sinden gun, with a border-to-screen homography.
- [Space Protector](https://courses.ece.cornell.edu/ece5990/ECE5725_Fall2018_Projects/lab_yp373_sl2737/index.html) (Cornell ECE5725):
  Raspberry Pi camera gun tracking a blue border with OpenCV.
- [Boresight](https://github.com/Akay7/Boresight): computer-vision light gun with markers on the bezel.
- One Euro filter: Casiez, Roussel, Vogel, *1€ Filter*, CHI 2012 (reimplemented from the paper).

## Contributing

Ideas, issues and pull requests are welcome: other platforms, faster detection, better accuracy, new examples, projects built on it.
See [CONTRIBUTING.md](CONTRIBUTING.md) and [ROADMAP.md](ROADMAP.md).

## Credits and licence

- Concept and testing: Andrea Giarrizzo ([@ovosodo](https://github.com/ovosodo)). Code written with the help of Claude (Anthropic).
- Libraries: [OpenCV](https://github.com/opencv/opencv) (Apache-2.0), [NumPy](https://github.com/numpy/numpy) (BSD-3-Clause).
- Licence: [MIT](LICENSE).
