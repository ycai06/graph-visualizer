from collections import deque

from .step import Step


def bfs(graph, start: int, end: int | None = None):
    visited = {start}
    frontier = {start}
    parent: dict[int, int] = {}
    queue = deque([start])
    tree_edges: set[tuple[int, int]] = set()

    yield Step(visited=set(visited), frontier=set(frontier), current=start,
               message=f"Start BFS at {start}")

    while queue:
        u = queue.popleft()
        frontier.discard(u)
        for v in sorted(graph.neighbors(u)):
            yield Step(visited=set(visited), frontier=set(frontier), current=u,
                        active_edge=(u, v), tree_edges=set(tree_edges),
                        message=f"Examine edge {u} -> {v}")
            if v not in visited:
                visited.add(v)
                frontier.add(v)
                parent[v] = u
                tree_edges.add((u, v))
                queue.append(v)
                yield Step(visited=set(visited), frontier=set(frontier), current=u,
                            tree_edges=set(tree_edges), message=f"Discover {v}")
                if end is not None and v == end:
                    path = _reconstruct(parent, start, end)
                    yield Step(visited=set(visited), frontier=set(frontier),
                                tree_edges=set(tree_edges), path=path, done=True,
                                message=f"Reached {end}, path length {len(path) - 1}")
                    return

    if end is not None:
        yield Step(visited=set(visited), tree_edges=set(tree_edges), done=True,
                    message=f"{end} is unreachable from {start}")
    else:
        yield Step(visited=set(visited), tree_edges=set(tree_edges), done=True,
                    message="BFS complete")


def _reconstruct(parent, start, end):
    path = [end]
    while path[-1] != start:
        path.append(parent[path[-1]])
    path.reverse()
    return path
