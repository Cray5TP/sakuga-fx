"""Measure every number used in the README. Run: python analysis/bench.py -> analysis/results.json"""
import json
import platform
import statistics as st
import sys
import time
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sakuga_fx import EFFECTS, apply_effects, demo_clip, parse_fx  # noqa: E402

OUT = Path(__file__).with_name("results.json")
W, H, FPS = 1280, 720, 24


def gray(f):
    return np.float32(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY))


def main():
    clip = demo_clip(W, H, FPS, 3.0, 1.5)
    base = clip[36]
    res = {"machine": f"{platform.processor() or platform.machine()}, Python {platform.python_version()}, "
                      f"OpenCV {cv2.__version__}, numpy {np.__version__}, {platform.system()}, CPU only",
           "frame": f"{W}x{H}"}

    # 1. milliseconds per frame for each effect (median of 15 runs, at k=0 where most effects are heaviest)
    ms = {}
    for name, (fn, n) in EFFECTS.items():
        t = []
        for _ in range(15):
            a = time.perf_counter()
            fn(base, 0, n, base)
            t.append((time.perf_counter() - a) * 1000)
        ms[name] = round(st.median(t), 1)
    res["ms_per_frame"] = ms

    # 2. shake: measured displacement of a textured frame, mean over 20 seeds, vs the commanded bound
    amp, decay, ks = 18, 0.78, range(10)
    meas, bound = [], []
    for k in ks:
        d = []
        for seed in range(20):
            o = EFFECTS["shake"][0](base, k, 10, base, amp=amp, decay=decay, seed=seed)
            (dx, dy), _ = cv2.phaseCorrelate(gray(base), gray(o))
            d.append(float(np.hypot(dx, dy)))
        meas.append(round(st.mean(d), 2))
        bound.append(round(amp * W / 1080 * decay ** k * 2 ** 0.5, 2))
    res["shake"] = {"amp_px_at_1080": amp, "decay": decay, "measured_px": meas, "bound_px": bound,
                    "first_over_last": round(meas[0] / meas[-1], 1)}

    # 3. strobe: mean brightness per frame on a bright disc over a mid-tone ground
    f = np.full((480, 270, 3), (90, 140, 200), np.uint8)
    cv2.circle(f, (135, 240), 70, (240, 240, 240), -1)
    lum = [round(float(x.mean())) for x in apply_effects([f] * 12, ["strobe@0"], FPS)]
    res["strobe"] = {"mean_brightness": lum, "swing": max(lum) - min(lum), "plain_frame": round(float(f.mean()))}

    # 4. window integrity: 5 effects on a 72-frame clip, how many frames outside all windows changed
    specs = ["speed@0.5+0.9", "smear@1.0+0.5:angle=0", "strobe@1.5", "hitstop@1.375+3f", "shake@2.0+10f", "zoom@2.0"]
    out = apply_effects(clip, specs, FPS)
    touched = set()
    for sp in specs:
        _, s0, n0, _ = parse_fx(sp, FPS)
        touched |= set(range(s0, min(s0 + n0, len(clip))))
    outside = [i for i in range(len(clip)) if i not in touched]
    res["integrity"] = {"frames": len(clip), "outside_windows": len(outside),
                        "outside_changed": sum(not np.array_equal(out[i], clip[i]) for i in outside),
                        "inside_changed": sum(not np.array_equal(out[i], clip[i]) for i in touched)}

    # 5. throughput of the whole 72-frame clip pipeline
    for tag, (w, h) in {"640x360": (640, 360), "1280x720": (1280, 720)}.items():
        c = demo_clip(w, h, FPS, 3.0, 1.5)
        a = time.perf_counter()
        apply_effects(c, specs, FPS)
        el = time.perf_counter() - a
        res[f"pipeline_{tag}"] = {"seconds": round(el, 2), "frames": len(c), "fps": round(len(c) / el, 1)}
    OUT.write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
