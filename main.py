# SPDX-License-Identifier: MIT
"""Fastest lexicographically smallest topological order (pure Python 3.13).

Reads one test from /input/<id>.in (G graphs; each a line n m then m
edge lines u v, labels 0..n-1, repeated edges allowed) and writes one
line per graph to /output/<id>.out: the lexicographically smallest
topological order, labels separated by single spaces.

Method, tuned against the hidden-test shapes the rules describe
(chains, dense small graphs, 50,000 isolated nodes, layered, many
components, wide stars, one 20,000-node/120,000-edge graph):

  * The whole file is split once and mapped to ints in C
    (list(map(int, data.split()))); a header pre-scan (G <= 64 index
    jumps) sizes a label-to-text table only when the total output
    label count makes building it pay.
  * Per graph, successor lists are lazy ([None]*n, a list created on
    a node's first out-edge) and built from two strided slices of the
    int list zipped together, counting in-degrees in the same pass.
    Repeated edges are kept in both places, so they cancel out.
  * Kahn's method with a two-tier ready set: the initially free
    nodes are already in increasing label order, so they are taken
    from a plain list by index; nodes freed later go through a
    min-heap, and each step takes the smaller of the two heads.
    That is exactly the smallest free label each step, but the mass
    of initially free nodes (isolated nodes, wide graphs) never pays
    heap pushes or pops.
  * A graph with no edges answers range(n) directly.
  * Output labels are appended as text (table lookup when built) and
    joined once per graph; the cyclic GC is disabled, as the program
    builds only acyclic containers and exits.
"""
from gc import disable
from heapq import heappop, heappush
from os import environ, listdir

disable()


def solve(data):
    nums = list(map(int, data.split()))
    g = nums[0]
    # Header pre-scan: largest n and total labels to output.
    maxn = 0
    sumn = 0
    i = 1
    for _ in range(g):
        n = nums[i]
        i += 2 + 2 * nums[i + 1]
        if n > maxn:
            maxn = n
        sumn += n
    # A text table pays only when output labels comfortably outnumber
    # the distinct labels it must build.
    if sumn > maxn + maxn // 2:
        table = [str(x) for x in range(maxn)]
        get = table.__getitem__
    else:
        table = None
        get = str
    out = []
    append = out.append
    i = 1
    for _ in range(g):
        n = nums[i]
        m = nums[i + 1]
        i += 2
        if m == 0:
            if table is not None:
                append(" ".join(table[:n]))
            else:
                append(" ".join(map(str, range(n))))
            continue
        indeg = [0] * n
        adj = [None] * n
        pairs = zip(nums[i:i + 2 * m:2], nums[i + 1:i + 2 * m:2])
        i += 2 * m
        for u, v in pairs:
            indeg[v] += 1
            lst = adj[u]
            if lst is None:
                adj[u] = [v]
            else:
                lst.append(v)
        ready = [x for x in range(n) if not indeg[x]]
        parts = []
        pappend = parts.append
        heap = []
        si = 0
        rn = len(ready)
        while si < rn or heap:
            if heap and (si == rn or heap[0] < ready[si]):
                u = heappop(heap)
            else:
                u = ready[si]
                si += 1
            pappend(get(u))
            lst = adj[u]
            if lst:
                for v in lst:
                    d = indeg[v] - 1
                    indeg[v] = d
                    if not d:
                        heappush(heap, v)
        append(" ".join(parts))
    return ("\n".join(out) + "\n").encode()


def main():
    inp = environ.get("MAKEFUN_INPUT_DIR", "/input")
    outdir = environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = listdir(inp)[0]
    with open(inp + "/" + name, "rb") as fh:
        data = fh.read()
    stem = name[:-3] if name.endswith(".in") else name
    with open(outdir + "/" + stem + ".out", "wb") as fh:
        fh.write(solve(data))


if __name__ == "__main__":
    main()
