from collections import deque

from .step import Step


def toposort(graph):
    """Kahn's algorithm. Only meaningful on a directed graph."""
    indegree = {n: 0 for n in graph.nodes()}
    for u in graph.nodes():
        for v in graph.neighbors(u):
            indegree[v] += 1

    queue = deque(sorted(n for n, d in indegree.items() if d == 0))
    order: list[int] = []
    visited: set[int] = set()

    yield Step(frontier=set(queue), message=f"Nodes with indegree 0: {sorted(queue)}")

    while queue:
        u = queue.popleft()
        order.append(u)
        visited.add(u)
        yield Step(visited=set(visited), order=list(order), current=u,
                    frontier=set(queue), message=f"Place {u} in order")
        for v in sorted(graph.neighbors(u)):
            indegree[v] -= 1
            yield Step(visited=set(visited), order=list(order), current=u,
                        active_edge=(u, v), frontier=set(queue),
                        message=f"Remove edge {u} -> {v}; indegree[{v}] = {indegree[v]}")
            if indegree[v] == 0:
                queue.append(v)
                yield Step(visited=set(visited), order=list(order), frontier=set(queue),
                            message=f"{v} now has indegree 0, enqueue")

    if len(order) != len(graph.nodes()):
        yield Step(visited=set(visited), order=list(order), done=True,
                    message="Cycle detected: no valid topological order exists")
    else:
        yield Step(visited=set(visited), order=list(order), done=True,
                    message=f"Topological order: {order}")
