"""Run the real CLI on the demo clip and cut the frames the README images and GIFs use.
Run: python analysis/make_frames.py   (writes assets/src/frames/*.jpg, assets/src/terminal.json, assets/demo.gif)"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
FR = ROOT / "assets" / "src" / "frames"
SPECS = ["speed@0.5+0.9", "smear@1.0+0.5:angle=0", "strobe@1.5", "hitstop@1.375+3f", "shake@2.0+10f", "zoom@2.0", "flare@1.5+8f:center=0.78x0.5"]
SHOTS = [30, 35, 37, 39, 45, 52]
CAT = [("strobe", "strobe@1.5", 41), ("silhouette", "silhouette@1.5+6f", 38), ("focus", "focus@1.5+12f", 38), ("speed", "speed@1.0+12f", 30),
       ("smear", "smear@1.0+12f:angle=0", 30), ("stretch", "stretch@1.0+2f", 30), ("zoom", "zoom@1.5", 37), ("shake", "shake@1.5+10f", 37),
       ("flash", "flash@1.5+6f", 36), ("flare", "flare@1.5+8f:center=0.78x0.5", 37), ("hitstop", "hitstop@1.0+12f", 34)]


def cli(*a):
    r = subprocess.run([sys.executable, "-m", "sakuga_fx", *a], cwd=ROOT, capture_output=True, text=True, check=True)
    return r.stdout.strip()


def frames(path):
    cap, out = cv2.VideoCapture(str(path)), []
    while True:
        ok, f = cap.read()
        if not ok:
            return out
        out.append(f)


def main():
    FR.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp())
    clip, hit = tmp / "clip.mp4", tmp / "hit.mp4"
    log = [("python -m sakuga_fx list", cli("list")), ("python -m sakuga_fx demo-clip out/clip.mp4", cli("demo-clip", str(clip)).replace(str(clip), "out/clip.mp4"))]
    cmd = "python -m sakuga_fx apply out/clip.mp4 out/hit.mp4 --fx " + " ".join(SPECS[:6])
    log.append((cmd, cli("apply", str(clip), str(hit), "--fx", *SPECS[:6]).replace(str(hit), "out/hit.mp4")))
    before, after = frames(clip), frames(hit)
    assert len(before) == len(after) == 72
    for i in SHOTS:
        cv2.imwrite(str(FR / f"before_{i}.jpg"), before[i], [cv2.IMWRITE_JPEG_QUALITY, 92])
        cv2.imwrite(str(FR / f"after_{i}.jpg"), after[i], [cv2.IMWRITE_JPEG_QUALITY, 92])
    # catalog: each effect alone on the plain clip
    for name, spec, idx in CAT:
        cv2.imwrite(str(FR / f"cat_{name}.jpg"), frames_for(clip, spec)[idx], [cv2.IMWRITE_JPEG_QUALITY, 92])
    cv2.imwrite(str(FR / "cat_original.jpg"), before[37], [cv2.IMWRITE_JPEG_QUALITY, 92])
    # hero strip: strobe frames
    strobe = frames_for(clip, "strobe@1.5")
    for j, i in enumerate((36, 38, 39, 41, 43, 46)):
        cv2.imwrite(str(FR / f"hero_{j}.jpg"), strobe[i], [cv2.IMWRITE_JPEG_QUALITY, 90])
    # demo gif: before | after, 480x270 each
    tiles = []
    for b, a in zip(before, after):
        t = [cv2.resize(x, (480, 270), interpolation=cv2.INTER_AREA) for x in (b, a)]
        for img, lab in zip(t, ("before", "after")):
            cv2.putText(img, lab, (12, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 4, cv2.LINE_AA)
            cv2.putText(img, lab, (12, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2, cv2.LINE_AA)
        tiles.append(np.hstack(t))
    seq = tmp / "g"
    seq.mkdir()
    for i, t in enumerate(tiles):
        cv2.imwrite(str(seq / f"f{i:04d}.png"), t)
    ff = shutil.which("ffmpeg") or r"C:\ffmpeg\ffmpeg.exe"
    subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", "24", "-i", str(seq / "f%04d.png"), "-vf",
                    "split[a][b];[a]palettegen=max_colors=128:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4",
                    "-loop", "0", str(ROOT / "assets" / "demo.gif")], check=True)
    (ROOT / "assets" / "src" / "terminal_cli.json").write_text(json.dumps(log, indent=1))
    shutil.rmtree(tmp, ignore_errors=True)
    print("ok", (ROOT / "assets" / "demo.gif").stat().st_size // 1024, "KB")


def frames_for(clip, spec):
    sys.path.insert(0, str(ROOT))
    from sakuga_fx import apply_effects
    return apply_effects(frames(clip), [spec], 24)


if __name__ == "__main__":
    main()
