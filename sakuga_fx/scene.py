"""A small code-drawn demo clip (glowing orb hits a stone pillar). No external footage."""
import math

import cv2
import numpy as np


def _background(w, h):
    t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    top, bot = np.float32((95, 50, 60)), np.float32((120, 150, 235))        # BGR dusk gradient
    bg = (top * (1 - t) + bot * t) * np.ones((1, w, 1), np.float32)
    bg = bg.astype(np.uint8)
    for k, (col, base, amp) in enumerate([((80, 60, 90), 0.62, 0.10), ((60, 45, 70), 0.72, 0.07)]):
        xs = np.linspace(0, w, 14)
        pts = [(0, h)] + [(int(x), int(h * (base - amp * abs(math.sin(i * 2.1 + k))))) for i, x in enumerate(xs)] + [(w, h)]
        cv2.fillPoly(bg, [np.int32(pts)], col, cv2.LINE_AA)
    cv2.rectangle(bg, (0, int(h * 0.82)), (w, h), (45, 38, 52), -1)
    return bg


def demo_clip(w=640, h=360, fps=24, seconds=3.0, hit=1.5):
    """Frames (list of BGR arrays) of an orb that speeds up, hits a pillar at ``hit`` s,
    which cracks and sheds shards, while the orb drifts back. Plain: no impact effects."""
    bg = _background(w, h)
    px, ptop, pw = int(w * 0.78), int(h * 0.28), int(w * 0.07)
    ground = int(h * 0.82)
    rng = np.random.default_rng(7)
    shards = [(rng.uniform(-1, 1), rng.uniform(0.3, 1.0), rng.uniform(5, 12), rng.uniform(-6, 6)) for _ in range(14)]
    n, nh = int(seconds * fps), int(hit * fps)
    x0, xh, r = w * 0.10, px - pw // 2 - h * 0.05, h * 0.05
    frames = []
    for i in range(n):
        f = bg.copy()
        after = max(i - nh, 0) / fps
        cv2.rectangle(f, (px - pw // 2, ptop), (px + pw // 2, ground), (150, 160, 175), -1)          # pillar
        cv2.rectangle(f, (px - pw // 2, ptop), (px - pw // 6, ground), (190, 200, 212), -1)          # lit side
        for y in range(ptop + 20, ground, 38):
            cv2.line(f, (px - pw // 2, y), (px + pw // 2, y), (120, 128, 142), 1, cv2.LINE_AA)       # stone seams
        if i >= nh:                                                                                  # crack
            cv2.polylines(f, [np.int32([[px, ptop + 40], [px - 8, ptop + 90], [px + 6, ptop + 140], [px - 5, ptop + 200]])],
                          False, (50, 50, 60), 2, cv2.LINE_AA)
            for dx, up, size, spin in shards:
                t = after
                sx, sy = px + dx * pw * 0.3 + dx * 220 * t, ptop + 90 - up * 160 * t + 520 * t * t
                if sy < ground:
                    c = math.cos(spin * t), math.sin(spin * t)
                    quad = np.float32([[-1, -1], [1.3, -0.6], [0.8, 1.2], [-1.2, 0.7]]) * size
                    quad = quad @ np.float32([[c[0], c[1]], [-c[1], c[0]]]) + [sx, sy]
                    cv2.fillConvexPoly(f, np.int32(quad), (165, 175, 190), cv2.LINE_AA)
        if i < nh:
            u = i / nh
            ox, oy = x0 + (xh - x0) * u ** 2.2, h * 0.5 - 40 * math.sin(math.pi * u) * (1 - u)
        else:
            ox, oy = xh - 60 * (1 - math.exp(-3 * after)), h * 0.5 + 40 * after
        glow = np.zeros((h, w, 3), np.float32)
        cv2.circle(glow, (int(ox), int(oy)), int(r * 2.2), (80, 190, 255), -1, cv2.LINE_AA)
        glow = cv2.GaussianBlur(glow, (0, 0), r * 0.9)
        f = np.clip(f + glow * 0.8, 0, 255).astype(np.uint8)
        cv2.circle(f, (int(ox), int(oy)), int(r), (120, 230, 255), -1, cv2.LINE_AA)
        cv2.circle(f, (int(ox - r * 0.25), int(oy - r * 0.25)), int(r * 0.45), (255, 255, 255), -1, cv2.LINE_AA)
        frames.append(f)
    return frames
