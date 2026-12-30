# B2: minimum spanning tree with Kruskal and Prim.
import heapq
from module_a.sorting import merge_sort


def check_graph(num_nodes, edges):
    if num_nodes < 0:
        raise ValueError("number of nodes cannot be negative")
    for u, v, w in edges:
        if u < 0 or v < 0 or u >= num_nodes or v >= num_nodes:
            raise ValueError("invalid node in edge")


# ---------- union-find ----------
def find(parent, x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]  # path compression
        x = parent[x]
    return x


def mst_kruskal(num_nodes, edges):
    check_graph(num_nodes, edges)
    parent = list(range(num_nodes))
    size = [1] * num_nodes
    chosen = []
    total = 0.0
    checks = 0

    ordered_edges, sort_stats = merge_sort(edges, key=lambda e: e[2])
    for u, v, w in ordered_edges:
        checks += 1
        a = find(parent, u)
        b = find(parent, v)
        if a != b:  # no cycle, so we take the edge
            if size[a] < size[b]:
                a, b = b, a
            parent[b] = a  # small tree goes under big tree
            size[a] += size[b]
            chosen.append((u, v, w))
            total += w

    if num_nodes > 0 and len(chosen) != num_nodes - 1:
        raise ValueError("graph is disconnected")
    return (chosen, total), {"edge_checks": checks, "edges_selected": len(chosen)}


def mst_prim(num_nodes, edges):
    check_graph(num_nodes, edges)
    if num_nodes == 0:
        return ([], 0.0), {"edge_checks": 0, "edges_selected": 0}

    graph = []
    for i in range(num_nodes):
        graph.append([])
    for u, v, w in edges:
        graph[u].append((w, u, v))
        graph[v].append((w, v, u))

    visited = [False] * num_nodes
    visited[0] = True
    heap = []
    for edge in graph[0]:
        heapq.heappush(heap, edge)

    chosen = []
    total = 0.0
    checks = 0

    while len(heap) > 0 and len(chosen) < num_nodes - 1:
        w, old, new = heapq.heappop(heap)
        checks += 1
        if visited[new]:
            continue
        visited[new] = True
        chosen.append((old, new, w))
        total += w
        for edge in graph[new]:
            if not visited[edge[2]]:
                heapq.heappush(heap, edge)

    if len(chosen) != num_nodes - 1:
        raise ValueError("graph is disconnected")
    return (chosen, total), {"edge_checks": checks, "edges_selected": len(chosen)}
