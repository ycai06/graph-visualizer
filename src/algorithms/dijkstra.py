import heapq

from .step import Step

INF = float("inf")


def dijkstra(graph, start: int, end: int | None = None):
    dist = {n: INF for n in graph.nodes()}
    dist[start] = 0.0
    parent: dict[int, int] = {}
    visited: set[int] = set()
    tree_edges: set[tuple[int, int]] = set()
    heap = [(0.0, start)]

    yield Step(distances=dict(dist), frontier={start}, current=start,
               message=f"Start Dijkstra at {start}")

    while heap:
        d, u = heapq.heappop(heap)
        if u in visited:
            continue
        visited.add(u)
        yield Step(visited=set(visited), distances=dict(dist), current=u,
                    tree_edges=set(tree_edges), message=f"Finalize {u} (dist={d:g})")

        if end is not None and u == end:
            path = _reconstruct(parent, start, end)
            yield Step(visited=set(visited), distances=dict(dist), path=path,
                        tree_edges=set(tree_edges), done=True,
                        message=f"Reached {end}, distance {dist[end]:g}")
            return

        for v, w in sorted(graph.neighbors(u).items()):
            if v in visited:
                continue
            nd = d + w
            yield Step(visited=set(visited), distances=dict(dist), current=u,
                        active_edge=(u, v), tree_edges=set(tree_edges),
                        message=f"Relax {u} -> {v} (candidate dist={nd:g})")
            if nd < dist[v]:
                dist[v] = nd
                parent[v] = u
                tree_edges.add((u, v))
                heapq.heappush(heap, (nd, v))
                yield Step(visited=set(visited), distances=dict(dist),
                            frontier={x for _, x in heap}, tree_edges=set(tree_edges),
                            message=f"Update dist[{v}] = {nd:g}")

    if end is not None and dist.get(end, INF) == INF:
        yield Step(visited=set(visited), distances=dict(dist), tree_edges=set(tree_edges),
                    done=True, message=f"{end} is unreachable from {start}")
    else:
        yield Step(visited=set(visited), distances=dict(dist), tree_edges=set(tree_edges),
                    done=True, message="Dijkstra complete")


def _reconstruct(parent, start, end):
    path = [end]
    while path[-1] != start:
        path.append(parent[path[-1]])
    path.reverse()
    return path
