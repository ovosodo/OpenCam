"""No webcam needed: a fake camera looks at a screen with a white border from random poses, and the pipeline
finds where the camera centre points. Shows the camera view (green = border found, red = aim) and prints the error.

    python examples/01_synthetic_demo.py            # window, any key = next pose, Esc = quit
    python examples/01_synthetic_demo.py --no-window
"""
import argparse
import time

import cv2
import numpy as np

from opencam import AimPipeline, border_image, default_config
from opencam.simulate import camera_view, random_pose, true_aim

SW, SH = 1920, 1080

ap = argparse.ArgumentParser()
ap.add_argument("--poses", type=int, default=20)
ap.add_argument("--no-window", action="store_true")
args = ap.parse_args()

cfg = default_config(border={"thickness": 30})
screen = border_image(SW, SH, cfg["border"]["thickness"])
cv2.putText(screen, "your game / app here", (SW // 2 - 330, SH // 2), cv2.FONT_HERSHEY_SIMPLEX, 2, (90, 90, 90), 3)
rng = np.random.default_rng(7)
errors = []
for i in range(args.poses):
    pipe = AimPipeline(cfg, SW, SH)                     # new pipeline: every pose is an independent test
    H = random_pose(SW, SH, rng=rng)
    frame = camera_view(screen, H, rng=rng)
    det, st = pipe.process(frame, time.perf_counter())
    truth = true_aim(H)
    err = float(np.hypot(*(st.aim - truth))) if st.ok else None
    errors.append(err)
    print(f"pose {i + 1:2d}: {det.reason:22s} aim {'-' if not st.ok else f'{st.aim[0]:7.1f},{st.aim[1]:7.1f}'}"
          f"  true {truth[0]:7.1f},{truth[1]:7.1f}  error {'-' if err is None else f'{err:.2f} px'}")
    if not args.no_window:
        view = frame.copy()
        if det.ok:
            cv2.polylines(view, [np.round(det.outer).astype(np.int32)], True, (0, 255, 0), 2)
            if det.inner is not None:
                cv2.polylines(view, [np.round(det.inner).astype(np.int32)], True, (255, 200, 0), 2)
        c = (view.shape[1] // 2, view.shape[0] // 2)
        cv2.drawMarker(view, c, (0, 0, 255), cv2.MARKER_CROSS, 30, 2)
        cv2.imshow("OpenCam - synthetic camera (any key: next, Esc: quit)", view)
        if cv2.waitKey(0) == 27:
            break
found = [e for e in errors if e is not None]
print(f"found {len(found)}/{len(errors)}, mean error {np.mean(found):.2f} px, max {np.max(found):.2f} px")
