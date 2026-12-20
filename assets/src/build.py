"""Render every README image (English + Korean twins) from one source.
Run from the repo root after analysis/bench.py and analysis/make_frames.py:
    python assets/src/build.py            # all stills + terminal.gif
    python assets/src/build.py hero       # one image
Requires: playwright + chromium, ffmpeg on PATH. Fonts load from Google Fonts at render time."""
import base64
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).parent
OUT = HERE.parent
FR = HERE / "frames"
R = json.loads((HERE.parents[1] / "analysis" / "results.json").read_text())
FFMPEG = shutil.which("ffmpeg") or r"C:\ffmpeg\ffmpeg.exe"


def img(name):
    return "data:image/jpeg;base64," + base64.b64encode((FR / f"{name}.jpg").read_bytes()).decode()


T = {
 "en": {
  "eyebrow": "sakuga-fx · python -m sakuga_fx", "h1": "Give any clip<br>an <em>impact frame</em>.",
  "sub": "Code-only 2D action effects for video and frames: impact strobes, speed lines, smear, shake, flares. One command, no GPU.",
  "chips": ["strobe", "speed lines", "smear", "shake", "flare"], "measured": "MEASURED",
  "hero_eyebrow": "6 effects · 72 frames · 720p · CPU", "hero_lbl": "to add 6 effects to a 3 s 720p clip",
  "hero_note": "Frames outside the effect windows: 0 of 24 changed. Reproduce:", "hero_strip": "one impact, frame by frame (code-drawn demo)",
  "r_title": "What the effects cost, and whether they do what they say", "r_sub": "Measured on 1280x720 frames, one CPU, no GPU",
  "r1": "Time per frame", "r1s": "milliseconds, median of 15 runs", "r2": "Shake fades out", "r2s": "pixels moved, mean of 20 seeds",
  "r2a": "measured", "r2b": "upper limit", "r3": "Strobe flips light and dark", "r3s": "mean brightness, 0 to 255",
  "r3a": "plain frame", "frame": "frame", "px": "px",
  "c_title": "All eleven effects, one at a time", "c_sub": "each applied alone to the same code-drawn demo clip",
  "cat": {"original": ("original", "no effect"), "strobe": ("strobe", "impact frames"), "silhouette": ("silhouette", "flat two colours"),
          "focus": ("focus", "radial lines"), "speed": ("speed", "horizontal lines"), "smear": ("smear", "motion blur"),
          "stretch": ("stretch", "vertical stretch"), "zoom": ("zoom", "zoom punch"), "shake": ("shake", "decaying shake"),
          "flash": ("flash", "white flash"), "flare": ("flare", "cross flare"), "hitstop": ("hitstop", "freeze")},
  "before": "Before", "after": "After",
  "bcap": "The plain demo clip, frames 30, 35, 37, 39, 45, 52. Drawn by code, no effects.",
  "acap": "Same frames after one real run of the 6 effects: speed, smear, strobe, hitstop, shake, zoom.",
 },
 "ko": {
  "eyebrow": "sakuga-fx · python -m sakuga_fx", "h1": "어떤 영상이든<br><em>임팩트 프레임</em>을.",
  "sub": "영상과 프레임에 2D 액션 효과를 코드만으로 입혀요: 임팩트 번쩍임, 속도선, 스미어, 흔들림, 플레어. 명령 하나, GPU 필요 없어요.",
  "chips": ["스트로브", "속도선", "스미어", "흔들림", "플레어"], "measured": "실측",
  "hero_eyebrow": "효과 6개 · 72프레임 · 720p · CPU", "hero_lbl": "3초짜리 720p 영상에 효과 6개를 입히는 시간",
  "hero_note": "효과 구간 밖 프레임: 24장 중 0장이 바뀌었어요. 재현:", "hero_strip": "타격 한 번을 프레임 단위로 (코드로 그린 데모)",
  "r_title": "효과가 얼마나 걸리고, 말한 대로 움직이는지", "r_sub": "1280x720 프레임, CPU 하나, GPU 없이 측정했어요",
  "r1": "프레임당 시간", "r1s": "밀리초, 15번 중 중앙값", "r2": "흔들림이 잦아들어요", "r2s": "움직인 픽셀, 시드 20개 평균",
  "r2a": "측정값", "r2b": "상한선", "r3": "스트로브는 밝고 어둡게 번갈아요", "r3s": "프레임별 평균 밝기 (0~255)",
  "r3a": "원본 프레임", "frame": "프레임", "px": "px",
  "c_title": "효과 열한 가지, 하나씩", "c_sub": "같은 코드 데모 영상에 하나씩만 입힌 모습이에요",
  "cat": {"original": ("원본", "효과 없음"), "strobe": ("스트로브", "임팩트 프레임"), "silhouette": ("실루엣", "두 색으로 납작하게"),
          "focus": ("집중선", "방사형 선"), "speed": ("속도선", "가로선"), "smear": ("스미어", "모션 블러"),
          "stretch": ("스트레치", "세로로 늘리기"), "zoom": ("줌 펀치", "확 키웠다 복귀"), "shake": ("흔들림", "점점 잦아드는 떨림"),
          "flash": ("플래시", "하얀 번쩍임"), "flare": ("플레어", "십자 빛번짐"), "hitstop": ("히트스톱", "잠깐 멈춤")},
  "before": "전", "after": "후",
  "bcap": "효과 없는 데모 영상의 30, 35, 37, 39, 45, 52번째 프레임이에요. 코드로 그렸어요.",
  "acap": "같은 프레임에 효과 6개(속도선, 스미어, 스트로브, 히트스톱, 흔들림, 줌)를 실제로 입힌 결과예요.",
 },
}

