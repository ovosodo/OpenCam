"""Size of the main screen in real pixels (used by the examples)."""
import os


def screen_size():
    if os.name == "nt":
        import ctypes
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)      # real pixels, not scaled ones
        except (AttributeError, OSError):
            ctypes.windll.user32.SetProcessDPIAware()
        u = ctypes.windll.user32
        return u.GetSystemMetrics(0), u.GetSystemMetrics(1)
    import tkinter
    r = tkinter.Tk()
    r.withdraw()
    size = r.winfo_screenwidth(), r.winfo_screenheight()
    r.destroy()
    return size
