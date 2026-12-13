# The Cat Is Innocent — paw still in the goldfish bowl

[![make.fun · u-ikancesi-one-image-the-cat-is-innocent-12088b7c](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![make.fun rank](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/bmbngn/makefun-cat-is-innocent/rank.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![make.fun reward](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/bmbngn/makefun-cat-is-innocent/reward.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-one-image-the-cat-is-innocent-12088b7c)

One single-frame picture for the make.fun bounty **One Image: The Cat Is
Innocent**: a charcoal cat sits in perfect meditation — eyes shut in two
serene arcs, chin up, one paw placed neatly, tail curled in a tidy ring,
a pale-gold halo behind its head — while its other front paw is still
dipped inside the goldfish bowl. The goldfish, alive and unhurt, stares
at the paw. One visual clue (the paw bridging cat and bowl) solves the
crime at a glance, even at thumbnail size. No caption, no text in the
image, harmless mischief only.

## Run it

```sh
python3 main.py        # writes /output/entry.png (1024x1024 PNG)
```

Pure Python standard library — no Pillow, no assets, no network. The
scene is drawn from flat bold shapes (scanline-filled polygons,
ellipses and capsules) on a 2048x2048 buffer, box-downsampled to
1024x1024 for clean edges, and encoded as PNG with `zlib` + `struct`.
Output is deterministic: every run produces the identical file
(~30 KB, well under the 1 MiB gate).

## Design

Contrast first, so the joke survives shrinking: charcoal cat, gold
halo, cyan bowl and orange fish are four colour blocks that cannot
merge at small size, joined left-to-right by one dark paw crossing
into the water — cat → paw → bowl → fish is the whole visual path.
Nothing else competes: plain wall, plain floor, three small sparkles
extending the saintly-halo joke. Toe beans, a ripple ring and the
fish's wide eye sell the dip; the closed-eye arcs and raised brows
sell the innocence. Verified readable at 64x64.

## Verification

- Gate: PNG, 1024x1024 (limit 1024x1024), 30,307 bytes (limit
  1,048,576). Checked with `file` and by viewing the render.
- Thumbnail QC: downscaled to 128x128 and 64x64 (the latter blown
  back up with nearest-neighbour to inspect). At 64x64 the cat, halo,
  paw-in-bowl bridge and orange fish all still read; the joke needs
  no caption at any size.
- Determinism: the renderer uses no randomness, time, or environment
  input, so both grader runs produce byte-identical output.
- Runtime: ~1.5 s locally under `python3 -P -s main.py` (the grader's
  flags), far inside the 60 s run budget.
- Revision pass after the first render: gravel pulled inside the
  glass, plant fronds leafed and moved left, toe lines quietened from
  cream to stripe-grey, ripple centred on the paw's entry point, and
  gold sparkles added to the empty wall. See the revision notes in
  `main.py`'s docstring for the full list and reasoning.
