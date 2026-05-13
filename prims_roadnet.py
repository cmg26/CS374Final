import heapq
import time
from pathlib import Path

_SCRIPT_DIR = Path(__file__).resolve().parent

def load_graph_adj(filepath):
    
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

    adj = [[] for _ in range(num_nodes)]
    for u, v, w in raw_edges:
        u_i, v_i = node_map[u], node_map[v]
        wt = int(w)
        adj[u_i].append((v_i, wt))
        adj[v_i].append((u_i, wt))

    return adj, num_nodes, len(raw_edges)

def prim_mst(adj, n):
    
    in_mst = [False] * n
    mst_edges = []
    total_cost = 0
    heap = []

    for s in range(n):
        if in_mst[s]:
            continue
        in_mst[s] = True
        for v, w in adj[s]:
            heapq.heappush(heap, (w, s, v))

        while heap:
            w, u, v = heapq.heappop(heap)
            if in_mst[v]:
                continue
            in_mst[v] = True
            mst_edges.append([u, v, w])
            total_cost += w
            for nb, wt in adj[v]:
                if not in_mst[nb]:
                    heapq.heappush(heap, (wt, v, nb))

    return mst_edges, total_cost

datasets = [
    ("Pennsylvania", _SCRIPT_DIR / "roadNet-PA-weighted.txt"),
    ("Texas",        _SCRIPT_DIR / "roadNet-TX-weighted.txt"),
    ("California",   _SCRIPT_DIR / "roadNet-CA-weighted.txt"),
]

print("  Prim's MST: Road Networks (PA / TX / CA)")

summary = []

for state, path in datasets:
    print(f"\n▶  {state}  ({path.name})")
    print(f"   Loading …", end=" ", flush=True)

    t0 = time.time()
    adj, num_nodes, num_edges = load_graph_adj(path)
    print(f"done  ({time.time()-t0:.1f}s)")

    print(f"   Nodes: {num_nodes:,}   Edges: {num_edges:,}")
    print(f"   Running Prim's …", end=" ", flush=True)

    t1 = time.time()
    mst_edges, total_cost = prim_mst(adj, num_nodes)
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
