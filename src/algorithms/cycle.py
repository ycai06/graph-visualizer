from .step import Step

WHITE, GRAY, BLACK = 0, 1, 2


class _CycleFound(Exception):
    pass


def cycle_detect(graph):
    if graph.directed:
        yield from _directed_cycle(graph)
    else:
        yield from _undirected_cycle(graph)


def _directed_cycle(graph):
    color = {n: WHITE for n in graph.nodes()}
    stack_path: list[int] = []
    tree_edges: set[tuple[int, int]] = set()

    def dfs(u):
        color[u] = GRAY
        stack_path.append(u)
        yield Step(visited={n for n, c in color.items() if c != WHITE},
                    frontier=set(stack_path), current=u, tree_edges=set(tree_edges),
                    message=f"Visit {u} (path: {stack_path})")
        for v in sorted(graph.neighbors(u)):
            yield Step(visited={n for n, c in color.items() if c != WHITE},
                        frontier=set(stack_path), current=u, active_edge=(u, v),
                        tree_edges=set(tree_edges), message=f"Examine edge {u} -> {v}")
            if color[v] == GRAY:
                cycle = stack_path[stack_path.index(v):] + [v]
                yield Step(visited={n for n, c in color.items() if c != WHITE},
                            path=cycle, tree_edges=set(tree_edges), done=True,
                            message=f"Cycle found: {' -> '.join(map(str, cycle))}")
                raise _CycleFound
            if color[v] == WHITE:
                tree_edges.add((u, v))
                yield from dfs(v)
        color[u] = BLACK
        stack_path.pop()

    try:
        for start in sorted(graph.nodes()):
            if color[start] == WHITE:
                yield from dfs(start)
    except _CycleFound:
        return

    yield Step(visited=set(graph.nodes()), tree_edges=set(tree_edges), done=True,
                message="No cycle detected; graph is a DAG")


def _undirected_cycle(graph):
    visited: set[int] = set()
    tree_edges: set[tuple[int, int]] = set()

    def dfs(u, parent):
        visited.add(u)
        yield Step(visited=set(visited), current=u, tree_edges=set(tree_edges),
                    message=f"Visit {u}")
        for v in sorted(graph.neighbors(u)):
            if v == parent:
                continue
            yield Step(visited=set(visited), current=u, active_edge=(u, v),
                        tree_edges=set(tree_edges), message=f"Examine edge {u} - {v}")
            if v in visited:
                yield Step(visited=set(visited), path=[u, v], tree_edges=set(tree_edges),
                            done=True, message=f"Cycle found via back edge {u} - {v}")
                raise _CycleFound
            tree_edges.add(tuple(sorted((u, v))))
            yield from dfs(v, u)

    try:
        for start in sorted(graph.nodes()):
            if start not in visited:
                yield from dfs(start, None)
    except _CycleFound:
        return

    yield Step(visited=set(graph.nodes()), tree_edges=set(tree_edges), done=True,
                message="No cycle detected")
