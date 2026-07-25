"""Core graph data structure used by both the visualizer and the algorithms."""

from __future__ import annotations

import math
from dataclasses import dataclass, field


@dataclass
class Edge:
    u: int
    v: int
    weight: float = 1.0


class Graph:
    """A node/edge graph that can be toggled between directed and undirected.

    Nodes are stored with their (x, y) canvas position so algorithms like A*
    can derive a Euclidean-distance heuristic straight from the layout.
    """

    def __init__(self, directed: bool = False) -> None:
        self.directed = directed
        self.positions: dict[int, tuple[float, float]] = {}
        self.adj: dict[int, dict[int, float]] = {}
        self._next_id = 0

    def add_node(self, x: float, y: float) -> int:
        node_id = self._next_id
        self._next_id += 1
        self.positions[node_id] = (x, y)
        self.adj[node_id] = {}
        return node_id

    def remove_node(self, node_id: int) -> None:
        self.positions.pop(node_id, None)
        self.adj.pop(node_id, None)
        for neighbors in self.adj.values():
            neighbors.pop(node_id, None)

    def add_edge(self, u: int, v: int, weight: float = 1.0) -> None:
        if u == v or u not in self.adj or v not in self.adj:
            return
        self.adj[u][v] = weight
        if not self.directed:
            self.adj[v][u] = weight

    def remove_edge(self, u: int, v: int) -> None:
        self.adj.get(u, {}).pop(v, None)
        if not self.directed:
            self.adj.get(v, {}).pop(u, None)

    def has_edge(self, u: int, v: int) -> bool:
        return v in self.adj.get(u, {})

    def neighbors(self, node_id: int) -> dict[int, float]:
        return self.adj.get(node_id, {})

    def nodes(self) -> list[int]:
        return list(self.positions.keys())

    def edges(self) -> list[Edge]:
        seen: set[tuple[int, int]] = set()
        result = []
        for u, neighbors in self.adj.items():
            for v, w in neighbors.items():
                key = (u, v) if self.directed else tuple(sorted((u, v)))
                if key in seen:
                    continue
                seen.add(key)
                result.append(Edge(u, v, w))
        return result

    def node_at(self, x: float, y: float, radius: float = 18.0) -> int | None:
        for node_id, (nx, ny) in self.positions.items():
            if math.hypot(nx - x, ny - y) <= radius:
                return node_id
        return None

    def euclidean(self, a: int, b: int) -> float:
        ax, ay = self.positions[a]
        bx, by = self.positions[b]
        return math.hypot(ax - bx, ay - by)

    def clear(self) -> None:
        self.positions.clear()
        self.adj.clear()
        self._next_id = 0

    def set_directed(self, directed: bool) -> None:
        if directed == self.directed:
            return
        self.directed = directed
        if directed:
            return
        # Undirected: mirror every existing edge.
        for u, neighbors in list(self.adj.items()):
            for v, w in list(neighbors.items()):
                self.adj[v][u] = w

    def to_dict(self) -> dict:
        return {
            "directed": self.directed,
            "positions": self.positions,
            "edges": [(e.u, e.v, e.weight) for e in self.edges()],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Graph":
        g = cls(directed=data.get("directed", False))
        id_map = {}
        for node_id, (x, y) in data["positions"].items():
            new_id = g.add_node(x, y)
            id_map[int(node_id)] = new_id
        for u, v, w in data["edges"]:
            g.add_edge(id_map[int(u)], id_map[int(v)], w)
        return g