STYLE = """
.frame{position:relative}
em{font-style:normal;background:linear-gradient(90deg,var(--sonnet),var(--fable));-webkit-background-clip:text;color:transparent}
.badge{position:absolute;top:22px;right:22px;font:600 12px 'JetBrains Mono','Noto Sans KR';color:#0b0c0e;background:var(--haiku);padding:5px 9px;border-radius:6px}
h1{font:800 60px/1.08 Inter,'Noto Sans KR';letter-spacing:-.035em;margin:22px 0 20px}
.ko h1{letter-spacing:-.02em;line-height:1.18}
"""


def page(lang, body_css, body):
    return f"""<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="common.css"><style>{STYLE}{body_css}</style></head>
<body class="{lang}">{body}</body></html>"""


def hero(lang):
    t = T[lang]
    thumbs = "".join(f'<img src="{img(f"hero_{i}")}">' for i in range(6))
    chips = "".join(f'<span class="chip"><span class="dot" style="background:var(--{c})"></span>{n}</span>'
                    for c, n in zip(["sonnet", "haiku", "opus", "fable", "sonnet"], t["chips"]))
    p = R["pipeline_1280x720"]["seconds"]
    css = """.frame{width:1280px;height:640px;padding:60px 72px;display:grid;grid-template-columns:1.2fr 1fr;gap:48px;align-items:center}
p.sub{font:400 20px/1.5 Inter,'Noto Sans KR';color:var(--text-secondary);max-width:540px}.chips{display:flex;flex-wrap:wrap;gap:10px;margin-top:30px}
.stat{padding:34px 34px 28px;position:relative}.big{font:700 96px/1 'JetBrains Mono';letter-spacing:-.04em;margin:14px 0 10px}
.lbl{font:500 18px/1.4 Inter,'Noto Sans KR'}.note{font:400 13px/1.5 Inter,'Noto Sans KR';color:var(--text-secondary);margin-top:10px}
.th{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-top:20px}.th img{width:100%;border-radius:6px;display:block}
.cap{font:400 12px 'JetBrains Mono','Noto Sans KR';color:var(--text-tertiary);margin-top:8px}"""
    body = f"""<div class="frame"><div><div class="eyebrow">{t['eyebrow']}</div><h1>{t['h1']}</h1><p class="sub">{t['sub']}</p><div class="chips">{chips}</div></div>
<div class="card stat"><span class="badge">{t['measured']}</span><div class="eyebrow">{t['hero_eyebrow']}</div>
<div class="big">{p:.1f}<span style="font-size:52px;margin-left:8px">s</span></div><div class="lbl">{t['hero_lbl']}</div><div class="th">{thumbs}</div><div class="cap">{t['hero_strip']}</div>
<div class="note">{t['hero_note']} <span class="mono" style="color:var(--text-primary)">python analysis/bench.py</span></div></div></div>"""
    return page(lang, css, body), 1280, 640


