import cv2
import numpy as np
import pytest

from sakuga_fx import EFFECTS, apply_effects, demo_clip, parse_fx
from sakuga_fx.cli import main
from sakuga_fx.effects import focus_lines_mask, flare_mask, speed_lines_mask, silhouette

CLIP = demo_clip(320, 180, 24, 3.0, 1.5)


def test_parse_seconds_frames_and_params():
    assert parse_fx("strobe@1.5", 24) == ("strobe", 36, 12, {})
    assert parse_fx("shake@1+10f:amp=24,decay=0.7", 24) == ("shake", 24, 10, {"amp": 24, "decay": 0.7})
    assert parse_fx("zoom@0.5+0.5", 24)[2] == 12
    assert parse_fx("flare@1:center=0.3x0.6", 24)[3] == {"center": (0.3, 0.6)}


@pytest.mark.parametrize("bad", ["nope@1", "strobe", "strobe@x", "strobe@1+"])
def test_parse_rejects_bad(bad):
    with pytest.raises(ValueError):
        parse_fx(bad, 24)


def test_start_outside_clip_raises():
    with pytest.raises(ValueError):
        apply_effects(CLIP, ["flash@99"], 24)


@pytest.mark.parametrize("name", sorted(EFFECTS))
def test_every_effect_keeps_shape_and_outside_untouched(name):
    out = apply_effects(CLIP, [f"{name}@1.0"], 24)
    n = EFFECTS[name][1]
    assert len(out) == len(CLIP) and all(o.shape == CLIP[0].shape and o.dtype == np.uint8 for o in out)
    for i in list(range(0, 24)) + list(range(24 + n, len(CLIP))):
        assert out[i] is CLIP[i]


def test_strobe_alternates_dark_and_light():
    f = np.full((480, 270, 3), (90, 140, 200), np.uint8)       # bright disc on a mid-tone ground
    cv2.circle(f, (135, 240), 70, (240, 240, 240), -1)
    m = [float(x.mean()) for x in apply_effects([f] * 12, ["strobe@0"], 24)[1:]]
    assert max(m) - min(m) > 100
    assert all(abs(m[i] - m[i + 1]) > 30 for i in range(6))   # later frames hand the colour back to the scene


def test_hitstop_freezes():
    out = apply_effects(CLIP, ["hitstop@1.0+4f"], 24)
    assert all(np.array_equal(out[24 + k], CLIP[24]) for k in range(4))


def test_shake_decays():
    out = apply_effects([CLIP[0]] * 12, ["shake@0+10f:amp=40"], 24)
    d = [abs(cv2.phaseCorrelate(np.float32(cv2.cvtColor(CLIP[0], cv2.COLOR_BGR2GRAY)),
                                np.float32(cv2.cvtColor(o, cv2.COLOR_BGR2GRAY)))[0][0]) for o in out[:10]]
    assert sum(d[:3]) > sum(d[7:])
    assert max(d) <= 40 * 320 / 1080 * 1.2


def test_zoom_punch_starts_big_and_returns():
    f = CLIP[0]
    out = apply_effects([f] * 14, ["zoom@0+12f"], 24)
    assert not np.array_equal(out[0], f)
    assert np.abs(out[11].astype(int) - f).mean() < np.abs(out[0].astype(int) - f).mean()


def test_masks_are_unit_range_and_seeded():
    for m in (focus_lines_mask(90, 160, 1), speed_lines_mask(90, 160, 1), flare_mask(90, 160)):
        assert 0 <= m.min() and m.max() <= 1 and m.max() > 0.5
    assert np.array_equal(focus_lines_mask(90, 160, 3), focus_lines_mask(90, 160, 3))
    assert not np.array_equal(focus_lines_mask(90, 160, 3), focus_lines_mask(90, 160, 4))


def test_silhouette_two_colours_only():
    s = silhouette(CLIP[10])
    assert len(np.unique(s.reshape(-1, 3), axis=0)) == 2


def test_cli_end_to_end(tmp_path, capsys):
    src, dst, png = tmp_path / "a.mp4", tmp_path / "b.mp4", tmp_path / "d.png"
    assert main(["demo-clip", str(src), "--size", "160x90"]) == 0
    assert main(["apply", str(src), str(dst), "--fx", "strobe@1.5", "shake@1.5"]) == 0
    assert cv2.VideoCapture(str(dst)).get(cv2.CAP_PROP_FRAME_COUNT) == 72
    assert main(["draw", "focus", str(png), "--size", "160x90"]) == 0 and png.exists()
    assert main(["apply", str(src), str(dst), "--fx", "bogus@1"]) == 2
    assert main(["list"]) == 0
