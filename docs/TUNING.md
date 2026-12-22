# Practical tuning

## Border

- **Thickness**: about 30 px on a 1920x1080 screen viewed from 0.5-1.5 m. Thicker is easier to find from far away; thinner hides less.
  Set it with `default_config(border={"thickness": ...})`, matching what you draw.
- **Margin**: distance of the frame from the screen edge (`border.margin`). Keep it 0 unless the screen edge is hidden by a bezel.
- **Keep the content away from the border.** A dark gap of a few pixels (or more) between the frame and bright content keeps the inner
  edge visible; the inner edge is what makes the ring check and the eight-corner fit possible.
- **Dark surroundings help**: a dark user interface or dark bars mean the webcam sees the whole ring even when overexposed.
- To draw the frame: `opencam.border_image()` gives a full-screen image; in your own UI just draw four white rectangles; over other
  programs use a transparent click-through window (see `examples/03_webcam_mouse_windows.py`).

## Full-screen games and apps

Exclusive full-screen programs draw over every window, so the frame must be drawn **inside** them:

- emulators often support overlays or artwork (for MAME, an artwork layout with four white rectangles around the game screen);
- for DirectX/OpenGL/Vulkan games a post-processing injector such as ReShade can draw a border shader;
- borderless-window mode is usually enough, and lets a normal overlay window stay on top.

## Camera

- **Format**: ask for MJPG; uncompressed YUY2 at 1280x720 often runs at only 5-10 fps on USB 2.0. `Camera.probe(modes)` tries a list of
  modes and keeps the first that reaches a minimum frame rate.
- **Frame rate**: 30 fps is usable, 60 fps halves the delay. Many cheap webcams advertise 60 but deliver 30: measure it (`cam.fps`).
- **Exposure**: automatic exposure makes the white border bleed and the frame rate drop in the dark. Use a short manual exposure:
  `exposure_sweep(cam, pipe.score_frame, values, wait, print)` tries values from dark to bright and keeps a short one that still finds the
  ring. On Windows DirectShow values are about log2(seconds), typically -11 (dark) to -2 (bright).
- **Focus**: a fixed-focus webcam is fine; autofocus hunting can blur the border for a moment.

## Distance and field of view

The whole border must be inside the camera frame. With a horizontal field of view `fov` and distance `d`, the camera sees a width of
`2 · d · tan(fov/2)`. Aiming at a corner of the screen while still seeing the opposite corner needs roughly twice the screen size in view:
for a 20" 4:3 monitor (40.6 x 30.5 cm) at 60 cm that is about 68° horizontal. Typical webcams (60-78°) work from about 1-2 times the
screen width away; closer requires a wider lens.

## Camera not on the aiming axis

A camera fixed beside a gun barrel or a remote looks in a slightly different direction:

- a constant **angle** offset: set `pipe.tracker.aim_cam = (x, y)`, the image point that matches the barrel (find it once by aiming at
  the screen centre);
- a **parallax** offset equal to the physical distance between camera and barrel, which matters only at short range.

## Smoothing

`default_config(filter={"enabled": True, "min_cutoff": 1.0, "beta": 0.02})` enables the One Euro filter: lower `min_cutoff` = less jitter
when still, higher `beta` = less lag when moving fast. Leave it off for the lowest latency (light guns); turn it on for a mouse pointer.

## Performance

Processing is 2-6 ms when the ring is found with a plain threshold, up to ~19 ms with the top-hat step and coloured corners at 1280x720 on
a laptop. If you need 60 fps on a slow machine, process a 640x480 stream or disable the top-hat (`detector.tophat`).