def svg_bars_h(data, w, h):
    mx = max(v for _, v in data) * 1.12
    row = h / len(data)
    s = f'<svg width="{w}" height="{h}">'
    for i, (n, v) in enumerate(data):
        y = i * row
        bw = (w - 150) * v / mx
        s += (f'<text x="0" y="{y + row * .66}" fill="#9c9c9c" font-family="JetBrains Mono" font-size="14">{n}</text>'
              f'<rect x="96" y="{y + 4}" width="{max(bw, 2)}" height="{row - 9}" rx="3" fill="#338ced"/>'
              f'<text x="{100 + bw}" y="{y + row * .66}" fill="#efefef" font-family="JetBrains Mono" font-size="13"> {v}</text>')
    return s + "</svg>"


def svg_lines(meas, bound, w, h, la, lb, ylab):
    mx, n = max(bound) * 1.1, len(meas)
    X = lambda i: 40 + (w - 56) * i / (n - 1)
    Y = lambda v: h - 30 - (h - 50) * v / mx
    s = f'<svg width="{w}" height="{h}">'
    for g in range(0, int(mx) + 1, 10):
        s += f'<line x1="40" x2="{w}" y1="{Y(g)}" y2="{Y(g)}" stroke="#2a2a2a"/><text x="30" y="{Y(g) + 4}" fill="#6f6f6f" font-family="JetBrains Mono" font-size="12" text-anchor="end">{g}</text>'
    for series, col, dash in ((bound, "#d28e05", "6 4"), (meas, "#00a888", "")):
        pts = " ".join(f"{X(i)},{Y(v)}" for i, v in enumerate(series))
        s += f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="3" stroke-dasharray="{dash}"/>'
        s += "".join(f'<circle cx="{X(i)}" cy="{Y(v)}" r="4" fill="{col}"/>' for i, v in enumerate(series)) if not dash else ""
    for i in range(n):
        s += f'<text x="{X(i)}" y="{h - 8}" fill="#6f6f6f" font-family="JetBrains Mono" font-size="12" text-anchor="middle">{i}</text>'
    s += f'<rect x="{w - 250}" y="2" width="12" height="12" fill="#00a888"/><text x="{w - 232}" y="13" fill="#efefef" font-family="JetBrains Mono, Noto Sans KR" font-size="13">{la}</text>'
    s += f'<rect x="{w - 130}" y="2" width="12" height="12" fill="#d28e05"/><text x="{w - 112}" y="13" fill="#efefef" font-family="JetBrains Mono, Noto Sans KR" font-size="13">{lb}</text></svg>'
    return s


def svg_cols(vals, ref, w, h, lref):
    n = len(vals)
    bw = (w - 50) / n
    Y = lambda v: h - 24 - (h - 40) * v / 255
    s = f'<svg width="{w}" height="{h}">'
    for i, v in enumerate(vals):
        col = "#338ced" if v >= ref else "#e76624"
        s += f'<rect x="{44 + i * bw}" y="{Y(v)}" width="{bw - 6}" height="{h - 24 - Y(v)}" rx="3" fill="{col}"/><text x="{44 + i * bw + (bw - 6) / 2}" y="{Y(v) - 5}" fill="#efefef" font-family="JetBrains Mono" font-size="12" text-anchor="middle">{v}</text>'
        s += f'<text x="{44 + i * bw + (bw - 6) / 2}" y="{h - 6}" fill="#6f6f6f" font-family="JetBrains Mono" font-size="12" text-anchor="middle">{i}</text>'
    s += f'<line x1="40" x2="{w}" y1="{Y(ref)}" y2="{Y(ref)}" stroke="#d28e05" stroke-dasharray="6 4" stroke-width="2"/><text x="44" y="{Y(ref) - 8}" fill="#d28e05" font-family="JetBrains Mono, Noto Sans KR" font-size="12" text-anchor="start">{lref} {ref}</text></svg>'
    return s


