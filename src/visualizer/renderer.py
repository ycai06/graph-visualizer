import math

import pygame

from . import colors

NODE_RADIUS = 18
ARROW_SIZE = 10


def _edge_color(step, u, v):
    if step is None:
        return colors.EDGE_DEFAULT
    if step.path and _consecutive(step.path, u, v):
        return colors.EDGE_PATH
    if step.active_edge == (u, v) or step.active_edge == (v, u):
        return colors.EDGE_ACTIVE
    key_fwd, key_rev = (u, v), (v, u)
    if key_fwd in step.tree_edges or key_rev in step.tree_edges:
        return colors.EDGE_TREE
    return colors.EDGE_DEFAULT


def _consecutive(path, u, v):
    for a, b in zip(path, path[1:]):
        if (a, b) == (u, v) or (a, b) == (v, u):
            return True
    return False


def _node_color(step, node_id, start, end):
    if step is not None:
        if step.path and node_id in step.path:
            return colors.NODE_PATH
        if step.current == node_id:
            return colors.NODE_CURRENT
        if node_id in step.frontier:
            return colors.NODE_FRONTIER
        if node_id in step.visited:
            return colors.NODE_VISITED
    if node_id == start:
        return colors.NODE_START
    if node_id == end:
        return colors.NODE_END
    return colors.NODE_DEFAULT


def draw_edge(screen, graph, font, u, v, weight, color, show_weight, width=3):
    ux, uy = graph.positions[u]
    vx, vy = graph.positions[v]
    dx, dy = vx - ux, vy - uy
    dist = math.hypot(dx, dy) or 1.0
    ux_dir, uy_dir = dx / dist, dy / dist
    start = (ux + ux_dir * NODE_RADIUS, uy + uy_dir * NODE_RADIUS)
    end = (vx - ux_dir * NODE_RADIUS, vy - uy_dir * NODE_RADIUS)
    pygame.draw.line(screen, color, start, end, width)

    if graph.directed:
        angle = math.atan2(-(end[1] - start[1]), end[0] - start[0])
        for sign in (1, -1):
            a = angle + sign * math.radians(150)
            tip = (end[0] + ARROW_SIZE * math.cos(a), end[1] - ARROW_SIZE * math.sin(a))
            pygame.draw.line(screen, color, end, tip, width)

    if show_weight:
        mid = ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2)
        label = font.render(f"{weight:g}", True, colors.WEIGHT_TEXT)
        rect = label.get_rect(center=mid)
        pygame.draw.rect(screen, colors.PANEL_BG, rect.inflate(6, 2))
        screen.blit(label, rect)


def draw_graph(screen, graph, font, step=None, hovered_node=None, hovered_edge=None,
                armed_node=None, start=None, end=None, show_weights=True):
    for e in graph.edges():
        color = _edge_color(step, e.u, e.v)
        if hovered_edge == (e.u, e.v) or hovered_edge == (e.v, e.u):
            color = colors.EDGE_HOVER
        draw_edge(screen, graph, font, e.u, e.v, e.weight, color, show_weights)

    for node_id, (x, y) in graph.positions.items():
        color = _node_color(step, node_id, start, end)
        pygame.draw.circle(screen, color, (x, y), NODE_RADIUS)

        border_color = colors.NODE_BORDER
        border_width = 2
        if node_id == armed_node:
            border_color = colors.NODE_ARMED
            border_width = 4
        elif node_id == hovered_node:
            border_color = colors.NODE_HOVER_BORDER
            border_width = 3
        pygame.draw.circle(screen, border_color, (x, y), NODE_RADIUS, border_width)

        label = font.render(str(node_id), True, colors.TEXT)
        screen.blit(label, label.get_rect(center=(x, y)))
