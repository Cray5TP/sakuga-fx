<p align="center"><img src="assets/hero.png" alt="Give any clip an impact frame. 2.4 s to add 6 effects to a 3 s 720p clip, measured." width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/python-3.9%2B-338ced?style=flat-square" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/tests-24_passing-00a888?style=flat-square" alt="24 tests passing">
  <img src="https://img.shields.io/badge/GPU-not_needed-e76624?style=flat-square" alt="no GPU">
</p>

<h1 align="center">⚡ 6 action effects on a 3 s 720p clip<br>in 2.4 s, on a CPU.</h1>

<h3 align="center">sakuga-fx adds the classic 2D action-animation look (impact frames, speed lines, smear, shake, flares) to video or frames with one command.<br>Measured on a 72-frame 1280x720 clip, no GPU, no AI model.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>⏱️ 2.4 s</h2><b>6 effects on 72 frames at 720p</b><br><sub>0.72 s at 640x360 · <code>python analysis/bench.py</code></sub></td>
<td align="center" width="33%"><h2>🎯 0 / 24</h2><b>untouched frames that changed</b><br><sub>and 48 of 48 frames inside an effect window did</sub></td>
<td align="center" width="33%"><h2>📉 9.4x</h2><b>shake fades from 16.6 px to 1.8 px</b><br><sub>always under the commanded limit</sub></td>
</tr></table>

<p align="center"><a href="#-install">🚀 Install</a> · <a href="#-results">📊 Results</a> · <a href="#%EF%B8%8F-how-it-works">⚙️ How it works</a> · <a href="docs/EFFECTS.md">📖 Effect reference</a> · <a href="README.ko.md">🇰🇷 한국어</a></p>

<p align="center"><img src="assets/results.png" alt="Time per frame, shake decay and strobe brightness, measured" width="100%"></p>

## 🌱 New here?

When an animated fight hits its big moment, the picture often does something odd for a split second: the screen flashes to black and white, thin lines radiate from the point of impact, the camera jolts and settles. Animators call these tricks impact frames, focus lines, camera shake and so on. This project is a toolbox that does them for you on any video or image frames, so a plain clip of something hitting something gets that punch. It is for video editors, game and motion-graphics hobbyists, and anyone who writes short scripts and wants the look without drawing it by hand. The headline "2.4 s" means: adding six of these effects to a three-second HD clip takes about two and a half seconds on an ordinary computer processor, so you can try variations quickly.

<p align="center"><img src="assets/demo.gif" alt="Plain demo clip on the left, the same clip with six effects on the right" width="88%"></p>

## Before → After

<p align="center"><img src="assets/before-after.png" alt="Before and after" width="100%"></p>

Left: frames of a code-drawn demo clip (an orb hits a pillar). Right: the same frames after `python -m sakuga_fx apply ... --fx speed@0.5+0.9 smear@1.0+0.5:angle=0 strobe@1.5 hitstop@1.375+3f shake@2.0+10f zoom@2.0`. Regenerate with `python analysis/make_frames.py && python assets/src/build.py before-after`.

## 🤔 Why

Editing apps give you blur and shake presets, but the specific "impact" look is a recipe: a few frames of flat silhouette and inverted drawing with fresh radial lines every frame, a freeze, a zoom that decays, a shake that fades. sakuga-fx writes that recipe as small pure functions that you place on a timeline with a short text spec, so the result is exactly repeatable. It works on numpy frames, so you can also use it inside your own Python.

| Effect | What it does | Default length |
|---|---|--:|
| `strobe` | impact frames: dark silhouette and pale inverted picture alternate, new focus lines each frame | 12 frames |
| `silhouette` | whole window as a flat two-colour silhouette | 6 |
| `hitstop` | freeze on the first frame | 3 |
| `zoom` | zoom punch that decays back to normal | 12 |
| `shake` | random camera offset that fades out | 10 |
| `speed` | horizontal speed lines, redrawn every 2 frames | 24 |
| `focus` | radial focus lines over the live picture | 12 |
| `smear` | directional motion blur | 6 |
| `stretch` | vertical stretch (a smear frame) | 2 |
| `flash` | white flash that fades | 6 |
| `flare` | cross-shaped lens flare that fades | 8 |

