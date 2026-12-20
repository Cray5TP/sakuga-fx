"""Place effects on a list of frames: ``name@start[+length][:key=value,...]``."""
import re

from .effects import EFFECTS

_RE = re.compile(r"^(\w+)@([\d.]+)(?:\+([\d.]+)(f?))?(?::(.*))?$")


def parse_fx(text, fps):
    """'shake@1.5+10f:amp=24' -> (name, start_frame, length_frames, params).
    Start is in seconds; the optional length is seconds, or frames with an 'f' suffix."""
    m = _RE.match(text.strip())
    if not m or m[1] not in EFFECTS:
        raise ValueError(f"bad effect {text!r}; use name@seconds[+length[f]][:key=value] with name in {sorted(EFFECTS)}")
    name, start, length, in_frames, raw = m.groups()
    n = EFFECTS[name][1] if length is None else (int(float(length)) if in_frames else max(1, round(float(length) * fps)))
    params = {}
    for part in (raw or "").split(","):
        if part:
            key, _, val = part.partition("=")
            params[key] = _num(val)
    return name, round(float(start) * fps), n, params


def _num(s):
    try:
        return float(s) if "." in s else int(s)
    except ValueError:
        if "x" in s:                                   # centre as 0.5x0.5
            a, b = s.split("x")
            return (float(a), float(b))
        return s


def apply_effects(frames, specs, fps=24):
    """Apply effect specs in order. Frames outside every window are returned untouched
    (same objects); the clip keeps its length. ``specs`` are strings or parsed tuples."""
    out = list(frames)
    for spec in specs:
        name, s, n, params = parse_fx(spec, fps) if isinstance(spec, str) else spec
        if not 0 <= s < len(out):
            raise ValueError(f"{name}: start frame {s} is outside the clip ({len(out)} frames)")
        fn = EFFECTS[name][0]
        anchor = out[s]
        for k in range(min(n, len(out) - s)):
            out[s + k] = fn(out[s + k], k, n, anchor, **params)
    return out
