#!/usr/bin/env python3
"""Shortest Path Blitz: fastest exact solver.

Reads one case from /input/<id>.in and writes answers to /output/<id>.out.

For each query (s, t) the answer is the least total weight of a directed
path from s to t, or -1 when t is unreachable from s. Weights are integers
(0..10**12), so path totals can pass 2**53: all arithmetic stays in exact
Python ints, never floats.

Strategy: group the queries by source and run Dijkstra once per distinct
source, stopping as soon as every target asked from that source has been
settled (a node popped from the heap has its final distance). This reuses
one search for all queries sharing a source instead of searching per query.
"""

import os
from heapq import heappop, heappush

INF = 10 ** 30


def solve(in_path: str, out_path: str) -> None:
    with open(in_path, "rb") as f:
        nums = list(map(int, f.read().split()))
    p = 0
    n = nums[p]
    m = nums[p + 1]
    q = nums[p + 2]
    p += 3

    adj = [[] for _ in range(n)]
    for _ in range(m):
        u = nums[p]
        v = nums[p + 1]
        w = nums[p + 2]
        p += 3
        adj[u].append((v, w))

    # by_source[s][t] = list of query indices asking (s, t).
    by_source = {}
    for i in range(q):
        s = nums[p]
        t = nums[p + 1]
        p += 2
        per_src = by_source.get(s)
        if per_src is None:
            by_source[s] = {t: [i]}
        else:
            lst = per_src.get(t)
            if lst is None:
                per_src[t] = [i]
            else:
                lst.append(i)

    answers = [-1] * q

    for s, per_src in by_source.items():
        pending = set(per_src)
        dist = [INF] * n
        dist[s] = 0
        heap = [(0, s)]
        push = heappush
        pop = heappop
        while heap and pending:
            d, u = pop(heap)
            if d != dist[u]:
                continue
            hit = per_src.get(u)
            if hit is not None:
                for qi in hit:
                    answers[qi] = d
                pending.discard(u)
                if not pending:
                    break
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd, v))

    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(str(a) for a in answers))
        f.write("\n")


def main() -> None:
    # The sandbox mounts the case at /input and collects answers from
    # /output; the same paths are also named in the environment
    # (MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR), which is what the local
    # process driver sets instead of mounting. Prefer the environment so
    # the entry runs the same way under both drivers.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    in_files = sorted(
        name for name in os.listdir(in_dir) if name.endswith(".in")
    )
    if len(in_files) != 1:
        raise SystemExit(f"expected exactly one .in file in {in_dir}, got {in_files}")
    case_id = in_files[0][:-3]
    os.makedirs(out_dir, exist_ok=True)
    solve(
        os.path.join(in_dir, in_files[0]),
        os.path.join(out_dir, case_id + ".out"),
    )


if __name__ == "__main__":
    main()
