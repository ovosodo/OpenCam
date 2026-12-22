"""Accuracy tests without a webcam (pytest, or: python tests/test_synthetic.py).
A screen with the white border, a dark grid and a filled white rectangle (a false positive) is projected
with random poses into a blurred, noisy fake webcam frame; the computed aim must match the true one."""
import time

import cv2
import numpy as np

from opencam import AimPipeline, BorderDetector, default_config, screen_homography, transform_points
from opencam.corners import CornerColorClassifier, apply_corner_colors, draw_markers
from opencam.simulate import camera_view, random_pose, true_aim

SW, SH, T = 1024, 768, 30
CW, CH = 1280, 720


def make_screen():
    s = np.zeros((SH, SW, 3), np.uint8)
    s[:, :] = 255
    s[T:SH - T, T:SW - T] = 0
    for i in range(1, 8):
        cv2.line(s, (SW * i // 8, T), (SW * i // 8, SH - T), (90,) * 3, 1)
        cv2.line(s, (T, SH * i // 8), (SW - T, SH * i // 8), (90,) * 3, 1)
    cv2.rectangle(s, (300, 250), (520, 400), (255,) * 3, -1)     # white "game" menu
    return s


def _errors(n, seed, screen, detect, **pose):
    rng = np.random.default_rng(seed)
    errs, fails = [], 0
    for _ in range(n):
        H = random_pose(SW, SH, CW, CH, rng=rng, **pose)
        cam = camera_view(screen, H, CW, CH, rng=rng)
        est = detect(cam, H)
        if est is None:
            fails += 1
            continue
        errs.append(float(np.linalg.norm(est - true_aim(H, CW, CH))))
    return np.array(errs or [999.0]), fails


def test_border_accuracy(n=40):
    det = BorderDetector()

    def detect(cam, H):
        d = det.detect(cam)
        return transform_points(screen_homography(d, SW, SH, 0, T), [[(CW - 1) / 2, (CH - 1) / 2]])[0] if d.ok else None
    errs, fails = _errors(n, 1, make_screen(), detect)
    print(f"border: poses {n}  failed {fails}  mean error {errs.mean():.2f} px  max {errs.max():.2f} px")
    assert fails == 0 and errs.max() < 4.0


def test_pipeline(n=30):
    def detect(cam, H):
        _, st = AimPipeline(default_config(border={"thickness": T}), SW, SH).process(cam, time.perf_counter())
        return st.aim if st.ok else None
    errs, fails = _errors(n, 3, make_screen(), detect)
    print(f"pipeline: poses {n}  failed {fails}  mean error {errs.mean():.2f} px  max {errs.max():.2f} px")
    assert fails == 0 and errs.max() < 4.0


def test_colored_corners_full_rotation(n=40):
    cfg = default_config(border={"thickness": T}, corners={"enabled": True})
    screen = make_screen()
    draw_markers(screen, cfg)
    det = BorderDetector(color_mask=True)
    cls = CornerColorClassifier(cfg["corners"]["colors"], cfg["corners"]["min_sat"], cfg["corners"]["min_val"])

    def detect(cam, H):
        d = apply_corner_colors(cam, det.detect(cam), SW, SH, cfg, cls, det.last_hsv)
        if not d.ok or d.color_matches < 3:
            return None
        return transform_points(screen_homography(d, SW, SH, 0, T), [[(CW - 1) / 2, (CH - 1) / 2]])[0]
    errs, fails = _errors(n, 2, screen, detect, roll_deg=180, scale=(0.4, 0.55), skew_px=25)
    print(f"coloured corners, 0-360 deg: poses {n}  failed {fails}  mean error {errs.mean():.2f} px  max {errs.max():.2f} px")
    assert fails == 0 and errs.max() < 4.0


def test_bright_wall(n=40):
    """Bright wall (190) around an overexposed screen: the top-hat step must still separate the border."""
    det = BorderDetector(extra_thresholds=())
    rng = np.random.default_rng(5)
    screen = make_screen()
    errs, fails = [], 0
    for _ in range(n):
        H = random_pose(SW, SH, CW, CH, rng=rng, roll_deg=15, skew_px=25)
        cam = cv2.warpPerspective(screen, H, (CW, CH), borderValue=(190,) * 3)
        cam = np.clip(cv2.GaussianBlur(cam, (5, 5), 1.2) * 1.1 + rng.normal(0, 6, cam.shape), 0, 255).astype(np.uint8)
        d = det.detect(cam)
        if not d.ok or d.inner is None:
            fails += 1
            continue
        est = transform_points(screen_homography(d, SW, SH, 0, T), [[(CW - 1) / 2, (CH - 1) / 2]])[0]
        errs.append(float(np.linalg.norm(est - true_aim(H, CW, CH))))
    errs = np.array(errs or [999.0])
    print(f"bright wall: poses {n}  ring not found {fails}  mean error {errs.mean():.2f} px  max {errs.max():.2f} px")
    assert fails == 0 and errs.max() < 4.0


if __name__ == "__main__":
    ok = True
    for test in (test_border_accuracy, test_pipeline, test_colored_corners_full_rotation, test_bright_wall):
        try:
            test()
        except AssertionError:
            ok = False
            print("  -> FAILED:", test.__name__)
    print("RESULT:", "PASSED" if ok else "FAILED")
    raise SystemExit(0 if ok else 1)
