# The principle

## 1. A reference the program controls

The screen shows a white rectangular frame of known thickness `t`, at a known distance `m` (margin) from the screen edge. In screen
pixels, for a `W x H` screen, its outer corners are

    (m, m)   (W - m, m)   (W - m, H - m)   (m, H - m)

and its inner corners are the same rectangle shrunk by `t`. Nothing else has to be known about the screen or its content.

## 2. What the camera sees

A camera looking at a flat rectangle from any position sees a **quadrilateral**: the rectangle transformed by a *homography*, a 3x3
matrix `H` (8 degrees of freedom) that maps points of the screen plane to points of the image:

    [x']     [h11 h12 h13] [X]
    [y']  ~  [h21 h22 h23] [Y]          image point = (x'/w', y'/w')
    [w']     [h31 h32  1 ] [1]

Four point correspondences (the four corners) are enough to solve for `H`. Distance changes the size of the quadrilateral, yaw and pitch
make it a trapezoid, roll rotates it: all of this is inside `H`, so nothing about the camera pose needs to be measured.

## 3. From the image to the screen

`H` is invertible. Its inverse maps **image points to screen points**. The camera is held so that its optical centre looks where the
user aims, so the aim point is simply

    aim = H⁻¹ · (image centre)

That is the whole method. If the camera is not aligned with the thing it is mounted on (a gun barrel, a remote), use another image point
instead of the centre (`Tracker.aim_cam`), or correct the aim point afterwards.

## 4. Making it robust

The difficult part is not the maths but finding the corners reliably and precisely in real webcam frames.

**Segmentation.** The border is the brightest large structure in the frame. The detector thresholds the image (Otsu, never below a
minimum, plus a few fixed higher levels in case a bright wall merges with the border at the Otsu level) and keeps contours that touch no
image edge and approximate a convex quadrilateral.

**Ring check.** A real border is a *ring*: a quadrilateral with a quadrilateral hole whose area ratio is known from `t`, `m`, `W`, `H`. A
white window, menu or wall is a filled shape, so a ring always wins over a filled rectangle, and holes much smaller than expected are
rejected.

**Top-hat.** When the camera is overexposed and a light wall or bezel touches the border, a plain threshold sees one big blob. The
morphological top-hat (image minus its opening with a kernel wider than the border) keeps thin bright stripes and removes large uniform
areas, separating the border again. It costs a few milliseconds, so it runs only when the plain thresholds fail.

**Sub-pixel corners.** Instead of trusting the four polygon vertices, every contour point is assigned to its nearest side; each side is
fitted with a robust line (`cv2.fitLine`, Huber loss) excluding the points near the corners; corners are the intersections of adjacent
lines. Hundreds of points per side average out noise and pixelation.

**Eight corners and RANSAC.** Overexposure makes the outer edge grow and the inner edge shrink by about the same amount; using both
cancels most of that bias. With eight correspondences `H` is estimated with RANSAC, so one corner pulled away (for example by a bright
bezel) is dropped instead of bending the result.

**Screen-shape check.** With a normal webcam (45-80° field of view) the two sides of a real screen seen in perspective must come out
perpendicular and in the right proportions once the focal length is taken into account (`geometry.looks_like_screen`). This rejects
quadrilaterals that are not the screen.

**Tracking band.** Once the border has been seen, the next frame searches only in a band around its predicted position, ignoring the
inside of the frame: bright content inside the screen can no longer be mistaken for the border.

**Jump confirmation.** A jump of more than a quarter of the screen in one frame is applied only if the next frame confirms it.

## 5. Why not the screen content itself?

Feature matching on the content (ORB, SIFT...) works only if the content is textured and known, changes every frame, and costs much more.
A constant, high-contrast frame is cheap to find, independent of what is shown, and can be placed where it hides nothing (black bars,
a thin outline around a window).

## 6. Error budget

- Corner noise: with ~1000 contour points per side, line fitting gives corners to a fraction of a pixel in the camera image.
- The camera has fewer pixels than the screen (e.g. the screen fills ~800 of 1280 camera pixels): one camera pixel is about two to three
  screen pixels, so sub-pixel corners matter.
- Lens distortion is not modelled: cheap webcams have little of it near the centre, where the aim point is. Calibrating the camera with
  OpenCV and undistorting the corners would remove it (see [ROADMAP.md](../ROADMAP.md)).
- Latency: one camera frame (33 ms at 30 fps) plus processing (6-19 ms on a laptop) plus display.
