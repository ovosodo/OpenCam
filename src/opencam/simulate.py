"""A fake webcam for trying the method without hardware: the screen image is projected with a random
pose (position, distance, roll, perspective), blurred and made noisy like a real webcam frame."""
import cv2
import numpy as np

from .geometry import rect_corners


def random_pose(screen_w, screen_h, cam_w=1280, cam_h=720, rng=None, roll_deg=20, scale=(0.45, 0.75), skew_px=35):
    """Homography screen -> camera image for a random pose that keeps the whole screen in the frame."""
    rng = rng or np.random.default_rng()
    while True:
        cx, cy = cam_w / 2 + rng.uniform(-0.12, 0.12) * cam_w, cam_h / 2 + rng.uniform(-0.12, 0.12) * cam_h
        k = rng.uniform(*scale) * min(cam_w / screen_w, cam_h / screen_h)
        w, h = screen_w * k, screen_h * k
        base = np.array([[-w, -h], [w, -h], [w, h], [-w, h]]) / 2
        a = np.radians(rng.uniform(-roll_deg, roll_deg))
        R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
        quad = base @ R.T + [cx, cy] + rng.uniform(-skew_px, skew_px, (4, 2))
        if (quad > 5).all() and (quad[:, 0] < cam_w - 5).all() and (quad[:, 1] < cam_h - 5).all():
            return cv2.getPerspectiveTransform(rect_corners(0, 0, screen_w, screen_h), quad.astype(np.float32))


def camera_view(screen, H_screen2cam, cam_w=1280, cam_h=720, rng=None, noise=6.0, background=0):
    """What the webcam would see: the screen warped by the pose, blurred, with gain, offset and noise."""
    rng = rng or np.random.default_rng()
    cam = cv2.warpPerspective(screen, H_screen2cam, (cam_w, cam_h), borderValue=(background,) * 3)
    cam = cv2.GaussianBlur(cam, (5, 5), 1.2).astype(np.float32)
    cam = cam * 0.9 + 15 + rng.normal(0, noise, cam.shape)
    return np.clip(cam, 0, 255).astype(np.uint8)


def true_aim(H_screen2cam, cam_w=1280, cam_h=720):
    """The screen point the centre of the camera really looks at (to measure the error)."""
    p = np.float32([[[(cam_w - 1) / 2.0, (cam_h - 1) / 2.0]]])
    return cv2.perspectiveTransform(p, np.linalg.inv(H_screen2cam)).reshape(2)
