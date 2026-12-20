"""sakuga-fx command line: list, demo-clip, apply, draw."""
import argparse
import sys

import cv2
import numpy as np

from . import video
from .effects import EFFECTS, flare_mask, focus_lines_mask, over, speed_lines_mask
from .scene import demo_clip
from .timeline import apply_effects

DESC = {
    "strobe": "alternating silhouette / inverted frames with focus lines (the impact frame)",
    "silhouette": "whole window as a flat two-colour silhouette", "hitstop": "freeze on the first frame",
    "zoom": "zoom punch that decays back", "shake": "decaying camera shake", "speed": "horizontal speed lines",
    "focus": "radial focus lines", "smear": "directional motion blur", "stretch": "vertical stretch (smear frame)",
    "flash": "white flash", "flare": "cross lens flare",
}


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sakuga-fx", description="2D action-animation effects for video and frames.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="show the effects")
    d = sub.add_parser("demo-clip", help="write a code-drawn demo clip without effects")
    d.add_argument("out")
    d.add_argument("--size", default="640x360")
    d.add_argument("--fps", type=int, default=24)
    a = sub.add_parser("apply", help="apply effects to a video or a folder of frames")
    a.add_argument("src")
    a.add_argument("dst", help="*.mp4, or a name without suffix for a folder of PNGs")
    a.add_argument("--fx", nargs="+", required=True, metavar="SPEC", help="name@seconds[+length[f]][:key=value,...]")
    r = sub.add_parser("draw", help="draw a mask pattern on a canvas")
    r.add_argument("kind", choices=["focus", "speed", "flare"])
    r.add_argument("out")
    r.add_argument("--size", default="1280x720")
    r.add_argument("--seed", type=int, default=0)
    r.add_argument("--bg", default="30,30,40", help="B,G,R background")
    args = ap.parse_args(argv)
    try:
        if args.cmd == "list":
            for k, (_, n) in EFFECTS.items():
                print(f"{k:<11} {n:>3} f  {DESC[k]}")
        elif args.cmd == "demo-clip":
            w, h = map(int, args.size.split("x"))
            video.write(args.out, demo_clip(w, h, args.fps), args.fps)
            print("wrote", args.out)
        elif args.cmd == "apply":
            frames, fps = video.read(args.src)
            video.write(args.dst, apply_effects(frames, args.fx, fps), fps)
            print(f"wrote {args.dst} ({len(frames)} frames, {fps:g} fps, {len(args.fx)} effects)")
        else:
            w, h = map(int, args.size.split("x"))
            bg = np.full((h, w, 3), [int(x) for x in args.bg.split(",")], np.uint8)
            m = {"focus": lambda: focus_lines_mask(h, w, args.seed), "speed": lambda: speed_lines_mask(h, w, args.seed),
                 "flare": lambda: flare_mask(h, w)}[args.kind]()
            cv2.imwrite(args.out, over(bg, m, (255, 255, 255)))
            print("wrote", args.out)
    except ValueError as e:
        print("error:", e, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
