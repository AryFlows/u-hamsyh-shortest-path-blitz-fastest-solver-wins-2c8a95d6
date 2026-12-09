import os
from heapq import heappush, heappop

INF = 10 ** 30


def solve(data):
    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]
    q = nums[2]

    adj = [[] for _ in range(n)]
    maxw = 0
    idx = 3
    end_e = 3 + 3 * m
    while idx < end_e:
        u = nums[idx]
        v = nums[idx + 1]
        w = nums[idx + 2]
        idx += 3
        if u != v:
            adj[u].append((v, w))
            if w > maxw:
                maxw = w

    # Group query indices by (source, target) pair; s == t answers 0.
    pair_idx = {}
    by_source = {}
    out = [""] * q
    qi = 0
    end_q = end_e + 2 * q
    while idx < end_q:
        s = nums[idx]
        t = nums[idx + 1]
        idx += 2
        if s == t:
            out[qi] = "0"
        else:
            key = (s << 15) | t
            lst = pair_idx.get(key)
            if lst is None:
                pair_idx[key] = [qi]
                tg = by_source.get(s)
                if tg is None:
                    by_source[s] = {t}
                else:
                    tg.add(t)
            else:
                lst.append(qi)
        qi += 1

    dist = [INF] * n
    distb = [INF] * n
    small_w = maxw <= 256

    # Reverse adjacency only when some source has few targets on a large
    # graph with few sources: bidirectional search then beats full SSSP.
    radj = None
    if len(by_source) <= 32 and n >= 2000 and any(
        len(tg) <= 8 for tg in by_source.values()
    ):
        radj = [[] for _ in range(n)]
        for u in range(n):
            for v, w in adj[u]:
                radj[v].append((u, w))

    def bidir(s, t):
        tf = [s]
        tb = [t]
        dist[s] = 0
        distb[t] = 0
        hf = [s]
        hb = [t]
        best = INF
        while hf and hb:
            if (hf[0] >> 15) <= (hb[0] >> 15):
                key = heappop(hf)
                u = key & 32767
                d = key >> 15
                if d != dist[u]:
                    continue
                if d + (hb[0] >> 15) >= best:
                    break
                bu = distb[u]
                if bu != INF and d + bu < best:
                    best = d + bu
                for v, w in adj[u]:
                    nd = d + w
                    dv = dist[v]
                    if nd < dv:
                        if dv == INF:
                            tf.append(v)
                        dist[v] = nd
                        heappush(hf, (nd << 15) | v)
                        bv = distb[v]
                        if bv != INF and nd + bv < best:
                            best = nd + bv
            else:
                key = heappop(hb)
                u = key & 32767
                d = key >> 15
                if d != distb[u]:
                    continue
                if d + (hf[0] >> 15) >= best:
                    break
                fu = dist[u]
                if fu != INF and d + fu < best:
                    best = d + fu
                for v, w in radj[u]:
                    nd = d + w
                    dv = distb[v]
                    if nd < dv:
                        if dv == INF:
                            tb.append(v)
                        distb[v] = nd
                        heappush(hb, (nd << 15) | v)
                        fv = dist[v]
                        if fv != INF and nd + fv < best:
                            best = nd + fv
        for u in tf:
            dist[u] = INF
        for u in tb:
            distb[u] = INF
        return -1 if best == INF else best

    for s, targets in by_source.items():
        base = s << 15
        if radj is not None and len(targets) <= 8:
            for t in targets:
                sv = str(bidir(s, t))
                for i in pair_idx[base | t]:
                    out[i] = sv
            continue
        remaining = set(targets)
        found = {}
        touched = [s]
        dist[s] = 0
        if small_w:
            # Bucketed Dial: heap over distinct distances, bucket per distance.
            buckets = {0: [s]}
            dheap = [0]
            bget = buckets.get
            while dheap:
                d = heappop(dheap)
                b = buckets.pop(d, None)
                if b is None:
                    continue
                for u in b:
                    if d != dist[u]:
                        continue
                    if u in remaining:
                        found[u] = d
                        remaining.discard(u)
                        if not remaining:
                            break
                    for v, w in adj[u]:
                        nd = d + w
                        dv = dist[v]
                        if nd < dv:
                            if dv == INF:
                                touched.append(v)
                            dist[v] = nd
                            bb = bget(nd)
                            if bb is None:
                                buckets[nd] = [v]
                                heappush(dheap, nd)
                            else:
                                bb.append(v)
                if not remaining:
                    break
        else:
            heap = [s]
            while heap:
                key = heappop(heap)
                u = key & 32767
                d = key >> 15
                if d != dist[u]:
                    continue
                if u in remaining:
                    found[u] = d
                    remaining.discard(u)
                    if not remaining:
                        break
                for v, w in adj[u]:
                    nd = d + w
                    dv = dist[v]
                    if nd < dv:
                        if dv == INF:
                            touched.append(v)
                        dist[v] = nd
                        heappush(heap, (nd << 15) | v)
        for t in remaining:
            found[t] = -1
        for u in touched:
            dist[u] = INF
        for t, d in found.items():
            sv = str(d)
            for i in pair_idx[base | t]:
                out[i] = sv

    return "\n".join(out) + "\n"


def main():
    in_dir = os.environ.get("INPUT_DIR", "/input")
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    name = None
    for f in os.listdir(in_dir):
        if f.endswith(".in"):
            name = f
            break
    if name is None:
        name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    result = solve(data)
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as fh:
        fh.write(result)


if __name__ == "__main__":
    main()