<p align="center"><img src="assets/catalog.png" alt="All eleven effects applied one at a time to the demo clip" width="100%"></p>

## 🚀 Install

<p align="center"><img src="assets/terminal.gif" alt="list effects, make a demo clip, apply effects, run tests, with real output" width="88%"></p>

```sh
git clone https://github.com/Cray5TP/sakuga-fx
cd sakuga-fx
pip install -e .            # needs numpy and opencv; ffmpeg is optional (H.264 output)
sakuga-fx demo-clip out/clip.mp4
sakuga-fx apply out/clip.mp4 out/hit.mp4 --fx speed@0.5+0.9 strobe@1.5 shake@2.0+10f zoom@2.0
sakuga-fx draw focus out/focus.png --size 1280x720      # just the pattern on a canvas
```

`--fx` takes `name@start[+length][:key=value,...]`. Start is in seconds. Length is seconds, or frames with an `f` suffix (`+10f`). Example: `shake@1.5+10f:amp=24,decay=0.7`. Effects are applied in the order you write them. Input can be a video or a folder of numbered PNG/JPG frames; the output is an `.mp4` or, with no suffix, a folder of PNGs. Python:

```python
from sakuga_fx import apply_effects, demo_clip
frames = demo_clip(640, 360, 24, 3.0)                 # list of BGR numpy arrays
out = apply_effects(frames, ["strobe@1.5", "shake@1.5+10f"], fps=24)
```

All options of every effect: [docs/EFFECTS.md](docs/EFFECTS.md).

## 📊 Results

One machine (AMD64 Family 25 Model 97, Python 3.12.8, OpenCV 5.1.0, numpy 2.4.6, Windows, CPU only), run on 2026-12-16. Raw numbers: [analysis/results.json](analysis/results.json).

<table>
<tr>
<td align="center" width="50%"><img src="assets/results.png" alt="Fig 1"><br><sub><b>Fig. 1</b> Cost per frame, shake decay and strobe brightness at 1280x720.</sub></td>
<td align="center" width="50%"><img src="assets/catalog.png" alt="Fig 2"><br><sub><b>Fig. 2</b> The eleven effects on one demo frame each.</sub></td>
</tr>
</table>

- **Speed.** Per 1280x720 frame, median of 15 runs: flare 107.9 ms, speed lines 59.2, strobe 57.1, focus lines 41.3, smear 36.9, silhouette 17.7, flash 14.1, shake 3.6, zoom 2.9, stretch 1.7, hitstop about 0. A whole 72-frame clip with six effects: **2.41 s at 1280x720 (29.8 fps), 0.72 s at 640x360 (100 fps)**.
- **Windows are respected.** In that clip, 0 of the 24 frames outside every effect window differ from the input, and all 48 frames inside a window do.
- **Shake fades.** Mean displacement over 20 seeds, measured with phase correlation on the rendered frame: 16.62 px on the first frame, 1.76 px on the tenth (9.4x smaller), and below the commanded upper limit on every frame.
- **Strobe flips.** On a bright disc over a mid-tone ground, the mean brightness swings between 81 and 191 (a plain frame is 155), a spread of 110 out of 255.

### How to read the results

- **ms per frame.** Lower is better. A 24 fps clip gives you 41.7 ms per frame to render in real time; the heaviest effect, flare, is about 2.6 times that, but an effect is only active for a few frames, not the whole clip. Under about 5 ms is effectively free.
- **Untouched frames changed.** Good is 0. Anything above 0 would mean an effect leaks outside the time you gave it.
- **Shake: measured vs upper limit.** Good is the green line staying under the dashed line and sloping down. A line above the limit, or one that stays flat, means the shake does not settle.
- **Strobe spread.** Good is a spread above about 100 out of 255 (clear light and dark alternation). A spread near 0 would read as a grey flicker.

## ⚙️ How it works

