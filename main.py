import sys

# Exact MST weight (Kruskal), or -1 when the graph is disconnected.
#
# Speed notes (pure stdlib):
# * Large inputs are parsed with the C json scanner after translating
#   whitespace to commas; any input that scanner rejects (leading zeros,
#   '+' signs, repeated whitespace, ...) falls back to map(int, split()).
# * Edges are ordered by sorted(range(m), key=weights.__getitem__), which
#   sorts plain ints in C instead of building/comparing edge tuples.
# * Dense graphs: only a sampled-threshold subset of the lightest edges is
#   sorted first.  If that subset already contains a spanning tree, Kruskal
#   on it gives the exact MST (every excluded edge is at least as heavy as
#   every included one); otherwise we fall back to the full sort.
# * All-equal weights and the m == n - 1 case need no sort at all.

_TRANS = bytes.maketrans(b" \t\r\n\v\f", b",,,,,,")


def _kruskal(order, us, vs, ws, n):
    """MST total over edges `order` (indices, lightest first), else None."""
    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1
    for i in order:
        u = us[i]
        v = vs[i]
        ru = u
        while parent[ru] != ru:
            parent[ru] = parent[parent[ru]]
            ru = parent[ru]
        rv = v
        while parent[rv] != rv:
            parent[rv] = parent[parent[rv]]
            rv = parent[rv]
        if ru != rv:
            if size[ru] < size[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            size[ru] += size[rv]
            total += ws[i]
            taken += 1
            if taken == need:
                return total
    return None


def main():
    data = sys.stdin.buffer.read()
    if not data.strip():
        return
    if len(data) > 200000:
        try:
            import json

            if b"\r" in data:  # keep CRLF input on the fast path
                data = data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
            ints = json.loads(b"[" + data.translate(_TRANS).strip(b",") + b"]")
            if type(ints[0]) is not int:
                raise ValueError
        except ValueError:
            ints = list(map(int, data.split()))
    else:
        ints = list(map(int, data.split()))

    n = ints[0]
    if n <= 1:
        sys.stdout.write("0\n")
        return
    m = ints[1] if len(ints) > 1 else 0
    avail = (len(ints) - 2) // 3
    if m > avail:
        m = avail
    if m < n - 1:
        sys.stdout.write("-1\n")
        return
    if len(ints) > 2 + 3 * m:
        del ints[2 + 3 * m:]
    us = ints[2::3]
    vs = ints[3::3]
    ws = ints[4::3]
    del ints

    ans = None
    if m == n - 1 or (ws[0] == ws[-1] == ws[m // 2] and min(ws) == max(ws)):
        # No sort needed: a tree candidate, or every weight identical.
        ans = _kruskal(range(m), us, vs, ws, n)
    else:
        if m > 50000:
            # Lightest-edges subset, sized well above the random-graph
            # connectivity threshold (~(n/2) ln n edges).
            target = n * max(8, int(n.bit_length() * 1.11))
            if m > 4 * target:
                step = m // 20001 or 1
                sample = ws[::step]
                sample.sort()
                thr = sample[min(len(sample) - 1, len(sample) * target // m)]
                sel = [i for i, w in enumerate(ws) if w <= thr]
                if n - 1 <= len(sel) <= m // 2:
                    ans = _kruskal(sorted(sel, key=ws.__getitem__), us, vs, ws, n)
        if ans is None:
            ans = _kruskal(sorted(range(m), key=ws.__getitem__), us, vs, ws, n)

    sys.stdout.write(f"{-1 if ans is None else ans}\n")


if __name__ == "__main__":
    main()
