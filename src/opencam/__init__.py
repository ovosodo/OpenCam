"""OpenCam: turn an ordinary webcam into an absolute pointing device.

The screen shows a white border; the webcam frames it; the four corners give a homography from the
camera image to the screen, and the centre of the camera image becomes a point on the screen.

Quick start:
    from opencam import AimPipeline, default_config
    pipe = AimPipeline(default_config(), screen_w=1920, screen_h=1080)
    det, st = pipe.process(frame_bgr, time.perf_counter())
    if st.ok: print(st.aim)        # screen pixels
"""
from .border import BorderDetector, Detection
from .capture import Camera, list_cameras
from .config import DEFAULT_CONFIG, default_config
from .filtering import OneEuroFilter, PointFilter
from .geometry import order_corners, rect_corners, transform_points
from .pipeline import AimPipeline
from .render import border_image, draw_crosshair
from .tracking import TrackState, Tracker, screen_homography

__version__ = "0.1.0"
__all__ = ["AimPipeline", "BorderDetector", "Camera", "DEFAULT_CONFIG", "Detection", "OneEuroFilter", "PointFilter",
           "TrackState", "Tracker", "border_image", "default_config", "draw_crosshair", "list_cameras", "order_corners",
           "rect_corners", "screen_homography", "transform_points"]