def results(lang):
    t = T[lang]
    ms = sorted(((k, v) for k, v in R["ms_per_frame"].items() if k != "hitstop"), key=lambda kv: -kv[1])
    sh, st = R["shake"], R["strobe"]
    css = """.frame{width:1280px;height:560px;padding:36px 44px}.top{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:22px}
.top h2{font:800 28px Inter,'Noto Sans KR';letter-spacing:-.02em}.top span{font:500 14px 'JetBrains Mono','Noto Sans KR';color:var(--text-secondary)}
.g{display:grid;grid-template-columns:1fr 1fr 1fr;gap:18px}.card{padding:20px 22px;height:408px}.card h3{font:700 18px Inter,'Noto Sans KR'}
.card p{font:400 12.5px 'JetBrains Mono','Noto Sans KR';color:var(--text-secondary);margin:4px 0 14px}"""
    body = f"""<div class="frame"><div class="top"><h2>{t['r_title']}</h2><span>{t['r_sub']}</span></div><div class="g">
<div class="card"><h3>{t['r1']}</h3><p>{t['r1s']}</p>{svg_bars_h(ms, 340, 310)}</div>
<div class="card"><h3>{t['r2']}</h3><p>{t['r2s']} · x: {t['frame']}</p>{svg_lines(sh['measured_px'], sh['bound_px'], 340, 310, t['r2a'], t['r2b'], t['px'])}</div>
<div class="card"><h3>{t['r3']}</h3><p>{t['r3s']} · x: {t['frame']}</p>{svg_cols(st['mean_brightness'], st['plain_frame'], 340, 310, t['r3a'])}</div></div></div>"""
    return page(lang, css, body), 1280, 560


def catalog(lang):
    t = T[lang]
    order = ["original", "strobe", "silhouette", "focus", "speed", "smear", "stretch", "zoom", "shake", "flash", "flare", "hitstop"]
    tiles = "".join(f'<div class="tile"><img src="{img("cat_" + k)}"><b class="mono">{t["cat"][k][0]}</b><span>{t["cat"][k][1]}</span></div>' for k in order)
    css = """.frame{width:1280px;height:870px;padding:34px 40px}h2{font:800 28px Inter,'Noto Sans KR';letter-spacing:-.02em}
.sub{font:500 14px 'JetBrains Mono','Noto Sans KR';color:var(--text-secondary);margin:6px 0 20px}.g{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}
.tile{background:var(--surface-1);border:1px solid var(--line);border-radius:12px;padding:8px 8px 10px}.tile img{width:100%;display:block;border-radius:6px;aspect-ratio:16/9;object-fit:cover}
.tile b{display:block;font:700 15px 'JetBrains Mono','Noto Sans KR';margin:8px 4px 0}.tile span{display:block;font:400 13px Inter,'Noto Sans KR';color:var(--text-secondary);margin:2px 4px 0}"""
    return page(lang, css, f'<div class="frame"><h2>{t["c_title"]}</h2><div class="sub">{t["c_sub"]}</div><div class="g">{tiles}</div></div>'), 1280, 870


