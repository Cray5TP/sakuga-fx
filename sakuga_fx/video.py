"""Read and write clips: video files or folders of numbered PNG/JPG frames."""
import shutil
import subprocess
import tempfile
from pathlib import Path

import cv2

IMG = {".png", ".jpg", ".jpeg", ".bmp"}


def read(path):
    """Return (frames, fps). The whole clip is held in memory; trim long videos first."""
    p = Path(path)
    if p.is_dir():
        files = sorted(f for f in p.iterdir() if f.suffix.lower() in IMG)
        if not files:
            raise ValueError(f"no image frames in {p}")
        return [cv2.imread(str(f)) for f in files], 24.0
    cap = cv2.VideoCapture(str(p))
    if not cap.isOpened():
        raise ValueError(f"cannot open {p}")
    fps, frames = cap.get(cv2.CAP_PROP_FPS) or 24.0, []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        frames.append(f)
    cap.release()
    if not frames:
        raise ValueError(f"no frames in {p}")
    return frames, fps


def write(path, frames, fps):
    """Write mp4 (re-encoded to H.264 when ffmpeg is on PATH) or a folder of PNGs (no suffix)."""
    p = Path(path)
    if not p.suffix:
        p.mkdir(parents=True, exist_ok=True)
        for i, f in enumerate(frames):
            cv2.imwrite(str(p / f"{i:05d}.png"), f)
        return
    p.parent.mkdir(parents=True, exist_ok=True)
    h, w = frames[0].shape[:2]
    ff = shutil.which("ffmpeg")
    tmp = Path(tempfile.mkdtemp()) / "raw.mp4" if ff else p
    vw = cv2.VideoWriter(str(tmp), cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
    for f in frames:
        vw.write(f)
    vw.release()
    if ff:
        subprocess.run([ff, "-y", "-loglevel", "error", "-i", str(tmp), "-c:v", "libx264", "-pix_fmt", "yuv420p", str(p)], check=True)
        shutil.rmtree(tmp.parent, ignore_errors=True)
