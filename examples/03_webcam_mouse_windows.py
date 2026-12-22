"""Windows: the webcam becomes an absolute mouse. A transparent, click-through window draws only the white
border over the desktop (or over a windowed / borderless game); the mouse cursor goes where the webcam points.

    python examples/03_webcam_mouse_windows.py [--camera 0] [--backend dshow] [--thickness 30]

Safety: the mouse moves only while the screen is seen; press Pause/Break to stop or resume, Ctrl+Alt+Q to quit.
Exclusive full-screen games draw over any window: draw the border inside the game instead (see docs/TUNING.md).
"""
import argparse
import ctypes
import tkinter as tk

from opencam import AimPipeline, Camera, default_config
from screen_size import screen_size

ap = argparse.ArgumentParser()
ap.add_argument("--camera", type=int, default=0)
ap.add_argument("--backend", default="dshow")
ap.add_argument("--thickness", type=int, default=30)
args = ap.parse_args()

SW, SH = screen_size()
u = ctypes.windll.user32
cfg = default_config(border={"thickness": args.thickness}, filter={"enabled": True})   # light smoothing for a mouse
pipe = AimPipeline(cfg, SW, SH)
cam = Camera(args.camera, 1280, 720, 60, "MJPG", args.backend).open()

# full-screen overlay: magenta = transparent, so only the white border is visible
root = tk.Tk()
root.overrideredirect(True)
root.geometry(f"{SW}x{SH}+0+0")
root.attributes("-topmost", True)
root.attributes("-transparentcolor", "#ff00ff")
c = tk.Canvas(root, width=SW, height=SH, bg="#ff00ff", highlightthickness=0)
c.pack()
t = args.thickness
for x0, y0, x1, y1 in ((0, 0, SW, t), (0, SH - t, SW, SH), (0, 0, t, SH), (SW - t, 0, SW, SH)):
    c.create_rectangle(x0, y0, x1, y1, fill="white", outline="")
root.update()
hwnd = u.GetParent(root.winfo_id())
GWL_EXSTYLE, WS_EX_LAYERED, WS_EX_TRANSPARENT, WS_EX_TOOLWINDOW, WS_EX_NOACTIVATE = -20, 0x80000, 0x20, 0x80, 0x8000000
u.SetWindowLongW(hwnd, GWL_EXSTYLE, u.GetWindowLongW(hwnd, GWL_EXSTYLE) | WS_EX_LAYERED | WS_EX_TRANSPARENT
                 | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE)          # clicks go through, never takes the focus

state = {"seq": -1, "paused": False, "pause_down": False}


def tick():
    down = bool(u.GetAsyncKeyState(0x13) & 0x8000)               # Pause/Break
    if down and not state["pause_down"]:
        state["paused"] = not state["paused"]
        print("paused" if state["paused"] else "resumed")
    state["pause_down"] = down
    if u.GetAsyncKeyState(0x11) & 0x8000 and u.GetAsyncKeyState(0x12) & 0x8000 and u.GetAsyncKeyState(0x51) & 0x8000:
        root.destroy()                                           # Ctrl+Alt+Q
        return
    seq, frame, ts = cam.latest()
    if frame is not None and seq != state["seq"]:
        state["seq"] = seq
        det, st = pipe.process(frame, ts)
        if st.ok and st.on_screen and pipe.monitor_ok and not state["paused"]:
            u.SetCursorPos(int(st.aim[0]), int(st.aim[1]))
    root.attributes("-topmost", True)
    root.after(5, tick)


print("Webcam mouse running: Pause/Break = pause, Ctrl+Alt+Q = quit")
root.after(500, tick)
try:
    root.mainloop()
finally:
    cam.close()
