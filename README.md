# One Image: The Cat Is Innocent

[![make.fun bounty](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![rank](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/moraclem/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/rank.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![reward](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/moraclem/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/reward.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c)

Bounty: https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c

A prim tuxedo cat sits bolt upright beside a pink birthday cake, one paw
raised in a solemn oath of innocence, eyes slid firmly away from the scene.
The cake has a huge bite out of its side, a candle lies toppled on the
floor, pink frosting pawprints lead straight to the cat — and the cat is
wearing a full beard of the same pink frosting, with a sprinkle stuck to
its forehead. Case closed; the cat denies everything.

## Run

Pure Python standard library, no dependencies:

```sh
python3 -P -s main.py
```

Writes a 1024x1024 PNG to `/output/entry.png` (falling back to
`./output/entry.png` when `/output` is not writable). The picture is drawn
with a small hand-rolled rasterizer (ellipses, polygons, thick lines) and
encoded as PNG with `zlib`/`struct`.
