# Changelog

## 0.1.0 — 2026-12-22
- First public release: the aiming method extracted from OpenCam Border Lightgun as a standalone library.
- Border detector (thresholds, top-hat, ring check, sub-pixel line-fitted corners), 8-corner RANSAC homography, tracking band, jump
  confirmation, One Euro filter, threaded webcam capture with reconnection, exposure search.
- Optional coloured corners (360° roll) and Wii-style sensor bar.
- Synthetic camera (`opencam.simulate`), tests, three examples, documentation of the principle, tuning and API.
