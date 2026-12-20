"""2D action-animation effects on numpy BGR uint8 frames (OpenCV conventions).

Every effect is a function ``fx(frame, k, n, anchor, **params) -> frame``:
``k`` is the 0-based frame inside the effect window, ``n`` the window length and
``anchor`` the frame at the window start. Effects are pure and seeded, so frame N is the
same on every run.
"""
import math

import cv2
import numpy as np

# (ink, paper) pairs in BGR for silhouette frames: black/white -> brown -> pink/red.
PALETTE = [((0, 0, 0), (255, 255, 255)), ((73, 77, 96), (209, 214, 221)), ((157, 161, 221), (40, 47, 131))]


def invert_light(f):
    """Inverted, faded line-art look: dark areas become pale, light areas stay pale."""
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32)
    return cv2.merge([np.clip(255 - (255 - g) * 0.35, 0, 255).astype(np.uint8)] * 3)


def silhouette(f, fg=(0, 0, 0), bg=(255, 255, 255), thr=None, mask=None):
    """Two-colour frame: bright areas (or ``mask``) get ``fg``, the rest ``bg``.
    Default threshold is Otsu; a fixed one turns light backgrounds into one flat colour."""
    if mask is None:
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        mask = (cv2.threshold(g, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)[1] if thr is None
                else (g > thr).astype(np.uint8) * 255) > 0
    return np.where(mask[..., None], np.uint8(fg), np.uint8(bg))


def over(f, mask, color):
    """Paint ``color`` over ``f`` where the 0..1 ``mask`` is set."""
    return (f * (1 - mask[..., None]) + np.float32(color) * mask[..., None]).astype(np.uint8)


def focus_lines_mask(h, w, seed, center=(0.5, 0.5), n=220, inner=(0.18, 0.30), jitter=0.10):
    """Radial 'focus' lines: n thin triangles from an inner radius (fraction of height) to
    past the frame edge. The centre and every line change with ``seed``. Returns 0..1."""
    rng = np.random.default_rng(seed)
    cx = w * (center[0] + rng.uniform(-jitter, jitter) / 2)
    cy = h * (center[1] + rng.uniform(-jitter, jitter) / 2)
    far = math.hypot(w, h)
    m = np.zeros((h, w), np.float32)
    for _ in range(n):
        a, r0 = rng.uniform(0, math.tau), h * rng.uniform(*inner)
        hw = rng.uniform(0.5, 2.5) / far * 6          # half width at the outer end, radians
        pts = np.int32([[cx + r0 * math.cos(a), cy + r0 * math.sin(a)],
                        [cx + far * math.cos(a - hw), cy + far * math.sin(a - hw)],
                        [cx + far * math.cos(a + hw), cy + far * math.sin(a + hw)]])
        cv2.fillConvexPoly(m, pts, 1.0, cv2.LINE_AA)
    return cv2.GaussianBlur(m, (0, 0), 0.6)


def speed_lines_mask(h, w, seed, n=80, length=(0.25, 0.60)):
    """Horizontal speed lines, 25..60 % of the width long, 1..4 px thick. Returns 0..1."""
    rng = np.random.default_rng(seed)
    m = np.zeros((h, w), np.float32)
    for _ in range(n):
        y, ln = int(rng.uniform(0, h)), int(w * rng.uniform(*length))
        x = int(rng.uniform(-ln * 0.3, w - ln * 0.7))
        cv2.line(m, (x, y), (x + ln, y), 1.0, int(rng.integers(1, 5)), cv2.LINE_AA)
    return m


def flare_mask(h, w, center=(0.5, 0.5), radius=0.18):
    """Cross-shaped lens flare: soft glow plus horizontal, vertical and faint diagonal streaks."""
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    r = radius * h
    dx, dy = xs - center[0] * w, ys - center[1] * h
    glow = np.exp(-((dx * dx + dy * dy) / (r * r)))
    hs = np.exp(-(dy / (r * 0.05)) ** 2) * np.exp(-np.abs(dx) / (r * 3))
    vs = np.exp(-(dx / (r * 0.05)) ** 2) * np.exp(-np.abs(dy) / (r * 3))
    u, v = (dx + dy) / 1.414, (dx - dy) / 1.414
    ds = 0.4 * (np.exp(-(v / (r * 0.04)) ** 2) * np.exp(-np.abs(u) / (r * 1.5))
                + np.exp(-(u / (r * 0.04)) ** 2) * np.exp(-np.abs(v) / (r * 1.5)))
    return np.clip(glow + hs + vs + ds, 0, 1)


# ---- window effects ---------------------------------------------------------------------