Every effect is a function `fx(frame, k, n, anchor, **params)`: `k` is the frame number inside the effect, `n` the window length, and `anchor` the frame where the window starts. A random generator seeded from `k` makes frame N identical on every run. `apply_effects` copies the frame list, runs each effect over its window, and leaves every other frame as the same object, so the clip keeps its length.

- **strobe** builds from the anchor frame: even frames get a two-colour silhouette (Otsu threshold) plus white focus lines, odd frames a faded inverted drawing plus black lines. The ink colour steps from black through brown to pink, so the picture hands back to the scene's colours. The first picture is shown twice so it can be read. The dark frame gets fewer lines than the pale one, otherwise the two frames end up equally bright.
- **focus lines** are thin triangles drawn from an inner radius to past the frame edge, with the centre and every line re-rolled each frame.
- **zoom** and **shake** are affine warps with reflected borders: scale `1 + (peak-1)·e^(−3k/(n/2))`, offset up to `amp·decay^k` pixels.
- **flare** is a soft glow plus horizontal, vertical and faint diagonal streaks, added to the picture and faded out.

## 🛠️ Customize

Parameters go after a colon, for example `strobe@1.5+16f:seed=3`, `speed@0:lines=120`, `flare@1.5:center=0.78x0.5,radius=0.25`. The list is in [docs/EFFECTS.md](docs/EFFECTS.md). To add an effect, write a function with the signature above and register it in `EFFECTS` in `sakuga_fx/effects.py`.

## 📖 Words used here

- **Frame.** One still picture. A video is many frames shown quickly. 24 fps means 24 frames per second.
- **Impact frame.** A frame, or a few, that look very different from the rest (black and white, flat colours, strong lines) to make a hit feel heavy.
- **Strobe.** Flashing between two looks every frame, like a camera flash going off and on.
- **Focus lines / speed lines.** Thin lines that point at the centre of the action (focus) or run sideways to show fast movement (speed).
- **Smear.** A frame where the moving thing is stretched or blurred along its path, so fast motion looks smooth instead of jumpy.
- **Hit-stop.** Freezing the picture for a couple of frames at the moment of impact.
- **Zoom punch.** A sudden zoom in that eases back out.
- **Shake / decay.** The picture jolts around, and each frame jolts a bit less than the last. "Decay" means the gradual fading away.
- **Lens flare.** The star-shaped glare you see when a bright light hits a camera lens.
- **Silhouette.** A picture reduced to two flat colours, like a cut-out shape.
- **Otsu threshold.** A standard way to split a picture automatically into "bright" and "dark" parts.
- **Phase correlation.** A way to measure how many pixels a picture has moved compared with another one. Used here to check the shake.
- **CLI.** Command-line interface: you use the tool by typing a command in a terminal.
- **CPU / GPU.** CPU is the computer's general processor; GPU is the graphics card. This tool only needs the CPU.
- **Median.** The middle value of a list. Used for timings so one slow run does not skew the result.
- **Seed.** A starting number for a random generator. The same seed gives the same "random" lines every time.

## ⚠️ Limits

- Timings come from one machine and move by about 30% between runs (the same 720p clip took 1.96 s, 2.41 s and 2.75 s in three runs); read them as orders of magnitude.
- Flare is the slowest effect (108 ms per frame at 720p) because it computes the glow over the whole frame; it is not optimized.
- The whole clip is loaded into memory. A 3 s 720p clip is about 200 MB; cut long videos first.
- Only horizontal speed lines; no per-pixel masks for strobe unless you use the Python API (`mask=`).
- Durations and strengths are taste values tuned by eye on the demo clip, not reproduced from any specific work. On very bright or very dark pictures the silhouette threshold may need `mask=`.
- The output is silent: audio is not carried over. Use ffmpeg to mux it back.
- Without ffmpeg the mp4 is written with the `mp4v` codec, which some browsers will not play.
- The strobe alternation fades in the last frames on purpose (colours return to the scene), so late frames of a 12-frame strobe differ less from each other.

## ⭐ If this helped

A star helps others find it. Bugs and effect ideas: open an issue.

## 📄 License

MIT, see [LICENSE](LICENSE). No third-party media is bundled, see [CREDITS.md](CREDITS.md).
