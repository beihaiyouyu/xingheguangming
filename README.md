# xingheguangming · 星河光明 (Star River Light)

A tiny, **zero-dependency** starfield renderer written in pure Python.
It paints a night sky — a soft nebula wash, hundreds of stars with varying
brightness and colour temperature, and a gentle cross-sparkle on the brightest
ones — and writes it out as a PNG. The PNG encoder itself is hand-rolled on
top of `zlib` and `struct`, so there is **nothing to install**: if you have
Python 3, it runs.

![Example output](example.png)

## Quick start

```bash
python3 starfield.py                    # writes starfield.png (1280x720)
python3 starfield.py -o sky.png --seed 7 --stars 1200 --width 1920 --height 1080
```

## Options

| Flag | Default | Meaning |
| --- | --- | --- |
| `-o`, `--output` | `starfield.png` | Output PNG path |
| `--width` | `1280` | Image width in pixels |
| `--height` | `720` | Image height in pixels |
| `--stars` | `900` | Number of stars |
| `--seed` | `42` | Random seed — same seed, same sky |

## How it works

1. **Base** — a near-black blue vertical gradient.
2. **Nebula** — a handful of soft radial glows in blue/violet/teal, computed
   at quarter resolution and upsampled for smoothness.
3. **Stars** — brightness follows a steep random curve (many faint, few
   bright); the top ~3% get a diffraction-style cross.
4. **PNG writer** — raw scanlines + `zlib` compression, ~20 lines, no Pillow.

## License

MIT — see [LICENSE](LICENSE).
