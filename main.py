"""Exact minimum vertex cover, computed as n - alpha(G).

Angle: split each graph into connected components, then run a bitmask
branch-and-reduce search for a maximum independent set per component.
Degree-0/1 vertices are taken for free; branching picks a maximum-degree
vertex (take it, or drop it). A greedy clique cover of the candidate set
bounds alpha from above (an independent set meets each clique at most
once), and a min-degree greedy independent set seeds the incumbent.
"""
import os
import sys
from glob import glob


def greedy_mis(adj, cand):
    """Min-degree greedy independent set size inside `cand`."""
    size = 0
    p = cand
    while p:
        bv, bd = -1, 99
        m = p
        while m:
            lsb = m & -m
            v = lsb.bit_length() - 1
            m ^= lsb
            d = (adj[v] & p).bit_count()
            if d < bd:
                bv, bd = v, d
                if d <= 1:
                    break
        size += 1
        p &= ~(adj[bv] | (1 << bv))
    return size


def clique_cover_bound(adj, p):
    """Greedy partition of P into cliques; alpha(P) <= number of cliques."""
    cliques = 0
    rest = p
    while rest:
        cliques += 1
        lsb = rest & -rest
        v = lsb.bit_length() - 1
        rest ^= lsb
        cand = rest & adj[v]
        while cand:
            lsb = cand & -cand
            v = lsb.bit_length() - 1
            rest ^= lsb
            cand &= adj[v]
    return cliques


def mis_size(adj, cand):
    """Size of a maximum independent set inside bitmask `cand`."""
    best = greedy_mis(adj, cand)
    stack = [(cand, 0)]
    while stack:
        p, cur = stack.pop()
        while p:
            # One scan: find a degree-0/1 vertex to take, else the
            # maximum-degree vertex to branch on.
            take = -1
            bv, bd = -1, -1
            m = p
            while m:
                lsb = m & -m
                v = lsb.bit_length() - 1
                m ^= lsb
                d = (adj[v] & p).bit_count()
                if d <= 1:
                    take = v
                    break
                if d > bd:
                    bv, bd = v, d
            if take >= 0:
                cur += 1
                p &= ~(adj[take] | (1 << take))
                continue
            if cur + p.bit_count() <= best:
                break
            if cur + clique_cover_bound(adj, p) <= best:
                break
            stack.append((p & ~(1 << bv), cur))
            stack.append((p & ~(adj[bv] | (1 << bv)), cur + 1))
            break
        else:
            if cur > best:
                best = cur
    return best


def solve_graph(n, adj):
    seen = 0
    cover = 0
    for s in range(n):
        if not adj[s] or (seen >> s) & 1:
            continue
        # Flood-fill one connected component.
        comp = 0
        frontier = 1 << s
        while frontier:
            comp |= frontier
            nxt = 0
            m = frontier
            while m:
                lsb = m & -m
                v = lsb.bit_length() - 1
                m ^= lsb
                nxt |= adj[v]
            frontier = nxt & ~comp
        seen |= comp
        cover += comp.bit_count() - mis_size(adj, comp)
    return cover


def main():
    data = sys.stdin.buffer.read()
    inputs = []
    if not data.strip():
        inputs = sorted(glob("/input/*.in"))
        if inputs:
            with open(inputs[0], "rb") as fh:
                data = fh.read()
    nums = iter(map(int, data.split()))
    try:
        t = next(nums)
    except StopIteration:
        return
    out = []
    for _ in range(t):
        n = next(nums)
        m = next(nums)
        adj = [0] * n
        for _ in range(m):
            u = next(nums)
            v = next(nums)
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        out.append(str(solve_graph(n, adj)))
    text = "\n".join(out) + "\n"
    if inputs:
        os.makedirs("/output", exist_ok=True)
        name = os.path.basename(inputs[0])[:-3] + ".out"
        with open(os.path.join("/output", name), "w") as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()