import json
import math
import os

import pygame

from .. import algorithms
from ..graph import Graph
from . import colors, renderer, ui
from .ui import TextInput

WINDOW_W, WINDOW_H = 1180, 760
PANEL_W = 340
SAVE_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "graph.json")

ALGO_FUNCS = {
    "bfs": algorithms.bfs,
    "dfs": algorithms.dfs,
    "dijkstra": algorithms.dijkstra,
    "astar": algorithms.astar,
    "prim": algorithms.prim,
    "kruskal": algorithms.kruskal,
    "toposort": algorithms.toposort,
    "cycle": algorithms.cycle_detect,
}
NEEDS_START = {"bfs", "dfs", "dijkstra", "astar", "prim"}
NEEDS_END = {"astar"}


def point_segment_distance(p, a, b):
    px, py = p
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    length_sq = dx * dx + dy * dy
    if length_sq == 0:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / length_sq))
    proj = (ax + t * dx, ay + t * dy)
    return math.hypot(px - proj[0], py - proj[1])


class App:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Graph Algorithm Visualizer")
        self.screen = pygame.display.set_mode((WINDOW_W, WINDOW_H))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("menlo,consolas,monospace", 16)
        self.small_font = pygame.font.SysFont("menlo,consolas,monospace", 13)

        self.graph = Graph(directed=False)
        self.weighted = False
        self.algorithm = "bfs"
        self.start = None
        self.end = None

        self.armed_node = None
        self.drag_node = None
        self.drag_moved = False
        self.pending_edge = None
        self.text_input: TextInput | None = None

        self.generator = None
        self.steps_cache: list = []
        self.step_index = -1
        self.playing = False
        self.speed = 3.0
        self.time_acc = 0.0

        self.message = "Click empty space to add nodes."

    # -- graph editing -------------------------------------------------
    def canvas_rect(self):
        return pygame.Rect(0, 0, WINDOW_W - PANEL_W, WINDOW_H)

    def reset_run(self):
        self.generator = None
        self.steps_cache = []
        self.step_index = -1
        self.playing = False

    def current_step(self):
        if 0 <= self.step_index < len(self.steps_cache):
            return self.steps_cache[self.step_index]
        return None

    def hovered_node(self, pos):
        if not self.canvas_rect().collidepoint(pos):
            return None
        return self.graph.node_at(pos[0], pos[1])

    def hovered_edge(self, pos):
        if not self.canvas_rect().collidepoint(pos):
            return None
        best, best_dist = None, 10.0
        for e in self.graph.edges():
            a = self.graph.positions[e.u]
            b = self.graph.positions[e.v]
            d = point_segment_distance(pos, a, b)
            if d < best_dist:
                best_dist, best = d, (e.u, e.v)
        return best

    def handle_left_click(self, pos):
        if not self.canvas_rect().collidepoint(pos):
            return
        node = self.graph.node_at(*pos)
        if node is None:
            self.armed_node = None
            self.graph.add_node(*pos)
            self.reset_run()
            return
        if self.armed_node is None:
            self.armed_node = node
        elif self.armed_node == node:
            self.armed_node = None
        else:
            u, v = self.armed_node, node
            self.armed_node = None
            if self.weighted:
                self.pending_edge = (u, v)
                self.text_input = TextInput(f"Weight for edge {u} -> {v}:")
            else:
                self.graph.add_edge(u, v, 1.0)
                self.reset_run()

    def finish_weight_input(self):
        if self.pending_edge is not None and self.text_input is not None:
            weight = self.text_input.value(default=1.0)
            self.graph.add_edge(*self.pending_edge, weight)
            self.reset_run()
        self.pending_edge = None
        self.text_input = None

    def delete_hovered(self, pos):
        node = self.hovered_node(pos)
        if node is not None:
            self.graph.remove_node(node)
            if self.start == node:
                self.start = None
            if self.end == node:
                self.end = None
            self.reset_run()
            return
        edge = self.hovered_edge(pos)
        if edge:
            self.graph.remove_edge(*edge)
            self.reset_run()

    def save_graph(self):
        with open(SAVE_PATH, "w") as f:
            json.dump(self.graph.to_dict(), f, indent=2)
        self.message = f"Saved to {os.path.abspath(SAVE_PATH)}"

    def load_graph(self):
        if not os.path.exists(SAVE_PATH):
            self.message = "No saved graph.json found."
            return
        with open(SAVE_PATH) as f:
            data = json.load(f)
        self.graph = Graph.from_dict(data)
        self.start = None
        self.end = None
        self.reset_run()
        self.message = "Graph loaded."

    # -- algorithm control ----------------------------------------------
    def start_algorithm(self):
        self.reset_run()
        if self.algorithm in NEEDS_START and self.start is None:
            self.message = "Select a start node first (right-click a node)."
            return
        if self.algorithm in NEEDS_END and self.end is None:
            self.message = "Select an end node first (shift+right-click a node)."
            return
        func = ALGO_FUNCS[self.algorithm]
        if self.algorithm == "astar":
            self.generator = func(self.graph, self.start, self.end)
        elif self.algorithm in ("bfs", "dfs", "dijkstra"):
            self.generator = func(self.graph, self.start, self.end)
        elif self.algorithm == "prim":
            self.generator = func(self.graph, self.start)
        else:
            self.generator = func(self.graph)
        self.advance(1)

    def advance(self, n=1):
        for _ in range(n):
            if self.step_index + 1 < len(self.steps_cache):
                self.step_index += 1
                continue
            if self.generator is None:
                return
            try:
                step = next(self.generator)
            except StopIteration:
                self.generator = None
                self.playing = False
                return
            self.steps_cache.append(step)
            self.step_index += 1

    def step_back(self):
        if self.step_index > 0:
            self.step_index -= 1
        self.playing = False

    def toggle_play(self):
        if self.generator is None and self.step_index == -1:
            self.start_algorithm()
            if self.generator is None:
                return
        self.playing = not self.playing

    # -- main loop --------------------------------------------------------
    def run(self):
        running = True
        while running:
            dt = self.clock.tick(60) / 1000.0
            running = self.handle_events()
            if self.playing:
                self.time_acc += dt
                interval = 1.0 / max(self.speed, 0.1)
                while self.time_acc >= interval:
                    self.time_acc -= interval
                    prev_index = self.step_index
                    self.advance(1)
                    if self.generator is None and self.step_index == prev_index:
                        self.playing = False
                        break
            self.draw()
        pygame.quit()

    def handle_events(self):
        mods = pygame.key.get_mods()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            if self.text_input is not None:
                if event.type == pygame.KEYDOWN:
                    result = self.text_input.handle_key(event)
                    if result is not None:
                        self.finish_weight_input()
                continue

            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    self.handle_left_click(event.pos)
                elif event.button == 3:
                    node = self.graph.node_at(*event.pos)
                    self.drag_node = node
                    self.drag_moved = False

            elif event.type == pygame.MOUSEMOTION:
                if self.drag_node is not None and event.buttons[2]:
                    self.graph.positions[self.drag_node] = event.pos
                    self.drag_moved = True

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 3 and self.drag_node is not None:
                    if not self.drag_moved:
                        if mods & pygame.KMOD_SHIFT:
                            self.end = self.drag_node
                        else:
                            self.start = self.drag_node
                        self.reset_run()
                    self.drag_node = None
                    self.drag_moved = False

            elif event.type == pygame.KEYDOWN:
                self.handle_key(event)
        return True

    def handle_key(self, event):
        key_to_algo = {pygame.K_1: "bfs", pygame.K_2: "dfs", pygame.K_3: "dijkstra",
                        pygame.K_4: "astar", pygame.K_5: "prim", pygame.K_6: "kruskal",
                        pygame.K_7: "toposort", pygame.K_8: "cycle"}
        if event.key in key_to_algo:
            self.algorithm = key_to_algo[event.key]
            self.reset_run()
        elif event.key == pygame.K_SPACE:
            self.toggle_play()
        elif event.key == pygame.K_n:
            self.playing = False
            if self.generator is None and self.step_index == -1:
                self.start_algorithm()
            else:
                self.advance(1)
        elif event.key == pygame.K_p:
            self.step_back()
        elif event.key == pygame.K_ESCAPE:
            self.reset_run()
        elif event.key == pygame.K_d:
            self.graph.set_directed(not self.graph.directed)
            self.reset_run()
        elif event.key == pygame.K_w:
            self.weighted = not self.weighted
        elif event.key == pygame.K_c:
            self.graph.clear()
            self.start = None
            self.end = None
            self.reset_run()
        elif event.key == pygame.K_s:
            self.save_graph()
        elif event.key == pygame.K_l:
            self.load_graph()
        elif event.key in (pygame.K_x, pygame.K_DELETE, pygame.K_BACKSPACE):
            self.delete_hovered(pygame.mouse.get_pos())
        elif event.key in (pygame.K_EQUALS, pygame.K_PLUS, pygame.K_KP_PLUS):
            self.speed = min(self.speed + 1, 20)
        elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
            self.speed = max(self.speed - 1, 0.5)

    def draw(self):
        self.screen.fill(colors.BACKGROUND)
        mouse_pos = pygame.mouse.get_pos()
        hovered_node = self.hovered_node(mouse_pos)
        hovered_edge = None if hovered_node is not None else self.hovered_edge(mouse_pos)

        renderer.draw_graph(self.screen, self.graph, self.font, step=self.current_step(),
                             hovered_node=hovered_node, hovered_edge=hovered_edge,
                             armed_node=self.armed_node, start=self.start, end=self.end,
                             show_weights=self.weighted)

        if self.armed_node is not None:
            ax, ay = self.graph.positions[self.armed_node]
            pygame.draw.line(self.screen, colors.NODE_ARMED, (ax, ay), mouse_pos, 2)

        panel_rect = pygame.Rect(WINDOW_W - PANEL_W, 0, PANEL_W, WINDOW_H)
        state = {
            "directed": self.graph.directed,
            "weighted": self.weighted,
            "algorithm": self.algorithm,
            "start": self.start,
            "end": self.end,
            "step": self.current_step(),
        }
        ui.draw_sidebar(self.screen, self.font, self.small_font, panel_rect, state)

        speed_label = self.small_font.render(
            f"Speed: {self.speed:g}x   {'PLAYING' if self.playing else 'PAUSED'}",
            True, colors.TEXT_DIM)
        self.screen.blit(speed_label, (10, WINDOW_H - 24))

        if self.text_input is not None:
            self.text_input.draw(self.screen, self.font)

        pygame.display.flip()
