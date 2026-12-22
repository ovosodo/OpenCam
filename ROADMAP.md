# Roadmap and open ideas

Contributions welcome on any of these.

- **Half-pixel offset**: the synthetic tests show a constant error of about +0.5 px on both axes (pixel-centre convention between contour
  points and screen coordinates). Fixing it should bring the mean error close to 0.2 px.
- **Lens distortion**: optional camera calibration (OpenCV chessboard) and undistortion of the corners.
- **Speed**: detection on a downscaled image first, full resolution only around the corners; target < 5 ms at 1280x720 for 60 fps
  webcams.
- **Partially visible border**: rebuild the frame from three sides (the line fits already use whole sides), so the camera can come closer.
- **Platforms**: examples for Linux and macOS (absolute mouse with `uinput` / Quartz), a Raspberry Pi example.
- **Packaging**: release on PyPI.
- **More examples**: a pygame shooting game, a presentation pointer, head pointing for accessibility.
