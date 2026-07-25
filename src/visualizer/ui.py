import pygame

from . import colors

ALGORITHMS = [
    ("1", "bfs", "BFS", "start"),
    ("2", "dfs", "DFS", "start"),
    ("3", "dijkstra", "Dijkstra", "start"),
    ("4", "astar", "A*", "start+end"),
    ("5", "prim", "Prim's MST", "start"),
    ("6", "kruskal", "Kruskal's MST", "none"),
    ("7", "toposort", "Topological Sort", "none (directed)"),
    ("8", "cycle", "Cycle Detection", "none"),
]


class TextInput:
    """A tiny modal numeric input used to enter an edge weight."""

    def __init__(self, prompt: str):
        self.prompt = prompt
        self.text = ""
        self.active = True

    def handle_key(self, event):
        if event.key == pygame.K_RETURN:
            self.active = False
            return True
        if event.key == pygame.K_ESCAPE:
            self.text = ""
            self.active = False
            return False
        if event.key == pygame.K_BACKSPACE:
            self.text = self.text[:-1]
        elif event.unicode and (event.unicode.isdigit() or event.unicode in ".-"):
            self.text += event.unicode
        return None

    def value(self, default=1.0):
        try:
            return float(self.text) if self.text else default
        except ValueError:
            return default

    def draw(self, screen, font):
        w, h = 260, 70
        cx, cy = screen.get_width() // 2, screen.get_height() // 2
        rect = pygame.Rect(cx - w // 2, cy - h // 2, w, h)
        pygame.draw.rect(screen, colors.PANEL_BG, rect, border_radius=6)
        pygame.draw.rect(screen, colors.TEXT_ACCENT, rect, 2, border_radius=6)
        label = font.render(self.prompt, True, colors.TEXT)
        screen.blit(label, (rect.x + 12, rect.y + 10))
        value = font.render(self.text + "|", True, colors.TEXT_ACCENT)
        screen.blit(value, (rect.x + 12, rect.y + 36))


def draw_sidebar(screen, font, small_font, panel_rect, state):
    pygame.draw.rect(screen, colors.PANEL_BG, panel_rect)
    pygame.draw.line(screen, colors.PANEL_BORDER, (panel_rect.x, 0),
                      (panel_rect.x, panel_rect.height), 2)

    x = panel_rect.x + 16
    y = 14
    line_h = 20

    def draw_line(text, color=colors.TEXT, font_obj=font):
        nonlocal y
        screen.blit(font_obj.render(text, True, color), (x, y))
        y += line_h

    draw_line("Graph Algorithm Visualizer", colors.TEXT_ACCENT)
    y += 6

    draw_line(f"Mode: {'DIRECTED' if state['directed'] else 'UNDIRECTED'}", colors.TEXT_DIM,
               small_font)
    draw_line(f"Weighted edges: {'ON' if state['weighted'] else 'OFF (all = 1)'}",
               colors.TEXT_DIM, small_font)
    y += 8

    draw_line("Algorithms:")
    for key, algo_id, name, needs in ALGORITHMS:
        active = state["algorithm"] == algo_id
        color = colors.TEXT_ACCENT if active else colors.TEXT_DIM
        marker = ">" if active else " "
        draw_line(f"{marker} [{key}] {name} ({needs})", color, small_font)
    y += 8

    draw_line("Controls:")
    for line in [
        "Click empty: add node",
        "Click node, click node: add edge",
        "Right-drag node: move it",
        "Right-click node: set START",
        "Shift+Right-click: set END",
        "X: delete hovered node/edge",
        "D: toggle directed   W: toggle weighted",
        "C: clear graph   S/L: save/load",
        "Space: play/pause   N: step   P: back",
        "+/-: speed   Esc: reset run",
    ]:
        draw_line(line, colors.TEXT_DIM, small_font)
    y += 8

    start = state.get("start")
    end = state.get("end")
    draw_line(f"Start: {start if start is not None else '-'}   "
              f"End: {end if end is not None else '-'}")
    y += 4

    step = state.get("step")
    if step is not None:
        draw_line("Status:", colors.TEXT_ACCENT)
        _wrap_text(screen, step.message, small_font, x, y, panel_rect.width - 32,
                    colors.TEXT)
        y += line_h * (1 + len(step.message) // 34)

        if step.distances:
            y += 6
            draw_line("Distances:", colors.TEXT_ACCENT)
            for node_id in sorted(step.distances):
                d = step.distances[node_id]
                dtext = "inf" if d == float("inf") else f"{d:g}"
                draw_line(f"  {node_id}: {dtext}", colors.TEXT_DIM, small_font)

        if step.order:
            y += 6
            draw_line("Order: " + ", ".join(map(str, step.order)), colors.TEXT_DIM,
                        small_font)

        if step.path:
            y += 6
            draw_line("Path: " + " -> ".join(map(str, step.path)), colors.NODE_PATH
                        if hasattr(colors, "NODE_PATH") else colors.TEXT, small_font)


def _wrap_text(screen, text, font, x, y, max_width, color):
    words = text.split(" ")
    line = ""
    for word in words:
        trial = f"{line} {word}".strip()
        if font.size(trial)[0] > max_width and line:
            screen.blit(font.render(line, True, color), (x, y))
            y += 18
            line = word
        else:
            line = trial
    if line:
        screen.blit(font.render(line, True, color), (x, y))
