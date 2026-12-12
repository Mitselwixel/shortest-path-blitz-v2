# shortest-path-blitz-v2

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/Mitselwixel/shortest-path-blitz-v2/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/Mitselwixel/shortest-path-blitz-v2/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

An exact shortest-path solver in pure Python (standard library only),
built for speed on large sparse directed graphs with non-negative
integer weights. Input is one case: `N M Q`, then `M` directed edges
`u v w`, then `Q` queries `s t`; the answer per query is the exact
minimum total weight from `s` to `t`, or `-1` when unreachable.
Weights up to 10^12 and path totals past 2^53 stay exact because all
arithmetic is Python integers.

How it is fast:

- Parsing turns whitespace into commas with a C-level `bytes.translate`
  and lets the `_json` C scanner parse the integers (importing `_json`
  is far cheaper than importing `json`).
- Edges are packed into single integers `(w << 15) | v` and heap keys
  into `(dist << 15) | node`, so the Dijkstra inner loop compares and
  unpacks plain ints instead of tuples.
- Queries are grouped by source; each Dijkstra run stops as soon as
  every target for that source has settled, and the distance array is
  reset only for touched nodes.
- When sources are mostly distinct, it switches to bidirectional
  Dijkstra per query (with an exact meeting rule that is safe for
  zero weights); when there are many distinct sources, a
  weak-component union-find first answers cross-component queries
  with `-1` without running Dijkstra at all.
- Degenerate cases (no edges, `s == t`) are answered directly.

The program reads the case from `/input/<id>.in` and writes answers to
`/output/<id>.out` (or `$MAKEFUN_OUTPUT_DIR` when set). With no file
in `/input` it reads stdin and writes stdout instead.

## Run it

```sh
printf '5 6 3\n0 1 5\n1 2 5\n0 2 20\n2 3 1\n3 4 1\n0 4 100\n0 4\n0 2\n4 0\n' | python3 main.py
# 12
# 10
# -1
```

## License

MIT — see `LICENSE`.
