# API

All names below are importable from `opencam` unless a module is shown.

## AimPipeline(cfg=None, screen_w=1920, screen_h=1080)

The complete per-frame method: border search with tracking band, homography, aim point, optional coloured corners and sensor bar,
jump confirmation.

- `process(frame_bgr, t) -> (Detection, TrackState)`: `t` is a time in seconds (e.g. `time.perf_counter()`), used by the filter and the
  tracking band.
- `monitor_ok`: True when the screen is recognised with certainty (full ring, or a screen-shaped quadrilateral stable for 1 s).
- `score_frame(frame, t)`: 0 = no border, 1 = outer contour, 2 = full ring (+ colours); used by the exposure search.
- `tracker.aim_cam`: image point used as the aim (None = image centre).
- `sensor_only`: aim from the sensor bar alone (when enabled in the config).

## TrackState

`ok`, `aim` (x, y screen pixels, filtered), `aim_raw` (unfiltered), `on_screen`, `H_cam2screen`, `H_screen2cam`, `outer`, `inner`
(4x2 corners in camera pixels), `confidence` (0-1), `source` ("border" or "sensor bar").

## Detection

`ok`, `outer`, `inner` (4x2 corners TL, TR, BR, BL in camera pixels; `inner` may be None), `confidence`, `threshold`, `reason`
(human-readable: "full ring", "outer contour only", "no bright area"...), `color_matches`, `rotation`.

## BorderDetector(use_otsu=True, min_threshold=140, fixed_threshold=200, min_area_frac=0.02, blur=3, color_mask=False, ..., tophat=True)

`detect(frame, gate=None) -> Detection`. `gate` is an optional mask: pixels outside it are ignored. `expected_hole_ratio` (inner/outer
area) can be set to reject holes that are too small.

## screen_homography(det, screen_w, screen_h, margin, thickness, ransac_px=25.0)

Camera-to-screen homography from a `Detection` (4 or 8 corners, RANSAC with 8). Sets `det.outer_rejected`.

## Tracker(cfg, screen_w, screen_h)

`update(det, frame_shape, t) -> TrackState`: homography, aim point and One Euro filter.

## Camera(index=0, width=1280, height=720, fps=60, fourcc="MJPG", backend="dshow")

Threaded capture keeping only the newest frame; reconnects by itself when the webcam is unplugged and plugged back.

- `probe(modes, min_fps=25, log=print)`: tries `[backend, fourcc, w, h, fps]` modes, keeps the first fast enough (call before `open`).
- `open()`, `close()`, `latest() -> (seq, frame, t)`, `fps`, `lost`, `info()`.
- `set_exposure(value)`, `set_auto_exposure()`, `show_settings()` (DirectShow settings dialog).
- `list_cameras(max_index=6, backend="dshow") -> [(index, w, h)]`.

Backends: `"any"` everywhere; `"dshow"` and `"msmf"` on Windows.

## opencam.exposure

`exposure_sweep(cam, score_frame, values, wait, log)` -> chosen value or None. `wait(seconds)` is your wait function
(`time.sleep`, or `cv2.waitKey` to keep OpenCV windows alive).

## Filters

`OneEuroFilter(min_cutoff, beta, d_cutoff)`; `PointFilter(**kw)` applies it to x and y: `f(x, y, t) -> (x, y)`, `reset()`.

## Drawing and geometry

- `border_image(w, h, thickness=30, margin=0)`, `draw_crosshair(img, point)`.
- `rect_corners(x0, y0, x1, y1)`, `order_corners(pts)`, `transform_points(H, pts)`; `opencam.geometry.looks_like_screen`,
  `refine_quad`, `draw_warped_grid`.

## opencam.simulate

`random_pose(screen_w, screen_h, cam_w, cam_h, rng)`, `camera_view(screen, H, cam_w, cam_h, rng)`, `true_aim(H, cam_w, cam_h)`: a fake
webcam for tests and experiments.

## Optional modules

- `opencam.corners`: `draw_markers(img, cfg)` draws the coloured L corners; enable with `default_config(corners={"enabled": True})`.
- `opencam.sensor_bar`: `SensorBar`, `PairTracker`; enable with `default_config(sensor_bar={"enabled": True})`.
