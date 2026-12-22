"""Images to show on the screen: the white border the webcam looks for, and a crosshair."""
import cv2
import numpy as np


def border_image(width, height, thickness=30, margin=0, color=(255, 255, 255), background=(0, 0, 0)):
    """A width x height BGR image with a white frame `thickness` pixels wide, `margin` pixels from the edge.
    Keep what you draw inside the frame dark, or at least away from the border: bright content touching
    the border makes it harder to see its inner edge."""
    img = np.full((height, width, 3), background, np.uint8)
    m, t = int(margin), int(thickness)
    cv2.rectangle(img, (m, m), (width - 1 - m, height - 1 - m), color, -1)
    cv2.rectangle(img, (m + t, m + t), (width - 1 - m - t, height - 1 - m - t), background, -1)
    return img


def draw_crosshair(img, point, size=18, color=(0, 0, 255), thickness=2):
    """Draws a crosshair at `point` (x, y) if it is inside the image."""
    if point is None:
        return img
    x, y = int(round(point[0])), int(round(point[1]))
    cv2.line(img, (x - size, y), (x + size, y), color, thickness, cv2.LINE_AA)
    cv2.line(img, (x, y - size), (x, y + size), color, thickness, cv2.LINE_AA)
    cv2.circle(img, (x, y), size // 2, color, thickness, cv2.LINE_AA)
    return img
