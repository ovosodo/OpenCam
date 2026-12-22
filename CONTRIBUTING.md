# Contributing

Thanks for helping. Everything here is in English: code, comments, docs, issues.

1. Fork, then `pip install -e ".[test]"` in a virtual environment.
2. Keep the core library free of platform-specific code (`opencam` depends only on NumPy and OpenCV); platform code goes in `examples/`.
3. Run `python -m pytest -q` (or `python tests/test_synthetic.py`): accuracy must not get worse. Add a synthetic test for new behaviour.
4. For real-camera changes, describe the webcam, resolution, fps and lighting you tested with, and the valid-frame percentage.
5. Small, focused pull requests are easiest to review.

Built something with OpenCam? Open an issue to have it listed in the README.
