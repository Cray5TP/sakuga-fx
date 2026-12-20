# Effect reference

[한국어](EFFECTS.ko.md) · [README](../README.md)

Spec: `name@start[+length][:key=value,...]`. `start` is seconds. `length` is seconds, or frames with an `f` suffix. Without a length the default below is used. Values with a dot are floats, others integers; a centre is written `0.5x0.5`.

| Effect | Default length | Parameters (default) |
|---|--:|---|
| `strobe` | 12 f | `center` (0.5x0.5), `seed` (0), `mask` (Python API only: boolean array for the silhouette) |
| `silhouette` | 6 f | none |
| `hitstop` | 3 f | none (repeats the first frame of the window) |
| `zoom` | 12 f | `peak` (1.25) scale on the first frame |
| `shake` | 10 f | `amp` (18) pixels at 1080 px width, `decay` (0.78) per frame, `seed` (0) |
| `speed` | 24 f | `lines` (80), `seed` (0), `color` (255,255,255 in the API) |
| `focus` | 12 f | `lines` (110), `seed` (0), `center` (0.5x0.5) |
| `smear` | 6 f | `angle` (0) degrees, `length` (0.15) fraction of width |
| `stretch` | 2 f | `sy` (1.6), `cy` (0.5) |
| `flash` | 6 f | `strength` (0.9) |
| `flare` | 8 f | `center` (0.5x0.5), `radius` (0.18) fraction of height |

Effects run in the order written, each on the output of the previous one. `hitstop` repeats the frame as it is at that moment, so put it after the effects you want frozen in.

## Python

```python
from sakuga_fx import apply_effects, parse_fx
apply_effects(frames, ["strobe@1.5"], fps=24)
apply_effects(frames, [("strobe", 36, 12, {"mask": my_bool_array})], fps=24)   # parsed form
parse_fx("shake@1.5+10f:amp=24", 24)   # ('shake', 36, 10, {'amp': 24})
```

Frames are numpy `uint8` BGR arrays (OpenCV convention). Frames outside every window are returned as the same objects.

## CLI

- `sakuga-fx list` lists the effects.
- `sakuga-fx demo-clip out.mp4 [--size 640x360] [--fps 24]` writes the code-drawn demo clip.
- `sakuga-fx apply SRC DST --fx SPEC...` applies effects to a video or a folder of frames.
- `sakuga-fx draw focus|speed|flare out.png [--size 1280x720] [--seed 0] [--bg B,G,R]` draws a pattern on a canvas.
