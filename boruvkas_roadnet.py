import time
from pathlib import Path

_SCRIPT_DIR = Path(__file__).resolve().parent


def load_edges(filepath):
    raw_edges = []
    node_set = set()

    with open(filepath) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            u, v, w = int(parts[0]), int(parts[1]), float(parts[2])
            raw_edges.append((u, v, w))
            node_set.add(u)
            node_set.add(v)

    node_list = sorted(node_set)
    node_map = {n: i for i, n in enumerate(node_list)}
    num_nodes = len(node_list)

    edges = []
    for u, v, w in raw_edges:
        edges.append([node_map[u], node_map[v], int(w)])

    return edges, num_nodes, len(raw_edges)


def boruvka_mst(n, edges):
    parent = list(range(n))
    rank = [0] * n

    def find(i):
        if parent[i] != i:
            parent[i] = find(parent[i])
        return parent[i]

    def try_union(u, v):
        x, y = find(u), find(v)
        if x == y:
            return False
        if rank[x] < rank[y]:
            parent[x] = y
        elif rank[x] > rank[y]:
            parent[y] = x
        else:
            parent[y] = x
            rank[x] += 1
        return True

    mst_edges = []
    total_cost = 0

    while True:
        best = {}
        for u, v, w in edges:
            ru, rv = find(u), find(v)
            if ru == rv:
                continue
            if ru not in best or w < best[ru][0]:
                best[ru] = (w, u, v)
            if rv not in best or w < best[rv][0]:
                best[rv] = (w, u, v)

        if not best:
            break

        seen = set()
        added_any = False
        for w, u, v in best.values():
            a, b = (u, v) if u < v else (v, u)
            key = (a, b)
            if key in seen:
                continue
            seen.add(key)
            if try_union(u, v):
                mst_edges.append([u, v, w])
                total_cost += w
                added_any = True

        if not added_any:
            break

    return mst_edges, total_cost


datasets = [
    ("Pennsylvania", _SCRIPT_DIR / "roadNet-PA-weighted.txt"),
    ("Texas",        _SCRIPT_DIR / "roadNet-TX-weighted.txt"),
    ("California",   _SCRIPT_DIR / "roadNet-CA-weighted.txt"),
]

print("  Borůvka's MST: Road Networks (PA / TX / CA)")

summary = []

for state, path in datasets:
    print(f"\n▶  {state}  ({path.name})")
    print(f"   Loading …", end=" ", flush=True)

    t0 = time.time()
    edges, num_nodes, num_edges = load_edges(path)
    print(f"done  ({time.time()-t0:.1f}s)")

    print(f"   Nodes: {num_nodes:,}   Edges: {num_edges:,}")
    print(f"   Running Borůvka's …", end=" ", flush=True)

    t1 = time.time()
    mst_edges, total_cost = boruvka_mst(num_nodes, edges)
    elapsed = time.time() - t1
    print(f"done  ({elapsed:.1f}s)")

    print(f"\n Results")
    print(f"   MST edges selected : {len(mst_edges):,}  (target = {num_nodes-1:,})")
    print(f"   Total MST weight   : {total_cost:,} m  ({total_cost/1000:,.1f} km)")

    cheapest = sorted(mst_edges, key=lambda x: x[2])[:5]
    print(f"\n   5 cheapest MST edges:")
    print(f"   {'From':>10}  {'To':>10}  {'Weight (m)':>12}")
    for u, v, w in cheapest:
        print(f"   {u:>10}  {v:>10}  {w:>12,}")

    summary.append((state, num_nodes, num_edges, len(mst_edges), total_cost, elapsed))

print("\n")
print("  Cross-State Summary")
print(f"  {'State':<14} {'Nodes':>10} {'MST Edges':>10} {'MST Weight (km)':>17} {'Time (s)':>9}")
for state, nodes, edges, mst_e, cost, t in summary:
    print(f"  {state:<14} {nodes:>10,} {mst_e:>10,} {cost/1000:>17,.1f} {t:>9.1f}")
