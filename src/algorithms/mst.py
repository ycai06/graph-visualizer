import heapq

from .step import Step


def _undirected_adjacency(graph):
    adj: dict[int, dict[int, float]] = {n: {} for n in graph.nodes()}
    for e in graph.edges():
        adj[e.u][e.v] = e.weight
        adj[e.v][e.u] = e.weight
    return adj


def prim(graph, start: int):
    adj = _undirected_adjacency(graph)
    visited = {start}
    tree_edges: set[tuple[int, int]] = set()
    total = 0.0
    heap = [(w, start, v) for v, w in adj[start].items()]
    heapq.heapify(heap)

    yield Step(visited=set(visited), current=start, message=f"Start Prim's at {start}")

    while heap and len(visited) < len(graph.nodes()):
        w, u, v = heapq.heappop(heap)
        if v in visited:
            yield Step(visited=set(visited), tree_edges=set(tree_edges), active_edge=(u, v),
                        message=f"Skip {u} - {v} (weight {w:g}); {v} already in tree")
            continue
        visited.add(v)
        tree_edges.add(tuple(sorted((u, v))))
        total += w
        yield Step(visited=set(visited), tree_edges=set(tree_edges), current=v,
                    active_edge=(u, v),
                    message=f"Add edge {u} - {v} (weight {w:g}); total = {total:g}")
        for nv, nw in adj[v].items():
            if nv not in visited:
                heapq.heappush(heap, (nw, v, nv))

    complete = len(visited) == len(graph.nodes())
    msg = f"MST complete, total weight {total:g}" if complete else \
          "Graph is disconnected; MST covers only the reachable component"
    yield Step(visited=set(visited), tree_edges=set(tree_edges), done=True, message=msg)


def kruskal(graph):
    parent: dict[int, int] = {n: n for n in graph.nodes()}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra == rb:
            return False
        parent[ra] = rb
        return True

    edges = sorted(graph.edges(), key=lambda e: e.weight)
    tree_edges: set[tuple[int, int]] = set()
    visited: set[int] = set()
    total = 0.0

    yield Step(message="Start Kruskal's: sort all edges by weight")

    for e in edges:
        yield Step(tree_edges=set(tree_edges), visited=set(visited), active_edge=(e.u, e.v),
                    message=f"Consider edge {e.u} - {e.v} (weight {e.weight:g})")
        if union(e.u, e.v):
            tree_edges.add(tuple(sorted((e.u, e.v))))
            visited.update((e.u, e.v))
            total += e.weight
            yield Step(tree_edges=set(tree_edges), visited=set(visited),
                        active_edge=(e.u, e.v),
                        message=f"Accept {e.u} - {e.v}; total = {total:g}")
        else:
            yield Step(tree_edges=set(tree_edges), visited=set(visited),
                        active_edge=(e.u, e.v),
                        message=f"Reject {e.u} - {e.v}; would form a cycle")

    roots = {find(n) for n in graph.nodes()}
    complete = len(roots) <= 1
    msg = f"MST complete, total weight {total:g}" if complete else \
          "Graph is disconnected; produced a minimum spanning forest"
    yield Step(tree_edges=set(tree_edges), visited=set(visited), done=True, message=msg)
