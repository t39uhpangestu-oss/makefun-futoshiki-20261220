# Futoshiki solver: bitmask domains, bound propagation, MRV search.
import os
import sys
sys.setrecursionlimit(10000)


def solve_one(n, grid, ineq):
    # domains as bitmasks, bit v (1..n) set = possible
    full = (1 << (n + 1)) - 2
    dom = [full] * (n * n)
    for i, v in enumerate(grid):
        if v:
            dom[i] = 1 << v
    less = [[] for _ in range(n * n)]   # cells that must be greater than i
    greater = [[] for _ in range(n * n)]
    for a, b in ineq:
        less[a].append(b)
        greater[b].append(a)
    peers = []
    for r in range(n):
        for c in range(n):
            p = [r * n + cc for cc in range(n) if cc != c]
            p += [rr * n + c for rr in range(n) if rr != r]
            peers.append(p)

    def propagate(dom):
        # returns new dom list or None; arc consistency + inequality bounds
        dom = dom[:]
        changed = True
        while changed:
            changed = False
            for i in range(n * n):
                d = dom[i]
                if d == 0:
                    return None
                if d & (d - 1) == 0:  # singleton: remove from peers
                    for p in peers[i]:
                        if dom[p] & d:
                            if dom[p] == d:
                                return None
                            dom[p] &= ~d
                            if dom[p] == 0:
                                return None
                            changed = True
                # inequality bounds: i < j  =>  i <= max(j)-1, j >= min(i)+1
                lo_i = (d & -d).bit_length() - 1
                hi_i = d.bit_length() - 1
                for j in less[i]:
                    dj = dom[j]
                    hi_j = dj.bit_length() - 1
                    # i must be < hi_j
                    cap = (1 << hi_j) - 2  # bits 1..hi_j-1
                    nd = d & cap
                    if nd != d:
                        if nd == 0:
                            return None
                        dom[i] = d = nd
                        changed = True
                        lo_i = (d & -d).bit_length() - 1
                        hi_i = d.bit_length() - 1
                    # j must be > lo_i
                    floor = ~((1 << (lo_i + 1)) - 1)
                    ndj = dj & floor
                    if ndj != dj:
                        if ndj == 0:
                            return None
                        dom[j] = ndj
                        changed = True
        return dom

    def search(dom):
        dom = propagate(dom)
        if dom is None:
            return None
        # MRV
        best, best_count = -1, 99
        for i, d in enumerate(dom):
            cnt = bin(d).count("1")
            if cnt > 1 and cnt < best_count:
                best, best_count = i, cnt
                if cnt == 2:
                    break
        if best == -1:
            return [(d.bit_length() - 1) for d in dom]
        d = dom[best]
        for v in range(1, n + 1):
            if d >> v & 1:
                nd = dom[:]
                nd[best] = 1 << v
                res = search(nd)
                if res is not None:
                    return res
        return None

    return search(dom)


def main():
    inp = "/input"
    files = [f for f in os.listdir(inp) if f.endswith(".in")] if os.path.isdir(inp) else []
    if files:
        name = files[0][:-3]
        with open(os.path.join(inp, files[0])) as f:
            data = list(map(int, f.read().split()))
        out_path = f"/output/{name}.out"
    else:
        data = list(map(int, sys.stdin.read().split()))
        out_path = None
    it = iter(data)
    t = next(it)
    out_lines = []
    for _ in range(t):
        n = next(it); k = next(it)
        grid = [next(it) for _ in range(n * n)]
        ineq = []
        for _ in range(k):
            r1 = next(it); c1 = next(it); r2 = next(it); c2 = next(it)
            ineq.append((r1 * n + c1, r2 * n + c2))
        sol = solve_one(n, grid, ineq)
        for r in range(n):
            out_lines.append(" ".join(str(sol[r * n + c]) for c in range(n)))
    text = "\n".join(out_lines) + "\n"
    if out_path:
        os.makedirs("/output", exist_ok=True)
        with open(out_path, "w") as f:
            f.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
