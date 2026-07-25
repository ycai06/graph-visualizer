from .step import Step


def dfs(graph, start: int, end: int | None = None):
    visited: set[int] = set()
    tree_edges: set[tuple[int, int]] = set()
    parent: dict[int, int] = {}
    stack = [start]

    yield Step(visited=set(visited), frontier={start}, current=start,
               message=f"Start DFS at {start}")

    found = False
    while stack and not found:
        u = stack.pop()
        if u in visited:
            continue
        visited.add(u)
        yield Step(visited=set(visited), current=u, tree_edges=set(tree_edges),
                    message=f"Visit {u}")
        if end is not None and u == end:
            path = _reconstruct(parent, start, end)
            yield Step(visited=set(visited), tree_edges=set(tree_edges), path=path,
                        done=True, message=f"Reached {end}, path length {len(path) - 1}")
            return
        for v in sorted(graph.neighbors(u), reverse=True):
            yield Step(visited=set(visited), current=u, active_edge=(u, v),
                        tree_edges=set(tree_edges), message=f"Examine edge {u} -> {v}")
            if v not in visited:
                parent.setdefault(v, u)
                tree_edges.add((u, v))
                stack.append(v)

    if end is not None:
        yield Step(visited=set(visited), tree_edges=set(tree_edges), done=True,
                    message=f"{end} is unreachable from {start}")
    else:
        yield Step(visited=set(visited), tree_edges=set(tree_edges), done=True,
                    message="DFS complete")


def _reconstruct(parent, start, end):
    path = [end]
    while path[-1] != start:
        path.append(parent[path[-1]])
    path.reverse()
    return path
