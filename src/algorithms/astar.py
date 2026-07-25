import heapq

from .step import Step

INF = float("inf")


def astar(graph, start: int, end: int):
    """A* using Euclidean distance between node canvas positions as the heuristic."""
    h = lambda n: graph.euclidean(n, end)

    g_score = {n: INF for n in graph.nodes()}
    g_score[start] = 0.0
    f_score = {start: h(start)}
    parent: dict[int, int] = {}
    visited: set[int] = set()
    tree_edges: set[tuple[int, int]] = set()
    counter = 0
    heap = [(f_score[start], counter, start)]
    open_set = {start}

    yield Step(distances={start: 0.0}, frontier=set(open_set), current=start,
               message=f"Start A* at {start}, target {end}")

    while heap:
        _, _, u = heapq.heappop(heap)
        if u in visited:
            continue
        open_set.discard(u)
        visited.add(u)
        yield Step(visited=set(visited), distances=dict(g_score), current=u,
                    tree_edges=set(tree_edges), frontier=set(open_set),
                    message=f"Expand {u} (g={g_score[u]:g}, h={h(u):g})")

        if u == end:
            path = _reconstruct(parent, start, end)
            yield Step(visited=set(visited), distances=dict(g_score), path=path,
                        tree_edges=set(tree_edges), done=True,
                        message=f"Reached {end}, distance {g_score[end]:g}")
            return

        for v, w in sorted(graph.neighbors(u).items()):
            if v in visited:
                continue
            tentative = g_score[u] + w
            yield Step(visited=set(visited), distances=dict(g_score), current=u,
                        active_edge=(u, v), tree_edges=set(tree_edges),
                        frontier=set(open_set),
                        message=f"Consider {u} -> {v} (tentative g={tentative:g})")
            if tentative < g_score[v]:
                parent[v] = u
                g_score[v] = tentative
                f_score[v] = tentative + h(v)
                tree_edges.add((u, v))
                counter += 1
                heapq.heappush(heap, (f_score[v], counter, v))
                open_set.add(v)
                yield Step(visited=set(visited), distances=dict(g_score),
                            frontier=set(open_set), tree_edges=set(tree_edges),
                            message=f"Update g[{v}] = {tentative:g}, f = {f_score[v]:g}")

    yield Step(visited=set(visited), distances=dict(g_score), tree_edges=set(tree_edges),
                done=True, message=f"{end} is unreachable from {start}")


def _reconstruct(parent, start, end):
    path = [end]
    while path[-1] != start:
        path.append(parent[path[-1]])
    path.reverse()
    return path