def before_after(lang):
    t = T[lang]
    shots = [30, 35, 37, 39, 45, 52]
    col = lambda pre: "".join(f'<img src="{img(f"{pre}_{i}")}">' for i in shots)
    css = """.frame{width:1600px;height:440px;padding:30px 36px;background:#101114}.g{display:grid;grid-template-columns:1fr 1fr;gap:32px}
.p h2{font:800 30px Inter,'Noto Sans KR';margin-bottom:12px}.p h2.a{color:var(--haiku)}.p h2.b{color:var(--text-secondary)}
.th{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}.th img{width:100%;display:block;border-radius:8px}
.p p{font:400 15px/1.5 Inter,'Noto Sans KR';color:var(--text-secondary);margin-top:14px}"""
    body = f"""<div class="frame"><div class="g"><div class="p"><h2 class="b">{t['before']}</h2><div class="th">{col('before')}</div><p>{t['bcap']}</p></div>
<div class="p"><h2 class="a">{t['after']}</h2><div class="th">{col('after')}</div><p>{t['acap']}</p></div></div></div>"""
    return page(lang, css, body), 1600, 440


def terminal():
    log = json.loads((HERE / "terminal_cli.json").read_text())
    tests = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=HERE.parents[1], capture_output=True, text=True).stdout.strip().splitlines()
    log.append(("python -m pytest -q", "\n".join(tests[-2:]).replace("\n\n", "\n")))
    ms = R["ms_per_frame"]
    log.append(("python analysis/bench.py   # abridged", f"strobe {ms['strobe']} ms/frame, shake {ms['shake']}, zoom {ms['zoom']}, flare {ms['flare']} (1280x720)\n"
                f"72 frames, 6 effects: {R['pipeline_1280x720']['seconds']} s at 1280x720, {R['pipeline_640x360']['seconds']} s at 640x360"))
    (HERE / "terminal_data.js").write_text("const LOG=" + json.dumps(log) + ";")
    return log


def render_stills(names):
    fns = {"hero": hero, "results": results, "catalog": catalog, "before-after": before_after}
    with sync_playwright() as p:
        b = p.chromium.launch()
        for n in names:
            for lang in ("en", "ko"):
                html, w, h = fns[n](lang)
                f = HERE / f"_{n}.{lang}.html"
                f.write_text(html, encoding="utf-8")
                pg = b.new_page(device_scale_factor=1 if n == "before-after" else 2, viewport={"width": w, "height": h})
                pg.goto(f.as_uri())
                pg.wait_for_load_state("networkidle")
                pg.evaluate("document.fonts.ready")
                if lang == "ko":                                  # guard: Korean must come from Noto Sans KR
                    assert pg.evaluate("document.fonts.check('16px \"Noto Sans KR\"')"), "Noto Sans KR did not load"
                out = OUT / (f"{n}.png" if lang == "en" else f"{n}.ko.png")
                pg.screenshot(path=str(out), clip={"x": 0, "y": 0, "width": w, "height": h})
                pg.close()
                f.unlink()
                print("wrote", out)
        b.close()


def terminal_gif():
    log = terminal()
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
        w, h, dur, fps = 960, 600, 16.0, 12
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": w, "height": h})
        pg.goto((HERE / "terminal.html").as_uri())
        pg.wait_for_load_state("networkidle")
        for i in range(int(dur * fps)):
            pg.evaluate(f"render({i / fps})")
            pg.screenshot(path=f"{tmp}/f{i:04d}.png")
        b.close()
        subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-framerate", str(fps), "-i", f"{tmp}/f%04d.png", "-vf",
                        "split[a][b];[a]palettegen=max_colors=96:stats_mode=diff[p];[b][p]paletteuse=dither=sierra2_4a:diff_mode=rectangle",
                        "-loop", "0", str(OUT / "terminal.gif")], check=True)
        print("wrote terminal.gif", (OUT / "terminal.gif").stat().st_size // 1024, "KB")


if __name__ == "__main__":
    args = sys.argv[1:] or ["hero", "results", "catalog", "before-after", "terminal"]
    stills = [a for a in args if a != "terminal"]
    if stills:
        render_stills(stills)
    if "terminal" in args:
        terminal_gif()
