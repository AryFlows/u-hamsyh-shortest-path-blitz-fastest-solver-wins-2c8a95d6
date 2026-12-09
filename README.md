# u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/AryFlows/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/AryFlows/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Entry for the make.fun bounty "Shortest Path Blitz: Fastest Solver Wins".

## Approach

`main.py` answers directed single-source shortest-path queries with exact
integer arithmetic:

- Fast bulk parse of the whole case (`map(int, data.split())`), adjacency
  built once, self-loops dropped (they can never improve a distance).
- Queries grouped by source and by (source, target) pair, so repeated pairs
  are answered once and each answer string is built once.
- Per source, Dijkstra with packed-integer heap keys `(dist << 15) | node`
  (no tuple allocation per push), stopping as soon as every target of that
  source is settled; distance array reused across sources via a touched-list
  reset.
- When the maximum edge weight is at most 256, a bucketed Dial search (heap
  over distinct distances, one bucket per distance) replaces the binary
  heap, which wins big on many-ties graphs.
- When a source has at most 8 targets on a large graph with few sources,
  bidirectional Dijkstra per pair over forward + reverse adjacency replaces
  the full single-source search.

Validated against a Bellman-Ford reference on hundreds of generated graphs
(zero-weight edges and cycles, parallel edges, self-loops, unreachable
targets, weights up to 10^12) with zero mismatches, and byte-identical on
all four public examples.
