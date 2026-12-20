# 효과 설명서

[English](EFFECTS.md) · [README](../README.ko.md)

지정 방식: `이름@시작[+길이][:키=값,...]`. `시작`은 초 단위예요. `길이`는 초이고, `f`를 붙이면 프레임 수예요. 길이를 빼면 아래 기본값을 써요. 소수점이 있으면 실수, 없으면 정수로 읽고, 중심점은 `0.5x0.5`처럼 적어요.

| 효과 | 기본 길이 | 매개변수 (기본값) |
|---|--:|---|
| `strobe` | 12프레임 | `center` (0.5x0.5), `seed` (0), `mask` (파이썬에서만: 실루엣으로 쓸 참/거짓 배열) |
| `silhouette` | 6프레임 | 없음 |
| `hitstop` | 3프레임 | 없음 (구간 첫 프레임을 그대로 반복해요) |
| `zoom` | 12프레임 | `peak` (1.25) 첫 프레임의 확대 배율 |
| `shake` | 10프레임 | `amp` (18) 폭 1080px 기준 픽셀, `decay` (0.78) 프레임마다 곱하는 값, `seed` (0) |
| `speed` | 24프레임 | `lines` (80), `seed` (0), `color` (API에서 255,255,255) |
| `focus` | 12프레임 | `lines` (110), `seed` (0), `center` (0.5x0.5) |
| `smear` | 6프레임 | `angle` (0) 도 단위, `length` (0.15) 폭에 대한 비율 |
| `stretch` | 2프레임 | `sy` (1.6), `cy` (0.5) |
| `flash` | 6프레임 | `strength` (0.9) |
| `flare` | 8프레임 | `center` (0.5x0.5), `radius` (0.18) 높이에 대한 비율 |

효과는 적은 순서대로, 앞 효과의 결과 위에 겹쳐져요. `hitstop`은 그 시점의 프레임을 그대로 반복하니까, 멈춘 화면에 넣고 싶은 효과 뒤에 적으세요.

## 파이썬

```python
from sakuga_fx import apply_effects, parse_fx
apply_effects(frames, ["strobe@1.5"], fps=24)
apply_effects(frames, [("strobe", 36, 12, {"mask": my_bool_array})], fps=24)   # 해석된 형태
parse_fx("shake@1.5+10f:amp=24", 24)   # ('shake', 36, 10, {'amp': 24})
```

프레임은 numpy `uint8` BGR 배열(OpenCV 방식)이에요. 어떤 구간에도 속하지 않는 프레임은 같은 객체로 그대로 돌려줘요.

## 명령줄

- `sakuga-fx list` 효과 목록을 보여 줘요.
- `sakuga-fx demo-clip out.mp4 [--size 640x360] [--fps 24]` 코드로 그린 데모 영상을 만들어요.
- `sakuga-fx apply SRC DST --fx SPEC...` 영상이나 프레임 폴더에 효과를 입혀요.
- `sakuga-fx draw focus|speed|flare out.png [--size 1280x720] [--seed 0] [--bg B,G,R]` 캔버스에 무늬만 그려요.
