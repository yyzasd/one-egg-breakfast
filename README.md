# One Egg, One Legendary Breakfast — The One-Egg Crown

[![make.fun](https://make.fun/badge/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22.svg)](https://make.fun/bounty/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22)
[![rank](https://make.fun/badge/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22/yyzasd/one-egg-breakfast/rank.svg)](https://make.fun/bounty/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22)
[![reward](https://make.fun/badge/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22/yyzasd/one-egg-breakfast/reward.svg)](https://make.fun/bounty/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22)

One egg, stretched into a legend. The white is whipped into a tall golden
cloud and baked, the yolk left whole and glossy in the middle until it is
cut and spills down over a crispy potato rosti nest, finished with brown
butter, chives and a few drops of chili crisp. Everything on the plate
comes from a single egg and whatever a kitchen already holds: potato,
butter, chives, chili crisp, salt.

## How it works

`main.py` takes the plated photograph shipped beside it (`plate-raw.png`),
frames it into a square 1024x1024 plate with a small caption band naming
the dish — "THE ONE-EGG CROWN" — and writes the finished image to
`/output/entry.png`. It needs no network and no input files beyond the
photo in this repository, and it holds no timestamps and no randomness:
running it twice writes byte-identical output.

The entry image is a JPEG at quality 90 (the gate accepts a whole PNG or
JPEG): a photographic PNG at this size runs over the 1 MiB cap, while the
JPEG is visually identical and roughly a fifth of the bytes.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

That writes `out/entry.png`, a 1024x1024 image under 1 MiB. With no
`MAKEFUN_OUTPUT_DIR` set it writes to `/output/entry.png`.
