import time
import sys

class Graph:
    def __init__(self, vertices):
        self.V = vertices
        self.graph = []

    # Edge -> vertex 1, vertex 2, weight
    def addEdge(self, u, v, w):
        self.graph.append([u, v, w])

    # A utility function to find set of an element i
    # (truly uses path compression technique)
    def find(self, parent, i):
        if parent[i] != i:
            # Reassignment of node's parent to root node as
            # path compression requires
            parent[i] = self.find(parent, parent[i])
        return parent[i]

    # A function that does union of two sets of x and y
    # (uses union by rank)
    def union(self, parent, rank, x, y):
        # Attach smaller rank tree under root of high rank tree (Union by Rank)
        if rank[x] < rank[y]:
            parent[x] = y
        elif rank[x] > rank[y]:
            parent[y] = x
        # If ranks are same, then make one as root and increment its rank by one
        else:
            parent[y] = x
            rank[x] += 1

    # The main function to construct MST using Kruskal's algorithm
    def KruskalMST(self):
        result = []
        i = 0
        e = 0

        # Sort all edges in non-decreasing order of their weight
        self.graph = sorted(self.graph, key=lambda item: item[2])

        parent = []
        rank = []

        # Create V subsets with single elements
        for node in range(self.V):
            parent.append(node)
            rank.append(0)

        # Number of edges to be taken is less than V-1
        # Also guard against running out of edges (disconnected graph)
        while e < self.V - 1 and i < len(self.graph):
            u, v, w = self.graph[i]
            i += 1
            x = self.find(parent, u)
            y = self.find(parent, v)

            if x != y:
                e += 1
                result.append([u, v, w])
                self.union(parent, rank, x, y)

        minimumCost = 0
        for u, v, weight in result:
            minimumCost += weight

        return result, minimumCost


def load_graph(filepath):
    """
    Reads the edge-list file.
    Node IDs in the file are not necessarily 0..N-1, so we remap them
    to a contiguous range that the parent[] array requires.
    """
    raw_edges = []
    node_set  = set()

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

    # Remap node IDs to 0-based indices
    node_list = sorted(node_set)
    node_map  = {n: i for i, n in enumerate(node_list)}
    num_nodes = len(node_list)

    g = Graph(num_nodes)
    for u, v, w in raw_edges:
        g.addEdge(node_map[u], node_map[v], int(w))   # cast to int (class uses %d print)

    return g, num_nodes, len(raw_edges)


# Increase recursion limit for path compression on large graphs
sys.setrecursionlimit(3_000_000)


# Run on all three states

datasets = [
    ("Pennsylvania", "/mnt/user-data/uploads/roadNet-PA-weighted.txt"),
    ("Texas",        "/mnt/user-data/uploads/roadNet-TX-weighted.txt"),
    ("California",   "/mnt/user-data/uploads/roadNet-CA-weighted.txt"),
]

print("=" * 62)
print("  Kruskal's MST  –  Road Networks (PA / TX / CA)")
print("=" * 62)

summary = []

for state, path in datasets:
    print(f"\n▶  {state}  ({path.split('/')[-1]})")
    print(f"   Loading …", end=" ", flush=True)

    t0 = time.time()
    g, num_nodes, num_edges = load_graph(path)
    print(f"done  ({time.time()-t0:.1f}s)")

    print(f"   Nodes: {num_nodes:,}   Edges: {num_edges:,}")
    print(f"   Running Kruskal's …", end=" ", flush=True)

    t1 = time.time()
    mst_edges, total_cost = g.KruskalMST()
    elapsed = time.time() - t1
    print(f"done  ({elapsed:.1f}s)")

    print(f"\n Results")
    print(f"   MST edges selected : {len(mst_edges):,}  (target = {num_nodes-1:,})")
    print(f"   Total MST weight   : {total_cost:,} m  ({total_cost/1000:,.1f} km)")

    # Show 5 cheapest MST edges as a sample
    cheapest = sorted(mst_edges, key=lambda x: x[2])[:5]
    print(f"\n   5 cheapest MST edges:")
    print(f"   {'From':>10}  {'To':>10}  {'Weight (m)':>12}")
    print("   " + "-" * 36)
    for u, v, w in cheapest:
        print(f"   {u:>10}  {v:>10}  {w:>12,}")

    summary.append((state, num_nodes, num_edges, len(mst_edges), total_cost, elapsed))

# Cross-state comparison table

print("\n\n" + "=" * 62)
print("  Cross-State Summary")
print("=" * 62)
print(f"  {'State':<14} {'Nodes':>10} {'MST Edges':>10} {'MST Weight (km)':>17} {'Time (s)':>9}")
print("  " + "-" * 60)
for state, nodes, edges, mst_e, cost, t in summary:
    print(f"  {state:<14} {nodes:>10,} {mst_e:>10,} {cost/1000:>17,.1f} {t:>9.1f}")
print("=" * 62)
