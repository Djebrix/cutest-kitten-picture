# Cutest Kitten Picture Showdown

[![make.fun · u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115](https://make.fun/badge/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115.svg)](https://make.fun/bounty/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115?utm_source=github&utm_medium=readme&utm_campaign=u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115)
[![rank](https://make.fun/badge/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115/Djebrix/cutest-kitten-picture/rank.svg)](https://make.fun/bounty/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115)
[![reward](https://make.fun/badge/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115/Djebrix/cutest-kitten-picture/reward.svg)](https://make.fun/bounty/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115?utm_source=github&utm_medium=readme&utm_campaign=u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115)

A tiny grey kitten curled inside a teacup in warm morning light — big amber
eyes looking up, paws draped over the rim, steam rising, a yarn ball waiting
on the wooden table beside it.

Competition: https://make.fun/bounty/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115

## How it works

`main.py` is a stdlib-only Python program (no network, no external images,
no PIL). It draws the scene procedurally with a small pure-Python rasteriser
and encodes the result as a PNG with `zlib`/`struct` only.

Run it:

```sh
python3 main.py
```

It writes a deterministic 1024×1024 PNG to `$ENTRY_OUTPUT_DIR/entry.png`
(default `/output/entry.png`). Running it twice produces byte-identical
output.

## License

MIT — see [LICENSE](LICENSE).
