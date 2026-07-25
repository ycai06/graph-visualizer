"""Shared step representation yielded by every algorithm generator.

Each algorithm is a generator function that yields a Step after every
meaningful unit of work (visiting a node, relaxing an edge, ...). The
visualizer just pulls steps off the generator and renders whatever fields
are populated, so new algorithms don't need any visualizer changes.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Step:
    visited: set[int] = field(default_factory=set)
    frontier: set[int] = field(default_factory=set)
    current: int | None = None
    active_edge: tuple[int, int] | None = None
    tree_edges: set[tuple[int, int]] = field(default_factory=set)
    path: list[int] | None = None
    distances: dict[int, float] | None = None
    order: list[int] | None = None
    message: str = ""
    done: bool = False
