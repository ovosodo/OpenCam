"""Real webcam: this window fills the screen with the white border and draws a red crosshair where the webcam
points. Hold the webcam (or the gun it is mounted in) 50-100 cm from the screen, aim, and the crosshair follows.

    python examples/02_webcam_aim.py [--camera 0] [--backend any|dshow|msmf] [--thickness 30]

Keys: Esc = quit, x = exposure search (frame the whole screen and keep still ~15 s), p = camera preview on/off.
"""
import argparse
import time

import cv2

from opencam import AimPipeline, Camera, border_image, default_config, draw_crosshair
from opencam.exposure import exposure_sweep
from screen_size import screen_size

ap = argparse.ArgumentParser()
ap.add_argument("--camera", type=int, default=0)
ap.add_argument("--backend", default="any", help="any, dshow or msmf (Windows)")
ap.add_argument("--thickness", type=int, default=30)
args = ap.parse_args()

SW, SH = screen_size()
cfg = default_config(border={"thickness": args.thickness})
pipe = AimPipeline(cfg, SW, SH)
cam = Camera(args.camera, 1280, 720, 60, "MJPG", args.backend).open()
background = border_image(SW, SH, args.thickness)
win = "OpenCam - webcam aim (Esc: quit)"
cv2.namedWindow(win, cv2.WINDOW_NORMAL)
cv2.setWindowProperty(win, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
preview, last_seq, last_print = True, -1, 0.0
try:
    while True:
        seq, frame, t = cam.latest()
        if frame is not None and seq != last_seq:
            last_seq = seq
            det, st = pipe.process(frame, t)
            img = background.copy()
            if preview:   # dim and small, far from the border: it must not look like part of the border
                small = cv2.resize(frame, (SW // 4, SW // 4 * frame.shape[0] // frame.shape[1]))
                y, x = (SH - small.shape[0]) // 2, (SW - small.shape[1]) // 2
                img[y:y + small.shape[0], x:x + small.shape[1]] = (small * 0.3).astype("uint8")
            if st.ok:
                draw_crosshair(img, st.aim)
            cv2.putText(img, f"{cam.fps:.0f} fps  {det.reason}", (args.thickness + 20, SH - args.thickness - 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (110, 110, 110), 1, cv2.LINE_AA)
            cv2.imshow(win, img)
            if time.perf_counter() - last_print > 0.5:
                last_print = time.perf_counter()
                print("aim:", "lost" if not st.ok else f"{st.aim[0]:.0f}, {st.aim[1]:.0f}")
        k = cv2.waitKey(1) & 0xFF
        if k == 27:
            break
        if k == ord("p"):
            preview = not preview
        if k == ord("x"):
            exposure_sweep(cam, pipe.score_frame, [-2, -3, -4, -5, -6, -7, -8, -9, -10, -11],
                           lambda s: cv2.waitKey(max(1, int(s * 1000))), print)
finally:
    cam.close()
    cv2.destroyAllWindows()