def strobe(f, k, n, anchor, center=(0.5, 0.5), seed=0, mask=None, **_):
    """Impact frames: every other frame is a dark silhouette with white focus lines, the
    frames between are a pale inverted drawing with black lines. Built from the anchor frame.
    The first frame is shown twice so it can be read."""
    h, w = anchor.shape[:2]
    j = max(k - 1, 0) if n > 2 else k                 # frame 0 repeats frame 1's picture
    if j % 2 == 0:
        ink, paper = PALETTE[min(len(PALETTE) - 1, j * len(PALETTE) // n)]
        # fewer lines on the dark frame, otherwise it brightens and the alternation dies
        return over(silhouette(anchor, paper, ink, mask=mask), focus_lines_mask(h, w, seed + j, center, n=110), (255, 255, 255))
    return over(invert_light(anchor), focus_lines_mask(h, w, seed + j, center, n=80), (0, 0, 0))


def silhouette_hold(f, k, n, anchor, **_):
    """The whole window as one flat two-colour silhouette."""
    ink, paper = PALETTE[0]
    return silhouette(f, paper, ink)


def hitstop(f, k, n, anchor, **_):
    """Freeze: every frame of the window repeats the anchor frame."""
    return anchor


def zoom(f, k, n, anchor, peak=1.25, **_):
    """Zoom punch: scale ``peak`` on the first frame, exponential decay back to 1."""
    s = 1 + (peak - 1) * math.exp(-3 * k / max(n / 2, 1))
    h, w = f.shape[:2]
    return cv2.warpAffine(f, cv2.getRotationMatrix2D((w / 2, h / 2), 0, s), (w, h), borderMode=cv2.BORDER_REFLECT)


def shake(f, k, n, anchor, amp=18, decay=0.78, seed=0, **_):
    """Random offset of up to ``amp`` px (at 1080 px width) times ``decay**k``."""
    h, w = f.shape[:2]
    a = amp * w / 1080 * decay ** k
    rng = np.random.default_rng(seed * 100 + k)
    m = np.float32([[1, 0, rng.uniform(-a, a)], [0, 1, rng.uniform(-a, a)]])
    return cv2.warpAffine(f, m, (w, h), borderMode=cv2.BORDER_REFLECT)


def speed(f, k, n, anchor, lines=80, seed=0, color=(255, 255, 255), **_):
    """Horizontal speed lines, redrawn every 2 frames (animation 'on twos')."""
    h, w = f.shape[:2]
    return over(f, speed_lines_mask(h, w, seed + k // 2, lines), color)


def focus(f, k, n, anchor, lines=110, seed=0, center=(0.5, 0.5), color=(255, 255, 255), **_):
    """Radial focus lines over the live frame."""
    h, w = f.shape[:2]
    return over(f, focus_lines_mask(h, w, seed + k, center, lines), color)


def smear(f, k, n, anchor, angle=0.0, length=0.15, **_):
    """Directional blur, ``length`` = fraction of the width, ``angle`` in degrees."""
    ln = max(3, int(f.shape[1] * length)) | 1
    ker = np.zeros((ln, ln), np.float32)
    ker[ln // 2] = 1
    ker = cv2.warpAffine(ker, cv2.getRotationMatrix2D((ln / 2 - 0.5, ln / 2 - 0.5), angle, 1), (ln, ln))
    return cv2.filter2D(f, -1, ker / max(float(ker.sum()), 1e-6))


def stretch(f, k, n, anchor, sy=1.6, cy=0.5, **_):
    """Vertical stretch by ``sy`` about row ``cy`` (fraction); frame size is kept."""
    h, w = f.shape[:2]
    return cv2.warpAffine(f, np.float32([[1, 0, 0], [0, sy, h * cy * (1 - sy)]]), (w, h), borderMode=cv2.BORDER_REFLECT)


def flash(f, k, n, anchor, strength=0.9, **_):
    """White flash that fades out quadratically."""
    a = strength * (1 - k / n) ** 2
    return (f * (1 - a) + 255 * a).astype(np.uint8)


def flare(f, k, n, anchor, center=(0.5, 0.5), radius=0.18, **_):
    """Cross lens flare that fades out."""
    h, w = f.shape[:2]
    m = flare_mask(h, w, center, radius) * (1 - k / n) ** 2
    return np.clip(f.astype(np.float32) + 255 * m[..., None], 0, 255).astype(np.uint8)


# name -> (function, default window in frames)
EFFECTS = {
    "strobe": (strobe, 12), "silhouette": (silhouette_hold, 6), "hitstop": (hitstop, 3),
    "zoom": (zoom, 12), "shake": (shake, 10), "speed": (speed, 24), "focus": (focus, 12),
    "smear": (smear, 6), "stretch": (stretch, 2), "flash": (flash, 6), "flare": (flare, 8),
}
